---
name: scanning-the-codebase
description: TDD stage 2 (p02-recon). Has the read-only orch-analyst subagent scan the code the ticket will extend, and orch-curator recall what earlier tickets learned about it, in parallel, and records both as 02-recon.md. Use when test-driven-ticket hands off p02-recon.
---

# TDD Stage 2: Scan the codebase (p02-recon)

**Mode: Agent.** The scan runs in **orch-analyst** (read-only, fresh context); this chat only writes its result to the file. Brief: test-driven-ticket `references/subagents.md`.

Start every reply with `━━ TDD · <TICKET> · Stage 2/10 Codebase scan · p02-recon ━━`, then `This step:` and `You get:` lines. End with the Result footer (Done, Files, Checker, Next with mode and where it runs).

**Done when:** 02-recon.md lists reuse / modify / create, test patterns, naming conventions and working commands, and any contract adjustments are shown to the user.

## Steps

1. In **one message**, send orch-analyst the brief for `p02-recon` and orch-curator a recall brief (recalling-learnings; `work:` the contract's goal, rules and modules). Both are read-only, so they run in parallel.
2. Write the analyst's filled template ([references/recon-template.md](references/recon-template.md)) to `<ticketDir>/02-recon.md`, with the curator's findings under "Relevant learnings". Add the recalled paths to state.md `compound.recalled`.
3. Update state.md: `stage: recon`, `nextTodo: p03-test-strategy`, history line.
4. Post: Reuse / Modify / Create (one line each), relevant learnings (one line each), naming conventions found, architectural conflicts, and "Contract adjustments proposed". Never edit 01-contract.md here; the user decides.

With Compound Engineering enabled, `/ce-explain` helps with an unfamiliar area. STOP.
