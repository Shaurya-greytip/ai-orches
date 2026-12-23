# Cursor modes per step

Cursor has four modes: **Agent** (full tools, including starting subagents), **Ask** (read-only answers), **Plan** (researches, asks, writes an editable plan), **Debug** (hypothesis-driven investigation). The agent can only switch Agent → Plan itself (SwitchMode tool, when available); every other switch is the user's: **Shift+Tab**, **Cmd+.** / **Ctrl+.**, or the mode picker.

| Step | Mode | Runs in |
| --- | --- | --- |
| `/what-to-do`, `/using-ai-orchestrator`, `status` | Ask or Agent | this chat |
| `/setting-up-a-repo` | Agent | this chat |
| New ticket: build the todo queue | **Plan** | this chat |
| p01, p03, p06 | Agent | this chat |
| p04 draft, p05 review | Agent | orch-implementer, orch-analyst |
| p02 recon | Agent | orch-analyst |
| p07 slice plan | **Plan** | this chat |
| p08 plan gate | Agent | this chat |
| preflight, scaffold, p09–p11, slices, p12–p15, p17 | Agent | subagents |
| p16 (sweep in this chat, each capture in orch-curator), p18 | Agent | this chat |
| Bugfix b2, hard or intermittent bug | **Debug** (or orch-analyst from Agent) | this chat / orch-analyst |

**Subagents need Agent mode.** Ask and Plan mode cannot start them.

## Mode check (first thing in every skill)

- Step writes files or starts a subagent, and you have no edit or Task tool → you are in Ask or Plan mode. Say: `This step needs Agent mode. Press Shift+Tab, then reply "next".` and stop.
- Plan step and you are in Agent mode → switch with SwitchMode if available; otherwise ask for Shift+Tab.
- **Never click Build** on the plan: Build executes todos in this chat, which is exactly what the subagents avoid.
- Known quirk: after Ask → Agent in the same chat, edits sometimes still fail. Start a new chat: `/test-driven-ticket <TICKET>`.
