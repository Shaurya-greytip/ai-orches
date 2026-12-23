# Installing ai-orchestrator in Cursor

Two steps: install the set **once per machine**, then set up **each repo** from inside Cursor. About 5 minutes the first time.

## 1. Before you start

| Need | Check |
| --- | --- |
| Cursor with Agent Skills and subagents (2.4 or later) | Type `/` in the Agent chat: built-in skills such as `create-skill` appear |
| python3 | `python3 --version` |
| git | `git --version` |
| gh (optional, for `/reviewing-pull-requests`) | `gh auth status` |

Any build tool works: the doctor detects Gradle, Maven, Node, Python and Go commands, and you can fill others in by hand. The TDD flow gets the most help on Gradle (qualityGate, pitest).

## 2. Install once per machine

From the set's folder:

```bash
./install.sh --dry-run    # shows what would change
./install.sh
```

| Puts | Where |
| --- | --- |
| 23 skills | `~/.cursor/skills/ai-orchestrator/` (replaced on every run) |
| 4 subagents | `~/.cursor/agents/orch-implementer.md`, `orch-verifier.md`, `orch-analyst.md`, `orch-curator.md` |

It never touches a repo. It removes the earlier `skills/tdd` set and its `tdd-*` subagents if it finds them, and lists competing TDD skills.

| Option | Does |
| --- | --- |
| `--dry-run` | prints every change, changes nothing |
| `--to-harness <dir>` | puts the set into a harness repo (`<dir>/skills/ai-orchestrator`, `<dir>/agents`); commit it there and run the harness install. A harness that mirrors `~/.cursor/skills` with `rsync --delete` would otherwise remove a separately installed set |
| `--uninstall [--yes]` | removes the skills folder and the four subagents; repos keep their files |
| `CURSOR_HOME=<dir> ./install.sh` | installs somewhere other than `~/.cursor` |

## 3. Restart Cursor and check

1. Restart Cursor so it discovers the skills and subagents.
2. Type `/test-driven-ticket` or `/using-ai-orchestrator` in the Agent chat: the skills appear. Cursor Settings should list the four `orch-*` subagents.

## 4. Set up each repo

Open the repo, switch to **Agent** mode (Shift+Tab or Cmd+.), and run:

```text
/setting-up-a-repo
```

It runs the doctor, then offers each fix and writes it after your yes: the guardrails rule, the `## AI orchestrator` section of AGENTS.md with your build and test commands, CONCEPTS.md, the naming rule, the work-folder choice, the learning capture policy and `docs/solutions/`. With several repos open it asks which one. An old `## TDD workflow` section is migrated, keeping your commands.

**Commit** `.cursor/rules`, `AGENTS.md`, `CONCEPTS.md`, `CODING_STANDARDS.md` and `docs/solutions/` so the whole team works the same way and shares one memory.

## 5. First run

```text
/using-ai-orchestrator
```

It tells you which flow fits. Later, `/what-to-do` shows what is done, what is pending and what you can type now. Each flow's first reply says what it is about to do and what to type next.

## 6. Compound Engineering (you can skip this)

No flow needs it. If you want it as an add-on: `/add-plugin compound-engineering`, then set `Compound Engineering: enabled` in the repo's AGENTS.md. Where it fits is in one file: `skills/test-driven-ticket/references/compound-engineering.md`. Captures and refreshes then use CE's `ce-compound` engine inside orch-curator. Set it back to `disabled` any time.

## 7. Updating

Pull the new set, `./install.sh`, restart Cursor, then `/setting-up-a-repo` in each repo: it updates the guardrails rule when the set's version changed. Read `CHANGELOG.md` for state changes in open work (1.1.0: TDD tickets need a `gates:` block; 1.2.0: skills renamed, so run `/setting-up-a-repo` in each repo once).

## 8. Troubleshooting

| Problem | Fix |
| --- | --- |
| Skills or subagents missing under `/` | Re-run `./install.sh` (or the harness install); restart Cursor; `/setting-up-a-repo` checks names, folders and duplicate installs |
| "not a valid subagent_type" | Known Cursor issue: the flows fall back to the general-purpose subagent reading the agent file; restart Cursor |
| The main chat writes code itself | Say "run it in orch-implementer"; check `~/.cursor/agents/orch-*.md` exist |
| "This step needs Agent mode" | Subagents only start in Agent mode: Shift+Tab, then `next` |
| Wrong build or test command | `/setting-up-a-repo` re-detects them into AGENTS.md |

More: `/using-ai-orchestrator` → troubleshooting.
