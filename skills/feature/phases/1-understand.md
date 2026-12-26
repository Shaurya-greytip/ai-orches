# Phase 1 of 5: Understand

**In:** a story, SRS or spec. **Out:** `01-contract.md` (what the story means) and `02-recon.md` (where it lands in the code). No code changes in this phase.

| Step | What happens | Runs in | You type |
| --- | --- | --- | --- |
| `p01-contract` | the requirement becomes a contract: every rule EXPLICIT, INFERRED or UNKNOWN | this chat | answers to the open questions, then `next` |
| `p02-recon` | the code the ticket will touch is scanned, and past learnings are recalled | orch-analyst + orch-curator | `next` |

**Mode: Agent.** Start every reply with `━━ TDD · <TICKET> · Phase 1 of 5 Understand · <todo id> ━━`, then `This step:` and `You get:` lines. End with the Result footer (Done, Files, Checker, Next with mode and where it runs).

## p01-contract (this chat)

**Done when:** every rule is classified, open questions are listed, and state.md is updated.

**Inputs:** `<tdd-docs>/<TICKET>/state.md`, and the requirement sources: JIRA story or ticket, SRS, technical or API spec, database spec, existing docs, what the user pasted. This chat does not read source files: the code is scanned at p02. If the requirement text is not available, ask the user to paste or attach it. Do not work from the ticket title alone.

1. Read every source. Identify: business objective, functional and technical requirements, existing functionality affected, user workflows, validation rules, business rules, edge cases, error scenarios, data requirements, API requirements, database impact, security and authorization, performance, backward compatibility, entities and aggregates, external dependencies.
2. Write `01-contract.md` using [../references/contract-template.md](../references/contract-template.md). Use the terms in `CONCEPTS.md`; a term the story uses differently goes in Open Questions.
3. Classify every rule:
   - **EXPLICIT**: stated directly in the requirement.
   - **INFERRED**: strongly supported by the sources, `CONCEPTS.md` or domain behavior. Say what supports it. Support from the code comes at p02.
   - **UNKNOWN**: needs a human decision. Put it in Open Questions.
4. Update state.md: `stage: contract`, `currentTodo: p01-contract`, `nextTodo: p02-recon`, add a history line.

Rules:

- Never turn an UNKNOWN into a business rule without the user's approval.
- Never invent requirements. Something plausible but unstated is an assumption (A1, A2…) or an open question (Q1, Q2…), not a rule.
- List what is explicitly out of scope. That list protects the slices later.

Post: business goal (one line), counts (rules, assumptions, open questions), the open questions in two short lists, and anything that looks risky. **For you:** what only a person can decide. **The code may answer:** what p02 will look up first (is there a payment date, how does a similar rule count days); the user need not answer these yet. STOP — ask approval before `p02-recon`. Open questions may stay open until `p05-tc-review-gate` in phase 2, but list them every time.

## Answers (any time before the lock)

The user answers a question, or accepts a proposal from p02, often in the same message as `next`. Write it down **first**, then run the step:

- The rule in 01-contract.md becomes EXPLICIT, basis `user, <date>`; an accepted proposal also names the code that supports it. Move the question to "Answered questions".
- Half an answer: record that half, keep the rest open under the same number.
- "I don't know, I have to ask finance": the rule stays UNKNOWN and the question becomes `Q1 (waiting for finance)`. Never fill it in yourself.
- Say in the reply which rules changed.

## p02-recon (orch-analyst + orch-curator)

**Done when:** 02-recon.md lists reuse / modify / create, test patterns, naming conventions and the build commands, and any contract adjustments are shown to the user.

1. In **one message**, send orch-analyst the brief for `p02-recon` ([../references/subagents.md](../references/subagents.md)) and orch-curator a recall brief (`recall-lessons`; `work:` the contract's goal and rules, and the modules you expect). Both are read-only, so they run in parallel. This chat reads no source files.
2. Write the analyst's filled template ([../references/recon-template.md](../references/recon-template.md)) to `<ticketDir>/02-recon.md`, with the curator's findings under "Relevant learnings". Add the recalled paths to state.md `compound.recalled`.
3. Update state.md: `stage: recon`, `currentTodo: p02-recon`, `nextTodo: p03-test-strategy`, history line.
4. Post these instead of the RESULT block, which is long: Reuse / Modify / Create (one line each), relevant learnings (one line each), naming conventions found, architectural conflicts, "Contract adjustments proposed" with the question each one would close, and the questions still open. A proposal goes into 01-contract.md only after the user accepts it (see Answers). A learning that conflicts with the code: say so in one line and suggest `/refresh-lessons`.

## End of the phase

Add these two lines above the Result footer, then STOP:

```text
Phase 1 done:  <N> rules, <Q> open questions · reuse <…>, create <…>
Phase 2 next:  Test cases — every behavior written as Given/When/Then, reviewed and locked by you
```
