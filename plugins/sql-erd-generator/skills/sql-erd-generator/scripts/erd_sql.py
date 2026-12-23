"""Replay PostgreSQL DDL (feature scripts, then service scripts) into the final schema. Standard library only.

Tolerant by design: the scripts are often a partial set, so a missing table is a note, not a failure.
"""
import re

# ---------------------------------------------------------------------------- tokens

WORD, QUOTED, STRING, NUMBER, OP, HOLE = "word", "quoted", "string", "number", "op", "hole"

TOKEN = re.compile(r"""
    (?P<space>\s+)
  | (?P<line>--[^\n]*)
  | (?P<block>/\*)
  | (?P<hole>\$\{[^}\n]*\} | \#\{[^}\n]*\} | \{\{[^}\n]*\}\} | \{[A-Za-z_][\w.\-]*\} | <[A-Za-z_]\w*>(?=\s*\.|\w)
            | (?<![:\w]):"?[A-Za-z_]\w*"?(?!:) | @[A-Za-z_]\w*@ | %[A-Za-z_]\w*%)
  | (?P<dollar>\$(?:[A-Za-z_]\w*)?\$)
  | (?P<estr>[eE]'(?:[^'\\]|\\.|'')*')
  | (?P<str>(?:[bBxXnN]|[uU]&)?'(?:[^']|'')*')
  | (?P<quoted>"(?:[^"]|"")*")
  | (?P<number>\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)
  | (?P<word>[^\W\d]\w*(?:\$\w*)*)
  | (?P<op>::|<=|>=|<>|!=|\|\||.)
""", re.X | re.S)
HOLE_ONLY = re.compile(r"^(\$\{[^}]*\}|#\{[^}]*\}|\{\{[^}]*\}\}|\{[\w.\-]+\}|<\w+>|@\w+@|%\w+%)$")


class Tok:
    __slots__ = ("kind", "text", "line", "start", "end")

    def __init__(self, kind, text, line, start, end):
        self.kind, self.text, self.line, self.start, self.end = kind, text, line, start, end

    def __repr__(self):
        return f"{self.kind}:{self.text}"


def tokenize(sql, line=1):
    out, i, n = [], 0, len(sql)
    statement_start = True
    while i < n:
        if statement_start and sql[i] == "\\":               # psql command: \i, \c, \set
            j = sql.find("\n", i)
            i = n if j < 0 else j
            continue
        m = TOKEN.match(sql, i)
        kind, text, j = m.lastgroup, m.group(), m.end()
        if kind == "block":                                   # comments nest in PostgreSQL
            depth, j = 1, i + 2
            while j < n and depth:
                if sql.startswith("/*", j):
                    depth, j = depth + 1, j + 2
                elif sql.startswith("*/", j):
                    depth, j = depth - 1, j + 2
                else:
                    j += 1
        elif kind == "dollar":
            close = sql.find(text, j)
            body_end = n if close < 0 else close
            out.append(Tok(STRING, sql[j:body_end], line + sql.count("\n", i, j), i, min(n, body_end + len(text))))
            j = min(n, body_end + len(text))
            statement_start = False
        elif kind == "space" or kind == "line":
            pass
        else:
            if kind == "word":
                tok = Tok(WORD, text.lower(), line, i, j)
            elif kind == "quoted":
                inner = text[1:-1].replace('""', '"')
                tok = Tok(HOLE if HOLE_ONLY.match(inner) else QUOTED, inner, line, i, j)
            elif kind == "estr":
                body = text[2:-1].replace("''", "'")
                body = body.replace("\\n", "\n").replace("\\t", "\t").replace("\\'", "'").replace("\\\\", "\\")
                tok = Tok(STRING, body, line, i, j)
            elif kind == "str":
                tok = Tok(STRING, text[text.index("'") + 1:-1].replace("''", "'"), line, i, j)
            elif kind == "hole":
                tok = Tok(HOLE, text, line, i, j)
            elif kind == "number":
                tok = Tok(NUMBER, text, line, i, j)
            else:
                tok = Tok(OP, text, line, i, j)
            out.append(tok)
            statement_start = tok.kind == OP and text == ";"
        line += sql.count("\n", i, j)
        i = j
    # ${prefix}employee -> employee
    joined = []
    for k, t in enumerate(out):
        if t.kind == HOLE and k + 1 < len(out) and out[k + 1].kind in (WORD, QUOTED) and out[k + 1].start == t.end:
            continue
        joined.append(t)
    return joined


COPY_DATA = re.compile(r"(?ims)^(\s*copy\s[^;]*?from\s+stdin[^;]*;)[^\n]*\n(.*?)^\\\.[ \t]*$")


