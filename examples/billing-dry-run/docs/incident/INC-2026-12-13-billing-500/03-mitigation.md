# Mitigation: INC-2026-12-13-billing-500

| Option | Fixes | Risk | Undo | Who can do it |
| --- | --- | --- | --- | --- |
| Revert BILL-88 (4792b67) and deploy | all new customers | tier lookups slow again | redeploy v2.31.0 | on-call |
| Restart billing-api (re-warms cache) | customers created so far | new signups fail again within minutes | none needed | on-call |

Recommended: revert BILL-88 — it removes the cause; the restart only resets it.
Deployed: 4792b67 (v2.31.0) · Revert: 4792b67
Decision (2026-12-13T10:20Z): revert, by on-call (Asha)
Done (2026-12-13T10:41Z): hotfix/INC-2026-12-13-billing-500-revert built and deployed as v2.31.1 by Asha · mitigatedAt: 10:41Z
Recovery confirmed (2026-12-13T10:55Z): 5xx back to 0.1%, steady 15 min
