# Add-on: Compound Engineering inside the TDD flow

**Off by default, and nothing here is needed.** Every TDD stage works fully without it. Read this file only when AGENTS.md says `Compound Engineering: enabled`. It is the only place in the TDD flow that names CE skills: the step skills do not, so switching CE on or off changes nothing in them.

When it is on, the TDD skills stay in charge of the order, the gates, the lock and state.md. A CE skill is called for one bounded job and its output comes back to the TDD stage.

## Where CE fits

| TDD point | CE skill | How it is used | Mode |
| --- | --- | --- | --- |
| Before p01, idea still vague | `/ce-brainstorm` | Requirements-only output becomes an input to p01. Stop CE there; do not continue to ce-plan. | Agent |
| Before p01, start isolated | `/ce-worktree` | New branch / worktree for the ticket | Agent |
| p05 test-case review gate | `/ce-doc-review <tdd-docs>/<T>/03-test-cases.md` | Extra reviewer lenses (coherence, feasibility). Findings are presented inside the normal gate; nothing is applied without approval. | Agent |
| p08 plan review gate | `/ce-doc-review <tdd-docs>/<T>/05-plan.md` | Same, for the plan | Agent |
| Slice failure (class A/C) or bugfix b2, cause unclear | `/ce-debug` → choose **Diagnosis only** | Causal chain with file:line. The fix itself happens in the TDD slice. | Debug / Agent |
| p15 adversarial review | `/ce-code-review` on the branch diff | Report-only by default, multi-reviewer. Use it as Pass 2 (code quality); Pass 1 (spec compliance against the locked TCs) stays with reviewing-ticket-changes. | Agent (report-only) |
| p15 simplification proposals | `/ce-simplify-code` (standalone, report first) | Apply accepted items as an extra slice. Never remove or weaken a locked test. | Agent |
| Any lesson checkpoint, p16 | `/ce-compound` | Same job as capturing-learnings, same `docs/solutions/` schema; use one or the other per lesson | Agent |
| Recall at p02, p15 | `ce-code-review`'s learnings pass | Reads the same store; recalling-learnings covers it without CE | Agent |
| Now and then | `/ce-compound refresh` | Same job as refreshing-learnings; either works on the shared store | Agent |
| Handoff | `/ce-handoff` | Alternative to handing-off-a-session | Agent |
| After p18, PR requested | `/ce-commit-push-pr` | PR body: paste the TDD final summary (traceability, RED → GREEN, lock stats) | Agent |
| Explaining code / a message | `/ce-explain`, `/wtf` | Any time | Ask |

## Do not use while a TDD ticket is active

| CE skill | Why |
| --- | --- |
| `ce-plan` | The TDD plan (p07) owns slices and todos; a second plan conflicts |
| `ce-work` | Implements end-to-end without the lock, RED baseline or per-slice gates |
| `lfg`, `afg` | Hands-off and pushes without approval; contradicts every human gate |
| `ce-brainstorm` after p01 | Reopens settled requirements; use handling-requirement-changes instead |

## Turning it on or off

On: install it with `/add-plugin compound-engineering`, then set `Compound Engineering: enabled` in the AGENTS.md `## AI orchestrator` section. Off: set it back to `disabled`; nothing else changes and open tickets carry on. The guardrails rule forbids `ce-plan`, `ce-work`, `lfg` and `afg` in every flow either way.

## What CE has and what the TDD set does itself

Compounding has four parts: **recall** (put past lessons in front of the next piece of work), **capture** (turn a corrected belief into a guard), **enforce** (review checks the written rules), **refresh** (keep the store accurate).

| Part | CE on its own | Inside a TDD ticket |
| --- | --- | --- |
| Recall | Only inside `ce-plan`, `ce-ideate` and `ce-code-review` (their learnings researcher). No standalone skill. | `ce-plan` is banned on TDD tickets, so CE's recall would never run. **recalling-learnings** does it at p02, p07 (per slice, as Known traps), p15 and bugfix b2. |
| Capture | `ce-compound` at the end of a solved problem, from the session's conversation | Subagents write a **lesson draft** the moment a belief is corrected (their context is gone once they return), and the draft is captured at that checkpoint. With CE enabled the capture **uses `ce-compound`**; without it, the curator's own version. |
| Enforce | `ce-code-review` grades diffs against `CODING_STANDARDS.md` | p15 grades changed lines against `CODING_STANDARDS.md` and the naming rule, and checks the diff against recalled lessons. A repeated lesson escalates to a test or standard. |
| Refresh | `ce-compound refresh` (the old name `ce-compound-refresh` forwards to it) | **refreshing-learnings**: uses `ce-compound refresh` when CE is enabled, its own rules otherwise. |
| Process | `ce-retro` over agent sessions | p16 process retro from the ticket's state.md history. |
| Proof | — | state.md `compound` ledger: recalled, applied, lessons, captured, shown in the final summary. |

Running `ce-compound` or `ce-compound refresh` alone **writes and tidies** the store but never puts a lesson in front of the implementer of the next slice. That read-back, wired into the stages, is what makes the TDD flow compound.
