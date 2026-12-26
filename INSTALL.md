# Installing DevFlow in Cursor

Once per machine, then once per service. About five minutes.

**You need:** Cursor 2.4 or later, `python3`, `git`. Optional: `gh` for pull requests, Docker for tests with a real database.

## 1. On your machine

```bash
./install.sh --dry-run
```

shows what would change. Then:

```bash
./install.sh
```

Restart Cursor and type `/` in the Agent chat: `story`, `where-am-i`, `devflow-help`, `impact`, `prove`, `tdd`, `review-pr` and `setup-repo` are there.

| Puts | Where |
| --- | --- |
| 8 skills | `~/.cursor/skills/devflow/` |
| 4 helpers | `~/.cursor/agents/devflow-*.md` |

It replaces both on every run, removes version 1 (`ai-orchestrator`), and never touches a repo.

| Option | Does |
| --- | --- |
| `--plugin` | installs it as a local Cursor plugin instead. Use one way, not both: each run removes the other |
| `--to-harness <dir>` | puts it into a shared harness repo |
| `--uninstall` | removes it. Your repos keep their files |

On an Enterprise plan an admin must allow local plugins. Without that, use plain `./install.sh`.

## 2. In each service

Open the repo, switch to **Agent** mode (Shift+Tab), and type `/setup-repo`. It shows each change and waits for your yes. Commit `AGENTS.md` and `.cursor/rules/devflow.mdc`.

## 3. All your services in one folder

`/impact` reads the folder next to your repo. Keep the clones there, and `git fetch` now and then: the answer is as fresh as the clones. The map is saved in `.service-map/` in that folder.

## Updating

`git pull`, `./install.sh`, restart Cursor, `/setup-repo` in each repo.

## When something is wrong

| Problem | Try |
| --- | --- |
| Commands missing under `/` | run `./install.sh` again, restart Cursor |
| "not a valid subagent_type" | a known Cursor problem. DevFlow continues with the general helper; restart Cursor |
| "Switch to Agent mode" | Shift+Tab, then send it again |
| It works, but not as you expected | `/devflow-help` and your question |
| Wrong build command | correct it in `AGENTS.md` |
| "not run: no XML report found" | the tool writes only HTML. `/setup-repo` shows the line that switches XML on |

**Changing DevFlow itself:** raise `VERSION` and the version in `.cursor-plugin/plugin.json` together, then `make test`.
