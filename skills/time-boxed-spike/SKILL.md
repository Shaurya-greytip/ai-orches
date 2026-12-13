---
name: time-boxed-spike
description: Answers a technical question with a time-boxed spike - agrees the question, the decision it feeds and the time box, checks prior art and past learnings, runs small throwaway experiments in a separate worktree, then writes findings with evidence and a recommendation. Spike code is never merged. Use when you type /time-boxed-spike, or ask to spike, prototype, try out, evaluate a library or approach, or find out whether something is feasible before committing to a design.
---

# Spike: learn fast, keep the answer, throw away the code

This chat is the orchestrator: it follows [../_shared/references/flow-engine.md](../_shared/references/flow-engine.md) (queue, gates, reply format, resume, commits) and delegates per [../_shared/references/subagents.md](../_shared/references/subagents.md). Subagent instructions per todo: [references/roles.md](references/roles.md). Artifact formats: [references/artifacts.md](references/artifacts.md).

**Mode: Agent** for every step.

## The idea

A spike buys knowledge, not code. It starts from a question whose answer changes a decision, spends a fixed budget on the cheapest experiments that could answer it, and ends with written findings someone can act on. The code is a by-product: it lives on a `spike/<ID>` branch in its own worktree, is never merged, and is deleted or archived at the end. If the answer is "build it", the real version starts as a TDD story seeded from the findings.

**Use another flow when:** the answer is already known and only needs building (`/test-driven-ticket`), or the question is about why existing code misbehaves (`/fixing-bugs-test-first`, or `/incident-response` in production).

## Start (`/time-boxed-spike <question>`)

Already started (`docs/spike/<ID>/state.md` exists, or the user says `next` or `status`)? Resume per the flow engine instead. Otherwise:

1. Agree an `<ID>` (ticket or slug like `SP-cache-choice`) and a `prefix` (e.g. `cache`).
2. Create the work folder `docs/spike/<ID>/` (or `local-docs/spike/<ID>/` when AGENTS.md keeps spike local) and `state.md` from [../_shared/references/state-template.md](../_shared/references/state-template.md): `flow: spike`, `repo:` the absolute git root, the Queue below, and:

   ```yaml
   flowData:
     question: <one line>
     timeboxExperiments: 3     # agreed at s01
     timeboxUntil: none        # or a date
     worktree: none            # path, set at s03
     branch: none              # spike/<ID>, set at s03
     merged: never             # stays never
     disposed: no              # deleted | archived:<tag>, set at s99
   ```

3. Fixed Queue. Experiments are added at s03:

   | # | Todo | Gate | Runs in | Status |
   | --- | --- | --- | --- | --- |
   | 1 | s01-question | ★ | this chat | pending |
   | 2 | s02-prior-art | | orch-analyst + orch-curator | pending |
   | 3 | s03-experiments | ★ | this chat | pending |
   | 4 | s90-findings | ★ | this chat | pending |
   | 5 | s95-learnings | | orch-curator | pending |
   | 6 | s99-dispose | | this chat | pending |

   Stages (set `stage:` to the stage of `nextTodo`): s01 `question` · s02 `prior-art` · s03 `design` · experiments `experimenting` · s90 `findings` · s95, s99 `learnings` · all finished `done`.

4. Run s01.

## Todos

**s01-question ★ (this chat).** Ask, then write `01-question.md`: the question in one sentence, the decision it feeds and who makes it, what is already known, the options to compare (including "do nothing"), the criteria and how each will be measured, the time box (a number of experiments, a date, or both), and the exit criteria: what answer would be good enough to stop early. A question that cannot change a decision is not worth a spike: say so. Stop for "approved".

**s02-prior-art (orch-analyst + orch-curator recall, in parallel; this chat for outside sources).** The analyst scans the codebase for related code, earlier attempts and constraints; the curator recalls learnings for the question's modules and options. Outside documentation, library docs or known benchmarks: this chat reads at most a handful of sources and cites them with links. Write `02-prior-art.md`. If prior art already answers the question, offer to skip to s90. Stop.

**s03-experiments ★ (this chat).** Write `03-experiments.md`: for each experiment, the hypothesis, the smallest thing to build, what it measures and how, the pass/fail line, and the runner (orch-implementer builds and measures; a heavy benchmark gets its own `<prefix>-NN-measure` row run by orch-verifier). Order them so the one most likely to kill an option runs first. Stay inside the time box. Add one Queue row per experiment between s03 and s90. After "approved", create the worktree from `repo`:

```bash
git worktree add -b spike/<ID> "<repo>/../<repo name>-spike-<ID>" <default branch>
```

Record `worktree` and `branch` in flowData. Every experiment brief carries `worktree:`.

**Experiments `<prefix>-NN-<slug>` (orch-implementer, or orch-verifier for a measure row; one per turn).** The subagent builds or measures in the worktree only and writes `experiments/<todo id>.md`. Post the RESULT. After each one, check the exit criteria: answered → offer to skip the remaining experiments (`skipped: answered by <id>`). Time box reached → stop experimenting and go to s90 with what is known. A surprise (the measurement contradicts what everyone assumed) is a lesson: capture per policy.

**s90-findings ★ (this chat).** Write `04-findings.md` from the experiment notes: the answer with a confidence level, evidence per option against the criteria, the recommendation, risks and unknowns left, and what a production version needs (rules, edge cases, non-functional requirements) so a TDD story can start from it. Offer an ADR draft if the decision is architectural. Stop for "approved".

**s95-learnings (orch-curator).** Capture what the spike proved or disproved that the next person would otherwise re-investigate (a measured fact, a rejected approach and why): `/capturing-learnings` sweep. Stop.

**s99-dispose (this chat).** Confirm nothing from `spike/<ID>` was merged or cherry-picked into a shared branch. Show `git -C <worktree> status --short` (experiment code is usually uncommitted). Ask: **delete** (`git worktree remove --force` and delete the branch, only after the user confirms that code can go) or **archive** (commit the worktree's files on `spike/<ID>`, tag `spike-archive/<ID>`, then remove the worktree and branch). Run the chosen git commands, record `flowData.disposed`, set `stage: done`. Offer next steps: `/test-driven-ticket` seeded with the findings, or close.

## Rules for this flow

- Spike code goes only to the worktree. Nothing in the main checkout changes except `docs/spike/<ID>/`.
- Commits only on `spike/<ID>`, with `git -C <worktree>`, and only when the user says `commit`; the spike's docs commit separately, on request. Never push it unless asked, never open a PR from it.
- No tests are required in a spike, but every measurement states its command, inputs and number of runs. A number without them does not count as evidence.
