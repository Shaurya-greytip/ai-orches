"""Find the SQL scripts, read module / kind / sequence from their names, and put them in run order."""
import heapq
import io
import os
import re
import zipfile

FEATURE_WORDS = {"feature", "features", "feat"}
SERVICE_WORDS = {"service", "services", "svc", "srv"}
KIND_WORDS = FEATURE_WORDS | SERVICE_WORDS
ROLLBACK_WORDS = {"rollback", "revert", "undo", "down", "uninstall", "disable"}
NOISE_WORDS = {"script", "scripts", "sql", "ddl", "module", "db"}
KIND_ORDER = {"feature": 0, "service": 1}


class Script:
    def __init__(self, path, text):
        self.path = path                       # as the person knows it
        self.name = os.path.basename(path)
        self.text = text
        self.module = ""
        self.kind = ""                         # feature | service | rollback
        self.seq = ()
        self.ticket = None
        self.doubts = []                       # reasons a person should confirm the reading
        self.creates, self.needs = set(), set()

    def as_dict(self):
        return {"file": self.name, "path": self.path, "module": self.module, "kind": self.kind,
                "sequence": list(self.seq), "check": self.doubts}


# ---------------------------------------------------------------------------- reading

def decode(raw):
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return raw.decode("utf-16", "replace")
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("cp1252", "replace")


def collect(inputs):
    """Files, folders and .zip files -> list of Script. Only *.sql is read."""
    scripts, missing = [], []
    for item in inputs:
        if os.path.isdir(item):
            root = os.path.abspath(item)
            for folder, dirs, files in os.walk(root):
                dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d not in ("node_modules", "__MACOSX"))
                for f in sorted(files):
                    if f.lower().endswith(".sql") and not f.startswith("."):
                        full = os.path.join(folder, f)
                        with open(full, "rb") as fh:
                            scripts.append(Script(os.path.relpath(full, root), decode(fh.read())))
        elif item.lower().endswith(".zip") and os.path.isfile(item):
            with open(item, "rb") as fh:
                archive = zipfile.ZipFile(io.BytesIO(fh.read()))
            for info in sorted(archive.infolist(), key=lambda i: i.filename):
                base = os.path.basename(info.filename)
                if base.lower().endswith(".sql") and not base.startswith(".") and "__MACOSX" not in info.filename:
                    scripts.append(Script(info.filename, decode(archive.read(info))))
        elif os.path.isfile(item):
            with open(item, "rb") as fh:
                scripts.append(Script(item if not os.path.isabs(item) else os.path.basename(item), decode(fh.read())))
        else:
            missing.append(item)
    return scripts, missing


# ---------------------------------------------------------------------------- names

def words_of(text):
    text = re.sub(r"([a-z])([A-Z])", r"\1_\2", text)
    text = re.sub(r"(?i)(feature|service)(?=\d)", r"\1_", text)
    text = re.sub(r"(?<=\d)(?=(?i:feature|service))", "_", text)
    return [w.lower() for w in re.split(r"[^A-Za-z0-9]+", text) if w]


def number_of(word):
    m = re.fullmatch(r"v?(\d+)", word)
    return int(m.group(1)) if m else None


def fix_dates(nums):
    """Day-first dates sort wrongly as numbers: 15012025 or 15-01-2025 -> 2025, 1, 15."""
    out, i = [], 0
    while i < len(nums):
        n = nums[i]
        if i + 2 < len(nums) and 1 <= n <= 31 and 1 <= nums[i + 1] <= 12 and 1990 <= nums[i + 2] <= 2099:
            out.append(nums[i + 2] * 10000 + nums[i + 1] * 100 + n)
            i += 3
            continue
        if i + 2 < len(nums) and 1990 <= n <= 2099 and 1 <= nums[i + 1] <= 12 and 1 <= nums[i + 2] <= 31:
            out.append(n * 10000 + nums[i + 1] * 100 + nums[i + 2])
            i += 3
            continue
        s = str(n).zfill(8)
        if len(s) == 8:
            iso = 1990 <= int(s[:4]) <= 2099 and 1 <= int(s[4:6]) <= 12 and 1 <= int(s[6:]) <= 31
            dmy = 1 <= int(s[:2]) <= 31 and 1 <= int(s[2:4]) <= 12 and 1990 <= int(s[4:]) <= 2099
            if dmy and not iso:
                n = int(s[4:] + s[2:4] + s[:2])
        out.append(n)
        i += 1
    return tuple(out)


def read_name(script, kind_first):
    stem = re.sub(r"(?i)\.sql$", "", script.name)
    ticket = re.search(r"(?<![A-Za-z0-9])([A-Z]{2,})-(\d{2,})(?!\d)", stem)
    if ticket:
        stem = stem[:ticket.start()] + " " + stem[ticket.end():]
    words = words_of(stem)
    if ROLLBACK_WORDS & set(words):
        script.kind = "rollback"
    at = [i for i, w in enumerate(words) if w in KIND_WORDS]
    if len(at) > 1:
        pick = at[0] if kind_first else at[-1]
        script.doubts.append("the name has more than one of 'feature' / 'service'")
        at = [pick]
    nums = [number_of(w) for w in words]

    def plain(ws):
        return [w for w in ws if number_of(w) is None and w not in NOISE_WORDS and w not in ROLLBACK_WORDS]

    module = []
    if at:
        k = at[0]
        if not script.kind:
            script.kind = "feature" if words[k] in FEATURE_WORDS else "service"
        module = plain(words[:k])
        if not module:                               # service_leave_02_add_half_day
            for w in words[k + 1:]:
                if number_of(w) is not None:
                    if module:
                        break
                    continue
                module.append(w)
            module = plain(module)
    else:
        for w in words:
            if number_of(w) is not None and module:
                break
            module += plain([w])
    folders = [f for f in re.split(r"[\\/]+", os.path.dirname(script.path)) if f and f not in (".", "..")]
    if not script.kind:
        for f in reversed(folders):
            fw = set(words_of(f))
            if fw & KIND_WORDS:
                script.kind = "feature" if fw & FEATURE_WORDS else "service"
                break
    folder_module = ""
    for f in reversed(folders):
        fw = [w for w in plain(words_of(f)) if w not in KIND_WORDS]
        if fw:
            folder_module = "_".join(fw)
            break
    script.module = "_".join(module) or folder_module
    script.folder_module = folder_module
    script.seq = fix_dates([n for n in nums if n is not None])
    if not script.seq and ticket:
        script.seq = (int(ticket.group(2)),)
    script.ticket = int(ticket.group(2)) if ticket else None


