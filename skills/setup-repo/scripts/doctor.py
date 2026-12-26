#!/usr/bin/env python3
"""What does this repo have, and is DevFlow set up here? Read-only.

  doctor.py <repo> [--json]

Finds the build commands, the quality tools and whether they write XML reports, the database, messaging and
API document, the services folder next to it, leftovers of older versions and skills that compete.
"""
import argparse
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SET = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(SET, "prove", "scripts"))
sys.path.insert(0, os.path.join(SET, "_shared", "scripts"))
from devflow_common import find, git, read  # noqa: E402
from quality_check import TOOLS, build_text  # noqa: E402

AGENTS = ["devflow-planner", "devflow-builder", "devflow-checker", "devflow-reviewer"]
RIVALS = ["test-driven-development", "tdd", "writing-plans", "executing-plans", "incremental-implementation", "ce-plan", "ce-work", "lfg"]
STACK = {"Database migrations": r"flyway|liquibase", "Testcontainers": r"testcontainers", "ArchUnit": r"archunit", "Mutation testing": r"pitest",
         "API document (springdoc)": r"springdoc", "Kafka": r"spring-kafka|kafka-clients", "RabbitMQ": r"spring-boot-starter-amqp|spring-rabbit",
         "Security": r"spring-boot-starter-security|spring-boot-starter-oauth2", "Feign": r"openfeign", "WebFlux": r"starter-webflux"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    repo = os.path.realpath(a.repo)
    if not os.path.isdir(repo):
        sys.exit(f"not a folder: {a.repo}")
    here = lambda *p: os.path.exists(os.path.join(repo, *p))
    cfg = build_text(repo)
    gradle, maven = here("build.gradle") or here("build.gradle.kts") or here("settings.gradle") or here("settings.gradle.kts"), here("pom.xml")
    r = {"build": "Gradle" if gradle else "Maven" if maven else "none found", "commands": {}, "tools": {}, "has": [], "todo": [], "info": []}
    on = {t for t, (p, _) in TOOLS.items() if re.search(p, cfg, re.I)}

    def wrapper(name, plain):
        d = repo
        for up in ("./", "../", "../../"):
            if os.path.exists(os.path.join(d, name)):
                return up + name
            d = os.path.dirname(d)
        return plain
    if gradle:
        g = wrapper("gradlew", "gradle")
        parts = [t for tool, t in (("JaCoCo", "jacocoTestReport"), ("Checkstyle", "checkstyleMain checkstyleTest"), ("PMD", "pmdMain"), ("SpotBugs", "spotbugsMain")) if tool in on]
        fast = [t for tool, t in (("Checkstyle", "checkstyleMain"), ("PMD", "pmdMain")) if tool in on]
        r["commands"] = {"Compile": f"{g} compileJava compileTestJava", "Some tests": f"{g} test --tests '<TestClass>'", "All tests": f"{g} test --continue",
                         "Fast checks": f"{g} {' '.join(fast)}" if fast else "", "All checks": f"{g} test {' '.join(parts)} --continue".replace("  ", " "),
                         "Team's gate": f"{g} " + ("qualityGate" if re.search(r"\bqualityGate\b", cfg) else "check"), "Run it": f"{g} bootRun" if re.search(r"org\.springframework\.boot", cfg) else ""}
    elif maven:
        m = wrapper("mvnw", "mvn")
        parts = [t for tool, t in (("JaCoCo", "jacoco:report"), ("Checkstyle", "checkstyle:checkstyle"), ("PMD", "pmd:pmd"), ("SpotBugs", "spotbugs:spotbugs")) if tool in on]
        fast = [t for tool, t in (("Checkstyle", "checkstyle:checkstyle"), ("PMD", "pmd:pmd")) if tool in on]
        r["commands"] = {"Compile": f"{m} -q test-compile", "Some tests": f"{m} test -Dtest='<TestClass>'", "All tests": f"{m} test --fail-at-end",
                         "Fast checks": f"{m} {' '.join(fast)}" if fast else "", "All checks": f"{m} verify {' '.join(parts)} --fail-at-end".replace("  ", " "),
                         "Team's gate": f"{m} verify", "Run it": f"{m} spring-boot:run" if "spring-boot-maven-plugin" in cfg else ""}
    else:
        r["todo"].append("No Gradle or Maven build here. DevFlow is made for Java services; fill in the commands by hand.")
    for tool, (_, globs) in TOOLS.items():
        reports = find(repo, *globs)
        r["tools"][tool] = "not configured" if tool not in on else "configured, XML report found" if reports else "configured, no XML report yet: run it once and check again"
    sonar = re.search(r"org\.sonarqube|sonar-maven|sonar\.", cfg) or here("sonar-project.properties")
    host = re.search(r"sonar\.host\.url[\"'>\s,=]+\s*[\"']?([^\s\"'<]+)", cfg + read(os.path.join(repo, "sonar-project.properties")) + read(os.path.join(repo, "gradle.properties")))
    r["tools"]["Sonar"] = f"configured, server: {host.group(1) if host else 'not set in the repo'}. Optional, off unless you turn it on" if sonar else "not configured (optional)"
    r["has"] = [k for k, p in STACK.items() if re.search(p, cfg, re.I)]
    boot = re.search(r"org\.springframework\.boot['\"]?\)?\s*version\s*\(?['\"]([\d.]+)|spring-boot-starter-parent</artifactId>\s*<version>([\d.]+)", cfg)
    r["spring_boot"] = (boot.group(1) or boot.group(2)) if boot else "yes" if "org.springframework.boot" in cfg else "no"
    parent = os.path.dirname(repo)
    try:
        near = [d for d in sorted(os.listdir(parent)) if d != os.path.basename(repo) and not d.startswith(".") and any(os.path.exists(os.path.join(parent, d, b)) for b in ("build.gradle", "build.gradle.kts", "pom.xml"))]
    except OSError:
        near = []
    r["services_folder"] = f"{parent} ({len(near) + 1} projects)" if near else "not found next to this repo: ask"
    head = git(repo, "symbolic-ref", "--short", "refs/remotes/origin/HEAD").strip().replace("origin/", "")
    r["default_branch"] = head or next((b for b in ("main", "master", "develop") if git(repo, "rev-parse", "--verify", "-q", b)), "unknown")

    md = read(os.path.join(repo, "AGENTS.md"))
    if "## DevFlow" not in md:
        r["todo"].append("AGENTS.md has no '## DevFlow' section")
    elif "<TODO" in md.split("## DevFlow")[1].split("\n## ")[0]:
        r["todo"].append("The '## DevFlow' section still has <TODO> lines")
    if re.search(r"^## (AI orchestrator|TDD workflow)", md, re.M):
        r["todo"].append("AGENTS.md still has the section of the old version: replace it with '## DevFlow', keep the commands")
    rule = os.path.join(repo, ".cursor", "rules", "devflow.mdc")
    if read(rule) != read(os.path.join(SET, "setup-repo", "templates", "rules", "devflow.mdc")):
        r["todo"].append("The rule .cursor/rules/devflow.mdc is " + ("different from this version" if os.path.exists(rule) else "missing"))
    for old in ("orch-guardrails.mdc", "tdd-guardrails.mdc", "tdd-core.mdc"):
        if here(".cursor", "rules", old):
            r["todo"].append(f"Old rule .cursor/rules/{old}: remove it, it gives other instructions")
    open_old = [p for d in ("docs", "local-docs") for p in glob.glob(os.path.join(repo, d, "*", "*", "state.md")) if not re.search(r"^stage: *done", read(p), re.M)]
    if open_old:
        r["info"].append(f"{len(open_old)} unfinished ticket(s) from version 1: " + ", ".join(os.path.basename(os.path.dirname(p)) for p in open_old[:5]) + ". Finish them with version 1.7.0, or start again with /story")

    home = os.environ.get("CURSOR_HOME") or os.path.expanduser("~/.cursor")
    places = [os.path.join(home, "agents"), os.path.join(home, "plugins", "local", "devflow", "agents")]
    missing = [x for x in AGENTS if not any(os.path.exists(os.path.join(p, x + ".md")) for p in places)]
    if missing:
        r["todo"].append("Helpers not installed: " + ", ".join(missing) + ". Run install.sh and restart Cursor")
    if any(glob.glob(os.path.join(home, *p)) for p in (("agents", "orch-*.md"), ("skills", "ai-orchestrator"), ("plugins", "local", "ai-orchestrator"))):
        r["todo"].append("Version 1 is still installed next to this one: run install.sh, it removes it")
    rivals = sorted({n for base in (os.path.join(home, "skills"), os.path.join(repo, ".cursor", "skills"), os.path.expanduser("~/.claude/skills")) for n in RIVALS
                     if glob.glob(os.path.join(base, n)) or glob.glob(os.path.join(base, "*", n))})
    if rivals:
        r["info"].append("Other skills that may answer the same requests: " + ", ".join(rivals))
    r["info"].append("Models: " + ("chosen" if os.path.exists(os.path.join(home, "devflow-models.md")) else "not chosen yet, /story asks once"))
    if a.json:
        print(json.dumps(r, indent=1))
        return
    print(f"{os.path.basename(repo)}: {r['build']}, Spring Boot {r['spring_boot']}, default branch {r['default_branch']}\nServices folder: {r['services_folder']}\n")
    print("| Purpose | Command |\n| --- | --- |")
    for k, v in r["commands"].items():
        if v:
            print(f"| {k} | `{v}` |")
    print("\n| Tool | Here |\n| --- | --- |")
    for k, v in r["tools"].items():
        print(f"| {k} | {v} |")
    print("\nAlso uses: " + (", ".join(r["has"]) or "nothing special found"))
    print(f"\nTo do ({len(r['todo'])}):" if r["todo"] else "\nSet up. Nothing to do.")
    print("\n".join("- " + x for x in r["todo"]))
    print("\n".join("Note: " + x for x in r["info"]))


if __name__ == "__main__":
    main()
