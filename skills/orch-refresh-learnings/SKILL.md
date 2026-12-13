---
name: orch-refresh-learnings
description: Audits docs/solutions against the current code so the store stays worth reading - keeps, updates, consolidates, replaces or deletes each learning, marks unconfirmable ones stale, prunes CODING_STANDARDS.md rules a check now covers, and tidies CONCEPTS.md. Use when you type /orch-refresh-learnings, after a large refactor, or about once a month.
---

# Orchestrator: Refresh the learnings

**Mode: Agent.** The audit runs in **orch-curator** (`mode: refresh`). This chat shows the report and asks before committing.

Start every reply with `━━ Orchestrator · Refresh · <scope> ━━`, then `This step:` and `You get:` lines. End with the Result footer (Done, Files, Checker, Next with mode and where it runs).

**Done when:** every learning in scope has one outcome with its evidence, the validator passes on every touched file, and the user decided about the commit.

## Why

A store only compounds while agents can trust it. Stale notes mislead, duplicates drift apart, and notes that only repeat what a test already enforces waste every reader's time.

## Steps

1. Scope: blank (whole store), a module, or a category. With more than about 30 learnings, go one category at a time.
2. Brief:

   ```text
   mode: refresh
   engine: ce | own
   repo: <absolute repo root>
   skillsDir: <absolute path of the ai-orchestrator skills folder>
   scope: <blank | module | category>
   ```

   With Compound Engineering enabled, `engine: ce` makes the curator run `ce-compound` with `mode:refresh mode:non-interactive` (that is what `/ce-compound-refresh` forwards to; the old name is deprecated). Otherwise it uses its own rules. You can also run `/ce-compound refresh` yourself; it works on the same store.

3. Post the curator's RESULT: outcome counts, standards removed or narrowed, one line per doc with its evidence.
4. Learnings recalled often but never applied (state.md `compound` blocks across every flow's work folders) are worth a closer look: wrong `applies_when`, or no longer useful.
5. Ask "Commit the refresh?". Deleted files stay in git history; nothing is archived in place.

## When to run

After a refactor that moved or renamed the modules learnings cite; when recall flags a learning that conflicts with the code; when the curator reported "consolidate with …" during a capture; otherwise about monthly. `/orch-setup-repo` shows how many learnings exist and how many are stale.
