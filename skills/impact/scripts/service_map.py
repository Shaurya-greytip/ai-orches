#!/usr/bin/env python3
"""Map which services depend on which, by reading a folder of cloned repos. Read-only for the repos.

  service_map.py scan <services folder>              build the map (.service-map/map.json and map.md)
  service_map.py impact <services folder> [filters]  who is affected by a change
      --service NAME      the service being changed (needed for everything except --topic/--table/--library)
      --endpoint "GET /orders/{id}"   one endpoint (method optional); repeatable
      --field NAME        a request/response field, column or event field; repeatable
      --topic NAME  --table NAME  --library NAME      repeatable
      --diff [BASE]       take the changed endpoints, topics, tables and fields from git diff BASE (default: main/master)
      --json              machine-readable

Finds REST (Feign, @HttpExchange, RestTemplate, RestClient, WebClient), Kafka and RabbitMQ, shared
tables, and internal libraries. Anything it cannot resolve is listed, never dropped. It reads text,
not bytecode: a link it does not find may still exist.
"""
import argparse
import json
import os
import re
import subprocess
import sys
from collections import defaultdict
from datetime import datetime

OUT = ".service-map"
SKIP = {".git", ".gradle", ".idea", ".mvn", "build", "target", "out", "bin", "node_modules", OUT, ".cursor", "docs"}
BUILD = ("build.gradle", "build.gradle.kts", "pom.xml")
HTTP = {"GetMapping": "GET", "PostMapping": "POST", "PutMapping": "PUT", "DeleteMapping": "DELETE", "PatchMapping": "PATCH",
        "GetExchange": "GET", "PostExchange": "POST", "PutExchange": "PUT", "DeleteExchange": "DELETE", "PatchExchange": "PATCH"}
MAPPING = "|".join(list(HTTP) + ["RequestMapping", "HttpExchange"])
STR = r'"((?:[^"\\]|\\.)*)"'
SQL_WORDS = {"select", "where", "set", "values", "the", "a", "an", "if", "only", "lateral", "unnest", "dual", "exists", "not", "on"}


def read(p):
    try:
        with open(p, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def git(repo, *args):
    try:
        r = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, timeout=20)
        return r.stdout.strip() if r.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        return ""


def blank_comments(t):
    """Remove comments but keep every line number and every string (URLs contain //)."""
    pat = re.compile(r'"""(?:.|\n)*?"""|"(?:[^"\\\n]|\\.)*"|\'(?:[^\'\\\n]|\\.)*\'|/\*(?:.|\n)*?\*/|//[^\n]*')
    return pat.sub(lambda m: m.group(0) if m.group(0)[0] in "\"'" else re.sub(r"[^\n]", " ", m.group(0)), t)


def line_of(t, pos):
    return t.count("\n", 0, pos) + 1


def balanced(t, start):
    """Text inside the parentheses that open at t[start], and the position after them."""
    depth, i, n = 0, start, len(t)
    while i < n:
        c = t[i]
        if c == '"':
            if t.startswith('"""', i):
                i = t.find('"""', i + 3)
                if i < 0:
                    return t[start + 1:], n
                i += 3
                continue
            i += 1
            while i < n and t[i] != '"':
                i += 2 if t[i] == "\\" else 1
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return t[start + 1:i], i + 1
        i += 1
    return t[start + 1:], n


def split_args(s):
    out, depth, cur, q = [], 0, "", False
    i = 0
    while i < len(s):
        c = s[i]
        if c == "\\" and q:
            cur += s[i:i + 2]
            i += 2
            continue
        if c == '"':
            q = not q
        if not q:
            if c in "([{<":
                depth += 1
            elif c in ")]}>":
                depth -= 1
            elif c == "," and depth <= 0:
                out.append(cur.strip())
                cur = ""
                i += 1
                continue
        cur += c
        i += 1
    if cur.strip():
        out.append(cur.strip())
    return out


# --- configuration -----------------------------------------------------------------------------

def yaml_props(text):
    """Enough YAML for application.yml: nested keys, scalars and simple lists. All documents are merged."""
    props, stack = {}, []
    for raw in text.splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if raw.strip() == "---":
            stack = []
            continue
        ind = len(raw) - len(raw.lstrip())
        s = raw.strip()
        if s.startswith("- "):
            key = ".".join(k for _, k in stack)
            props.setdefault(key, [])
            if isinstance(props[key], list):
                props[key].append(s[2:].strip().strip("\"'"))
            continue
        m = re.match(r"([^:\s][^:]*?):(?:\s+(.*))?$", s)
        if not m:
            continue
        while stack and stack[-1][0] >= ind:
            stack.pop()
        stack.append((ind, m.group(1).strip("\"'")))
        v = (m.group(2) or "").strip()
        v = re.sub(r"\s+#.*$", "", v) if not v.startswith(("\"", "'")) else v
        if v:
            props[".".join(k for _, k in stack)] = v.strip("\"'")
    return {k: (",".join(v) if isinstance(v, list) else v) for k, v in props.items()}


def load_props(files):
    props, rank = {}, lambda p: (0 if re.search(r"(application|bootstrap)\.(ya?ml|properties)$", p) else 1, p)
    for p in sorted(files, key=rank):
        t = read(p)
        new = yaml_props(t) if p.endswith(("yml", "yaml")) else dict(
            (a.strip(), b.strip()) for a, _, b in (l.partition("=") for l in t.splitlines() if "=" in l and not l.lstrip().startswith("#")))
        for k, v in new.items():
            props.setdefault(norm_key(k), v)      # the base file wins; profile files fill gaps
    return props


def norm_key(k):
    return re.sub(r"[-_]", "", k).lower()


def resolve(v, props, depth=0):
    """Replace ${key:default}. Returns the text; what stays unresolved keeps its ${...}."""
    def one(m):
        key, _, default = m.group(1).partition(":")
        got = props.get(norm_key(key.strip()))
        return got if got is not None else (default if _ else m.group(0))
    new = re.sub(r"\$\{([^${}]+)\}", one, v)
    return resolve(new, props, depth + 1) if new != v and depth < 5 else new