def statements(sql, line=1):
    sql = COPY_DATA.sub(lambda m: m.group(1) + "\n" + re.sub(r"[^\n]", "", m.group(2)), sql)
    current, depth = [], 0
    for t in tokenize(sql, line):
        if t.kind == OP:
            if t.text in "([":
                depth += 1
            elif t.text in ")]":
                depth = max(0, depth - 1)
            elif t.text == ";" and depth == 0:
                if current:
                    yield current
                current = []
                continue
        current.append(t)
    if current:
        yield current


# ---------------------------------------------------------------------------- model

class Column:
    def __init__(self, name, type_):
        self.name, self.type = name, type_
        self.nullable, self.default, self.comment = True, None, ""
        self.identity = self.generated = False
        self.origin = None                 # script label where it was added
        self.by_service = False            # added or changed by a service script
        self.enum = None


class Key:
    def __init__(self, name, cols):
        self.name, self.cols = name, cols


class ForeignKey:
    def __init__(self, name, cols, ref, ref_cols, on_delete="", origin=None):
        self.name, self.cols, self.ref, self.ref_cols = name, cols, ref, ref_cols
        self.on_delete, self.origin = on_delete, origin


class Table:
    def __init__(self, key, module, origin):
        self.key = key                     # (schema, name)
        self.module, self.origin = module, origin
        self.columns = {}
        self.pk = None                     # Key
        self.uniques, self.fks = [], []
        self.comment, self.partitions = "", 0
        self.missing = False               # used by the scripts but never created in this set
        self.known_columns = True          # False for CREATE TABLE AS
        self.history = []

    @property
    def name(self):
        return self.key[1]


class Tokens:
    """Cursor over one statement."""

    def __init__(self, toks):
        self.t, self.i = toks, 0

    def peek(self, k=0):
        return self.t[self.i + k] if self.i + k < len(self.t) else None

    def done(self):
        return self.i >= len(self.t)

    def at(self, *words):
        for k, w in enumerate(words):
            p = self.peek(k)
            if p is None or p.text != w or p.kind not in (WORD, OP):
                return False
        return True

    def take(self, *words):
        if self.at(*words):
            self.i += len(words)
            return True
        return False

    def next(self):
        t = self.peek()
        self.i += 1
        return t

    def name(self):
        """[hole.][catalog.][schema.]name -> (schema, name); None when it is only a placeholder."""
        parts = []
        while True:
            t = self.peek()
            if t is None or t.kind not in (WORD, QUOTED, HOLE):
                break
            self.i += 1
            parts.append(None if t.kind == HOLE else t.text)
            if not self.at("."):
                break
            self.i += 1
        if not parts or parts[-1] is None:
            return None
        return (parts[-2] if len(parts) > 1 and parts[-2] else "", parts[-1])

    def group(self):
        """Tokens inside the ( ) that starts here."""
        if not self.at("("):
            return None
        depth, start = 0, self.i + 1
        while not self.done():
            t = self.next()
            if t.kind == OP and t.text == "(":
                depth += 1
            elif t.kind == OP and t.text == ")":
                depth -= 1
                if depth == 0:
                    return self.t[start:self.i - 1]
        return self.t[start:]


def split_commas(toks):
    out, cur, depth = [], [], 0
    for t in toks:
        if t.kind == OP and t.text in "([":
            depth += 1
        elif t.kind == OP and t.text in ")]":
            depth -= 1
        if t.kind == OP and t.text == "," and depth == 0:
            out.append(cur)
            cur = []
        else:
            cur.append(t)
    if cur:
        out.append(cur)
    return out


def names_in(toks):
    """Column names of a key; None when one of them is an expression."""
    names = []
    for part in split_commas(toks or []):
        if not part or part[0].kind not in (WORD, QUOTED):
            return None
        if any(t.kind == OP and t.text not in "." for t in part[1:]):
            return None
        names.append(part[0].text)
    return names or None


def spell(toks):
    """Token list back to readable SQL."""
    out = ""
    for a, t in enumerate(toks):
        text = "'" + t.text.replace("'", "''") + "'" if t.kind == STRING else \
               ('"' + t.text + '"' if t.kind == QUOTED else t.text)
        glue = a and not (t.text in (")", ",", ".", "::", "[", "]", "(") or toks[a - 1].text in ("(", ".", "::", "["))
        out += (" " if glue else "") + text
    return out


TYPE_NAMES = [(r"^character varying", "varchar"), (r"^character(?=\(|$)", "char"), (r"^bpchar", "char"),
              (r"^timestamp(\(\d\))? with time zone", r"timestamptz\1"), (r"^timestamp(\(\d\))? without time zone", r"timestamp\1"),
              (r"^time(\(\d\))? with time zone", r"timetz\1"), (r"^time(\(\d\))? without time zone", r"time\1"),
              (r"^(int4|int)(?=\b)", "integer"), (r"^int8\b", "bigint"), (r"^int2\b", "smallint"), (r"^bool\b", "boolean"),
              (r"^decimal\b", "numeric"), (r"^float8\b", "double precision"), (r"^float4\b", "real"),
              (r"^serial4\b", "serial"), (r"^serial8\b", "bigserial"), (r"^pg_catalog\.", "")]


