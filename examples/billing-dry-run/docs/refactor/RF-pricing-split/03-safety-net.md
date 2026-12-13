# Safety net: RF-pricing-split

## Baseline (r03)
Base commit: df7fc70 (HEAD before the first edit; working tree clean)
gradle --offline test --tests PricingServiceTest --tests BillingServiceTest → 6 passed, 0 failed · pre-existing failures: none · coverage: not configured · benchmark: not needed

## Net (r04)
| Behavior | Test | New? | Caught when sabotaged |
| --- | --- | --- | --- |
| bulk 5% at 10+ units | PricingCharacterizationTest.tenOrMoreUnits… | yes | yes |
| SILVER 5% | …silverWithoutCoupon… | yes | yes |
| WELCOME10 −10.00 | …welcomeCoupon… | yes | yes |
| floor at zero | …discountsNeverMakeTheTotalNegative | yes | yes |
| unknown coupon message | …unknownCouponIsRejectedWithItsCode | yes | yes |
| malformed PCT → NumberFormatException | …malformedPercentageCouponFailsToParse | yes | yes |
| GOLD due +45 | …goldPaysWithinFortyFiveDays | yes | yes |
| HALF_UP to cents | …totalRoundsHalfUpToCents | yes | yes |

Unpinned, with why: none. Suspected bugs pinned as-is: malformed PCT throws NumberFormatException, not IllegalArgumentException (ticket later).

## Gate (r05)
Approved 2026-12-13 · net tests 14 · caught 8/8
