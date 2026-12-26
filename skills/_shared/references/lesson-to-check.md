# The second time, make it a check

A written rule gets forgotten. A check does not. When the same kind of mistake happens a **second** time (a correction by the user, a review comment, a bug), offer to stop it for good. Once is not enough: note it and go on.

Take the first that works:

| Strongest first | Example |
| --- | --- |
| 1. **A design where it cannot happen** | `Money` instead of `BigDecimal`, so nobody can forget the rounding |
| 2. **A check in a tool the build already runs** | a PMD or Checkstyle rule, an ArchUnit test: controllers never call repositories |
| 3. **A test** | the exact case that broke |
| 4. **One line in `AGENTS.md`** | only when it needs judgment and no tool can see it |

1. Say what happened twice, with both places, and what you suggest. **The team decides**: ask before you write it. A new tool or library is only a suggestion.
2. **Prove the check.** It passes on today's code, and it fails on the real past mistake: put the mistake back with `break_check.py` ([../../prove/SKILL.md](../../prove/SKILL.md), part 3). A check that was never seen failing is not a check.
3. Its message says what to do instead, not only what is wrong.
4. It finds old problems too → list them, and let the user choose: fix now, a separate story, or a baseline.

Examples for Java: [../stacks/java/guards.md](../stacks/java/guards.md). A line in `AGENTS.md` that a check now covers can go.
