# Contract: PROJ-42 Late fee for overdue invoices

Status: draft

## Summary

- **Business goal:** charge a late fee when an invoice is paid after its due date.
- **Actors:** finance (records the payment date), customer.
- **Inputs:** an Invoice (total, due date, customer tier), the payment date.
- **Outputs:** the late fee in money (2 decimals) and the amount due.
- **State changes:** none (calculation only; persisting the fee is out of scope).

## Business rules

| ID | Rule | Class | Basis |
| --- | --- | --- | --- |
| BR-001 | Paid after the due date → fee = 2% of the invoice total per started 30-day period overdue | EXPLICIT | story |
| BR-002 | Fee is capped at 10% of the invoice total | EXPLICIT | story |
| BR-003 | GOLD customers pay no late fee | EXPLICIT | story |
| BR-004 | Paid on or before the due date → no fee | EXPLICIT | story ("paying on the due date is not late") |
| BR-005 | Fee rounded to cents, HALF_UP | EXPLICIT | story |
| BR-006 | Amount due = invoice total + fee | INFERRED | the invoice total already includes tax (PricingService.price) |

## Validation

| ID | Rule | Class |
| --- | --- | --- |
| VAL-001 | Payment date is required | INFERRED |
| VAL-002 | Payment date before the issue date is rejected | EXPLICIT (Q1 answered 2026-12-13) |

## Error behavior

| ID | Condition | Expected behavior | Class |
| --- | --- | --- | --- |
| ERR-001 | payment date null | IllegalArgumentException("paidOn is required"), no fee computed | INFERRED |

## Backward compatibility

- PricingService.price and Invoice are unchanged.

## Explicitly out of scope

- Persisting the fee, notifying the customer, waiving fees, tax on the fee (Q2).

## Assumptions

- A1: days overdue = calendar days between dueOn and paidOn.

## Open questions

- Q1: answered — yes, reject with IllegalArgumentException.
- Q2: answered — no, the fee is not taxed.