def type_name(toks):
    toks = [t for i, t in enumerate(toks) if not (t.kind == HOLE or (t.text == "." and i and toks[i - 1].kind == HOLE))]
    text = re.sub(r"\s+", " ", spell(toks)).replace(", ", ",").strip().replace('"', "")
    for rx, to in TYPE_NAMES:
        text = re.sub(rx, to, text)
    return text


STOP = {"constraint", "not", "null", "default", "primary", "unique", "references", "check", "collate", "generated",
        "storage", "compression", "using", "deferrable", "initially", "enable", "disable", "no", "with", "on"}
TABLE_RULE = {"constraint", "primary", "unique", "foreign", "check", "exclude", "like"}


# ---------------------------------------------------------------------------- replay

class Schema:
    def __init__(self):
        self.tables = {}
        self.enums = {}
        self.indexes = {}                  # unique index name -> (table key, Key)
        self.temp = set()
        self.partitions = {}               # partition key -> parent key
        self.dropped = {}                  # table key -> where
        self.search_path = ""
        self.notes = []                    # {level, text, file, line}
        self.script = None
        self.line = 0
        self.condition = ""

    # ---- helpers

    def note(self, level, text):
        n = {"level": level, "text": text, "file": self.script.name if self.script else "", "line": self.line}
        if n not in self.notes:
            self.notes.append(n)

    def log(self, table, text):
        table.history.append({"text": text, "file": self.script.name, "line": self.line,
                              "kind": self.script.kind, "module": self.script.module})

    def key(self, name):
        schema, table = name
        schema = schema or self.search_path
        return ("" if schema == "public" else schema, table)

    def find(self, name):
        """The table a name means: exact, then the only table with that name in any schema."""
        key = self.key(name)
        if key in self.tables:
            return self.tables[key]
        same = [t for k, t in self.tables.items() if k[1] == key[1]]
        if len(same) == 1 and (not name[0] or not same[0].key[0]):
            return same[0]
        return None

    def need(self, name):
        """Table for an ALTER; a placeholder when the set does not have its CREATE TABLE."""
        table = self.find(name)
        if table is None:
            key = self.key(name)
            table = Table(key, self.script.module, self.script.name)
            table.missing = True
            self.tables[key] = table
            self.note("warn", f"{key[1]} is changed here, but no script in the set creates it; only the columns seen here are drawn")
        return table

    # ---- run

    def run(self, script):
        self.script, self.search_path = script, ""
        for toks in statements(script.text):
            self.statement(toks)

    def statement(self, toks):
        c = Tokens(toks)
        self.line = toks[0].line
        first = toks[0].text if toks[0].kind == WORD else ""
        try:
            if first == "create":
                self.create(c, toks)
            elif first == "alter":
                self.alter(c)
            elif first == "drop":
                self.drop(c)
            elif first == "comment":
                self.comment(c)
            elif first == "do":
                for t in toks:
                    if t.kind == STRING:
                        self.block(t)
                        break
            elif first == "set" or (first == "select" and len(toks) > 4 and toks[1].text in ("set_config", "pg_catalog")):
                self.path(toks)
            elif first == "select" and any(t.kind == WORD and t.text == "into" for t in toks):
                self.select_into(toks)
        except (IndexError, AttributeError, TypeError) as e:          # one odd statement must not stop the set
            self.note("warn", f"could not read this statement, so it is not in the diagram: {spell(toks[:12])} … ({type(e).__name__})")

    def path(self, toks):
        for i, t in enumerate(toks):
            if t.text == "search_path":
                for u in toks[i + 1:]:
                    if u.kind in (WORD, QUOTED, STRING) and u.text not in ("to", "=", "local", ""):
                        self.search_path = u.text if u.text not in ("public", "pg_catalog", "default") else ""
                        return
                    if u.kind == HOLE:
                        self.search_path = ""
                        return

    # ---- DO blocks

    def block(self, tok):
        for toks in statements(tok.text, tok.line):
            start, depth, condition = 0, 0, ""
            opened = None
            for i, t in enumerate(toks):
                if t.kind == OP and t.text == "(":
                    depth += 1
                elif t.kind == OP and t.text == ")":
                    depth -= 1
                elif depth == 0 and t.kind == WORD:
                    if t.text in ("if", "elsif") and (i == 0 or toks[i - 1].text in ("then", "else", "begin", "loop") or i == start):
                        if not (i and toks[i - 1].text == "end"):
                            opened = i
                    if t.text in ("then", "else", "begin", "loop"):
                        if t.text == "then" and opened is not None:
                            condition = spell(toks[opened:i])
                        start = i + 1
            rest = toks[start:]
            if not rest or rest[0].kind != WORD:
                continue
            if rest[0].text == "execute":
                self.execute(rest)
            elif rest[0].text in ("create", "alter", "drop", "comment"):
                self.line = rest[0].line
                if condition and not re.search(r"(?i)information_schema|pg_|to_regclass|\bexists\b|not found|\bv?_?exists|is null", condition):
                    self.note("warn", f"this change runs only when a condition is true ({condition[:90]}); the diagram shows it as applied")
                self.statement(rest)

    def execute(self, toks):
        body = toks[1:]
        self.line = toks[0].line
        if body and body[0].text == "format":
            inner = Tokens(body[1:]).group() or []
            args = split_commas(inner)
            text = args[0][0].text if args and args[0] and args[0][0].kind == STRING else ""
            values = [a[0].text if len(a) == 1 and a[0].kind == STRING else None for a in args[1:]]
            it = iter(values)

            def fill(m):
                v = next(it, None)
                return v if v is not None else "${value}"
            text = re.sub(r"%(?:\d+\$)?[IsL]", fill, text)
        else:
            text, depth, gap = "", 0, False
            for t in body:
                if t.kind == WORD and t.text in ("using", "into") and depth == 0:
                    break
                if t.kind == OP and t.text == "(":
                    depth += 1
                elif t.kind == OP and t.text == ")":
                    depth -= 1
                if t.kind == STRING and depth == 0:
                    text, gap = text + t.text, False
                elif t.kind in (WORD, QUOTED) and not gap:
                    text, gap = text + "${value}", True
        if re.match(r"(?i)\s*(create|alter|drop|comment)\b", text):
            line = self.line
            for st in statements(text, line):
                for t in st:
                    t.line = line
                self.statement(st)

    # ---- CREATE

    def create(self, c, toks):
        c.take("create")
        c.take("or", "replace")
        temp = False
        while c.peek() and c.peek().text in ("global", "local", "temp", "temporary", "unlogged", "foreign", "unique"):
            if c.at("unique"):
                break
            temp |= c.peek().text in ("temp", "temporary")
            c.next()
        if c.take("table"):
            return self.create_table(c, temp)
        if c.take("unique", "index"):
            return self.unique_index(c)
        if c.take("type"):
            name = c.name()
            if name and c.take("as", "enum"):
                self.enums.setdefault(name[1], [t.text for t in c.group() or [] if t.kind == STRING])
            return
        if c.at("function") or c.at("procedure"):
            for t in toks:
                if t.kind == STRING and re.search(r"(?i)\b(create\s+table|alter\s+table)\b", t.text):
                    self.note("warn", "a function here changes tables when it is called; those changes are not in the diagram")
                    break

    def create_table(self, c, temp):
        guarded = c.take("if", "not", "exists")
        name = c.name()
        if name is None:
            return self.note("warn", "a table with a name built at run time is not in the diagram")
        if temp:
            self.temp.add(name[1])
            return
        self.temp.discard(name[1])
        key = self.key(name)
        if c.take("partition", "of"):
            parent = self.find(c.name() or ("", ""))
            if parent and parent.name != key[1]:
                self.partitions[key] = parent.key
                parent.partitions += 1
            return
        old = self.tables.get(key)
        fresh = Table(key, self.script.module, self.script.name)
        saved, self.tables[key] = old, fresh
        body = c.group() if c.at("(") else None
        if body is not None:
            for part in split_commas(body):
                if part:
                    self.table_part(fresh, Tokens(part), part)
        if c.take("inherits"):
            for part in split_commas(c.group() or []):
                parent = self.find(Tokens(part).name() or ("", ""))
                if parent:
                    merged = {n: self.copy(col) for n, col in parent.columns.items()}
                    merged.update(fresh.columns)
                    fresh.columns = merged
        if any(t.kind == WORD and t.text == "as" for t in c.t[c.i:]) and (body is None or not fresh.columns or self.bare(fresh)):
            fresh.known_columns = False
            fresh.columns = {}
            self.note("warn", f"{key[1]} is created from a query (CREATE TABLE AS), so its columns are not known")
        self.finish_not_null(fresh)
        if saved is not None and not saved.missing:
            self.tables[key] = saved
            extra = [n for n in fresh.columns if n not in saved.columns]
            lost = f"; {', '.join(extra)} would not be added" if extra else ""
            if guarded:
                if extra:
                    self.note("warn", f"{key[1]} already exists (from {saved.origin}), so CREATE TABLE IF NOT EXISTS does nothing here{lost}")
            else:
                self.note("warn", f"{key[1]} is created twice (first in {saved.origin}); the first one is kept{lost}")
            return
        if saved is not None:                         # changed before it was created: keep both parts
            for n, col in saved.columns.items():
                fresh.columns.setdefault(n, col)
            fresh.fks += saved.fks
            fresh.history = saved.history
        self.dropped.pop(key, None)
        self.log(fresh, "created")

    @staticmethod
    def bare(table):
        return all(not col.type for col in table.columns.values())

    @staticmethod
    def copy(col):
        new = Column(col.name, col.type)
        new.nullable, new.default, new.comment, new.origin = col.nullable, col.default, col.comment, col.origin
        return new

    def finish_not_null(self, table):
        if table.pk:
            for n in table.pk.cols:
                if n in table.columns:
                    table.columns[n].nullable = False

    def table_part(self, table, c, part):
        head = c.peek()
        if head.kind == WORD and head.text in TABLE_RULE and not (
                len(part) > 1 and head.text in ("like",) and part[1].kind == OP):
            if c.take("like"):
                source = self.find(c.name() or ("", ""))
                if source:
                    everything = any(t.text in ("all", "indexes") for t in c.t[c.i:])
                    for n, col in source.columns.items():
                        table.columns[n] = self.copy(col)
                        table.columns[n].origin = self.script.name
                    if everything and source.pk:
                        table.pk = Key(f"{table.name}_pkey", list(source.pk.cols))
                return
            return self.table_rule(table, c)
        self.column(table, c)

    def column(self, table, c, log=False):
        name = c.next()
        if name.kind not in (WORD, QUOTED):
            return None
        kind = []
        while not c.done():
            t = c.peek()
            if t.kind == WORD and t.text in STOP and not (t.text == "with" and kind and kind[-1].text in ("timestamp", "time", ")")):
                break
            if t.kind == WORD and t.text == "with":                 # with time zone
                kind += [c.next(), c.next(), c.next()]
                continue
            kind.append(c.next())
        col = Column(name.text, type_name([k for k in kind if k is not None]))
        col.origin, col.by_service = self.script.name, self.script.kind == "service"
        if re.match(r"(small|big)?serial", col.type):
            col.nullable = False
        table.columns[col.name] = col
        self.column_rules(table, col, c)
        return col

    def column_rules(self, table, col, c):
        rule = None
        while not c.done():
            if c.take("constraint"):
                rule = c.next().text
            elif c.take("not", "null"):
                col.nullable = False
            elif c.take("null"):
                pass
            elif c.take("default"):
                expr, depth = [c.next()], 0
                if expr[0].text == "(":
                    depth = 1
                while not c.done():
                    t = c.peek()
                    if depth == 0 and t.kind == WORD and t.text in STOP and t.text != "with":
                        break
                    depth += {"(": 1, "[": 1, ")": -1, "]": -1}.get(t.text, 0) if t.kind == OP else 0
                    expr.append(c.next())
                col.default = spell(expr)
            elif c.take("primary", "key"):
                table.pk = Key(rule or f"{table.name}_pkey", [col.name])
                col.nullable, rule = False, None
            elif c.take("unique"):
                table.uniques.append(Key(rule or f"{table.name}_{col.name}_key", [col.name]))
                rule = None
            elif c.take("references"):
                self.references(table, [col.name], c, rule)
                rule = None
            elif c.take("check"):
                c.group()
                rule = None
            elif c.take("generated"):
                while not c.done() and not c.at("as"):
                    c.next()
                c.take("as")
                if c.take("identity"):
                    col.identity, col.nullable = True, False
                else:
                    col.generated = True
                if c.at("("):
                    c.group()
            else:
                c.next()

    def references(self, table, cols, c, rule):
        ref = c.name()
        if ref is None:
            return self.note("warn", f"{table.name}.{', '.join(cols)} references a table whose name is built at run time")
        ref_cols = names_in(c.group()) if c.at("(") else None
        on_delete = ""
        while not c.done():
            if c.take("match"):
                c.next()
            elif c.take("on", "delete") or c.at("on", "update"):
                deleting = not c.take("on", "update")
                word = c.next().text
                if word in ("set", "no") and not c.done():
                    word += " " + c.next().text
                    if c.at("("):
                        c.group()
                if deleting:
                    on_delete = word
            elif c.take("deferrable") or c.take("not", "deferrable") or c.take("not", "valid"):
                pass
            elif c.take("initially"):
                c.next()
            else:
                break
        fk = ForeignKey(rule or f"{table.name}_{'_'.join(cols)}_fkey", cols, ref, ref_cols, on_delete, self.script.name)
        fk.path = self.search_path
        for old in table.fks:
            if old.cols == cols and old.ref[1] == ref[1]:
                return None
        taken, base, n = {f.name for f in table.fks}, fk.name, 1
        while fk.name in taken:
            fk.name, n = f"{base}{n}", n + 1
        table.fks.append(fk)
        return fk

    def table_rule(self, table, c):
        rule = None
        if c.take("constraint"):
            rule = c.next().text
        if c.take("primary", "key"):
            if c.take("using", "index"):
                index = self.indexes.pop(c.next().text, None)
                cols = index[1].cols if index else None
            else:
                cols = names_in(c.group())
            if cols:
                table.pk = Key(rule or f"{table.name}_pkey", cols)
                self.finish_not_null(table)
                return f"primary key ({', '.join(cols)})"
        elif c.take("unique"):
            if c.take("using", "index"):
                return None
            if c.take("nulls"):
                c.take("not")
                c.take("distinct")
            cols = names_in(c.group())
            if cols:
                table.uniques.append(Key(rule or f"{table.name}_{'_'.join(cols)}_key", cols))
                return f"unique ({', '.join(cols)})"
        elif c.take("foreign", "key"):
            cols = names_in(c.group())
            if cols and c.take("references"):
                fk = self.references(table, cols, c, rule)
                return f"foreign key ({', '.join(cols)}) to {fk.ref[1]}" if fk else None
        return None

    def unique_index(self, c):
        c.take("concurrently")
        c.take("if", "not", "exists")
        name = None if c.at("on") else c.name()
        if not c.take("on"):
            return
        c.take("only")
        target = c.name()
        table = self.find(target) if target else None
        if c.take("using"):
            c.next()
        cols = names_in(c.group())
        partial = any(t.kind == WORD and t.text == "where" for t in c.t[c.i:])
        if table and cols and not partial:
            key = Key(name[1] if name else f"{table.name}_{'_'.join(cols)}_idx", cols)
            table.uniques.append(key)
            self.indexes[key.name] = (table.key, key)

    def select_into(self, toks):
        depth = 0
        for i, t in enumerate(toks):
            depth += {"(": 1, ")": -1}.get(t.text, 0) if t.kind == OP else 0
            if depth == 0 and t.kind == WORD and t.text == "into":
                c = Tokens(toks[i + 1:])
                if c.peek() and c.peek().text in ("temp", "temporary"):
                    return
                name = c.name()
                if name and self.find(name) is None:
                    table = Table(self.key(name), self.script.module, self.script.name)
                    table.known_columns = False
                    self.tables[table.key] = table
                    self.log(table, "created from a query")
                    self.note("warn", f"{name[1]} is created from a query (SELECT INTO), so its columns are not known")
                return

    # ---- ALTER

    def alter(self, c):
        c.take("alter")
        if c.take("type"):
            name = c.name()
            if name and c.take("add", "value"):
                c.take("if", "not", "exists")
                values = self.enums.setdefault(name[1], [])
                t = c.next()
                if t and t.text not in values:
                    place = c.next().text if c.at("before") or c.at("after") else None
                    near = c.next().text if place else None
                    at = values.index(near) + (place == "after") if near in values else len(values)
                    values.insert(at, t.text)
            elif name and c.take("rename", "to"):
                new = c.next().text
                self.enums[new] = self.enums.pop(name[1], [])
                for table in self.tables.values():
                    for col in table.columns.values():
                        if re.sub(r"(\[\])+$", "", col.type).split(".")[-1] == name[1]:
                            col.type = col.type.replace(name[1], new)
            elif name and c.take("rename", "value"):
                old, _, new = c.next(), c.next(), c.next()
                self.enums[name[1]] = [new.text if v == old.text else v for v in self.enums.get(name[1], [])]
            return
        c.take("foreign")
        if not c.take("table"):
            return
        if_exists = c.take("if", "exists")
        c.take("only")
        name = c.name()
        c.take("*")
        if name is None:
            return self.note("warn", "a change to a table whose name is built at run time is not in the diagram")
        if name[1] in self.temp and self.find(name) is None:
            return
        if self.key(name) in self.partitions:
            return
        actions = [Tokens(a) for a in split_commas(c.t[c.i:]) if a]
        shape = any(a.peek().text in ("add", "drop", "alter", "rename", "attach", "set") for a in actions)
        if not shape or (if_exists and self.find(name) is None):
            return
        if actions[0].at("rename", "to") and self.find(name) is None:
            new = (name[0], actions[0].peek(2).text)
            if self.find(new):                       # the CREATE already has the new name
                return
        table = self.need(name)
        for a in actions:
            if a.peek().kind == WORD:
                self.line = a.peek().line
                self.alter_action(table, a)

    def alter_action(self, table, c):
        service = self.script.kind == "service"
        if c.take("add"):
            if c.peek() and c.peek().kind == WORD and c.peek().text in TABLE_RULE and not c.at("like"):
                text = self.table_rule(table, c)
                if text:
                    self.log(table, "added " + text)
                return
            c.take("column")
            c.take("if", "not", "exists")
            old = table.columns.get(c.peek().text)
            if old is not None:                      # the feature script already has it: normal, not a problem
                probe = Schema()
                probe.script = self.script
                new = probe.column(Table(table.key, "", ""), c)
                if new and not same_type(new.type, old.type):
                    self.note("warn", f"{table.name}.{old.name} is {old.type} in {old.origin} but {new.type} here; the first one is kept")
                return
            col = self.column(table, c)
            if col:
                self.log(table, f"added {col.name} ({col.type})")
        elif c.take("drop"):
            if c.take("constraint"):
                c.take("if", "exists")
                self.drop_rule(table, c.next().text)
                return
            c.take("column")
            c.take("if", "exists")
            name = c.next().text
            if table.columns.pop(name, None):
                self.log(table, f"dropped {name}")
            self.forget_column(table, name)
        elif c.take("alter"):
            c.take("column")
            name = c.next().text
            col = table.columns.get(name)
            if col is None:
                if not table.missing:
                    self.note("warn", f"{table.name}.{name} is changed here, but the table has no such column at this point")
                    return
                col = table.columns[name] = Column(name, "")
                col.origin = self.script.name
            if c.take("set", "data", "type") or c.take("type"):
                kind = []
                while not c.done() and not (c.peek().kind == WORD and c.peek().text in ("using", "collate")):
                    kind.append(c.next())
                new = type_name(kind)
                if new != col.type:
                    self.log(table, f"{name}: {col.type or 'type not known'} → {new}")
                    col.type, col.by_service = new, col.by_service or service
            elif c.take("set", "not", "null"):
                if col.nullable:
                    self.log(table, f"{name}: now required")
                    col.by_service |= service
                col.nullable = False
            elif c.take("drop", "not", "null"):
                if not col.nullable:
                    self.log(table, f"{name}: now optional")
                    col.by_service |= service
                col.nullable = True
            elif c.take("set", "default"):
                col.default = spell(c.t[c.i:])
            elif c.take("drop", "default"):
                col.default = None
            elif c.take("add", "generated"):
                col.identity, col.nullable = True, False
        elif c.take("rename"):
            if c.take("to"):
                new = (table.key[0], c.next().text)
                old = table.key
                if self.tables.get(new) is not None:
                    return self.note("warn", f"{old[1]} cannot be renamed to {new[1]}: that table exists already")
                self.tables = {new if k == old else k: t for k, t in self.tables.items()}
                table.key = new
                for t in self.tables.values():
                    for fk in t.fks:
                        if self.key(fk.ref) == old or fk.ref == old:
                            fk.ref = new
                self.log(table, f"renamed from {old[1]}")
            elif c.take("constraint"):
                old, _, new = c.next().text, c.next(), c.next().text
                for rule in [table.pk] + table.uniques + table.fks:
                    if rule and rule.name == old:
                        rule.name = new
            else:
                c.take("column")
                old, _, new = c.next().text, c.next(), c.next().text
                if old not in table.columns:
                    if new not in table.columns and not table.missing:
                        self.note("warn", f"{table.name}.{old} is renamed here, but the table has no such column at this point")
                    return
                if new in table.columns:             # the feature script already has the new name
                    table.columns.pop(old)
                    self.forget_column(table, old)
                    return
                table.columns = {new if n == old else n: col for n, col in table.columns.items()}
                col = table.columns[new]
                col.name, col.by_service = new, col.by_service or service
                swap = lambda cols: [new if n == old else n for n in cols]
                for rule in [table.pk] + table.uniques + table.fks:
                    if rule:
                        rule.cols = swap(rule.cols)
                for t in self.tables.values():
                    for fk in t.fks:
                        if fk.ref_cols and self.find(fk.ref) is table:
                            fk.ref_cols = swap(fk.ref_cols)
                self.log(table, f"{old} renamed to {new}")
        elif c.take("attach", "partition"):
            part = c.name()
            if part:
                key = self.key(part)
                self.tables.pop(key, None)
                self.partitions[key] = table.key
                table.partitions += 1
        elif c.take("set", "schema"):
            old, new = table.key, ("" if c.peek().text == "public" else c.peek().text, table.name)
            self.tables = {new if k == old else k: t for k, t in self.tables.items()}
            table.key = new
            for t in self.tables.values():
                for fk in t.fks:
                    if self.key(fk.ref) == old:
                        fk.ref = new

    def forget_column(self, table, name):
        table.fks = [f for f in table.fks if name not in f.cols]
        table.uniques = [u for u in table.uniques if name not in u.cols]
        if table.pk and name in table.pk.cols:
            table.pk = None

    def drop_rule(self, table, name):
        for fk in table.fks:
            if fk.name == name:
                self.log(table, f"dropped foreign key ({', '.join(fk.cols)}) to {fk.ref[1]}")
        before = len(table.fks) + len(table.uniques) + bool(table.pk)
        table.fks = [f for f in table.fks if f.name != name]
        table.uniques = [u for u in table.uniques if u.name != name]
        if table.pk and table.pk.name == name:
            table.pk = None
        return before

    # ---- DROP, COMMENT

    def drop(self, c):
        c.take("drop")
        if c.take("table"):
            c.take("if", "exists")
            for part in split_commas(c.t[c.i:]):
                name = Tokens(part).name()
                table = self.find(name) if name else None
                if table is not None:
                    self.tables.pop(table.key)
                    self.dropped[table.key] = f"{self.script.name}:{self.line}"
        elif c.take("index"):
            c.take("concurrently")
            c.take("if", "exists")
            name = c.name()
            hit = self.indexes.pop(name[1], None) if name else None
            if hit and hit[0] in self.tables:
                table = self.tables[hit[0]]
                table.uniques = [u for u in table.uniques if u is not hit[1]]

    def comment(self, c):
        c.take("comment")
        c.take("on")
        what = c.next().text
        if what not in ("table", "column"):
            return
        parts = []
        while c.peek() and c.peek().kind in (WORD, QUOTED, HOLE):
            t = c.next()
            parts.append("" if t.kind == HOLE else t.text)
            if not c.take("."):
                break
        c.take("is")
        text = c.peek().text if c.peek() and c.peek().kind == STRING else ""
        if what == "table":
            table = self.find((parts[-2] if len(parts) > 1 else "", parts[-1]))
            if table:
                table.comment = text
        elif len(parts) > 1:
            table = self.find((parts[-3] if len(parts) > 2 else "", parts[-2]))
            if table and parts[-1] in table.columns:
                table.columns[parts[-1]].comment = text

    # ---- end

    def finish(self):
        """Resolve foreign keys to tables; add a box for tables that are used but not in the set."""
        for table in list(self.tables.values()):
            kept = []
            for fk in table.fks:
                self.search_path = getattr(fk, "path", "")
                target = self.find(fk.ref)
                self.search_path = ""
                if target is None:
                    key = self.key(fk.ref)
                    where = self.dropped.get(key)
                    if where:
                        self.notes.append({"level": "info", "file": where.split(":")[0], "line": int(where.split(":")[1]),
                                           "text": f"{key[1]} is dropped here, so the link from {table.name} is gone"})
                        continue
                    target = Table(key, "", "")
                    target.missing = True
                    self.tables[key] = target
                    self.notes.append({"level": "warn", "file": fk.origin, "line": 0,
                                       "text": f"{table.name} points to {key[1]}, but no script in the set creates {key[1]}; it is drawn as a dashed box"})
                if target.missing:
                    for n in fk.ref_cols or []:
                        if n not in target.columns:
                            col = target.columns[n] = Column(n, table.columns[fk.cols[0]].type if fk.cols[0] in table.columns else "")
                            col.type = {"serial": "integer", "bigserial": "bigint"}.get(col.type, col.type)
                    if target.pk is None and len(fk.ref_cols or []) == 1:
                        target.pk = Key("", list(fk.ref_cols))      # a foreign key points to a key
                fk.target = target
                if not fk.ref_cols:
                    fk.ref_cols = list(target.pk.cols) if target.pk else []
                gone = [n for n in fk.ref_cols if n not in target.columns]
                if gone and not target.missing and target.known_columns:
                    self.notes.append({"level": "warn", "file": fk.origin, "line": 0,
                                       "text": f"{table.name} points to {target.name}.{', '.join(gone)}, which does not exist"})
                kept.append(fk)
            table.fks = kept
        for table in self.tables.values():
            for col in table.columns.values():
                base = re.sub(r"(\[\])+$", "", col.type).split(".")[-1]
                if base in self.enums:
                    col.enum = self.enums[base]


