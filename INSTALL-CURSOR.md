# Installing the TDD skill set in Cursor

About 5 minutes per project.

## 1. Before you start

| Need | Check |
| --- | --- |
| Cursor with Agent Skills and subagents (2.4 or later) | Type `/` in the Agent chat: built-in skills such as `create-skill` appear |
| python3 | `python3 --version` |
| git | `git --version` |
| A Gradle, Maven or Node project | Gradle gets the most help (qualityGate, pitest detection) |

## 2. Install into a project

```bash
cd ~/Desktop/skill/tdd
./install.sh ~/IdeaProjects/<your-service>
```

| Puts | Where | On re-run |
| --- | --- | --- |
| 18 skills | `.cursor/skills/tdd/` | replaced (managed folder) |
| 4 subagents | `.cursor/agents/tdd-implementer.md`, `tdd-verifier.md`, `tdd-analyst.md`, `tdd-curator.md` | replaced |
| Guardrails rule (4 lines) | `.cursor/rules/tdd-guardrails.mdc` | replaced; the old `tdd-core.mdc` is removed |
| Naming rule | `.cursor/rules/naming-conventions.mdc` | kept, it is yours |
| TDD section | `AGENTS.md` | added once |
| Concepts (shared vocabulary) | `CONCEPTS.md` | created once |
| Coding standards | `CODING_STANDARDS.md` | optional, offered by `/tdd-setup-repo` |
| Folders | `docs/tdd/`, `docs/solutions/` (the learning store) | — |

`--global-skills` puts skills and subagents in `~/.cursor/` for every project (the rule stays per project). `--uninstall` removes skills, subagents and rule, and keeps your docs.

**Commit** `.cursor/skills/tdd`, `.cursor/agents/tdd-*.md`, `.cursor/rules`, `AGENTS.md`, `CONCEPTS.md`, `CODING_STANDARDS.md` and `docs/solutions/` so the team shares one workflow and one memory.

## 3. Restart Cursor and verify

1. Restart Cursor so it discovers skills and subagents.
2. Type `/tdd` in the Agent chat: 18 skills appear. Cursor Settings → Rules, Skills, Subagents should list the 4 tdd subagents.
3. In **Agent** mode run `/tdd-setup-repo`. It fills the AGENTS.md commands from your build file, checks the subagents, offers to seed `CONCEPTS.md`, offers `CODING_STANDARDS.md`, sets the learning capture policy (offer / auto / end-of-ticket), reports the learning store's health and lists competing skills.

## 4. First story

```text
/tdd-run-ticket PROJ-123
```

| You see | Do |
| --- | --- |
| "This step works best in Plan mode" | Shift+Tab to Plan; it builds the full todo queue |
| The plan with 25–40 todos | Review it. **Do not click Build.** Switch to Agent, reply `next` |
| `━━ TDD · PROJ-123 · Stage 6/10 Slices · rot-07-validator ━━` | Where you are. The footer says the next step, its mode and where it runs |
| A RESULT block | That came back from a subagent; the code is in your working tree. Review the diff in Source Control, then `commit` or `next` |
| "This step needs Agent mode" | Subagents only start in Agent mode: Shift+Tab, `next` |

Lost: `/tdd-help`.

## 5. Optional: Compound Engineering

```text
/add-plugin compound-engineering
```

Then `/tdd-setup-repo` again and set `Compound Engineering: enabled`. Captures and refreshes then run CE's `ce-compound` engine (inside tdd-curator); recall still comes from tdd-recall-learnings, because CE's own recall only runs inside `ce-plan`, which stays out of TDD tickets along with `ce-work`, `lfg` and `afg`.

## 6. Conflicts to avoid

Cursor also loads skills from `.claude/skills`, `.codex/skills`, `~/.claude/skills`, `~/.codex/skills`, and subagents from `.claude/agents` and `~/.claude/agents`. Superpowers' `test-driven-development` or Matt Pocock's `tdd` there compete with this set. `/tdd-setup-repo` lists every one it finds.

## 7. Troubleshooting

| Problem | Fix |
| --- | --- |
| Skills or subagents missing | Restart Cursor; re-run `install.sh`; `/tdd-setup-repo` checks names and folders |
| "not a valid subagent_type" | Known Cursor issue: the skills fall back to the general-purpose subagent reading the agent file; restart Cursor |
| The main chat writes code | Say "run it in tdd-implementer"; check the subagents are installed |
| Several todos in one turn | `.cursor/rules/tdd-guardrails.mdc` present? Never click Build |
| Wrong commands | `/tdd-setup-repo` re-detects them |
| Main chat long after many slices | `/tdd-handoff-session PROJ-123`, then continue in a new chat |
