# Incident artifacts

All in the incident folder. UTC times everywhere. No secrets, tokens or personal data in any file: redact before saving.

## Severity (default; AGENTS.md may name the team's own)

| Severity | Meaning | Example |
| --- | --- | --- |
| SEV1 | Critical: core service down for most users, data loss or corruption, security breach | checkout fails for everyone |
| SEV2 | Major: significant degradation or a key feature down for many users; no workaround | payments 30% failing |
| SEV3 | Minor: partial impact, a workaround exists, or a small group affected | export slow for large accounts |
| SEV4 | Low: cosmetic or internal-only, no customer impact | admin page error |

When unsure between two, pick the higher and lower it later.

## 01-incident.md

```markdown
# <ID>: <symptom in a few words>

Severity: SEVn · Status: investigating · Started: <UTC> · Detected: <UTC> (how: alert | customer | engineer)

## Impact
Who and how many · which features · data at risk? · money at risk?

## Recent changes (window <from>–<to>)
| Time (UTC) | Change | Where | Suspect? |
| --- | --- | --- | --- |

## Timeline
| Time (UTC) | Event |
| --- | --- |
```

Every turn that learns something adds a timeline line.

## 03-mitigation.md

```markdown
# Mitigation: <ID>

| Option | Fixes | Risk | Undo | Who can do it |
| --- | --- | --- | --- | --- |

Recommended: <option> — <why>
Deployed: <sha running in production> · Revert: <shas to revert, or none>
Decision (<UTC>): <option, by whom>
Done (<UTC>): <what was run, by whom> · mitigatedAt: <UTC>
Recovery confirmed (<UTC>): <metric back to normal, steady since>
```

Mitigation options to consider, fastest and safest first: roll back the deploy · turn the feature flag off · revert the config change · fail over or drain the bad instance or region · scale out · shed load or rate-limit the noisy client · pause the bad job or consumer · block the poisonous input · hotfix (last: it is new code under pressure).

## 05-postmortem.md (blameless)

```markdown
# Postmortem: <ID> — <title>

Severity · duration (start → mitigated → resolved) · authors · date

## Summary
<3–4 sentences anyone in the company can read>

## Impact
Users, requests, data, money, SLO budget used.

## Timeline (UTC)
Key moments only: start, detection, escalation, mitigation, recovery, resolution.

## Root cause and trigger
<from 04-root-cause.md, in plain words, with links>

## Contributing factors
- …

## Detection and response
Time to detect · time to mitigate · what helped · what slowed us down

## What went well / what went poorly / where we got lucky
- …

## Action items
| Action | Type | Owner | Due | Ticket |
| --- | --- | --- | --- | --- |
| <make it impossible or loud> | prevent | <name> | <date> | <link> |
```

Types: **prevent** (the failure cannot happen again), **detect** (an alert or check that would have fired sooner), **mitigate** (faster or safer recovery: a flag, a runbook, an automatic rollback), **process** (how the team works). Blameless: describe what the system allowed and what information people had, never who should have known better.

## Stakeholder update (on request)

```text
[<SEVn>] <ID> — <status: investigating | mitigating | monitoring | resolved> — <UTC>
Impact: <who is affected and how, in plain words>
Now: <what we are doing>
Next update: <UTC time>
```
