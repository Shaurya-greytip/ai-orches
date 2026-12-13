# Findings: Does billing need a tier cache at all?

**Answer:** not for the in-memory directory (17 ns per lookup); unknown for the production customer service · confidence: medium (stand-in directory, noisy spread)
**Recommendation:** BILL-91 bills from the customer the directory already returns (BillingService.java:19); add a cache only if the production lookup is measured slow, and then with a miss path.

## Evidence
| Criterion | Directory | TierCache | Do nothing |
| --- | --- | --- | --- |
| lookup cost (< 1 µs) | 17.4 ns ✓ | 7.1 ns ✓ | broken for new customers |

Sources: experiments/tc-01-lookup-cost.md, 02-prior-art.md

## Risks and unknowns left
- Production lookup cost (remote?) — tc-02 skipped: answered enough for the decision; measure in staging if the team still worries.

## What a production version needs
- No second source of truth for tier; a test that bills a customer created after startup.

## Follow-ups
- BILL-91 as planned; optional staging measurement.