# --- one service -------------------------------------------------------------------------------

def norm_path(p):
    p = re.sub(r"[?#].*$", "", p)
    p = re.sub(r"\{[^/]*\}|%[sd]", "{}", p)
    p = "/" + p.strip("/")
    return re.sub(r"/{2,}", "/", p)


def join(a, b):
    return norm_path((a or "").rstrip("/") + "/" + (b or "").lstrip("/"))


class Service:
    def __init__(self, root, path):
        self.root, self.path = root, path
        self.name = os.path.basename(path)
        self.java, self.conf, self.sql, self.builds = [], [], [], []
        for d, dirs, files in os.walk(path):
            dirs[:] = sorted(x for x in dirs if x not in SKIP and not x.startswith("."))
            for f in sorted(files):
                p = os.path.join(d, f)
                test = "/src/test/" in p.replace(os.sep, "/")
                if f in BUILD or f.endswith(".versions.toml"):
                    self.builds.append(p)
                elif test:
                    continue
                elif f.endswith((".java", ".kt")):
                    self.java.append(p)
                elif re.match(r"(application|bootstrap).*\.(ya?ml|properties)$", f):
                    self.conf.append(p)
                elif f.endswith(".sql") or (f.endswith((".xml", ".yaml", ".yml", ".json")) and re.search(r"changelog|liquibase", p)):
                    self.sql.append(p)
        self.props = load_props(self.conf)
        self.app = resolve(self.props.get("spring.application.name", ""), self.props) or self.name
        self.text = {p: blank_comments(read(p)) for p in self.java}
        self.consts = {}
        for p, t in self.text.items():
            cls = os.path.splitext(os.path.basename(p))[0]
            for m in re.finditer(r"\bString\s+(\w+)\s*=\s*" + STR + r"\s*;", t):
                self.consts[(cls, m.group(1))] = m.group(2)
        self.endpoints, self.calls, self.pub, self.sub = [], [], [], []
        self.tables, self.unresolved, self.types = [], [], {}
        self.provides, self.uses = [], []
        for p in self.java:
            self.scan_java(p, self.text[p])
        for p in self.sql:
            self.scan_sql(p, read(p))
        self.scan_stream()
        self.scan_builds()

    def rel(self, p):
        return os.path.relpath(p, self.root).replace(os.sep, "/")

    def at(self, p, t, pos):
        return f"{self.rel(p)}:{line_of(t, pos)}"

    def value(self, expr, cls):
        """(text, resolved?) for a Java expression that should be a string."""
        expr = expr.strip()
        parts, ok = [], True
        for piece in self.plus(expr):
            piece = piece.strip()
            m = re.fullmatch(STR, piece)
            if m:
                parts.append(m.group(1))
                continue
            m = re.fullmatch(r"(?:(\w+)\.)?(\w+)", piece)
            c = self.consts.get((m.group(1) or cls, m.group(2))) if m else None
            if c is None and m:
                c = self.injected(cls, m.group(2))
            if c is None:
                parts.append("{}")
                ok = ok and bool(parts[:-1])       # a value after a known start is a path variable
            else:
                parts.append(c)
        v = resolve("".join(parts), self.props)
        return v, ok and "${" not in v

    @staticmethod
    def plus(expr):
        out, depth, cur, q = [], 0, "", False
        for i, c in enumerate(expr):
            if c == '"' and (i == 0 or expr[i - 1] != "\\"):
                q = not q
            if not q:
                depth += (c in "([") - (c in ")]")
                if c == "+" and depth == 0:
                    out.append(cur)
                    cur = ""
                    continue
            cur += c
        return out + [cur]

    def injected(self, cls, name):
        """A field or constructor parameter that carries @Value("...")."""
        for p, t in self.text.items():
            if os.path.splitext(os.path.basename(p))[0] != cls:
                continue
            m = re.search(r"@Value\(\s*" + STR + r"\s*\)\s*(?:(?:private|protected|public|final)\s+)*String\s+" + re.escape(name) + r"\b", t)
            if m:
                return m.group(1)
            m = re.search(r"\bthis\." + re.escape(name) + r"\s*=\s*(\w+)\s*;", t)
            if m and m.group(1) != name:
                return self.injected(cls, m.group(1))
        return None

    def anno_paths(self, args, cls):
        named = {}
        plain = []
        for a in split_args(args):
            m = re.match(r"(\w+)\s*=\s*(?!=)(.*)$", a, re.S)
            if m:
                named[m.group(1)] = m.group(2)
            else:
                plain.append(a)
        raw = named.get("path") or named.get("value") or named.get("url") or (plain[0] if plain else '""')
        items = split_args(raw.strip()[1:-1]) if raw.strip().startswith("{") else [raw]
        methods = re.findall(r"\b(GET|POST|PUT|DELETE|PATCH)\b", named.get("method", ""))
        return [self.value(i, cls)[0] for i in items] or [""], methods, named

    def scan_java(self, p, t):
        cls = os.path.splitext(os.path.basename(p))[0]
        decl = re.search(r"\b(class|interface|record|enum)\s+" + re.escape(cls) + r"\b", t) or re.search(r"\b(class|interface|record)\s+\w+", t)
        head_end = decl.start() if decl else 0
        head = t[:head_end]
        self.fields(cls, t)

        feign = re.search(r"@FeignClient\s*(\()?", head)
        exchange_iface = decl and decl.group(1) == "interface" and re.search(r"@(\w+Exchange)\b", t)
        is_ctrl = re.search(r"@(RestController|Controller)\b", head) or (decl and decl.group(1) == "interface" and not feign and not exchange_iface
                                                                        and re.search(r"@(%s)\b" % "|".join(k for k in HTTP if "Mapping" in k), t))
        base, bases = {}, [""]
        for m in re.finditer(r"@(RequestMapping|HttpExchange)\s*\(", head):
            args, _ = balanced(t, m.end() - 1)
            bases, _, _ = self.anno_paths(args, cls)
        if feign:
            args = balanced(t, feign.end() - 1)[0] if feign.group(1) else ""
            base = dict(re.findall(r"(\w+)\s*=\s*([^,]+(?:\+[^,]+)*)", args))
            if not base and args.strip():
                base = {"name": args.strip()}
            target = self.value(base.get("name") or base.get("value") or base.get("contextId") or '""', cls)[0]
            url, known = self.value(base["url"], cls) if base.get("url") else ("", True)
            prefix = self.value(base["path"], cls)[0] if base.get("path") else ""
            bases = [join(prefix, b) for b in bases]
        for m in re.finditer(r"@(%s)\b\s*(\()?" % MAPPING, t):
            if m.start() < head_end:
                continue
            args, after = balanced(t, m.end() - 1) if m.group(2) else ("", m.end())
            paths, methods, _ = self.anno_paths(args, cls)
            methods = [HTTP[m.group(1)]] if m.group(1) in HTTP else (methods or ["ANY"])
            sig = re.sub(STR, '""', t[after:after + 900])
            types = re.findall(r"\b([A-Z]\w+)\b", re.split(r"[{;]", sig)[0])
            for b in bases:
                for x in paths:
                    for meth in methods:
                        row = {"method": meth, "path": join(b, x), "at": self.at(p, t, m.start()), "types": sorted(set(types))}
                        if feign:
                            self.calls.append({**row, "via": "Feign", "target": target, "url": url})
                        elif exchange_iface:
                            self.calls.append({**row, "via": "@HttpExchange", "target": "", "url": ""})
                        elif is_ctrl:
                            self.endpoints.append(row)
        if not feign:
            self.scan_http_calls(p, t, cls)
        self.scan_messages(p, t, cls)
        for m in re.finditer(r"@(?:Table|SecondaryTable|JoinTable|CollectionTable)\s*\(", t):
            args, _ = balanced(t, m.end() - 1)
            n = re.search(r"\bname\s*=\s*([^,)]+)", args)
            if n:
                self.table(self.value(n.group(1), cls)[0], "entity", self.at(p, t, m.start()))
        for m in re.finditer(r"@Entity\b", t):
            if not re.search(r"@Table\s*\([^)]*\bname\s*=", t):
                self.table(re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", cls), "entity", self.at(p, t, m.start()))
        for m in re.finditer(r'"""((?:.|\n)*?)"""|' + STR, t):
            s = m.group(1) or m.group(2) or ""
            if re.search(r"\b(select\s.+\sfrom|insert\s+into|update\s+\w+(\s+\w+)?\s+set|delete\s+from|merge\s+into)\b", s, re.I | re.S):
                before = t[max(0, m.start() - 60):m.start()]
                jpql = "@Query" in before and "nativeQuery" not in t[m.end():m.end() + 80] + before
                if not jpql:
                    self.scan_statement(s, self.at(p, t, m.start()))

    def fields(self, cls, t):
        """Field names of records and simple data classes, for the 'which fields does the caller read' check."""
        for m in re.finditer(r"\brecord\s+(\w+)\s*(?:<[^>]*>)?\s*\(", t):
            args, _ = balanced(t, m.end() - 1)
            names = []
            for a in split_args(args):
                j = re.search(r'@JsonProperty\(\s*(?:value\s*=\s*)?"([^"]+)"', a)
                w = re.findall(r"\w+", re.sub(r"@\w+(\([^)]*\))?", "", a))
                if w:
                    names.append(j.group(1) if j else w[-1])
            self.types[m.group(1)] = names
        if cls not in self.types:
            names = []
            for m in re.finditer(r'((?:@\w+(?:\([^)]*\))?\s*)*)(?:private|protected|public)\s+(?!static)(?:final\s+)?[\w<>\[\], .?]+?\s+(\w+)\s*(?:=[^;(]*)?;', t):
                j = re.search(r'@JsonProperty\(\s*(?:value\s*=\s*)?"([^"]+)"', m.group(1))
                names.append(j.group(1) if j else m.group(2))
            if names:
                self.types[cls] = names

    def scan_http_calls(self, p, t, cls):
        bases = []
        for m in re.finditer(r"\.(?:baseUrl|rootUri)\s*\(", t):
            v, ok = self.value(balanced(t, m.end() - 1)[0], cls)
            bases.append(v if ok else "")
        uses = re.search(r"\b(RestTemplate|RestClient|WebClient)\b", t)
        if not uses:
            return
        base = bases[0] if len(bases) == 1 else ""
        pats = [(r"\.uri\s*\(", None),
                (r"\.(getForObject|getForEntity|postForObject|postForEntity|postForLocation|put|delete|exchange|patchForObject)\s*\(", 1)]
        verbs = {"get": "GET", "post": "POST", "put": "PUT", "delete": "DELETE", "patc": "PATCH"}
        for pat, g in pats:
            for m in re.finditer(pat, t):
                args, _ = balanced(t, m.end() - 1)
                first = (split_args(args) or [""])[0]
                if g:
                    name = m.group(1)
                    if name in ("put", "delete", "exchange") and not re.search(r"(?i)(template|rest|http|client)\w*\s*$", t[max(0, m.start() - 40):m.start()]):
                        continue           # Map.put and friends
                    verb = verbs.get(re.match(r"[a-z]{3,4}", name).group(0)[:4], verbs.get(name[:3], "ANY"))
                    if name == "exchange":
                        x = re.search(r"HttpMethod\.(\w+)", args)
                        verb = x.group(1) if x else "ANY"
                else:
                    x = re.findall(r"\.(get|post|put|delete|patch)\s*\(\s*\)", t[max(0, m.start() - 200):m.start()])
                    verb = x[-1].upper() if x else "ANY"
                where = self.at(p, t, m.start())
                if "->" in first:
                    x = re.search(r"\.(?:path|replacePath)\s*\(\s*" + STR, first)
                    first = f'"{x.group(1)}"' if x else first
                v, ok = self.value(first, cls)
                if not ok or not v.strip("{}/ "):
                    self.unresolved.append({"kind": "REST call", "at": where, "text": re.sub(r"\s+", " ", first)[:90]})
                    continue
                full = v if re.match(r"\w+://", v) else base.rstrip("/") + "/" + v.lstrip("/")
                h = re.match(r"\w+://([^/]+)(/.*)?$", full)
                self.calls.append({"method": verb, "path": norm_path(h.group(2) or "/") if h else norm_path(full),
                                   "at": where, "types": re.findall(r"\b([A-Z]\w+)\.class", t[m.start():m.start() + 400]),
                                   "via": uses.group(1), "target": "", "url": full if h else ""})

    def scan_messages(self, p, t, cls):
        def add(bucket, kind, expr, pos):
            expr = expr.strip()
            items = split_args(expr[1:-1]) if expr.startswith("{") else [expr]
            for i in items:
                v, ok = self.value(i, cls)
                if ok and v:
                    for one in v.split(","):
                        bucket.append({"kind": kind, "name": one.strip(), "at": self.at(p, t, pos)})
                else:
                    self.unresolved.append({"kind": f"{kind} {'publisher' if bucket is self.pub else 'listener'}", "at": self.at(p, t, pos), "text": re.sub(r"\s+", " ", i)[:90]})
        for m in re.finditer(r"@(KafkaListener|RabbitListener)\s*\(", t):
            args, _ = balanced(t, m.end() - 1)
            named = {}
            for a in split_args(args):
                k = re.match(r"(\w+)\s*=\s*(.*)$", a, re.S)
                if k:
                    named[k.group(1)] = k.group(2)
            kafka = m.group(1) == "KafkaListener"
            for key in (("topics", "topicPattern") if kafka else ("queues", "queuesToDeclare", "bindings")):
                if key in named:
                    if key in ("queuesToDeclare", "bindings"):
                        got = re.findall(r'(?:@Exchange|@Queue)\s*\(\s*(?:(?:value|name)\s*=\s*)?' + STR, named[key]) + re.findall(r'\bkey\s*=\s*' + STR, named[key])
                        for g in got:
                            add(self.sub, "RabbitMQ", f'"{g}"', m.start())
                    else:
                        add(self.sub, "Kafka" if kafka else "RabbitMQ", named[key], m.start())
        if re.search(r"\b(KafkaTemplate|KafkaOperations|KafkaProducer|ProducerRecord)\b", t):
            for m in re.finditer(r"\bnew\s+ProducerRecord\s*(?:<[^>]*>)?\s*\(|\b\w*(?i:kafka|template|producer|publisher|sender)\w*\s*\.\s*send\s*\(", t):
                first = (split_args(balanced(t, m.end() - 1)[0]) or [""])[0]
                if first.startswith("new ProducerRecord") or re.search(r"(?i)record$", first):
                    continue
                add(self.pub, "Kafka", first, m.start())
            for m in re.finditer(r"KafkaHeaders\.TOPIC\s*,\s*([^)]+)\)", t):
                add(self.pub, "Kafka", m.group(1), m.start())
        if re.search(r"\b(RabbitTemplate|AmqpTemplate|RabbitOperations)\b", t):
            for m in re.finditer(r"\.\s*(convertAndSend|convertSendAndReceive)\s*\(", t):
                args = split_args(balanced(t, m.end() - 1)[0])
                for a in args[:-1][:2]:
                    add(self.pub, "RabbitMQ", a, m.start())

    def scan_stream(self):
        """Spring Cloud Stream: spring.cloud.stream.bindings.<name>-in-0.destination"""
        for p in self.conf:
            t = read(p)
            props = yaml_props(t) if p.endswith(("yml", "yaml")) else dict((a.strip(), b.strip()) for a, _, b in (l.partition("=") for l in t.splitlines()))
            for k, v in props.items():
                m = re.search(r"spring\.cloud\.stream\.bindings\.(.+)\.destination$", k)
                if m:
                    bucket = self.pub if re.search(r"-out-\d+$|(?i:output)", m.group(1)) else self.sub
                    for one in resolve(v, self.props).split(","):
                        bucket.append({"kind": "Stream", "name": one.strip(), "at": self.rel(p)})

    def table(self, name, how, at):
        n = name.strip().strip('`"[]').split(".")[-1].strip('`"[]').lower()
        if re.fullmatch(r"[a-z_][\w$]*", n) and n not in SQL_WORDS:
            self.tables.append({"name": n, "how": how, "at": at})

    def scan_statement(self, s, at, how="SQL"):
        s = re.sub(r"--[^\n]*|/\*(?:.|\n)*?\*/", " ", s)
        ctes = {c.lower() for c in re.findall(r"(?:\bwith|,)\s+(?:recursive\s+)?(\w+)\s+as\s*\(", s, re.I)}
        for m in re.finditer(r"\b(from|join|into|update|table(?:\s+if\s+(?:not\s+)?exists)?)\s+([`\"\[\]\w.$]+)", s, re.I):
            verb = m.group(1).lower().split()[0]
            before = s[max(0, m.start() - 12):m.start()].lower()
            if (verb == "from" and re.search(r"(extract|trim|substring)\s*\([^)]*$", s[max(0, m.start() - 40):m.start()], re.I)) or (verb == "update" and before.rstrip().endswith(("for", "on", "key"))):
                continue
            if m.group(2).lower() not in ctes:
                self.table(m.group(2), how, at)

    def scan_sql(self, p, t):
        if p.endswith(".sql"):
            for m in re.finditer(r"[^;]+", t):
                self.scan_statement(m.group(0), f"{self.rel(p)}:{line_of(t, m.start() + len(m.group(0)) - len(m.group(0).lstrip()))}", "migration")
        else:
            for m in re.finditer(r"""tableName["']?\s*[=:]\s*["']?([\w.]+)""", t):
                self.table(m.group(1), "migration", f"{self.rel(p)}:{line_of(t, m.start())}")

    def scan_builds(self):
        ext = {}
        for p in self.builds:
            t = read(p)
            for m in re.finditer(r"""(?:def\s+|\bset\(["']|\bval\s+)?(\w+)\s*=\s*["']([\w.\-]+)["']""", t):
                ext.setdefault(m.group(1), m.group(2))
            if p.endswith("pom.xml"):
                body = re.sub(r"<!--.*?-->", "", t, flags=re.S)
                props = dict(re.findall(r"<([\w.\-]+)>([^<]+)</\1>", (re.search(r"<properties>(.*?)</properties>", body, re.S) or [None, ""])[1]))
                parent = re.search(r"<parent>(.*?)</parent>", body, re.S)
                own = re.sub(r"<(parent|dependencies|dependencyManagement|build|profiles)>.*?</\1>", "", body, flags=re.S)
                tag = lambda n, s: (re.search(rf"<{n}>\s*([^<]+?)\s*</{n}>", s or "") or [None, ""])[1]
                group = tag("groupId", own) or tag("groupId", parent and parent.group(1))
                self.provides.append((group, tag("artifactId", own)))
                for d in re.finditer(r"<dependency>(.*?)</dependency>", body, re.S):
                    v = tag("version", d.group(1))
                    v = re.sub(r"\$\{([^}]+)\}", lambda x: props.get(x.group(1), x.group(0)), v)
                    g = tag("groupId", d.group(1)).replace("${project.groupId}", group)
                    self.uses.append({"group": g, "artifact": tag("artifactId", d.group(1)), "version": v or "managed", "at": f"{self.rel(p)}:{line_of(body, d.start())}"})
            else:
                folder = os.path.dirname(p)
                g = re.search(r"""^\s*group\s*=?\s*["']([\w.\-]+)["']""", t, re.M)
                s = re.search(r"""rootProject\.name\s*=\s*["']([^"']+)["']""", read(os.path.join(folder, "settings.gradle")) or read(os.path.join(folder, "settings.gradle.kts")))
                self.provides.append((g.group(1) if g else "", s.group(1) if s else os.path.basename(folder)))
                for m in re.finditer(r"""["']([\w.\-]+):([\w.\-]+)(?::([^"'@]+))?["']""", t):
                    v = re.sub(r"\$\{?(\w+)\}?", lambda x: ext.get(x.group(1), x.group(0)), m.group(3) or "managed")
                    self.uses.append({"group": m.group(1), "artifact": m.group(2), "version": v, "at": f"{self.rel(p)}:{line_of(t, m.start())}"})
                for m in re.finditer(r"""module\s*=\s*["']([\w.\-]+):([\w.\-]+)["'](?:.*?version(?:\.ref)?\s*=\s*["']([^"']+)["'])?""", t):
                    self.uses.append({"group": m.group(1), "artifact": m.group(2), "version": ext.get(m.group(3) or "", m.group(3) or "managed"), "at": f"{self.rel(p)}:{line_of(t, m.start())}"})

    def owner(self):
        for f in ("CODEOWNERS", ".github/CODEOWNERS", "docs/CODEOWNERS"):
            m = re.search(r"^\*\s+(.+)$", read(os.path.join(self.path, f)), re.M)
            if m:
                return m.group(1).strip()
        m = re.search(r"^\s*owner:\s*(\S+)", read(os.path.join(self.path, "catalog-info.yaml")), re.M)
        return m.group(1) if m else ""

    def state(self):
        top = git(self.path, "rev-parse", "--show-toplevel")
        if not top or os.path.realpath(top) != os.path.realpath(self.path):
            return {"git": False}
        up = git(self.path, "rev-list", "--count", "HEAD..@{upstream}")
        fetch = os.path.join(self.path, ".git", "FETCH_HEAD")
        days = int((datetime.now().timestamp() - os.path.getmtime(fetch)) / 86400) if os.path.exists(fetch) else None
        return {"git": True, "branch": git(self.path, "rev-parse", "--abbrev-ref", "HEAD"), "commit": git(self.path, "rev-parse", "--short", "HEAD"),
                "dirty": bool(git(self.path, "status", "--porcelain")), "behind": int(up) if up.isdigit() else None, "fetchedDaysAgo": days}

    def data(self):
        return {"name": self.name, "app": self.app, "folder": os.path.relpath(self.path, self.root), "owner": self.owner(), "state": self.state(),
                "endpoints": self.endpoints, "calls": self.calls, "publishes": self.pub, "listens": self.sub, "tables": self.tables,
                "types": self.types, "provides": self.provides, "uses": self.uses, "unresolved": self.unresolved,
                "port": self.props.get("server.port", ""), "context": self.props.get("server.servlet.contextpath", "") or self.props.get("spring.webflux.basepath", ""),
                "db": resolve(self.props.get("spring.datasource.url", ""), self.props)}


# --- the map -----------------------------------------------------------------------------------

def find_services(root):
    """Every folder directly under root (or one level deeper) that has a build file."""
    found = []
    for n in sorted(os.listdir(root)):
        p = os.path.join(root, n)
        if n.startswith(".") or n in SKIP or not os.path.isdir(p):
            continue
        if any(os.path.exists(os.path.join(p, b)) for b in BUILD):
            found.append(p)
        else:
            for m in sorted(os.listdir(p)):
                q = os.path.join(p, m)
                if not m.startswith(".") and os.path.isdir(q) and any(os.path.exists(os.path.join(q, b)) for b in BUILD):
                    found.append(q)
    return found


def host_of(url):
    m = re.match(r"\w+://([^/:]+)(?::(\d+))?", url or "")
    return (m.group(1), m.group(2) or "") if m else ("", "")


def simplify(n):
    return re.sub(r"[^a-z0-9]", "", re.sub(r"[-_.]?(service|svc|api|app)$", "", n.lower()))


def target_of(call, services):
    """(services it may call, how sure). By name, then host, then local port."""
    names = [n for n in (call["target"], host_of(call["url"])[0]) if n]
    for n in names:
        exact = [s for s in services if n.lower() in (s["name"].lower(), s["app"].lower())]
        if exact:
            return exact, "seen in code"
    for n in names:
        near = [s for s in services if n not in ("localhost", "127.0.0.1") and simplify(n.split(".")[0]) and simplify(n.split(".")[0]) in (simplify(s["name"]), simplify(s["app"]))]
        if near:
            return near, "seen in code"
    h, port = host_of(call["url"])
    if h in ("localhost", "127.0.0.1") and port:
        by = [s for s in services if s["port"] == port]
        if len(by) == 1:
            return by, "seen in code"
    return [], ""


def paths_match(a, b):
    x, y = a.strip("/").split("/"), b.strip("/").split("/")
    return len(x) == len(y) and all(p == q or "{}" in p or "{}" in q for p, q in zip(x, y))


def link(services):
    links = []
    for s in services:
        for c in s["calls"]:
            cands, sure = target_of(c, services)
            named = bool(cands)
            hits = []
            for t in (cands or [x for x in services if x is not s]):
                for e in t["endpoints"]:
                    full = [e["path"]] + ([join(t["context"], e["path"])] if t["context"] else [])
                    if any(paths_match(c["path"], f) for f in full) and ("ANY" in (c["method"], e["method"]) or c["method"] == e["method"]):
                        hits.append((sum(p == q for p, q in zip(c["path"].split("/"), e["path"].split("/"))), t, e))
            if hits:
                best = max(h[0] for h in hits)
                for score, t, e in hits:
                    if score == best and t is not s:
                        links.append({"kind": "REST", "from": s["name"], "to": t["name"], "what": f"{e['method']} {e['path']}", "at": c["at"], "provider": e["at"],
                                      "via": c["via"], "types": c["types"], "providerTypes": e["types"], "sure": sure if named else "likely: only the path matches"})
            elif named:
                for t in cands:
                    if t is not s:
                        links.append({"kind": "REST", "from": s["name"], "to": t["name"], "what": f"{c['method']} {c['path']}", "at": c["at"], "provider": "", "via": c["via"],
                                      "types": c["types"], "providerTypes": [], "sure": "calls it, but no such endpoint was found"})
            else:
                where = c["url"] or c["target"] or "unknown host"
                s["unresolved"].append({"kind": "REST call to something outside this folder, or unknown", "at": c["at"], "text": f"{c['method']} {c['path']} ({where})"})
        for l in s["listens"]:
            pubs = [(t, p) for t in services for p in t["publishes"] if p["name"] == l["name"]]
            for t, p in pubs:
                if t is not s:
                    links.append({"kind": l["kind"], "from": s["name"], "to": t["name"], "what": l["name"], "at": l["at"], "provider": p["at"], "via": "listener", "types": [], "providerTypes": [], "sure": "seen in code"})
            if not pubs:
                s["unresolved"].append({"kind": f"{l['kind']} listener with no publisher found", "at": l["at"], "text": l["name"]})
        for u in s["uses"]:
            for t in services:
                if t is not s and any(u["artifact"] == a and (not g or u["group"] == g) for g, a in t["provides"]):
                    links.append({"kind": "library", "from": s["name"], "to": t["name"], "what": f"{u['artifact']} {u['version']}", "at": u["at"], "provider": "", "via": "build file", "types": [], "providerTypes": [], "sure": "seen in code"})
    tables = defaultdict(lambda: defaultdict(list))
    for s in services:
        for x in s["tables"]:
            tables[x["name"]][s["name"]].append(x)
    dbs = {s["name"]: re.sub(r"[?;].*$", "", s["db"]) for s in services}
    for name, users in tables.items():
        if len(users) < 2:
            continue
        for a in users:
            for b in users:
                if a != b:
                    da, db = dbs[a], dbs[b]
                    known = da and db and "${" not in da + db
                    sure = "seen in code" if known and da == db else ("likely: same table name, database addresses differ" if known else "likely: same table name, database address unknown")
                    links.append({"kind": "table", "from": a, "to": b, "what": name, "at": users[a][0]["at"], "allAt": sorted({x["at"] for x in users[a]}), "provider": users[b][0]["at"], "via": users[a][0]["how"], "types": [], "providerTypes": [], "sure": sure})
    seen, out = set(), []
    for l in links:
        k = (l["kind"], l["from"], l["to"], l["what"], l["at"])
        if k not in seen:
            seen.add(k)
            out.append(l)
    return out


def scan(root):
    paths = find_services(root)
    services = [Service(root, p).data() for p in paths]
    links = link(services)
    return {"made": datetime.now().isoformat(timespec="minutes"), "root": root, "services": services, "links": links}


def stale(services):
    out = []
    for s in services:
        st = s["state"]
        if not st.get("git"):
            out.append(f"{s['name']}: not a git repo of its own, so its age is unknown")
            continue
        why = []
        if st["branch"] not in ("main", "master", "develop", "HEAD"):
            why.append(f"on branch {st['branch']}")
        if st["behind"]:
            why.append(f"{st['behind']} commits behind")
        if st["fetchedDaysAgo"] is not None and st["fetchedDaysAgo"] > 7:
            why.append(f"last fetched {st['fetchedDaysAgo']} days ago")
        if st["dirty"]:
            why.append("uncommitted changes")
        if why:
            out.append(f"{s['name']} ({st['commit']}): " + ", ".join(why))
    return out


def markdown(m):
    L = [f"# Service map\n\nMade {m['made']} from `{m['root']}`. {len(m['services'])} projects, {len(m['links'])} links.",
         "\nRead from source text. A missing link means \"not found\", not \"does not exist\".\n",
         "| Uses | Depends on | How | What | Where | How sure |", "| --- | --- | --- | --- | --- | --- |"]
    for l in sorted(m["links"], key=lambda x: (x["to"], x["kind"], x["from"])):
        L.append(f"| {l['from']} | {l['to']} | {l['kind']} | `{l['what']}` | {l['at']} | {l['sure']} |")
    un = [(s["name"], u) for s in m["services"] for u in s["unresolved"]]
    L.append(f"\n## Could not be resolved ({len(un)})\n")
    L += [f"- **{n}** · {u['kind']} · {u['at']} · `{u['text']}`" for n, u in un] or ["None."]
    st = stale(m["services"])
    L.append(f"\n## Clones to check ({len(st)})\n")
    L += [f"- {x}" for x in st] or ["All look current."]
    return "\n".join(L) + "\n"


# --- impact ------------------------------------------------------------------------------------

def reads_field(m, svc, types, field):
    """True/False/None: does any type the caller maps the answer to carry this field?"""
    s = next(x for x in m["services"] if x["name"] == svc)
    known = [s["types"][t] for t in types if t in s["types"]]
    if not known:
        return None
    todo, seen = [t for t in types if t in s["types"]], set()
    while todo:
        t = todo.pop()
        if t in seen:
            continue
        seen.add(t)
        if field.lower() in (f.lower() for f in s["types"][t]):
            return True
    return False


def snake(n):
    return re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", n).lower()


def from_diff(m, svc, base):
    """Endpoints, topics, tables and fields on lines the diff touches."""
    s = next(x for x in m["services"] if x["name"] == svc)
    repo = os.path.join(m["root"], s["folder"])
    base = base or next((b for b in ("origin/main", "origin/master", "main", "master") if git(repo, "rev-parse", "--verify", "-q", b)), "HEAD")
    mb = git(repo, "merge-base", base, "HEAD") or base
    diff = git(repo, "diff", "-U0", "--no-color", mb, "--", ".")
    if not diff:
        return {"base": base, "files": [], "endpoints": [], "topics": [], "tables": [], "fields": [], "library": []}
    files, cur, removed, lines = [], None, [], defaultdict(set)
    prefix = os.path.normpath(s["folder"]).replace(os.sep, "/")
    top = git(repo, "rev-parse", "--show-toplevel")
    sub = os.path.relpath(os.path.realpath(repo), os.path.realpath(top)).replace(os.sep, "/") if top else "."
    local = lambda f: f[len(sub) + 1:] if sub != "." and f.startswith(sub + "/") else f
    old = None
    for l in diff.splitlines():
        if l.startswith("--- "):
            old = None if l[4:] == "/dev/null" else local(l[6:])
        elif l.startswith("+++ "):
            cur = old if l[4:] == "/dev/null" else local(l[6:])
            files.append(cur)
        elif l.startswith("@@"):
            a = re.search(r"\+(\d+)(?:,(\d+))?", l)
            n = int(a.group(2) or 1)
            lines[cur].update(range(int(a.group(1)), int(a.group(1)) + max(n, 1)))
        elif l.startswith("-") and cur:
            removed.append((cur, l[1:]))
    changed = {f"{prefix}/{f}" for f in files}
    java = {os.path.splitext(os.path.basename(f))[0] for f in files if f.endswith((".java", ".kt")) and "src/test/" not in f}
    in_file = lambda at: at.rsplit(":", 1)[0] in changed
    out = {"base": base, "files": files,
           "endpoints": [f"{e['method']} {e['path']}" for e in s["endpoints"] if set(e["types"]) & java or
                         (in_file(e["at"]) and any(abs(int(e["at"].rsplit(":", 1)[1]) - n) <= 12 for n in lines[e["at"].rsplit(":", 1)[0][len(prefix) + 1:]]))],
           "topics": sorted({x["name"] for x in s["publishes"] + s["listens"] if in_file(x["at"])}),
           "tables": sorted({x["name"] for x in s["tables"] if in_file(x["at"])}), "library": []}
    # endpoints deleted by the diff are no longer in the scan: read them from the removed lines
    gone = []
    for f, l in removed:
        for x in re.finditer(r"@(%s)\(\s*(?:value\s*=\s*|path\s*=\s*)?%s" % ("|".join(HTTP), STR), l):
            old_text = blank_comments(git(repo, "show", f"{mb}:./{f}"))
            b = re.search(r"@RequestMapping\(\s*(?:value\s*=\s*|path\s*=\s*)?" + STR, old_text.split(" class ")[0])
            e = f"{HTTP[x.group(1)]} {join(b.group(1) if b else '', x.group(2))}"
            if e not in [f"{q['method']} {q['path']}" for q in s["endpoints"]]:
                gone.append(e)
    out["removedEndpoints"] = sorted(set(gone))
    # fields that existed before and are gone from the same type now
    fields = set()
    for f in {f for f, _ in removed if f.endswith(".java") and "src/test/" not in f}:
        probe = Service.__new__(Service)
        probe.types = {}
        cls = os.path.splitext(os.path.basename(f))[0]
        probe.fields(cls, blank_comments(git(repo, "show", f"{mb}:./{f}")))
        for t, names in probe.types.items():
            if not re.search(r"(Service|Controller|Repository|Config|Client|Application|Policy)$", t):
                fields |= set(names) - set(s["types"].get(t, []))
    out["fields"] = sorted(fields)
    if any(p[1] for p in s["provides"]) and any(l["kind"] == "library" and l["to"] == svc for l in m["links"]):
        out["library"] = [svc]
    return out


def impact(m, a):
    rows = []
    ep, topics, tables, fields, libs, gone = list(a.endpoint), list(a.topic), list(a.table), list(a.field), list(a.library), []
    diff = None
    if a.diff is not None:
        diff = from_diff(m, a.service, a.diff)
        ep += diff["endpoints"]
        gone = diff["removedEndpoints"] if "removedEndpoints" in diff else []
        topics += diff["topics"]
        tables += diff["tables"]
        fields += diff["fields"]
        libs += diff["library"]
    everything = a.service and not (ep or topics or tables or fields or libs or gone) and a.diff is None

    def want(e, what):
        meth, _, path = e.strip().rpartition(" ")
        wm, _, wp = what.partition(" ")
        return paths_match(norm_path(path), wp) and (not meth or "ANY" in (meth.upper(), wm) or meth.upper() == wm)
    for l in m["links"]:
        if a.service and l["to"] != a.service and l["kind"] != "library":
            continue
        verdict, hit = "", False
        if l["kind"] == "REST":
            removed = any(want(e, l["what"]) for e in gone)
            hit = everything or removed or any(want(e, l["what"]) for e in ep) or bool(fields and not ep and a.diff is None)
            if hit and removed:
                verdict = "breaks: the endpoint is gone"
            elif hit and fields:
                got = {f: reads_field(m, l["from"], l["types"], f) for f in fields}
                yes = [f for f, v in got.items() if v]
                if yes:
                    verdict = "breaks: it reads " + ", ".join(yes)
                elif all(v is False for v in got.values()):
                    verdict = "calls it, but does not read " + ", ".join(fields)
                else:
                    verdict = "check: could not see which fields it reads"
            elif hit:
                verdict = "calls it: safe only if fields, codes and rules stay the same"
        elif l["kind"] in ("Kafka", "RabbitMQ", "Stream"):
            hit = everything or l["what"] in topics
            verdict = "listens to it: check the message fields and meaning"
        elif l["kind"] == "table":
            hit = everything or l["what"] in [t.lower() for t in tables]
            verdict = "reads or writes the same table: check columns" + (" " + ", ".join(snake(f) for f in fields) if fields else "")
            if hit and fields:
                files = [read(os.path.join(m["root"], x.rsplit(":", 1)[0])).lower() for x in l.get("allAt", [l["at"]])]
                used = [f for f in fields if any(re.search(rf"\b({re.escape(snake(f))}|{re.escape(f.lower())})\b", t) for t in files)]
                verdict = ("breaks if the column changes: it uses " + ", ".join(snake(f) for f in used)) if used else "same table, but these columns were not seen in its SQL"
        elif l["kind"] == "library":
            hit = (l["to"] in libs or l["what"].split()[0] in libs) or (everything and l["to"] == a.service)
            verdict = "uses the library: affected when it moves to the new version"
        if hit:
            rows.append({**{k: l[k] for k in ("kind", "from", "to", "what", "at", "sure")}, "verdict": verdict})
    order = lambda r: (0 if r["verdict"].startswith("breaks") else 1, r["from"])
    rows.sort(key=order)
    un = [{"service": s["name"], **u} for s in m["services"] if s["name"] != a.service for u in s["unresolved"]]
    owners = {s["name"]: s["owner"] for s in m["services"]}
    return {"made": m["made"], "service": a.service, "diff": diff, "changed": {"endpoints": sorted(set(ep)), "removed endpoints": gone, "topics": sorted(set(topics)), "tables": sorted(set(tables)), "fields": sorted(set(fields)), "libraries": sorted(set(libs))},
            "affected": [{**r, "owner": owners.get(r["from"], "")} for r in rows], "unresolved": un, "clones": stale(m["services"])}


def show(r):
    print(f"Impact of the change in {r['service'] or '(no service named)'} — map made {r['made']}")
    for k, v in r["changed"].items():
        if v:
            print(f"  changed {k}: {', '.join(v)}")
    if r["diff"] is not None and not r["diff"]["files"]:
        print(f"  no difference from {r['diff']['base']}")
    print()
    if r["affected"]:
        print("| Service | How | What | What happens | Where | How sure | Owner |\n| --- | --- | --- | --- | --- | --- | --- |")
        for a in r["affected"]:
            print(f"| {a['from']} | {a['kind']} | `{a['what']}` | {a['verdict']} | {a['at']} | {a['sure']} | {a['owner'] or '-'} |")
    else:
        print("None found. That is not proof that nothing is affected: see the unresolved list.")
    print(f"\nCould not be resolved in other services: {len(r['unresolved'])} (any of these could also use your change)")
    for u in r["unresolved"][:25]:
        print(f"- {u['service']} · {u['kind']} · {u['at']} · {u['text']}")
    if len(r["unresolved"]) > 25:
        print(f"- … {len(r['unresolved']) - 25} more in map.md")
    if r["clones"]:
        print(f"\nClones to check first, this answer is only as fresh as they are: {len(r['clones'])}")
        for c in r["clones"][:30]:
            print(f"- {c}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=("scan", "impact"))
    ap.add_argument("root")
    ap.add_argument("--service", default="")
    for o in ("endpoint", "field", "topic", "table", "library"):
        ap.add_argument(f"--{o}", action="append", default=[])
    ap.add_argument("--diff", nargs="?", const="", default=None)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    a.root = os.path.abspath(a.root)
    if not os.path.isdir(a.root):
        sys.exit(f"not a folder: {a.root}")
    m = scan(a.root)      # always fresh: text scanning is fast, a stale map is worse than a slow one
    if not m["services"]:
        sys.exit(f"no Gradle or Maven projects found under {a.root}")
    os.makedirs(os.path.join(a.root, OUT), exist_ok=True)
    with open(os.path.join(a.root, OUT, "map.json"), "w", encoding="utf-8") as f:
        json.dump(m, f, indent=1)
    with open(os.path.join(a.root, OUT, "map.md"), "w", encoding="utf-8") as f:
        f.write(markdown(m))
    if a.command == "scan":
        if a.json:
            print(json.dumps(m, indent=1))
            return
        un = sum(len(s["unresolved"]) for s in m["services"])
        print(f"{len(m['services'])} projects, {len(m['links'])} links, {un} unresolved, {len(stale(m['services']))} clones to check")
        print(f"Map: {os.path.join(a.root, OUT, 'map.md')}")
        return
    names = [s["name"] for s in m["services"]]
    if a.service and a.service not in names:
        hit = [s["name"] for s in m["services"] if a.service in (s["app"], os.path.basename(s["folder"]))] or [n for n in names if a.service.lower() in n.lower()]
        if len(hit) != 1:
            sys.exit(f"no service '{a.service}'. Known: {', '.join(names)}")
        a.service = hit[0]
    if not a.service and (a.endpoint or a.field or a.diff is not None or not (a.topic or a.table or a.library)):
        sys.exit("say which service changes: --service NAME")
    r = impact(m, a)
    print(json.dumps(r, indent=1)) if a.json else show(r)


if __name__ == "__main__":
    main()