def classify(scripts, pattern=None):
    """Fill module, kind and seq. `pattern` is a regex with named groups module, kind and (optional) seq."""
    rx = re.compile(pattern, re.I) if pattern else None
    first = last = 0
    for s in scripts:
        w = words_of(re.sub(r"(?i)\.sql$", "", s.name))
        at = [i for i, x in enumerate(w) if x in KIND_WORDS]
        if len(at) == 1:
            lead = [x for x in w[:at[0]] if number_of(x) is None]
            first, last = first + (not lead), last + bool(lead)
    for s in scripts:
        m = rx.search(s.path.replace("\\", "/")) if rx else None
        if m:
            g = m.groupdict()
            s.module = (g.get("module") or "").strip("_-. ").lower()
            k = (g.get("kind") or "").lower()
            s.kind = "feature" if k in FEATURE_WORDS or k.startswith("f") else "service"
            s.seq = fix_dates([int(n) for n in re.findall(r"\d+", g.get("seq") or "")])
            s.folder_module = ""
            if ROLLBACK_WORDS & set(words_of(s.name)):
                s.kind = "rollback"
        else:
            read_name(s, kind_first=first > last)
            if rx:
                s.doubts.append("the name does not match the pattern")
        if not s.kind:
            s.kind = "feature" if re.search(r"(?i)\bcreate\s+(unlogged\s+)?table\b", s.text) else "service"
            s.doubts.append(f"no 'feature' or 'service' in the name; read as {s.kind} from its content")
    clash = {}
    for s in scripts:
        if s.ticket is not None and s.kind == "service":
            clash.setdefault(s.module, []).append(s)
    for group in clash.values():
        group.sort(key=lambda s: s.seq)
        for a, b in zip(group, group[1:]):
            if a.seq < b.seq and a.ticket > b.ticket:
                b.doubts.append(f"by number it runs after {a.name}, but its ticket is older; the number is used")
    # leave_add_half_day (service) belongs to leave (feature)
    known = sorted({s.module for s in scripts if s.kind == "feature" and s.module}, key=len, reverse=True)
    for s in scripts:
        if s.kind != "feature" and s.module not in known:
            hit = next((k for k in known if s.module.startswith(k + "_")), None)
            if not hit and s.folder_module in known:
                hit = s.folder_module
            if hit:
                s.module = hit
            elif known and s.module:
                s.doubts.append(f"no feature script for module '{s.module}' in this set")
        if not s.module:
            s.module = "general"
            s.doubts.append("no module in the name")


# ---------------------------------------------------------------------------- order

def order(scripts):
    """Feature scripts before service scripts; inside each, by sequence number, and a script that uses a
    table comes after the script that creates it (module feature files are often fed in alphabetical order)."""
    result = []
    for kind in ("feature", "service"):
        group = sorted((s for s in scripts if s.kind == kind), key=lambda s: (s.seq, s.module, s.name.lower()))
        rank = {id(s): i for i, s in enumerate(group)}
        makers = {}
        for s in group:
            for t in s.creates:
                makers.setdefault(t, s)
        after = {id(s): set() for s in group}
        last_in_module = {}
        for s in group:
            prev = last_in_module.get(s.module)
            if prev is not None:
                after[id(s)].add(id(prev))
            last_in_module[s.module] = s
            for t in s.needs - s.creates:
                maker = makers.get(t)
                if maker is not None and maker is not s and maker.module != s.module:
                    after[id(s)].add(id(maker))
        by_id = {id(s): s for s in group}
        users = {i: [] for i in by_id}
        for i, deps in after.items():
            for d in deps:
                users[d].append(i)
        left = {i: len(d) for i, d in after.items()}
        heap = [(rank[i], i) for i, n in left.items() if n == 0]
        heapq.heapify(heap)
        done = set()
        while len(done) < len(group):
            if heap:
                _, i = heapq.heappop(heap)
            else:                                    # modules that need each other: take the first by name
                i = min((j for j in by_id if j not in done), key=lambda j: rank[j])
            if i in done:
                continue
            done.add(i)
            result.append(by_id[i])
            for u in users[i]:
                left[u] -= 1
                if left[u] == 0 and u not in done:
                    heapq.heappush(heap, (rank[u], u))
    return result


def apply_manual_order(scripts, names):
    """`names`: file names (or path endings) in run order. Files not listed are left out."""
    picked, unknown = [], []
    for n in names:
        n = n.strip().replace("\\", "/")
        if not n or n.startswith("#"):
            continue
        hits = [s for s in scripts if s.path.replace("\\", "/") == n] or \
               [s for s in scripts if s.path.replace("\\", "/").endswith("/" + n) or s.name == n]
        if hits:
            picked += [h for h in hits if h not in picked]
        else:
            unknown.append(n)
    return picked, unknown
