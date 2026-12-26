#!/usr/bin/env python3
"""Read-only health check for the ai-orchestrator skill set in a project.

Usage:
    python3 orch_doctor.py [project-dir]

Prints OK / WARN / FAIL lines plus detected commands, naming statistics and
entity names. Never modifies files. Exit 1 if any FAIL, else 0.
"""
import os
import re
import sys
from collections import Counter

# The set this script belongs to: <set>/setup-repo/scripts/orch_doctor.py
SET_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TEMPLATES = os.path.join(SET_DIR, "setup-repo", "templates")
STACKS = os.path.join(SET_DIR, "_shared", "stacks")
EXPECTED_AGENTS = ["orch-implementer", "orch-verifier", "orch-analyst", "orch-curator"]
OLD_AGENTS = ["tdd-implementer", "tdd-verifier", "tdd-analyst", "tdd-curator"]
# Retired skill names (see CHANGELOG 1.2.0, 1.5.0 and 1.6.0). review-pr and orch-help came back in 1.6.0, so they are not here.
OLD_SKILL_NAMES = ["tdd-run-ticket", "tdd-fix-bug", "refactor-code", "spike-explore", "incident-respond", "tdd-define-contract", "tdd-scan-codebase", "tdd-design-test-cases", "tdd-write-test-suite", "tdd-plan-slices", "tdd-implement-slice", "tdd-review-changes", "tdd-handle-change", "tdd-document-api", "tdd-verify-and-close", "orch-setup-repo", "orch-handoff-session", "orch-recall-learnings", "orch-capture-learning", "orch-refresh-learnings",
                   "test-driven-ticket", "fixing-bugs-test-first", "safe-refactoring", "time-boxed-spike",
                   "reviewing-pull-requests", "incident-response", "setting-up-a-repo", "using-ai-orchestrator",
                   "handing-off-a-session", "handling-requirement-changes", "recalling-learnings",
                   "capturing-learnings", "refreshing-learnings", "designing-test-cases", "planning-slices",
                   "writing-failing-tests", "implementing-a-slice", "documenting-the-api", "reviewing-ticket-changes",
                   "verifying-and-closing", "defining-the-contract", "scanning-the-codebase"]


def set_skills():
    """Skill names shipped with this set (every sibling folder holding a SKILL.md)."""
    names = []
    for d in sorted(os.listdir(SET_DIR)):
        f = os.path.join(SET_DIR, d, "SKILL.md")
        if os.path.isfile(f):
            m = re.search(r"^name:\s*(\S+)", open(f, encoding="utf-8").read(), flags=re.M)
            names.append(m.group(1) if m else d)
    return names
CONFLICTS = {
    "test-driven-development": "Superpowers or addyosmani agent-skills",
    "writing-plans": "Superpowers",
    "executing-plans": "Superpowers",
    "subagent-driven-development": "Superpowers",
    "brainstorming": "Superpowers",
    "code-review-and-quality": "addyosmani agent-skills",
    "debugging-and-error-recovery": "addyosmani agent-skills",
    "incremental-implementation": "addyosmani agent-skills",
    "planning-and-task-breakdown": "addyosmani agent-skills",
    "code-simplification": "addyosmani agent-skills",
    "tdd": "Matt Pocock or Cursor pstack",
    "implement": "Matt Pocock",
    "implement-spec": "Matt Pocock",
    "to-tickets": "Matt Pocock",
    "ce-plan": "Compound Engineering",
    "ce-work": "Compound Engineering",
    "lfg": "Compound Engineering",
    "afg": "Compound Engineering",
}
HOME = os.path.expanduser("~")
CURSOR_HOME = os.environ.get("CURSOR_HOME") or os.path.join(HOME, ".cursor")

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
    dirs += [os.path.join(CURSOR_HOME, "skills")] + [os.path.join(HOME, r) for r in rels if r != ".cursor/skills"]
    return [d for d in dirs if os.path.isdir(d)]


