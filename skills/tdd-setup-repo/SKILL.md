---
name: tdd-setup-repo
description: One-time setup and health check for the TDD skill set in a repository. Detects the build tool, test setup, quality gate and mutation tasks, fills AGENTS.md commands, checks the four subagents, seeds CONCEPTS.md and the naming rule from the code, sets the learning capture policy, checks the learning store, and finds competing TDD skills. Use when you type /tdd-setup-repo, on a new repo, or when TDD skills misbehave.
disable-model-invocation: true
---

# TDD: Set up the repo (and re-check it)

**Mode: Agent.** The health check only reads, but the fixes write files. If you have no file-editing tools you are in Ask or Plan mode: tell the user "Switch to Agent mode (Shift+Tab or Cmd+.) and run /tdd-setup-repo again", and stop.

Safe to run any time. Every change to a file the user owns is offered first and applied only if they approve.

**Done when:** the health report shows no FAIL, or every remaining FAIL has been shown to the user with its fix, and the summary lines below were printed.

## Header

```text
━━ TDD · Setup ━━
This step: checks this repo for the TDD workflow and fixes what you approve
You get:   working commands in AGENTS.md, subagents in place, CONCEPTS.md, naming rule, capture policy, learning-store health, conflict report
```

## Phase 1: Diagnose

Run the health check from this skill's folder (use the absolute path of the folder that holds this SKILL.md; the shell starts in the project, not here):

```bash
python3 "<this skill's folder>/scripts/tdd_doctor.py" .
```

Show the report as it is. If python3 is missing, do the same checks by reading files and say so.

## Phase 2: Fix (one offer at a time, each needs a yes)

Work through the report's FAIL and WARN lines in this order:

1. **Skills, subagents or rule missing or old.** The 18 skills, the 4 subagents (`.cursor/agents/tdd-implementer.md`, `tdd-verifier.md`, `tdd-analyst.md`, `tdd-curator.md`) and `.cursor/rules/tdd-guardrails.mdc` must all be present. Tell the user to run the set's `install.sh <project>`, then restart Cursor. Never delete anything.
2. **AGENTS.md commands.** Replace each `<TODO>` in the "TDD workflow" section with the command the doctor detected (compile, scoped tests, all tests, quality gate, mutation). Show the proposed lines before writing. If the doctor found no `qualityGate` task, write `./gradlew build check` and note it.
3. **TDD docs location.** Ask: commit the ticket artifacts (`docs/tdd`) or keep them local (`local-docs/tdd` + a `.gitignore` line)? Write the answer into AGENTS.md.
4. **Concepts.** If `CONCEPTS.md` is missing or still the template, offer to seed it with the core domain nouns from the entities the doctor found: one-sentence definitions, *Avoid:* lines for synonyms, no class names or paths. Ask the user for any meaning you cannot read from the code; never invent one.
4a. **Coding standards (optional).** If there is no `CODING_STANDARDS.md`, ask whether the team wants one (from the set's `CODING_STANDARDS.template.md`). Rules enter it only after a real review finding or fix; captures and refreshes maintain it. A repo without one is fine.
4b. **Learning capture policy.** Ask: `offer` (default: capture is offered at each lesson checkpoint), `auto` (captured without asking), or `end-of-ticket` (all at p16). Write it to the AGENTS.md `Learning capture:` line.
4c. **Learning store health.** Report the doctor's learning counts. Errors or stale learnings → suggest `/tdd-refresh-learnings`.
5. **Naming rule.** Use the doctor's naming statistics (for example "Request DTOs: 41 `*Request`, 3 `*Dto`") to propose edits to `.cursor/rules/naming-conventions.mdc` that match the codebase's majority style. Show the diff first.
6. **Competing skills.** For each conflicting skill the doctor found (Superpowers `test-driven-development`, `writing-plans`, `executing-plans`; Matt Pocock `tdd`, `implement`; Compound Engineering `ce-plan`, `ce-work`, `lfg`, `afg`), explain the conflict and the options: remove it from this project, move it out of auto-loading folders, or keep it and rely on the AGENTS.md guard line. Never delete or edit another tool's skills yourself.
7. **Compound Engineering.** If the CE plugin is installed, set the AGENTS.md line to `Compound Engineering: enabled` (the guardrails rule already bans ce-plan, ce-work, lfg and afg on TDD tickets) and suggest `/ce-setup` once. If it is not installed, mention it is optional: `/add-plugin compound-engineering`.
8. **Folders.** Create `docs/tdd/`, `docs/solutions/` if missing.

## Phase 3: Summary

```text
━━ Result ━━
Fixed:    <list>
Skipped:  <list with reason>
Still to do by you: <list, e.g. fill CONCEPTS.md meanings>
Run /tdd-setup-repo anytime to re-check.
Run /tdd-help to ask which skill fits or what comes next.
Start a story: /tdd-run-ticket PROJ-123  (Plan mode, then Agent)
```
