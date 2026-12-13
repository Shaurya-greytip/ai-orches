# Troubleshooting

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| A tdd skill does not show under `/` | Folder name differs from `name:` in SKILL.md, or not installed | `/tdd-setup-repo`; re-run `install.sh`; restart Cursor |
| `/tdd-help` or `/tdd-setup-repo` never runs by itself | By design (`disable-model-invocation: true`) | Type them |
| The main chat writes code itself | Subagents missing, or the agent skipped delegation | Check `.cursor/agents/tdd-*.md` exist (`/tdd-setup-repo`); say "run it in tdd-implementer" |
| "not a valid subagent_type" | Known Cursor issue with custom subagents | The skill falls back to `generalPurpose` + "read .cursor/agents/<name>.md and follow it"; restart Cursor |
| "This step needs Agent mode" | Ask and Plan mode cannot start subagents | Shift+Tab to Agent, reply `next` |
| The agent does several todos in one turn | Guardrails rule missing, or Build clicked on the plan | Check `.cursor/rules/tdd-guardrails.mdc`; never click Build |
| A subagent ignores a project rule | Cursor subagents may not receive rules | The subagent files carry their own rules; put must-follow commands in AGENTS.md |
| Code before tests or before the lock | A competing TDD skill is loaded (Superpowers, Matt Pocock, CE ce-work) | `/tdd-setup-repo` lists them by folder |
| Checker: slice table and YAML todos differ | Plan edited in one place only | Edit 05-plan.md and the Cursor plan together |
| Checker: TC with no slice or two slices | Plan coverage gap | Fix the "Expected GREEN" lists in 05-plan.md |
| Names drift from what you approved | New name not in the Names section | The implementer returns NEEDS_DECISION; add the name or the pattern to the naming rule |
| Wrong build or test command | AGENTS.md `<TODO>` lines | `/tdd-setup-repo` re-detects them |
| Main chat still getting long | Many slices in one chat | `/tdd-handoff-session <TICKET>`, continue in a new chat |
| Edits fail after Ask → Agent in the same chat | Cursor quirk | New chat: `/tdd-run-ticket <TICKET>` |