def plugin_roots():
    """Installed Cursor plugins: every folder in plugins/local, and the newest copy of each plugin in plugins/cache."""
    base, newest = os.path.join(CURSOR_HOME, "plugins"), {}
    for where in ("local", "cache"):
        top = os.path.join(base, where)
        for dirpath, dirnames, _ in os.walk(top):
            if dirpath[len(top):].count(os.sep) > 4:
                dirnames[:] = []
            manifest = read(os.path.join(dirpath, ".cursor-plugin", "plugin.json")) or read(os.path.join(dirpath, "plugin.json"))
            if manifest is None:
                continue
            dirnames[:] = []  # a plugin holds no other plugins
            m = re.search(r'"name"\s*:\s*"([^"]+)"', manifest)
            key, age = (where, m.group(1) if m else dirpath), os.path.getmtime(dirpath)
            if key not in newest or age > newest[key][0]:
                newest[key] = (age, dirpath)
    return [path for _, path in newest.values()]


def find_skills(root, max_depth=4):
    """{skill name: [folders]} under root; a name can appear more than once."""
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
            found.setdefault(name, []).append(dirpath)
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
    version = (read(os.path.join(SET_DIR, "VERSION")) or read(os.path.join(os.path.dirname(SET_DIR), "VERSION")) or "dev").strip()
    print(f"ai-orchestrator doctor {version} — {project}\n")

    # git
    if os.path.exists(os.path.join(project, ".git")):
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
        if re.search(r"jmh", build_text, flags=re.I):
            cmds["Benchmark"] = f"{g} jmh"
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
        pkg = read(os.path.join(project, "package.json")) or ""
        runner = "npx vitest run" if "vitest" in pkg else ("npx jest" if "jest" in pkg else "npm test --")
        cmds.update({"Compile": "npx tsc --noEmit" if os.path.exists(os.path.join(project, "tsconfig.json")) else "npm run build",
                     "Scoped tests": f"{runner} <path/to/file.test>", "All tests": "npm test",
                     "Quality gate": "npm run lint && npm test"})
    elif any(os.path.exists(os.path.join(project, f)) for f in ("pyproject.toml", "setup.py", "requirements.txt")):
        oks.append("Python project")
        py = (read(os.path.join(project, "pyproject.toml")) or "") + (read(os.path.join(project, "requirements.txt")) or "")
        cmds.update({"Compile": "python -m compileall -q .", "Scoped tests": "pytest <tests/test_file.py>::<test_name>",
                     "All tests": "pytest -q",
                     "Quality gate": ("ruff check . && " if "ruff" in py else "") + ("mypy . && " if "mypy" in py else "") + "pytest -q"})
        if "mutmut" in py:
            cmds["Mutation testing"] = "mutmut run"
    elif os.path.exists(os.path.join(project, "go.mod")):
        oks.append("Go module")
        cmds.update({"Compile": "go build ./... && go vet ./...", "Scoped tests": "go test ./<pkg> -run '<TestName>'",
                     "All tests": "go test ./...", "Quality gate": "go vet ./... && go test -race ./...",
                     "Benchmark": "go test -bench=. -run=^$ ./<pkg>"})
    else:
        fails.append("no build file found (build.gradle, pom.xml, package.json, pyproject.toml or go.mod) — fill AGENTS.md commands by hand")

    # stack: picks the stack pack the subagents read (skills/_shared/stacks/<stack>/)
    build_files = gradle_files + (["pom.xml"] if os.path.exists(os.path.join(project, "pom.xml")) else [])
    for d in sorted(os.listdir(project)):            # modules one level down
        for f in ("build.gradle", "build.gradle.kts", "pom.xml"):
            if os.path.isfile(os.path.join(project, d, f)):
                build_files.append(os.path.join(d, f))
    all_build = "".join(read(os.path.join(project, f)) or "" for f in build_files)
    stack = "java" if build_files else "other"
    spring = "yes" if re.search(r"org\.springframework\.boot|spring-boot", all_build) else "no"
    if stack == "java":
        pack = os.path.join(STACKS, stack)
        if os.path.isdir(pack):
            oks.append(f"stack: java, Spring Boot: {spring} (stack pack _shared/stacks/java)")
        else:
            fails.append("stack pack _shared/stacks/java missing from the installed set — run the set's ./install.sh again")
    else:
        info.append("stack: other — no stack pack; subagents follow the repo's own tests and build files")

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
    elif gradle_files or os.path.exists(os.path.join(project, "pom.xml")):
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
        else:
            types = sorted({m.group(2) for p in java_files(main_dir)
                            for m in re.finditer(r"^\s*public\s+(record|enum)\s+(\w+)", read(p) or "", flags=re.M)})
            if types:
                info.append(f"domain types (records, enums) for CONCEPTS.md ({len(types)}): " + ", ".join(types[:40]))

    # AGENTS.md
    agents = read(os.path.join(project, "AGENTS.md"))
    if agents is None:
        fails.append("AGENTS.md missing — /setup-repo creates it with the '## AI orchestrator' section")
    elif "## AI orchestrator" not in agents:
        if "## TDD workflow" in agents:
            fails.append("AGENTS.md still has the old '## TDD workflow' section — /setup-repo migrates it to '## AI orchestrator' and keeps your commands")
        else:
            fails.append("AGENTS.md has no '## AI orchestrator' section — /setup-repo adds it")
    else:
        section = agents.split("## AI orchestrator", 1)[1].split("\n## ", 1)[0]
        section = re.sub(r"<!--.*?-->", "", section, flags=re.S)  # the template's own comment mentions <TODO>
        todos = section.count("<TODO")
        if todos:
            warns.append(f"AGENTS.md '## AI orchestrator' section still has {todos} <TODO> line(s)")
        else:
            oks.append("AGENTS.md '## AI orchestrator' section filled in")
        old = sorted({n for n in OLD_SKILL_NAMES if re.search(r"(?<![\w-])/?" + re.escape(n) + r"(?![\w-])", section)})
        if old:
            warns.append(f"AGENTS.md '## AI orchestrator' section uses old skill names ({', '.join(old)}) — /setup-repo rewrites the Flows line")
        m = re.search(r"^- Stack:\s*([a-z][\w-]*)(?:.*?Spring Boot:\s*(yes|no))?", section, flags=re.M)
        if not m:
            warns.append(f"AGENTS.md '## AI orchestrator' section has no 'Stack:' line — /setup-repo adds '- Stack: {stack} · Spring Boot: {spring}'")
        elif m.group(1) != "other" and not os.path.isdir(os.path.join(STACKS, m.group(1))):
            fails.append(f"AGENTS.md says 'Stack: {m.group(1)}' but the set has no such stack pack (have: {', '.join(sorted(d for d in os.listdir(STACKS) if os.path.isdir(os.path.join(STACKS, d))))}, or other)")
        elif m.group(1) != stack or (stack == "java" and m.group(2) and m.group(2) != spring):
            warns.append(f"AGENTS.md says 'Stack: {m.group(1)}{' · Spring Boot: ' + m.group(2) if m.group(2) else ''}' but the doctor detected 'Stack: {stack} · Spring Boot: {spring}'")
        expect = {"Gradle": r"gradle", "Maven": r"mvn", "Node": r"npm|npx|yarn|pnpm", "Python": r"pytest|python", "Go module": r"\bgo "}
        tool = next((k for k in expect if any(m.startswith(k) for m in oks)), None)
        rows = re.findall(r"^\|\s*(Compile|Scoped tests|All tests|Quality gate)\s*\|\s*(.*?)\s*\|\s*$", section, flags=re.M)
        wrong = [name for name, cmd in rows if "<TODO" not in cmd and tool and not re.search(expect[tool], cmd)]
        if wrong:
            warns.append(f"AGENTS.md commands ({', '.join(wrong)}) do not look like {tool} commands — /setup-repo re-detects them")

    # concepts, standards, rules, folders
    concepts = read(os.path.join(project, "CONCEPTS.md"))
    if concepts is None:
        warns.append("CONCEPTS.md missing (shared vocabulary read by recall and the naming rule)")
    elif "The seller who lists items and receives" in concepts:
        warns.append("CONCEPTS.md is still the template — /setup-repo can seed it from your entities")
    else:
        oks.append("CONCEPTS.md present")
    if os.path.exists(os.path.join(project, "docs", "GLOSSARY.md")):
        warns.append("docs/GLOSSARY.md found — move its terms into CONCEPTS.md (the set now uses CONCEPTS.md)")
    if os.path.exists(os.path.join(project, "CODING_STANDARDS.md")):
        oks.append("CODING_STANDARDS.md present (reviews grade changed lines against it)")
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
        (warns if (stale or no_fm) else oks).append(msg + (" — run /refresh-lessons" if (stale or no_fm) else ""))
        if not files:
            info.append("learning store is empty — the first corrected belief on a ticket starts it")
    # subagents (the main chat delegates all code, test runs and reviews to these)
    agent_dirs = [os.path.join(project, ".cursor", "agents"), os.path.join(CURSOR_HOME, "agents"),
                  os.path.join(project, ".claude", "agents"), os.path.join(HOME, ".claude", "agents")]
    agent_dirs += [os.path.join(p, "agents") for p in plugin_roots()]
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
        oks.append("subagents orch-implementer, orch-verifier, orch-analyst, orch-curator installed")
    for d in agent_dirs:
        for a in OLD_AGENTS:
            f = os.path.join(d, a + ".md")
            if os.path.isfile(f):
                warns.append(f"old subagent {f} — replaced by orch-*; re-run install.sh (it removes the old ones) or delete it")
    for a, d in found_agents.items():
        if d.startswith(project) and os.path.isfile(os.path.join(CURSOR_HOME, "agents", a + ".md")):
            warns.append(f"{a} is installed both in this repo and in ~/.cursor/agents — keep one (the install is per machine)")
    nested = os.path.join(project, ".cursor", "agents")
    if os.path.isdir(nested):
        for dirpath, _, files in os.walk(nested):
            if dirpath != nested and any(f.endswith(".md") for f in files):
                warns.append(f"markdown files in a subfolder of .cursor/agents ({dirpath}) are picked up as extra subagents by Cursor")
                break
    for old in ("tdd-core.mdc", "tdd-guardrails.mdc"):
        if os.path.exists(os.path.join(project, ".cursor", "rules", old)):
            warns.append(f".cursor/rules/{old} is the old rule — remove it (orch-guardrails.mdc replaces it)")

    rule_path = os.path.join(project, ".cursor", "rules", "orch-guardrails.mdc")
    rule = read(rule_path)
    if rule is None:
        fails.append(".cursor/rules/orch-guardrails.mdc missing — /setup-repo writes it")
    elif rule.strip() != (read(os.path.join(TEMPLATES, "rules", "orch-guardrails.mdc")) or "").strip():
        warns.append("orch-guardrails.mdc differs from this set's version — /setup-repo updates it")
    else:
        oks.append("rule orch-guardrails.mdc (current)")
    if os.path.exists(os.path.join(project, ".cursor", "rules", "naming-conventions.mdc")):
        oks.append("rule naming-conventions.mdc")
    else:
        warns.append(".cursor/rules/naming-conventions.mdc missing — /setup-repo offers one")
    if not os.path.isdir(os.path.join(project, "docs", "solutions")):
        warns.append("docs/solutions/ missing (the learning store)")
    flows = [f for f in ("tdd", "refactor", "spike", "review", "incident")
             if os.path.isdir(os.path.join(project, "docs", f)) or os.path.isdir(os.path.join(project, "local-docs", f))]
    info.append("work folders in use: " + (", ".join(flows) if flows else "none yet (each flow creates docs/<flow>/<ID>/ when it starts)"))

    # tools the flows use
    gh = any(os.access(os.path.join(p, "gh"), os.X_OK) for p in os.environ.get("PATH", "").split(os.pathsep))
    gitcfg = read(os.path.join(project, ".git", "config")) or ""
    origin = re.search(r'\[remote "origin"\][^\[]*?url\s*=\s*(\S+)', gitcfg, flags=re.S)
    origin_url = origin.group(1) if origin else ""
    if gh and "github.com" in origin_url:
        info.append("gh CLI found and origin is on GitHub — PR tool: gh (check `gh auth status`)")
    elif gh:
        info.append(f"gh CLI found but origin is not GitHub ({origin_url or 'no origin'}) — PR tool: none; /review-pr works from a branch")
    else:
        info.append("gh CLI not found — PR tool: none; /review-pr works from a branch or a pasted diff")
    head = read(os.path.join(project, ".git", "refs", "remotes", "origin", "HEAD"))
    if head and "refs/remotes/origin/" in head:
        cmds["Default branch"] = head.strip().rsplit("/", 1)[-1]

    # skills: ours, and conflicts
    all_found = {}
    plugin_skills = [d for d in (os.path.join(p, "skills") for p in plugin_roots()) if os.path.isdir(d)]
    for d in skill_dirs(project) + plugin_skills:
        for name, paths in find_skills(d).items():
            all_found.setdefault(name, []).extend(paths)
    expected = set_skills()
    missing = [s for s in expected if s not in all_found]
    if missing:
        fails.append(f"{len(missing)} skill(s) not where Cursor looks: {', '.join(missing)} — run install.sh, restart Cursor")
    else:
        as_plugin = all(any(p.startswith(d + os.sep) for d in plugin_skills) for s in expected for p in all_found[s])
        oks.append(f"all {len(expected)} ai-orchestrator skills installed" + (" (as a Cursor plugin)" if as_plugin else ""))
    twice = [n for n in expected if len(all_found.get(n, [])) > 1]
    if len(twice) > 3:  # the whole set, not one stray copy
        homes = sorted({os.path.dirname(p) for n in twice for p in all_found[n]})
        warns.append(f"the set is installed {len(homes)} times ({', '.join(homes)}) — every command shows twice; keep one: "
                     "./install.sh or ./install.sh --plugin removes the other, a marketplace copy goes in Cursor under Customize")
    else:
        for name in twice:
            warns.append(f"skill '{name}' installed {len(all_found[name])} times ({', '.join(all_found[name])}) — another tool uses the same name, or a stray copy: keep one")
    for d in skill_dirs(project):
        if os.path.isfile(os.path.join(d, "tdd", "tdd-run-ticket", "SKILL.md")):
            warns.append(f"old set at {os.path.join(d, 'tdd')} — re-run install.sh (it removes it) or delete it")
    for name, owner in CONFLICTS.items():
        for path in all_found.get(name, []):
            warns.append(f"competing skill '{name}' ({owner}) at {path} — Cursor loads it too")
    ce = any(n.startswith("ce-") for n in all_found) or os.path.isdir(os.path.join(project, ".compound-engineering"))
    if ce:
        on = bool(agents and re.search(r"Compound Engineering:\**\s*enabled", agents))
        info.append(f"Compound Engineering plugin found; the flows {'use it as an add-on (AGENTS.md: enabled)' if on else 'ignore it (AGENTS.md does not enable it), which is fine'}")

    # python for the checkers
    oks.append(f"python {sys.version.split()[0]} (checkers can run)")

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
    print(f"\nDetected stack line for AGENTS.md:\n  - Stack: {stack} · Spring Boot: {spring if stack == 'java' else 'no'}")
    print(f"\n{len(fails)} fail, {len(warns)} warn")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
