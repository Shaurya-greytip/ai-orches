# Installing ai-orchestrator in Cursor

Two steps: install the set **once per machine**, then set up **each repo** from inside Cursor. About 5 minutes the first time.

## 1. Before you start

| Need | Check |
| --- | --- |
| Cursor with Agent Skills and subagents (2.4 or later) | Type `/` in the Agent chat: built-in skills such as `create-skill` appear |
| python3 | `python3 --version` |
| git | `git --version` |
| gh (optional, for `/review-pr`) | `gh auth status` |

Any build tool works: the doctor detects Gradle, Maven, Node, Python and Go commands, and you can fill others in by hand. The TDD flow gets the most help on Gradle (qualityGate, pitest).

## 2. Install once per machine

From the set's folder:

```bash
./install.sh --dry-run    # shows what would change
./install.sh
```

| Puts | Where |
| --- | --- |
| 21 skills | `~/.cursor/skills/ai-orchestrator/` (replaced on every run) |
| 4 subagents | `~/.cursor/agents/orch-implementer.md`, `orch-verifier.md`, `orch-analyst.md`, `orch-curator.md` |

**Or as a Cursor plugin** (same skills, same commands, listed under **Customize** where you can switch it off):

```bash
./install.sh --plugin
```

It copies the set to `~/.cursor/plugins/local/ai-orchestrator`. Pick one way: each run removes the other, because Cursor would load both and show every command twice. On an Enterprise plan an admin must first allow local plugins; until then Cursor skips the folder without a message, so use plain `./install.sh`. More ways to share the plugin: section 8.

It never touches a repo. It removes the earlier `skills/tdd` set and its `tdd-*` subagents if it finds them, and lists competing TDD skills.

| Option | Does |
| --- | --- |
| `--plugin` | installs the set as a local Cursor plugin instead |
| `--dry-run` | prints every change, changes nothing |
| `--to-harness <dir>` | puts the set into a harness repo (`<dir>/skills/ai-orchestrator`, `<dir>/agents`); commit it there and run the harness install. A harness that mirrors `~/.cursor/skills` with `rsync --delete` would otherwise remove a separately installed set |
| `--uninstall [--yes]` | removes the set, however it was installed; repos keep their files |
| `CURSOR_HOME=<dir> ./install.sh` | installs somewhere other than `~/.cursor` |

## 3. Restart Cursor and check

1. Restart Cursor so it discovers the skills and subagents.
2. Type `/feature` or `/orch-help` in the Agent chat: the skills appear. Cursor Settings should list the four `orch-*` subagents.

## 4. Set up each repo

Open the repo, switch to **Agent** mode (Shift+Tab or Cmd+.), and run:

```text
/setup-repo
```

It runs the doctor, then offers each fix and writes it after your yes: the guardrails rule, the `## AI orchestrator` section of AGENTS.md with your build and test commands, CONCEPTS.md, the naming rule, the work-folder choice, the learning capture policy and `docs/solutions/`. With several repos open it asks which one. An old `## TDD workflow` section is migrated, keeping your commands.

**Commit** `.cursor/rules`, `AGENTS.md`, `CONCEPTS.md`, `CODING_STANDARDS.md` and `docs/solutions/` so the whole team works the same way and shares one memory.

## 5. First run

```text
/orch-help
```

It tells you which flow fits. Later, `/what-to-do` shows what is done, what is pending and what you can type now. Each flow's first reply says what it is about to do and what to type next.

## 6. Compound Engineering (you can skip this)

No flow needs it. If you want it as an add-on: `/add-plugin compound-engineering`, then set `Compound Engineering: enabled` in the repo's AGENTS.md. Where it fits is in one file: `skills/feature/references/compound-engineering.md`. Captures and refreshes then use CE's `ce-compound` engine inside orch-curator. Set it back to `disabled` any time.

## 7. Updating

Pull the new set, `./install.sh` (add `--plugin` if you use the plugin), restart Cursor, then `/setup-repo` in each repo: it updates the guardrails rule when the set's version changed. Read `CHANGELOG.md` for state changes in open work (1.1.0: TDD tickets need a `gates:` block; 1.6.0: every skill has a new short name, so run `/setup-repo` in each repo once).

## 8. Sharing it as a plugin

The repo is a valid plugin: `.cursor-plugin/plugin.json` describes it, `.cursor-plugin/marketplace.json` lets Cursor read the repo as a marketplace.

| For | Do this | Updates |
| --- | --- | --- |
| You, while it still changes | `./install.sh --plugin` from a clone | `git pull`, run it again, reload Cursor |
| Your team (Team or Enterprise plan) | Dashboard → Plugins → Team marketplaces → import `https://github.com/Shauryapst/ai-orches` | Refresh there, or switch on auto refresh |
| Anyone, one-off | `/add-plugin https://github.com/Shauryapst/ai-orches` in Cursor chat | **stuck on the version you first added** (a known Cursor bug), so avoid it for now |
| Everyone | submit it to the Cursor Marketplace | every update is reviewed first; needs an open-source LICENSE file, which this repo does not have yet |

The plugin holds the skills and the four subagents. The guardrails rule is not in it on purpose: as a plugin rule it would sit in every chat of every project, so `/setup-repo` writes it only into the repos that use the flows.

**Changing the set:** raise `VERSION` and the version in `.cursor-plugin/plugin.json` together (a test checks it).

## 9. Troubleshooting

| Problem | Fix |
| --- | --- |
| Skills or subagents missing under `/` | Re-run `./install.sh` (or the harness install); restart Cursor; `/setup-repo` checks names, folders and duplicate installs |
| "not a valid subagent_type" | Known Cursor issue: the flows fall back to the general-purpose subagent reading the agent file; restart Cursor |
| The main chat writes code itself | Say "run it in orch-implementer"; check `~/.cursor/agents/orch-*.md` exist |
| "This step needs Agent mode" | Subagents only start in Agent mode: Shift+Tab, then `next` |
| Wrong build or test command | `/setup-repo` re-detects them into AGENTS.md |

More: `/orch-help` → troubleshooting.
