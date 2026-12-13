# Codebase Recon: PROJ-42

## Where the change lives

- **Relevant module:** com.acme.billing (single module)
- **Existing entry point:** none in this repo; BillingService.bill is the closest (src/main/java/com/acme/billing/BillingService.java:19)
- **Existing service:** PricingService.price (PricingService.java:15) computes `total` incl. tax; Invoice.dueOn set there (PricingService.java:56)
- **Existing repository:** InvoiceRepository (in memory)
- **Existing DTO / model:** records Invoice, Customer, LineItem; enum Tier
- **Existing validator:** none; validation is inline in record constructors (LineItem.java:6–8) and services (PricingService.java:16)
- **Exception handling:** IllegalArgumentException for bad input; no error codes
- **Transaction boundaries:** none (in memory)

## Tests today

- **Test patterns:** JUnit 4 unit tests, one test class per service (PricingServiceTest, BillingServiceTest); camelCase behavior names, no @DisplayName
- **Fixtures and builders:** none; records built inline
- **Mocks:** none
- **Integration and DB setup:** none

## Conventions observed

- **API conventions:** no HTTP layer in this repo
- **Naming:** *Service for logic, records for data, methods verb + noun (price, bill, save, find)
- **Concepts used:** Invoice, Tier, Customer from CONCEPTS.md; "late fee" is new (proposed term)
- **Written rules:** no CODING_STANDARDS.md

## Build and test commands (from AGENTS.md)

| Purpose | Command | Works? |
| --- | --- | --- |
| Compile | gradle --offline compileJava compileTestJava | yes |
| Scoped tests | gradle --offline test --tests '<fully.qualified.TestClass>' | yes |
| All tests | gradle --offline test --continue | yes |
| Quality gate | gradle --offline qualityGate | yes |

## Relevant learnings (from orch-curator recall)

- nothing recorded yet for billing; worth capturing if something surprises us

## Plan of attack

- **Reuse:** Invoice (total, dueOn, customer.tier)
- **Modify:** none
- **Create:** LateFeeCalculator (pure calculation), LateFeeCalculatorTest

## Potential architectural conflicts

- TierCache (TierCache.java) holds tiers globally; the fee must use invoice.customer().tier(), not the cache

## Contract adjustments proposed

- Add "Late fee" to CONCEPTS.md
- VAL-002 / Q1 and Q2 still need answers before p05