SAME = {"serial": "integer", "bigserial": "bigint", "smallserial": "smallint"}


def same_type(a, b):
    a, b = (SAME.get(x, x).split(".")[-1].lower() for x in (a, b))
    return a == b


def family(type_):
    """Types that can be joined: integers together, text together, uuid alone."""
    t = re.sub(r"\(.*", "", SAME.get(type_, type_)).strip()
    if t in ("smallint", "integer", "bigint", "numeric"):
        return "number"
    if t in ("varchar", "text", "char", "citext"):
        return "text"
    return t


def scan_uses(script):
    """Table names a script creates and needs, for ordering. DO blocks count too."""
    creates, needs = set(), set()

    def look(sql):
        toks = tokenize(sql)
        for i, t in enumerate(toks):
            if t.kind == STRING and re.search(r"(?i)\b(create|alter)\s+table\b", t.text):
                look(t.text)
            if t.kind != WORD or t.text not in ("table", "references"):
                continue
            c = Tokens(toks[i + 1:i + 14])
            c.take("if", "not", "exists")
            c.take("if", "exists")
            c.take("only")
            name = c.name()
            if not name:
                continue
            before = toks[i - 1].text if i else ""
            if t.text == "references" or before == "alter":
                needs.add(name[1])
            elif before in ("create", "unlogged"):
                creates.add(name[1])
    look(COPY_DATA.sub("", script.text))
    script.creates, script.needs = creates, needs
