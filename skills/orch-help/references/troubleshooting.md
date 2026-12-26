# Troubleshooting

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| A skill does not show under `/` | Folder name differs from `name:` in SKILL.md, or not installed | `/setup-repo`; re-run `install.sh`; restart Cursor |
| Installed as a plugin, but nothing shows under `/` | Cursor was not reloaded, or an Enterprise admin has local plugins switched off (then Cursor skips the folder silently) | **Developer: Reload Window**; ask the admin for "Allow Local Plugin Imports", or use plain `./install.sh` |
| Every command shows twice | The plugin and the plain install are both there, or the plugin was also added by URL | `/setup-repo` lists the copies; run `./install.sh --plugin` (or `./install.sh`) again: it removes the other one |
| The main chat writes code itself | Subagents missing, or the agent skipped delegation | Check `~/.cursor/agents/orch-*.md` exist (`/setup-repo`); say "run it in orch-implementer" |
| "not a valid subagent_type" | Known Cursor issue with custom subagents | The skill falls back to `generalPurpose` + "read ~/.cursor/agents/<name>.md and follow it"; restart Cursor |
| "This step needs Agent mode" | Ask and Plan mode cannot start subagents | Shift+Tab to Agent, reply `next` |
| The agent does several todos in one turn | Guardrails rule missing, or Build clicked on the plan | Check `.cursor/rules/orch-guardrails.mdc`; never click Build |
| A subagent ignores a project rule | Cursor subagents may not receive rules | The subagent files carry their own rules; put must-follow commands in AGENTS.md |
| Code before tests or before the lock | A competing TDD skill is loaded (Superpowers, Matt Pocock, CE ce-work) | `/setup-repo` lists them by folder |
| Checker: slice table and YAML todos differ | Plan edited in one place only | Edit 05-plan.md and the Cursor plan together |
| Checker: TC with no slice or two slices | Plan coverage gap | Fix the "Expected GREEN" lists in 05-plan.md |
| Names drift from what you approved | New name not in the Names section | The implementer returns NEEDS_DECISION; add the name or the pattern to the naming rule |
| Wrong build or test command | AGENTS.md `<TODO>` lines | `/setup-repo` re-detects them |
| Main chat still getting long | Many slices in one chat | `/pause-safely <TICKET>`, continue in a new chat |
| Edits fail after Ask → Agent in the same chat | Cursor quirk | New chat, then the flow's start command with the same ID (it resumes) |
| Checker: nextTodo is not the first unfinished todo | state.md edited by hand, or a subagent did not update it | Set `nextTodo` to the first unfinished Queue row; check that todo's History line |
| Checker: gate is 'done' but not 'approved' | Work went past a ★ gate without an explicit "approved" | Show the gate's artifact again and ask for approval before anything else |
| Checker: repo: does not match the git root | Several repos open; the work folder sits in another repo | Fix `repo:` in state.md, or move the work folder to the repo it changes |
| A subagent ran a TDD todo in another flow | Brief missing `flow:` | Re-send with the brief format in `_shared/references/subagents.md` |
| `git worktree add` fails: already exists | An earlier spike, review or hotfix worktree was left | `git worktree list`, then `git worktree remove <path>` once its work is saved |
| Refactor step reports a behavior change | The step is not a pure refactoring | Revert the step, re-plan at r06, or split the change out to `/feature` |
| Review comments posted twice | A failed post was retried | Delete the duplicate review on the PR; the flow records the first URL |
