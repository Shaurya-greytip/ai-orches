---
name: setting-up-a-repo
description: Sets up a repository for the ai-orchestrator flows (TDD, refactor, spike, PR review, incident) and re-checks it any time. Writes the guardrails rule, the AGENTS.md section with detected build and test commands, CONCEPTS.md, the naming rule and work folders; checks the installed skills and four subagents, the learning store and competing skills. Use when you type /setting-up-a-repo, on a new repo, after updating the set, or when a flow misbehaves.
disable-model-invocation: true
---

# Orchestrator: Set up the repo (and re-check it)

**Mode: Agent.** The health check only reads, but the fixes write files. If you have no file-editing tools you are in Ask or Plan mode: tell the user "Switch to Agent mode (Shift+Tab or Cmd+.) and run /setting-up-a-repo again", and stop.

The skills and subagents are installed **once per machine** by the set's `install.sh` (into `~/.cursor`). This skill sets up **one repo**: everything it writes lives in the repo and is committed, so the whole team works the same way. Safe to run any time. Every change to a file the user owns is shown first and applied only after a yes.

**Done when:** the health report shows no FAIL, or every remaining FAIL has been shown with its fix, and the summary below was printed.

## Header

```text
━━ Orchestrator · Setup ━━
This step: checks this repo for the ai-orchestrator flows and fixes what you approve
You get:   the guardrails rule, AGENTS.md commands, CONCEPTS.md, naming rule, work folders, learning-store health, conflict report
```

## Which repo

With several folders open in the workspace, ask which repo to set up (list them). Work only in that repo's root: run every command with its absolute path, because Cursor may resolve paths from the first folder. Templates live in this skill's folder: `<this skill's folder>/templates/`.

## Phase 1: Diagnose

```bash
python3 "<this skill's folder>/scripts/orch_doctor.py" "<repo root>"
```

Show the report as it is. If python3 is missing, do the same checks by reading files and say so.

## Phase 2: Fix (one offer at a time, each needs a yes)

1. **Set not installed, old or duplicated.** Skills missing, an old `skills/tdd` folder or `tdd-*` subagents, or the set installed twice (machine and repo) → tell the user to run the set's `./install.sh` (it removes the old layout) and restart Cursor. Never delete installed skills yourself.
2. **Guardrails rule.** Write `templates/rules/orch-guardrails.mdc` to `.cursor/rules/orch-guardrails.mdc` when it is missing or differs (the set's version changed). Remove an old `tdd-guardrails.mdc` or `tdd-core.mdc` in the same step.
3. **AGENTS.md section.**
   - No `## AI orchestrator` section → append `templates/AGENTS.section.md` (create AGENTS.md if needed).
   - An old `## TDD workflow` section → replace it with the new section, carrying over every filled command, the docs location, capture policy and CE line. Show the before and after.
   - Old skill names in the section (from before 1.2.0, e.g. `tdd-run-ticket`, `review-pr`; the doctor lists them) → replace the **Flows** line with the template's. Leave the other lines as they are.
4. **Commands.** Replace each `<TODO>` with what the doctor detected (compile, scoped tests, all tests, quality gate, mutation, benchmark, default branch). Delete rows that do not apply. Fill the `Stack:` line from the doctor's "Detected stack line" (`java` with `Spring Boot: yes|no`, or `other`): it picks the stack pack the subagents read for language-specific examples (`_shared/stacks/<stack>/`). Show the lines before writing. Never invent a command the doctor did not find; ask instead.
5. **Work folders.** Ask: commit the flow artifacts (`docs/<flow>/`) or keep them local (`local-docs/<flow>/` plus a `.gitignore` line)? Incident and review notes can hold sensitive detail; local is a fair choice for those even when TDD docs are committed. Write the answer into the section.
6. **PR tool.** Only when the doctor says gh is found **and** origin is on GitHub, run `gh auth status`; signed in → `PR tool: gh`. Otherwise `none` (`/reviewing-pull-requests` then works from a branch or a pasted diff).
7. **Concepts.** Missing or still the template → offer to seed `CONCEPTS.md` from `templates/CONCEPTS.template.md` with the core domain nouns the doctor found (entities, or records and enums): one-sentence definitions, *Avoid:* lines for synonyms, no class names or paths. Ask for any meaning you cannot read from the code; never invent one.
8. **Coding standards (optional).** No `CODING_STANDARDS.md` → ask whether the team wants one (`templates/CODING_STANDARDS.template.md`). Rules enter it only after a real review finding or fix. A repo without one is fine.
9. **Learning capture policy.** Ask: `offer` (default), `auto`, or `end-of-ticket`. Write it to the `Learning capture:` line.
10. **Learning store health.** Report the doctor's counts. Errors or stale learnings → suggest `/refreshing-learnings`.
11. **Naming rule.** Missing → offer `templates/rules/naming-conventions.mdc` (it is the repo's from then on; never overwrite it later). Then use the doctor's naming statistics to propose edits that match the codebase's majority style, and set its `globs:` to the repo's language. Show the diff first.
12. **Competing skills.** For each one found (Superpowers `test-driven-development`, `writing-plans`, `executing-plans`; addyosmani agent-skills `test-driven-development`, `code-review-and-quality`, `debugging-and-error-recovery`, `incremental-implementation`, `planning-and-task-breakdown`, `code-simplification`; Matt Pocock or Cursor pstack `tdd`, Matt Pocock `implement`; Compound Engineering `ce-plan`, `ce-work`, `lfg`, `afg`), explain the conflict and the options: remove it, move it out of auto-loading folders, or keep it and rely on the guardrails rule. Never delete or edit another tool's skills.
13. **Compound Engineering.** Installed → set `Compound Engineering: enabled` (the rule already bans ce-plan, ce-work, lfg and afg inside a flow) and suggest `/ce-setup` once. Not installed → mention it is optional: `/add-plugin compound-engineering`.
14. **Folders.** Create `docs/solutions/`. Flow folders are created by each flow when it starts.

**Several repos in one workspace.** Every flow's state.md names its `repo:` and every subagent brief carries that repo's absolute root, so commands always run in the right place. If two open repos have different commands, say so: each keeps its own AGENTS.md section.

## Phase 3: Summary

```text
━━ Result ━━
Fixed:    <list>
Skipped:  <list with reason>
Still to do by you: <list, e.g. fill CONCEPTS.md meanings, commit the new files>
Commit:   .cursor/rules, AGENTS.md, CONCEPTS.md, CODING_STANDARDS.md, docs/solutions/
Next:     /using-ai-orchestrator to pick a flow · /test-driven-ticket PROJ-123 · /safe-refactoring <target> · /time-boxed-spike <question> · /reviewing-pull-requests <number> · /incident-response <INC-id>
```
