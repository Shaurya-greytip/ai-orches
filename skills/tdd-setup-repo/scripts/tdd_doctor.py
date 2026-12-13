#!/usr/bin/env python3
"""Read-only health check for the TDD skill set in a project.

Usage:
    python3 tdd_doctor.py [project-dir]

Prints OK / WARN / FAIL lines plus detected commands, naming statistics and
entity names. Never modifies files. Exit 1 if any FAIL, else 0.
"""
import os
import re
import sys
from collections import Counter

EXPECTED_SKILLS = [
    "tdd-run-ticket", "tdd-help", "tdd-setup-repo", "tdd-define-contract",
    "tdd-scan-codebase", "tdd-design-test-cases", "tdd-handle-change",
    "tdd-plan-slices", "tdd-write-test-suite", "tdd-implement-slice",
    "tdd-document-api", "tdd-review-changes", "tdd-capture-learning",
    "tdd-recall-learnings", "tdd-refresh-learnings",
    "tdd-verify-and-close", "tdd-fix-bug", "tdd-handoff-session",
]
EXPECTED_AGENTS = ["tdd-implementer", "tdd-verifier", "tdd-analyst", "tdd-curator"]
CONFLICTS = {
    "test-driven-development": "Superpowers",
    "writing-plans": "Superpowers",
    "executing-plans": "Superpowers",
    "subagent-driven-development": "Superpowers",
    "brainstorming": "Superpowers",
    "tdd": "Matt Pocock",
    "implement": "Matt Pocock",
    "implement-spec": "Matt Pocock",
    "to-tickets": "Matt Pocock",
    "ce-plan": "Compound Engineering",
    "ce-work": "Compound Engineering",
    "lfg": "Compound Engineering",
    "afg": "Compound Engineering",
}
HOME = os.path.expanduser("~")

fails, warns, oks, info = [], [], [], []


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return None


def skill_dirs(project):
    rels = [".cursor/skills", ".claude/skills", ".agents/skills", ".codex/skills"]
    dirs = [os.path.join(project, r) for r in rels]
    dirs += [os.path.join(HOME, r) for r in rels]
    return [d for d in dirs if os.path.isdir(d)]


def find_skills(root, max_depth=4):
    found = {}
    root_depth = root.rstrip(os.sep).count(os.sep)
    for dirpath, dirnames, filenames in os.walk(root):
        if dirpath.count(os.sep) - root_depth > max_depth:
            dirnames[:] = []
            continue
        if "SKILL.md" in filenames:
            text = read(os.path.join(dirpath, "SKILL.md")) or ""
            m = re.search(r"^name:\s*(\S+)", text, flags=re.M)
            name = m.group(1).strip("\"'") if m else os.path.basename(dirpath)
            found[name] = dirpath
    return found


def java_files(base):
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = [d for d in dirnames if d not in ("build", "target", ".gradle", "node_modules", ".git")]
        for f in filenames:
            if f.endswith((".java", ".kt")):
                yield os.path.join(dirpath, f)


