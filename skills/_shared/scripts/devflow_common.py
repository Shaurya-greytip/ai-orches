"""Shared by the DevFlow scripts: git diff, JUnit reports and the tables in story.md. Read-only."""
import glob
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict

SKIP = {".git", ".gradle", ".idea", "node_modules", "build", "target", "out", "bin", ".service-map"}


def read(p):
    try:
        with open(p, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def git(repo, *args):
    r = subprocess.run(["git", "-C", repo, "-c", "core.quotepath=off", *args], capture_output=True, text=True, errors="replace")
    return r.stdout if r.returncode == 0 else ""


def find_base(repo, base=""):
    """The commit this branch started from. HEAD when there is nothing to compare with."""
    if base and not git(repo, "rev-parse", "--verify", "-q", base + "^{commit}"):
        sys.exit(f"no such base: {base}")
    names = [base] if base else ["origin/HEAD", "origin/main", "origin/master", "main", "master"]
    for n in names:
        if git(repo, "rev-parse", "--verify", "-q", n + "^{commit}"):
            return (git(repo, "merge-base", n, "HEAD") or n).strip(), n
    return "HEAD", "HEAD"


class Diff:
    """Lines added or changed since base, uncommitted and untracked files included. Paths are relative to repo."""

    def __init__(self, repo, base=""):
        self.repo = os.path.realpath(repo)
        if not git(self.repo, "rev-parse", "--show-toplevel"):
            sys.exit(f"not in a git repo: {repo}")
        self.commit, self.base = find_base(self.repo, base)
        self.added, self.removed, self.new_files = defaultdict(dict), defaultdict(list), set()
        cur = old = None
        n = 0
        for l in git(self.repo, "diff", "-U0", "--no-color", "--no-ext-diff", "--relative", self.commit, "--", ".").splitlines():
            if l.startswith("diff --git"):
                cur = old = None
            elif l.startswith("--- ") and cur is None:
                old = None if l[4:] == "/dev/null" else l[6:].rstrip("\t")
            elif l.startswith("+++ ") and cur is None:
                cur = old if l[4:] == "/dev/null" else l[6:].rstrip("\t")
                self.added[cur]
                if old is None:
                    self.new_files.add(cur)
            elif l.startswith("@@"):
                n = int(re.search(r"\+(\d+)", l).group(1))
            elif l.startswith("+"):
                self.added[cur][n] = l[1:]
                n += 1
            elif l.startswith("-"):
                self.removed[cur].append(l[1:])
        for f in git(self.repo, "ls-files", "--others", "--exclude-standard", "--", ".").splitlines():
            p = os.path.join(self.repo, f)
            if os.path.isfile(p) and os.path.getsize(p) < 2_000_000:
                self.new_files.add(f)
                self.added[f] = {i + 1: x for i, x in enumerate(read(p).splitlines())}

    @property
    def files(self):
        return sorted(self.added)

    def stale(self, reports, tests_too=True, shared=False):
        """Why these reports do not cover the changed code, or "". Checked per module, so one fresh module cannot hide another.
        tests_too: a changed test also makes the report old. shared: one module may hold the report for all."""
        rel = {p: os.path.relpath(p, self.repo).replace(os.sep, "/") for p in reports}
        for f in self.files:
            full = os.path.join(self.repo, f)
            m = re.match(r"(.*?)src/(\w+)/(?:java|kotlin)/", f)
            if not m or not f.endswith((".java", ".kt")) or not os.path.exists(full):
                continue
            mod, is_test = m.group(1), m.group(2) != "main"
            if is_test and not tests_too:
                continue
            mine = [p for p in reports if rel[p].startswith(mod) and re.match(r"(build|target)/", rel[p][len(mod):])]
            if not mine and shared:
                mine = reports
            named = [p for p in mine if os.path.basename(p) in ("main.xml", "test.xml")]
            if named:
                mine = [p for p in named if os.path.basename(p) == ("test.xml" if is_test else "main.xml")]
                if not mine and is_test:
                    continue                      # this tool does not look at tests here
            if not mine:
                return f"not run: no report for {mod.rstrip('/') or 'this module'}"
            if max(os.path.getmtime(p) for p in mine) < os.path.getmtime(full):
                return f"not run: the report is older than {os.path.basename(f)}. Run it again; if the build says up to date, add --rerun"
        return ""


def find(repo, *patterns):
    """Report files of every module."""
    out = []
    for d, dirs, _ in os.walk(repo):
        dirs[:] = [x for x in dirs if x not in SKIP and not x.startswith(".")]
        for p in patterns:
            out += glob.glob(os.path.join(d, p))
    return sorted(set(out))


def parse(p):
    try:
        return ET.parse(p).getroot()
    except (ET.ParseError, OSError):
        return None


JUNIT = ("build/test-results/*/TEST-*.xml", "target/surefire-reports/TEST-*.xml", "target/failsafe-reports/TEST-*.xml")


def junit(repo):
    """[{cls, name, result: passed|failed|skipped, why, file, time}]"""
    out = []
    for p in find(repo, *JUNIT):
        root = parse(p)
        for c in (root.iter("testcase") if root is not None else []):
            bad = c.find("failure") if c.find("failure") is not None else c.find("error")
            out.append({"cls": c.get("classname", ""), "name": c.get("name", ""),
                        "result": "failed" if bad is not None else "skipped" if c.find("skipped") is not None else "passed",
                        "why": (bad.get("message") or (bad.text or "").strip().split("\n")[0])[:200] if bad is not None else "",
                        "file": p, "time": os.path.getmtime(p)})
    return out


def test_index(repo):
    """{(simple class, method): (label text, file, line)} from @DisplayName and @ParameterizedTest(name=...). Maven reports only the method name."""
    out = {}
    for d, dirs, files in os.walk(repo):
        dirs[:] = [x for x in dirs if x not in SKIP and not x.startswith(".")]
        if f"{os.sep}src{os.sep}" not in d + os.sep or f"{os.sep}main{os.sep}" in d + os.sep:
            continue
        for f in files:
            if f.endswith((".java", ".kt")):
                t = read(os.path.join(d, f))
                for m in re.finditer(r'((?:@\w+(?:\((?:"(?:[^"\\]|\\.)*"|"""(?:.|\n)*?"""|[^()"]|\([^()]*\))*\))?\s*)+)(?:(?:public|private|protected|final|static)\s+)*(?:void|fun)\s+(\w+)', t):
                    if re.search(r"@(\w*Test|TestFactory)\b", m.group(1)):
                        label = " ".join(re.findall(r'"((?:[^"\\]|\\.)*)"', m.group(1)))
                        out[(os.path.splitext(f)[0], m.group(2))] = (label, os.path.join(d, f), t.count("\n", 0, m.start(2)) + 1)
    return out


def test_labels(repo):
    return {k: v[0] for k, v in test_index(repo).items()}


# --- story.md ----------------------------------------------------------------------------------

def sections(text):
    out, cur = {}, None
    for l in text.splitlines():
        m = re.match(r"## +(.+?)\s*$", l)
        if m:
            cur = m.group(1).strip().lower()
            out[cur] = []
        elif cur:
            out[cur].append(l)
    return {k: re.sub(r"<!--.*?-->", "", "\n".join(v), flags=re.S).strip() for k, v in out.items()}


def table(text):
    """(header, rows) of the first markdown table."""
    rows = []
    for l in text.splitlines():
        if l.strip().startswith("|"):
            rows.append([c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", l.strip().strip("|"))])
        elif rows:
            break
    if len(rows) < 2 or not all(re.fullmatch(r":?-+:?", c) for c in rows[1]):
        return [], []
    return rows[0], [r + [""] * (len(rows[0]) - len(r)) for r in rows[2:]]


def fields(text):
    """The '- Name: value' lines above the first section."""
    return {k.strip().lower(): v.strip() for k, v in re.findall(r"^- ([^:\n]+):[ \t]*(.*)$", text.split("\n## ")[0], re.M)}


def ids(kind, text):
    """C1, C2-C4 or C2–C4 → ['C1', 'C2', 'C3', 'C4']"""
    out = []
    for a, b in re.findall(rf"\b{kind}(\d+)\b(?:\s*[-–]\s*{kind}?(\d+)\b)?", text):
        out += [f"{kind}{n}" for n in range(int(a), int(b or a) + 1)]
    return list(dict.fromkeys(out))


class Story:
    def __init__(self, folder):
        self.folder = os.path.abspath(folder)
        self.path = os.path.join(self.folder, "story.md")
        if not os.path.exists(self.path):
            sys.exit(f"no story.md in {folder}")
        self.text = read(self.path)
        self.id = os.path.basename(self.folder)
        self.meta = fields(self.text)
        self.sec = sections(self.text)
        self.sentences = table(self.sec.get("story", ""))[1]
        self.rules = table(self.sec.get("rules", ""))[1]
        self.cases = table(self.sec.get("cases", ""))[1]
        self.slices = table(self.sec.get("slices", ""))[1]
        self.questions = table(self.sec.get("questions", ""))[1]
        self.grid = table(self.sec.get("edge cases", ""))
        self.proof = read(os.path.join(self.folder, "proof.md"))
        self.breaks = table(sections(self.proof).get("deliberate breaks", ""))[1]

    def case_tests(self, repo):
        """{case: [test result]}. A test belongs to a case when its label says '<story> C<n>'."""
        labels = test_labels(repo)
        out = {r[0]: [] for r in self.cases}
        pats = {c: re.compile(rf"(?<![\w-]){re.escape(self.id)}[ -]{c}(?!\d)") for c in out}
        for t in junit(repo):
            cls = re.split(r"[.$]", t["cls"])
            method = re.match(r"\w*", t["name"]).group(0)
            label = t["name"] + " " + " ".join(labels.get((c, method), "") for c in cls)
            for c, p in pats.items():
                if p.search(label):
                    out[c].append(t)
        return out
