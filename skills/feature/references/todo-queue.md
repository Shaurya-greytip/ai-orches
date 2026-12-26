# Todo queue (Cursor plan rules)

When a Cursor plan is created for a TDD ticket, the YAML `todos` array **is** the execution queue. One human stop = one YAML todo.

Emit the full queue in the **first** plan. Slice ids may be drafts before the test lock; `slice-plan` refines them at `p07-impl-plan`. It does not invent the queue for the first time.

This overrides the usual "keep the plan to a handful of todos" default. A full story with fewer than about **15** todos is invalid; split it before showing the plan. A typical story has 25–40.

## Rules

1. Never merge two stops into one todo.
2. Never leave a stop only in the markdown body.
3. The body's slice table and the YAML `todos` array have the **same ids in the same order**.
4. One todo per agent turn applies from `p01-contract`, not only after RED.
5. Every todo `content` ends with the literal next id (the last one with `STOP — story complete after approval.`):

```text
"<id>: <one sentence of scope>. STOP — ask approval before <next-id>."
```

## Required skeleton

Replace `px` with the ticket's slicePrefix.

| Block | Todo ids (in order) | Never merge into |
| --- | --- | --- |
| Contract | `p01-contract`, `p02-recon`, `p03-test-strategy`, `p04-test-cases`, `p05-tc-review-gate`, `p06-tc-lock` | one "write the contract" todo |
| Plan | `p07-impl-plan`, `p08-plan-review-gate` | the contract block |
| Scaffold | `px-00-preflight`, `px-01-constants` (if needed), then one todo per DTO / model / repository / service-shell slice | one "scaffold" todo |
| Tests and RED | `p09-test-suite` (or one `px-NN-test-suite` per entity for large stories), `p10-tc-mapping`, `p11-red-baseline` | one "tests + RED" todo |
| Behavior | one `px-NN-<behavior>` per behavior: validator, each endpoint or operation, controller, security, aggregate, regression retarget | one "implement the feature" todo |
| Close-out | `p12-openapi`, `p13-regression`, `p14-traceability`, `p15-adversarial`, `p16-learnings`, `p17-quality-gate`, `p18-changelog` | one "final" todo |

`p18-changelog` is always last and never bundled with `p17-quality-gate`. `p16-learnings` comes before the gate so any new check it adds is verified by the gate.

## Invalid plan (never emit this)

```text
1. Contract + recon + test strategy + test cases
2. Lock + implementation plan
3. Test suite + RED baseline
4. Incremental implementation (all slices)
5. OpenAPI + regression + quality gate + changelog
```

That collapse is still wrong when the markdown body lists the real slices.

## Example YAML (shortened)

```yaml
todos:
  - id: p01-contract
    content: "p01-contract: Understand the requirement and write 01-contract.md. STOP — ask approval before p02-recon."
    status: pending
  - id: p02-recon
    content: "p02-recon: Inspect the codebase and write 02-recon.md. STOP — ask approval before p03-test-strategy."
    status: pending
  # ...
  - id: rot-07-validator
    content: "rot-07-validator: Implement request validation; expect TC-ROT-V-001..006 GREEN. STOP — ask approval before rot-08-create."
    status: pending
  # ...
  - id: p18-changelog
    content: "p18-changelog: Update CHANGELOG and post the final summary. STOP — story complete after approval."
    status: pending
```

## Self-check before presenting the plan

- [ ] YAML todo count equals the body's slice-table row count, same ids, same order.
- [ ] No todo contains two STOP gates.
- [ ] Scaffold, test suite, TC mapping and RED baseline are separate todos.
- [ ] OpenAPI, regression, traceability, adversarial review and learnings are separate todos.
- [ ] `p17-quality-gate` and `p18-changelog` are separate, changelog last.
- [ ] Every `content` but the last ends with `STOP — ask approval before <next-id>`.
