---
title: "A cache warmed once at startup fails for records created after startup"
date: 2026-12-13
module: "billing"
problem_type: runtime_error
component: service_layer
severity: high
tags: ["cache", "startup", "customer", "tier"]
category: runtime-errors
ticket: INC-2026-12-13-billing-500
symptoms: ["IllegalStateException no tier cached for customer <id> for new customers only"]
root_cause: stale_cache
resolution_type: code_fix
---

## Problem
`TierCache.warm` loaded tiers once; `BillingService.bill` read only the cache.

## Symptoms
HTTP 500 when billing customers created after a deploy; existing customers fine.

## What Didn't Work
A restart re-warms the cache but new signups fail again minutes later.

## Solution
Revert BILL-88 (mitigation); BILL-91 bills from `CustomerDirectory` (`src/main/java/com/acme/billing/BillingService.java`, `bill`).

## Why This Works
The directory is the source of truth and always has new customers.

## Prevention
Any cache on a request path needs a miss path (load and store) or a refresh; a test must create a record after warm-up.
