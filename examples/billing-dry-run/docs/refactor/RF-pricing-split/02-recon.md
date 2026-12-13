# Recon: RF-pricing-split

map:       PricingService.price ← BillingService.bill (BillingService.java:21), PricingServiceTest (6 tests), BillingServiceTest (1)
depends:   Tier, Customer, LineItem, Invoice; TAX_RATE constant; no I/O, no clock
hidden:    coupon codes matched by string ("WELCOME10", prefix "PCT"); Integer.parseInt on the PCT suffix (non-numeric → NumberFormatException, not IllegalArgumentException's message)
coverage:  standard total ✓ PricingServiceTest.standardCustomerPaysListPricePlusTax · GOLD total ✓ goldCustomerGetsTenPercentOff · GOLD+PCT ✓ bug17_gold · SILVER+PCT ✓ bug17_silver · empty items ✓ emptyInvoiceIsRejected · due date STANDARD ✓ (first test)
           bulk 10+ units 5% — uncovered · SILVER without coupon — uncovered · WELCOME10 — uncovered · floor at zero — uncovered · unknown coupon — uncovered · malformed PCT — uncovered · GOLD due date +45 — uncovered · HALF_UP at .005 — uncovered
seams:     tier rate (PricingService.java:31–35), coupon block (:37–48), due date (:55)
hotspots:  order of discounts (tier → coupon → floor); scale of BigDecimal before setScale(2) at the end
invariants at risk: "unknown coupon" message (:46); totals to the cent (BigDecimal scale grows through multiplications)

Relevant learnings (orch-curator):
1. docs/solutions/logic-errors/coupon-applies-after-tier-discount.md · logic_error · billing
   insight: tier discount first, then the coupon, the same for every tier
   applies: the coupon extraction step must keep that order and add no tier branch
