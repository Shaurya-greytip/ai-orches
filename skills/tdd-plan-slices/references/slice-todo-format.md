# 05-plan.md format

## Slice table

List **every** todo, phases included, so the table and the Cursor YAML todos are the same list.

| # | Todo id | Kind | Scope (one line) | Expected GREEN | Cumulative GREEN |
| --- | --- | --- | --- | --- | --- |
| 1 | p01-contract | phase | Requirement contract | – | – |
| … | … | … | … | … | … |
| 9 | rot-00-preflight | scaffold | Build compiles, baseline suite recorded | 0 | 0 / N |
| … | … | … | … | … | … |
| 17 | rot-07-service-create | behavior | Create a rotation | 3 | 13 / N |
| … | … | … | … | … | … |
| 30 | p18-changelog | close-out | CHANGELOG + final summary | – | N / N |

Kind: `phase` | `scaffold` (structure only, before RED) | `tests` | `behavior` | `close-out`.
This table and the Cursor YAML todos have the same ids in the same order. Put the YAML `todos:` block at the end of this file as well (in a ```yaml fence), so the checker can compare them.

## Slice detail (one block per slice)

```text
Todo ID:       rot-07-service-create
Scope:         Implement creation behavior.
Files:         ShiftRotationService.java, ShiftRotationServiceTest.java
Purpose:       Persist a valid rotation and return its ID.
Dependencies:  rot-05-repository-impl, rot-06-validator
Expected GREEN:
               TC-ROT-C-001, TC-ROT-C-002, TC-ROT-C-003
Intentionally still RED:
               update tests, delete tests, bulk tests
Out of scope:  update, delete, controller redesign
Expected file count: 2
Known traps:   docs/solutions/logic-errors/soft-deleted-rotations.md   (or none)
Risk:          MEDIUM
```

## Names section

Every name the scaffolding will create. Approved at p08; scaffolding uses these exactly.

| Kind | Name | Purpose | CONCEPTS.md term |
| --- | --- | --- | --- |
| Request DTO | CreateShiftRotationRequest | POST body | Shift rotation |
| Response DTO | ShiftRotationResponse | | |
| Entity | ShiftRotation | | |
| Service method | ShiftRotationService.createRotation | | |
| Endpoint | POST /shift-rotations | | |
| Exception | ShiftRotationNotFoundException | 404 | |

Check before presenting:

- [ ] Follows the naming conventions recorded in 02-recon.md, the naming rule and CODING_STANDARDS.md.
- [ ] Uses CONCEPTS.md terms, not synonyms.
- [ ] No vague names: Data, Info, Manager, Helper, Util, Processor, result, temp, obj.
- [ ] Methods are verb + business noun; booleans start with is / has / can.

## Coverage check

```text
Locked TCs: N
Assigned to a behavior slice: N
Unassigned: <list or none>
```
