# Worked examples: the 2026-12-13 dry runs

Every flow was run end to end on a small Gradle billing service (records, a pricing service with a planted bug, a cache commit that caused an incident, and a PR branch with planted flaws), following the skills literally, with real builds and the checkers at every step. These are the work folders it produced.

| Flow | Folder | What happened |
| --- | --- | --- |
| TDD story | `docs/tdd/PROJ-42` | late fee: 9 locked TCs, RED baseline 9/9, three slices to 9/9 GREEN, gate pass |
| TDD bug | `docs/tdd/BUG-17` | GOLD + PCT coupon double discount; root cause also found SILVER losing its discount |
| Refactor | `docs/refactor/RF-pricing-split` | 8 characterization tests, sabotage caught 8/8, four steps GREEN, recalled BUG-17's learning and applied it |
| PR review | `docs/review/feature-csv-export` | build green, review found 3 blocking issues (CSV quoting, swallowed IOException, deleted test) |
| Incident | `docs/incident/INC-2026-12-13-billing-500` | startup-only cache; injected instruction in the log ignored; token redacted; revert from the deployed commit |
| Spike | `docs/spike/SP-tier-cache` | answered by the first experiment; nothing merged |
| Learnings | `docs/solutions/` | two learnings captured, both pass the validator |

`repo:` paths point at the sandbox where the runs happened; the tests rewrite them. Gaps the runs exposed, and their fixes: `GAPS.md`.

The repo itself is here too (`src/`, `build.gradle`, `AGENTS.md`, `CONCEPTS.md`). To build it, put `junit-4.13.2.jar` and `hamcrest-core-1.3.jar` in `libs/` (they ship in Gradle's own `lib/` folder) and run `gradle --offline test`.
