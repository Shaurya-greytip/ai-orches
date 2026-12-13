---
name: defining-the-contract
description: TDD stage p01-contract. Reads a JIRA story, SRS or spec and writes the requirement contract with every rule marked EXPLICIT, INFERRED or UNKNOWN. Use when starting the TDD workflow on a ticket, or when test-driven-ticket hands off p01-contract.
---

# TDD Stage: Requirement Contract (p01-contract)

**Mode: Agent**, this chat.

Start every reply with `━━ TDD · <TICKET> · Stage 1/10 Contract · p01-contract ━━`, then `This step:` and `You get:` lines. End with the Result footer (Done, Files, Checker, Next with mode and where it runs).

**Done when:** every rule is classified, open questions are listed, and state.md is updated.
**With Compound Engineering (optional):** if the idea is still vague, `/ce-brainstorm` first (requirements only) and use its output here.

Goal: understand the requirement and write it down as a contract before anything else happens. No code changes in this stage.

## Inputs

- `<tdd-docs>/<TICKET>/state.md` (create it via test-driven-ticket if missing)
- The requirement sources: JIRA story or ticket, SRS, technical or API spec, database spec, existing docs, user-provided requirements, existing implementation.

If the requirement text is not available, ask the user to paste or attach it. Do not work from the ticket title alone.

Use the terms in `CONCEPTS.md`; a term the story uses differently goes in Open Questions. Past learnings are recalled at p02; a rule a recalled learning supports can later become INFERRED, citing it.

## Steps

1. Read every source. Identify:
   business objective, functional and technical requirements, existing functionality affected, user workflows, validation rules, business rules, edge cases, error scenarios, data requirements, API requirements, database impact, security and authorization, performance, backward compatibility, entities and aggregates, external dependencies.
2. Write `01-contract.md` using [references/contract-template.md](references/contract-template.md).
3. Classify every rule:
   - **EXPLICIT**: stated directly in the requirement.
   - **INFERRED**: strongly supported by existing code or domain behavior. Say what supports it.
   - **UNKNOWN**: needs a human decision. Put it in Open Questions.
4. Update state.md: `stage: contract`, `currentTodo: p01-contract`, `nextTodo: p02-recon`, add a history line.

## Rules

- Never turn an UNKNOWN into a business rule without the user's approval.
- Never invent requirements. If something is plausible but unstated, it is an assumption (A1, A2…) or an open question (Q1, Q2…), not a rule.
- List what is explicitly out of scope. That list protects the slices later.
- Do not modify code.

## Gate

Post in chat: business goal (one line), counts (rules, assumptions, open questions), the open questions in full, and anything that looks risky.

STOP — ask approval before `p02-recon`. Open questions may stay open until the test-case review gate (`p05-tc-review-gate`), but list them every time.