def main(argv):
    project = os.path.abspath(argv[1] if len(argv) > 1 else ".")
    if not os.path.isdir(project):
        print(f"FAIL: not a folder: {project}")
        return 1
    print(f"TDD doctor — {project}\n")

    # git
    if os.path.isdir(os.path.join(project, ".git")):
        oks.append("git repository")
    else:
        warns.append("not a git repository root (commits and diffs will not work here)")

    # build tool
    gradle_files = [f for f in ("build.gradle", "build.gradle.kts") if os.path.exists(os.path.join(project, f))]
    build_text = "".join(read(os.path.join(project, f)) or "" for f in gradle_files)
    wrapper = os.path.exists(os.path.join(project, "gradlew"))
    cmds = {}
    if gradle_files:
        g = "./gradlew" if wrapper else "gradle"
        oks.append(f"Gradle project ({', '.join(gradle_files)}{', wrapper' if wrapper else ', no wrapper'})")
        cmds["Compile"] = f"{g} compileJava compileTestJava"
        cmds["Scoped tests"] = f"{g} test --tests '<fully.qualified.TestClass>'"
        cmds["All tests"] = f"{g} test --continue"
        if re.search(r"qualityGate", build_text):
            oks.append("qualityGate task found")
            cmds["Quality gate"] = f"{g} qualityGate"
        else:
            warns.append("no qualityGate task in build.gradle — gate will use build + check")
            cmds["Quality gate"] = f"{g} build check"
        if re.search(r"pitest", build_text):
            oks.append("pitest plugin found (mutation testing available)")
            cmds["Mutation testing"] = f"{g} pitest"
        else:
            info.append("no pitest plugin — mutation testing off (optional: id 'info.solidsoft.pitest')")
        for tool in ("jacoco", "checkstyle", "pmd", "spotbugs"):
            if re.search(tool, build_text, flags=re.I):
                info.append(f"{tool} configured")
        if re.search(r"junit-jupiter|useJUnitPlatform", build_text):
            oks.append("JUnit 5")
        if re.search(r"testcontainers", build_text, flags=re.I):
            info.append("Testcontainers available for integration tests")
        if re.search(r"springdoc|swagger", build_text, flags=re.I):
            info.append("springdoc / swagger present (OpenAPI step can use it)")
    elif os.path.exists(os.path.join(project, "pom.xml")):
        oks.append("Maven project")
        mvn = "./mvnw" if os.path.exists(os.path.join(project, "mvnw")) else "mvn"
        cmds.update({
            "Compile": f"{mvn} -q test-compile",
            "Scoped tests": f"{mvn} test -Dtest='<TestClass>'",
            "All tests": f"{mvn} test",
            "Quality gate": f"{mvn} verify",
        })
        pom = read(os.path.join(project, "pom.xml")) or ""
        if "pitest" in pom:
            cmds["Mutation testing"] = f"{mvn} org.pitest:pitest-maven:mutationCoverage"
    elif os.path.exists(os.path.join(project, "package.json")):
        oks.append("Node project (package.json)")
        cmds.update({"All tests": "npm test", "Quality gate": "npm run lint && npm test"})
    else:
        fails.append("no build file found (build.gradle, pom.xml or package.json)")

    # tests
    test_dir = os.path.join(project, "src", "test")
    if os.path.isdir(test_dir):
        tests = list(java_files(test_dir))
        oks.append(f"{len(tests)} test source files under src/test")
        sample = "".join((read(p) or "")[:4000] for p in tests[:200])
        for marker, label in (("@WebMvcTest", "MockMvc slice tests"), ("@SpringBootTest", "Spring Boot integration tests"),
                              ("@DataJpaTest", "JPA slice tests"), ("Mockito", "Mockito"), ("@DisplayName", "@DisplayName used")):
            if marker in sample:
                info.append(f"test style: {label}")
    else:
        warns.append("no src/test folder found")

    # naming statistics and entities
    main_dir = os.path.join(project, "src", "main")
    if os.path.isdir(main_dir):
        suffixes = Counter()
        entities = []
        for p in java_files(main_dir):
            name = os.path.splitext(os.path.basename(p))[0]
            for suf in ("Request", "Response", "Dto", "DTO", "Service", "Repository", "Controller",
                        "Manager", "Helper", "Util", "Utils", "Processor", "Mapper", "Exception"):
                if name.endswith(suf):
                    suffixes[suf] += 1
                    break
            text = read(p) or ""
            if re.search(r"^\s*@Entity\b", text, flags=re.M):
                entities.append(name)
        if suffixes:
            info.append("naming stats: " + ", ".join(f"*{k}={v}" for k, v in suffixes.most_common()))
        vague = sum(suffixes[s] for s in ("Manager", "Helper", "Util", "Utils", "Processor"))
        if vague:
            warns.append(f"{vague} classes use vague suffixes (Manager/Helper/Util/Processor) — consider an ArchUnit rule")
        if entities:
            info.append(f"entities ({len(entities)}): " + ", ".join(sorted(entities)[:40]))

    # AGENTS.md
    agents = read(os.path.join(project, "AGENTS.md"))
    if agents is None:
        fails.append("AGENTS.md missing (run install.sh, or /tdd-setup-repo to create the TDD section)")
    elif "## TDD workflow" not in agents:
        fails.append("AGENTS.md has no '## TDD workflow' section")
    else:
        todos = agents.count("<TODO")
        if todos:
            warns.append(f"AGENTS.md TDD section still has {todos} <TODO> line(s)")
        else:
            oks.append("AGENTS.md TDD section filled in")

    # concepts, standards, rules, folders
    concepts = read(os.path.join(project, "CONCEPTS.md"))
    if concepts is None:
        warns.append("CONCEPTS.md missing (shared vocabulary read by recall and the naming rule)")
    elif "The seller who lists items and receives" in concepts:
        warns.append("CONCEPTS.md is still the template — /tdd-setup-repo can seed it from your entities")
    else:
        oks.append("CONCEPTS.md present")
    if os.path.exists(os.path.join(project, "docs", "GLOSSARY.md")):
        warns.append("docs/GLOSSARY.md found — move its terms into CONCEPTS.md (the set now uses CONCEPTS.md)")
    if os.path.exists(os.path.join(project, "CODING_STANDARDS.md")):
        oks.append("CODING_STANDARDS.md present (p15 grades changed lines against it)")
    else:
        info.append("no CODING_STANDARDS.md — optional; captures can only write standards once it exists")
    if agents and "Learning capture:" not in agents:
        warns.append("AGENTS.md has no 'Learning capture:' line (offer | auto | end-of-ticket)")
    # learning store health
    store = os.path.join(project, "docs", "solutions")
    if os.path.isdir(store):
        files = []
        for dp, dn, fn in os.walk(store):
            files += [os.path.join(dp, f) for f in fn if f.endswith(".md") and f.lower() != "readme.md"]
        stale = sum(1 for f in files if re.search(r"^status:\s*stale", read(f) or "", flags=re.M))
        no_fm = sum(1 for f in files if not (read(f) or "").startswith("---"))
        msg = f"learning store: {len(files)} learnings, {stale} stale, {no_fm} without frontmatter"
        (warns if (stale or no_fm) else oks).append(msg + (" — run /tdd-refresh-learnings" if (stale or no_fm) else ""))
        if not files:
            info.append("learning store is empty — the first corrected belief on a ticket starts it")
    # subagents (the main chat delegates all code, test runs and reviews to these)
    agent_dirs = [os.path.join(project, ".cursor", "agents"), os.path.join(HOME, ".cursor", "agents"),
                  os.path.join(project, ".claude", "agents"), os.path.join(HOME, ".claude", "agents")]
    found_agents = {}
    for d in agent_dirs:
        for a in EXPECTED_AGENTS:
            f = os.path.join(d, a + ".md")
            if a not in found_agents and os.path.isfile(f):
                text = read(f) or ""
                if not re.search(rf"^name:\s*{a}\s*$", text, flags=re.M):
                    warns.append(f"subagent file {f} has no 'name: {a}' line")
                found_agents[a] = d
    missing_agents = [a for a in EXPECTED_AGENTS if a not in found_agents]
    if missing_agents:
        fails.append(f"subagent(s) missing: {', '.join(missing_agents)} — work would run in the main chat; run install.sh")
    else:
        oks.append("subagents tdd-implementer, tdd-verifier, tdd-analyst, tdd-curator installed")
    nested = os.path.join(project, ".cursor", "agents")
    if os.path.isdir(nested):
        for dirpath, _, files in os.walk(nested):
            if dirpath != nested and any(f.endswith(".md") for f in files):
                warns.append(f"markdown files in a subfolder of .cursor/agents ({dirpath}) are picked up as extra subagents by Cursor")
                break
    old_rule = os.path.join(project, ".cursor", "rules", "tdd-core.mdc")
    if os.path.exists(old_rule):
        warns.append(".cursor/rules/tdd-core.mdc is the old, larger rule — remove it (tdd-guardrails.mdc replaces it)")

    for rule in ("tdd-guardrails.mdc", "naming-conventions.mdc"):
        if os.path.exists(os.path.join(project, ".cursor", "rules", rule)):
            oks.append(f"rule {rule}")
        else:
            fails.append(f".cursor/rules/{rule} missing")
    for folder in ("docs/tdd", "docs/solutions"):
        if not os.path.isdir(os.path.join(project, folder)):
            warns.append(f"{folder}/ missing")

    # skills: ours, and conflicts
    all_found = {}
    for d in skill_dirs(project):
        for name, path in find_skills(d).items():
            all_found.setdefault(name, []).append(path)
    missing = [s for s in EXPECTED_SKILLS if s not in all_found]
    if missing:
        fails.append(f"{len(missing)} TDD skill(s) not installed: {', '.join(missing)}")
    else:
        oks.append(f"all {len(EXPECTED_SKILLS)} TDD skills installed")
    for name, owner in CONFLICTS.items():
        for path in all_found.get(name, []):
            warns.append(f"competing skill '{name}' ({owner}) at {path} — Cursor loads it too")
    ce = any(n.startswith("ce-") for n in all_found) or os.path.isdir(os.path.join(project, ".compound-engineering"))
    if ce:
        info.append("Compound Engineering detected — see compound-engineering.md for the guard line")
        if agents and not re.search(r"Compound Engineering:\**\s*enabled", agents):
            warns.append("CE is installed but AGENTS.md does not say 'Compound Engineering: enabled' with the guard line")

    # python for the checker
    oks.append(f"python {sys.version.split()[0]} (checker can run)")

    for m in oks:
        print(f"OK:    {m}")
    for m in info:
        print(f"INFO:  {m}")
    for m in warns:
        print(f"WARN:  {m}")
    for m in fails:
        print(f"FAIL:  {m}")
    if cmds:
        print("\nDetected commands for AGENTS.md:")
        for k, v in cmds.items():
            print(f"  {k:<17} {v}")
    print(f"\n{len(fails)} fail, {len(warns)} warn")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
