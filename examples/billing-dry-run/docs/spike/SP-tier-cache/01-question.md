# SP-tier-cache: Does billing need a tier cache at all?

Decision it feeds: BILL-91 (remove TierCache or fix it) · decided by: billing team · needed by: 2026-12-18

## Known already
- INC-2026-12-13: the startup-only cache broke billing for new customers.

## Options
| Option | Why it is on the list |
| --- | --- |
| Do nothing / keep current | baseline (broken for new customers) |
| Read the tier from CustomerDirectory | source of truth, no cache |
| Cache with a miss path | if the directory is too slow |

## Criteria
| Criterion | How measured | Must / nice |
| --- | --- | --- |
| tier lookup cost per invoice | ns per lookup, median of 5 runs, 10k customers | must: < 1 µs |

## Time box
2 experiments, until 2026-12-14

## Exit early when
the directory lookup alone is under 1 µs
