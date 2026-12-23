"""Find links that the scripts do not declare, from column names. A link is drawn only when one table fits."""
import re

from erd_sql import ForeignKey, family

ID_END = re.compile(r"_(id|uuid|uid|fk|ref|key)$")
PREFIX = re.compile(r"^(tbl|tb|mst|master|trn|txn|lkp|ref|dim|fact|t|m)_")
SUFFIX = re.compile(r"_(master|mst|tbl|table|details|detail|info)$")


def singular(word):
    if word.endswith("ies") and len(word) > 4:
        return word[:-3] + "y"
    if re.search(r"(ss|sh|ch|x|z)es$", word) or word.endswith("uses"):
        return word[:-2]
    if word.endswith("s") and not re.search(r"(ss|us|is)$", word):
        return word[:-1]
    return word


def short(name):
    return singular(SUFFIX.sub("", PREFIX.sub("", name.lower())))


def names_for(table):
    """Names that a column may use for this table, best first: employee_master -> employee_master, employee."""
    return {singular(table.name.lower()), short(table.name)}


def id_column(table):
    if table.pk and len(table.pk.cols) == 1:
        return table.pk.cols[0]
    if table.pk and "id" in table.pk.cols:
        return "id"
    if not table.pk and "id" in table.columns:
        return "id"
    return None


def find_links(schema, links=(), unlinks=(), guess=True):
    """Adds .links (ForeignKey with .declared False) and returns the columns a person should look at."""
    tables = [t for t in schema.tables.values()]
    for t in tables:
        for fk in t.fks:
            fk.declared, fk.reason = True, ""
    manual, problems = set(), []

    def split(ref):
        table, _, col = ref.strip().rpartition(".")
        s, _, n = table.rpartition(".")
        return schema.find((s, n)), col

    for link in links:
        left, _, right = link.partition("=")
        child, ccol = split(left)
        parent, pcol = split(right)
        if not child or ccol not in child.columns or not parent or pcol not in parent.columns:
            problems.append(link)
            continue
        manual.add((child.key, ccol))
        if not any(f.cols == [ccol] and f.target is parent for f in child.fks):
            add(child, ccol, parent, pcol, "confirmed by you")
    blocked = set()
    for u in unlinks:
        child, ccol = split(u)
        if child:
            blocked.add((child.key, ccol))
        else:
            problems.append(u)
    if not guess:
        return {"ambiguous": [], "unmatched": [], "people": [], "problems": problems}

    # a column name that is a declared key somewhere means the same thing elsewhere
    learned = {}
    for t in tables:
        for fk in t.fks:
            if fk.declared and len(fk.cols) == 1 and len(fk.ref_cols) == 1:
                learned.setdefault(fk.cols[0], {})[(fk.target.key, fk.ref_cols[0])] = fk

    by_pk = {}
    for t in tables:
        k = id_column(t)
        if k and k != "id":
            by_pk.setdefault(k, []).append(t)

    ambiguous, unmatched, people = [], [], []
    for t in tables:
        if t.missing and not t.columns:
            continue
        linked = {c for fk in t.fks for c in fk.cols}
        for col in list(t.columns.values()):
            n = col.name.lower()
            if col.name in linked or (t.key, col.name) in blocked or n == "id":
                continue
            own_key = t.pk and t.pk.cols == [col.name]
            looks_like_id = bool(ID_END.search(n))
            if re.fullmatch(r"\w+(ed|en)_by", n) and family(col.type) in ("number", "uuid"):
                people.append(f"{t.name}.{col.name}")
            if not looks_like_id and n not in by_pk:
                continue
            found = {}                                           # table key -> (score, table, column, reason)

            def offer(score, target, target_col, reason):
                if target_col is None or target_col not in target.columns:
                    return
                if target is t and target_col == col.name:
                    return
                old = found.get(target.key)
                if old is None or old[0] < score:
                    found[target.key] = (score, target, target_col, reason)

            for (key, ref_col), fk in learned.get(col.name, {}).items():
                offer(4, fk.target, ref_col, "same column name is a declared key elsewhere")
            for target in by_pk.get(n, []):
                offer(4 if not own_key else 0, target, id_column(target), f"same name as the key of {target.name}")
            for name, owners in by_pk.items():                   # approver_emp_id ends with the key emp_id
                if n.endswith("_" + name):
                    for target in owners:
                        offer(2, target, name, f"column name ends with the key of {target.name}")
            base = ID_END.sub("", n)
            if looks_like_id:
                if base in ("parent", "parent_" + short(t.name), "parent_" + singular(t.name)):
                    offer(4, t, id_column(t), "parent of the same table")
                for target in tables:
                    if own_key and target is t:
                        continue
                    words = names_for(target)
                    if singular(base) in words:
                        offer(3, target, id_column(target), "column name matches the table name")
                        continue
                    if target.module and target.module == t.module:
                        bare = {re.sub(rf"^{re.escape(target.module)}_", "", w) for w in words}
                        if singular(base) in bare and not own_key:
                            offer(3, target, id_column(target), "column name matches the table name in this module")
                            continue
                    if any(len(w) > 3 and singular(base).endswith("_" + w) for w in words):
                        offer(2, target, id_column(target), "column name ends with the table name")
            best = max((f[0] for f in found.values()), default=0)
            hits = [f for f in found.values() if f[0] == best and best > 0]
            if len(hits) > 1:
                near = [h for h in hits if h[1].module == t.module]
                longest = max(len(h[1].name) for h in hits)
                if best == 2:                                    # leave_request beats request
                    hits = [h for h in hits if len(h[1].name) == longest]
                elif len(near) == 1:
                    hits = near
            kind_column = base + "_type"
            if not hits:
                if looks_like_id and not own_key:
                    reason = f"points to different tables, by {kind_column}" if kind_column in t.columns else ""
                    unmatched.append({"table": t.name, "column": col.name, "reason": reason})
                continue
            if len(hits) > 1:
                ambiguous.append({"table": t.name, "column": col.name,
                                  "options": sorted(f"{h[1].name}.{h[2]}" for h in hits)})
                continue
            _, target, target_col, reason = hits[0]
            a, b = family(col.type), family(target.columns[target_col].type)
            if a and b and a != b:
                unmatched.append({"table": t.name, "column": col.name,
                                  "reason": f"type {col.type} does not fit {target.name}.{target_col} ({target.columns[target_col].type})"})
                continue
            add(t, col.name, target, target_col, reason)
    return {"ambiguous": ambiguous, "unmatched": unmatched, "people": people, "problems": problems}


def keys_of(table, name):
    """PK, FK (declared), UK, and ref for a link that is only found from the name."""
    linked = [fk.declared for fk in table.fks if name in fk.cols]
    return [k for k, on in (("PK", table.pk and name in table.pk.cols), ("FK", any(linked)),
                            ("ref", linked and not any(linked)),
                            ("UK", any(k.cols == [name] for k in table.uniques))) if on]


def add(child, ccol, parent, pcol, reason):
    fk = ForeignKey("", [ccol], parent.key, [pcol], "", "")
    fk.target, fk.declared, fk.reason = parent, False, reason
    child.fks.append(fk)


def cardinality(table, fk):
    """(parent side, child side): 'one' or 'maybe'; 'many' or 'one'."""
    cols = set(fk.cols)
    keys = ([table.pk] if table.pk else []) + table.uniques
    single = any(set(k.cols) <= cols for k in keys)
    optional = any(table.columns[c].nullable for c in fk.cols if c in table.columns)
    return ("maybe" if optional else "one"), ("one" if single else "many")
