# Review: RF-pricing-split

## Equivalence
equivalent: yes
findings:   [LOW] PricingService.java:31 — price() still branches on Tier.STANDARD — not observable (only intermediate scale differs; total is setScale(2)) — goal "no tier branches" not met — fix: always multiply by priceFactor() → new step prc-04
tests:      none changed beyond additions
invariants: API ✓ · errors ✓ (same messages, NumberFormatException kept) · totals ✓ (net 14/14) · due dates ✓

Re-review after prc-04: equivalent: yes · findings: none · price() has no tier or coupon branch.

## Verify
gradle --offline test qualityGate → 23 passed, 0 failed; qualityGate pass · tests 6 → 14 in the net (+8 characterization) · coverage and benchmark not configured
