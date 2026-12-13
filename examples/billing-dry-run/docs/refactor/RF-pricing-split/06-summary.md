# Summary: RF-pricing-split

End state met: price() reads line totals → tier factor → CouponPolicy → floor → tax → due date; no tier or coupon branches.
Steps: prc-01..04, one commit each. Net 14/14 GREEN after every step; sabotage caught 8/8.
Characterization tests: kept (PricingCharacterizationTest), renamed nothing.
Follow-ups: malformed PCT coupon throws NumberFormatException (pinned as-is) → ticket.
Compound: recalled 1 (coupon-after-tier, applied in prc-02: no tier branch in CouponPolicy) · lessons 0 · captured 0.
