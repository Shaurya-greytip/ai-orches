#!/usr/bin/env python3
"""Which quality problems did THIS change add? Reads the reports the build already wrote; runs nothing.

  quality_check.py <repo or module> [--base BRANCH] [--json]

Compares Checkstyle, PMD, SpotBugs and JUnit reports (Gradle and Maven) with the git diff. New problems
and old ones are listed apart. Every tool gets one word: pass, fail, not configured, or not run.
Also flags new suppressions, disabled tests and loosened gates. Exit 1 when something needs you.
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "_shared", "scripts"))
from devflow_common import SKIP, Diff, find, junit, parse, read  # noqa: E402

TOOLS = {
    "Checkstyle": (r"checkstyle", ("build/reports/checkstyle/*.xml", "target/checkstyle-result.xml", "target/checkstyle-reports/*.xml")),
    "PMD": (r"\bpmd\b|maven-pmd", ("build/reports/pmd/*.xml", "target/pmd.xml")),
    "SpotBugs": (r"spotbugs|findbugs", ("build/reports/spotbugs/*.xml", "target/spotbugsXml.xml")),
    "JaCoCo": (r"jacoco", ("build/reports/jacoco/**/*.xml", "build/reports/jacoco/*/*.xml", "target/site/jacoco*/jacoco.xml")),
}
SUPPRESS = [
    (r"@Suppress(Warnings|FBWarnings)?\b", "turns a warning off"),
    (r"\bNOSONAR\b", "hides the line from Sonar"),
    (r"\bNOPMD\b", "hides the line from PMD"),
    (r"CHECKSTYLE[:.\s]*(OFF|SUPPRESS)", "turns Checkstyle off"),
    (r"@(Disabled\w*|Ignore)\b", "test does not run"),
    (r"\bassumeTrue\(\s*false|\bassumeFalse\(\s*true", "test never runs"),
    (r"@(\w*Generated)\b", "hides the code from JaCoCo"),
]
LOOSE = [
    (r"ignoreFailures\s*(=|\()?\s*true|failOnViolation\W+false|failsOnError\W+false|failOnError\W+false|testFailureIgnore\W+true|haltOnFailure\W+false", "the gate can no longer fail the build"),
    (r"-x\s+\w*[tT]est|-DskipTests|skipTests\W+true|<skip>\s*true|enabled\s*=\s*false", "something is switched off"),
    (r"exclud", "something is excluded"),
    (r"<suppress\b|<Match>|<Bug\b", "a problem is filtered out"),
]
CONFIG = re.compile(r"(^|/)(build\.gradle(\.kts)?|pom\.xml|gradle\.properties|sonar-project\.properties|lombok\.config)$|checkstyle|pmd|spotbugs|findbugs|suppress|ruleset|jacoco|(^|/)buildSrc/|\.gradle(\.kts)?$", re.I)


def build_text(repo):
    out = []
    here = repo
    for _ in range(4):           # a module's tools are often configured in the parent build
        for f in ("build.gradle", "build.gradle.kts", "pom.xml", "settings.gradle"):
            out.append(read(os.path.join(here, f)))
        if os.path.exists(os.path.join(here, ".git")):
            break
        here = os.path.dirname(here)
    for d, dirs, files in os.walk(repo):
        dirs[:] = [x for x in dirs if x not in SKIP and not x.startswith(".") and x != "src" or x == "buildSrc"]
        out += [read(os.path.join(d, f)) for f in files if f.endswith((".gradle", ".gradle.kts", ".versions.toml")) or f == "pom.xml"]
    return re.sub(r"/\*.*?\*/|<!--.*?-->|^\s*//[^\n]*", "", "\n".join(out), flags=re.S | re.M)


def violations(tool, path, repo):
    """[(file relative to repo, first line, last line, rule, message)]"""
    root = parse(path)
    if root is None:
        return None
    out = []

    def rel(p):
        p = os.path.realpath(p)
        return os.path.relpath(p, repo).replace(os.sep, "/")
    num = lambda e, k: int(e.get(k) or 0)
    if tool == "Checkstyle":
        for f in root.iter("file"):
            for e in f.iter("error"):
                if e.get("severity", "error") not in ("info", "ignore"):
                    out.append((rel(f.get("name")), num(e, "line"), num(e, "line"), (e.get("source") or "").split(".")[-1].replace("Check", ""), e.get("message", "")))
    elif tool == "PMD":
        for f in root.iter():
            if f.tag.split("}")[-1] == "file":
                for v in f:
                    if v.tag.split("}")[-1] == "violation":
                        out.append((rel(f.get("name")), num(v, "beginline"), num(v, "beginline"), v.get("rule", ""), (v.text or "").strip()))
    elif tool == "SpotBugs":
        dirs = [s.text for s in root.iter("SrcDir") if s.text]
        for b in root.iter("BugInstance"):
            lines = [x for x in b.findall("SourceLine")]
            s = next((x for x in lines if x.get("primary") == "true"), lines[0] if lines else None)
            if s is None:
                s = next((x for y in ("Method", "Field", "Class") for x in b.findall(f"{y}/SourceLine")), None)
            src = s.get("sourcepath", "") if s is not None else ""
            full = next((os.path.join(d, src) for d in dirs if os.path.isfile(os.path.join(d, src))), None) or \
                next((p for p in find(repo, "src/*/java/" + src, "src/*/kotlin/" + src)), src)
            exact = s is not None and s in lines and s.get("start")
            out.append((rel(full) if os.path.isabs(full) else full, num(s, "start") if exact else 0, num(s, "end") if exact else 0, b.get("type", ""),
                        (b.findtext("LongMessage") or b.findtext("ShortMessage") or b.get("category", ""))))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo")
    ap.add_argument("--base", default="")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    repo = os.path.realpath(a.repo)
    d = Diff(repo, a.base)
    cfg = build_text(repo)
    tools, new, near, old = {}, [], [], 0

    for tool, (pat, globs) in TOOLS.items():
        files = find(repo, *globs)
        if not files:
            tools[tool] = "not run: no XML report found" if re.search(pat, cfg, re.I) else "not configured"
            continue
        old_report = d.stale(files, tests_too=tool in ("Checkstyle", "PMD", "JaCoCo"), shared=tool == "JaCoCo")
        if old_report:
            tools[tool] = old_report
            continue
        if tool == "JaCoCo":
            tools[tool] = "ran: see coverage_check.py"
            continue
        mine, bad = 0, False
        for p in files:
            vs = violations(tool, p, repo)
            if vs is None:
                bad = True
                continue
            for f, a1, a2, rule, msg in vs:
                row = {"tool": tool, "file": f, "line": a1, "rule": rule, "message": msg}
                if f in d.new_files or any(n in d.added.get(f, {}) for n in range(a1, a2 + 1) if a1):
                    new.append(row)
                    mine += 1
                elif f in d.added and not a1:
                    near.append(row)
                else:
                    old += 1
        tools[tool] = "not run: a report could not be read" if bad else f"fail: {mine} new" if mine else "pass"

    tests = junit(repo)
    failed = [t for t in tests if t["result"] == "failed"]
    if not tests:
        tools["Tests"] = "not run: no JUnit report found"
    elif d.stale(sorted({t["file"] for t in tests})):
        tools["Tests"] = d.stale(sorted({t["file"] for t in tests}))
    else:
        c = lambda r: sum(t["result"] == r for t in tests)
        tools["Tests"] = f"{'fail' if failed else 'pass'}: {c('passed')} passed, {c('failed')} failed, {c('skipped')} skipped"

    flags = []
    for f, lines in d.added.items():
        code = f.endswith((".java", ".kt"))
        conf = CONFIG.search(f) and not code
        for n, l in sorted(lines.items()):
            for pat, why in (SUPPRESS if code else LOOSE if conf else []):
                if re.search(pat, l) and not re.match(r"\s*import\s", l):
                    flags.append({"file": f, "line": n, "why": why, "text": l.strip()[:120]})
                    break
    for f, lines in d.removed.items():
        now = "\n".join(d.added[f].values())
        if "/src/test/" in "/" + f:
            k = sum(bool(re.search(r"@(\w*Test)\b", l)) for l in lines) - len(re.findall(r"@(\w*Test)\b", now))
            if k > 0:
                flags.append({"file": f, "line": 0, "why": f"{k} test(s) removed", "text": ""})
        elif CONFIG.search(f) and not f.endswith((".java", ".kt")):
            for l in lines:
                if re.search(r"minimum|<module\b|<rule\b|threshold|qualityGate|checkstyle|pmd|spotbugs|jacoco|Werror", l, re.I) and l.strip() not in now:
                    flags.append({"file": f, "line": 0, "why": "a gate setting was removed or changed", "text": l.strip()[:120]})

    notes = []
    if re.search(LOOSE[0][0], cfg):
        notes.append("The build is set to ignore some failures, so a green build does not prove these tools passed. Trust this list, not the build's exit code.")
    if re.search(r"org\.sonarqube|sonar-maven|sonar\.", cfg) or os.path.exists(os.path.join(repo, "sonar-project.properties")):
        notes.append("Sonar is configured. It is optional and was not checked here.")
    r = {"base": d.base, "changed_files": len(d.files), "tools": tools, "new": new, "line_unknown": near, "old_problems": old,
         "failed_tests": [{k: t[k] for k in ("cls", "name", "why")} for t in failed], "flags": flags, "notes": notes}
    if a.json:
        print(json.dumps(r, indent=1))
    else:
        print(f"Quality of this change, against {d.base} ({len(d.files)} files changed)\n\n| Check | Result |\n| --- | --- |")
        for k, v in tools.items():
            print(f"| {k} | {v} |")
        show = [("New problems, fix these", [f"{x['tool']} {x['rule']} · {x['file']}:{x['line']} · {x['message']}" for x in new]),
                ("Failing tests", [f"{t['cls']} · {t['name']} · {t['why']}" for t in failed]),
                ("Needs your decision: checks or tests made weaker", [f"{x['file']}{':' + str(x['line']) if x['line'] else ''} · {x['why']} · {x['text']}" for x in flags]),
                ("In a file you changed, but the tool gives no line", [f"{x['tool']} {x['rule']} · {x['file']} · {x['message']}" for x in near])]
        for title, rows in show:
            if rows:
                print(f"\n{title} ({len(rows)}):")
                print("\n".join("- " + x for x in rows[:40]) + (f"\n- … {len(rows) - 40} more" if len(rows) > 40 else ""))
        print(f"\nOld problems, not from this change: {old}")
        for n in notes:
            print("Note: " + n)
    sys.exit(1 if new or failed or flags else 0)


if __name__ == "__main__":
    main()
