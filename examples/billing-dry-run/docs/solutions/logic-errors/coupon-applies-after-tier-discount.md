---
title: "Percentage coupons apply after the tier discount, the same way for every tier"
date: 2026-12-13
module: "billing"
problem_type: logic_error
component: service_layer
severity: high
tags: ["pricing", "coupon", "tier", "discount"]
category: logic-errors
ticket: BUG-17
symptoms: ["GOLD invoice with a PCT coupon billed about 10% too low", "SILVER invoice with a PCT coupon billed without the tier discount"]
root_cause: logic_error
resolution_type: code_fix
---

## Problem
The percentage-coupon branch of `PricingService.price` treated tiers differently.

## Symptoms
GOLD with PCT10 on 100.00 billed 86.02 instead of 95.58; SILVER lost its 5%.

## What Didn't Work
Nothing was tried before the trace; the tier-specific branch looked intentional and nobody questioned it.

## Solution
Tier discount first, then the coupon, with no tier branch in the coupon code (`src/main/java/com/acme/billing/PricingService.java`, `price`). Pinned by `src/test/java/com/acme/billing/PricingServiceTest.java` (`bug17_*`).

## Why This Works
Discounts compose in one order for every customer, so a new tier cannot change how coupons behave.

## Prevention
The two `bug17_*` tests hold the rule. When adding a tier or a coupon type, add a test that combines it with the other.
