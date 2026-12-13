# TC mapping: PROJ-42

| TC | Test class | Method |
| --- | --- | --- |
| TC-LF-C-001 | LateFeeCalculatorTest | tc_LF_C_001_paidOnDueDateHasNoFee |
| TC-LF-C-002 | LateFeeCalculatorTest | tc_LF_C_002_oneDayLateIsOnePeriod |
| TC-LF-C-003 | LateFeeCalculatorTest | tc_LF_C_003_thirtyDaysLateIsStillOnePeriod |
| TC-LF-C-004 | LateFeeCalculatorTest | tc_LF_C_004_thirtyOneDaysLateStartsASecondPeriod |
| TC-LF-C-005 | LateFeeCalculatorTest | tc_LF_C_005_feeIsCappedAtTenPercent |
| TC-LF-C-006 | LateFeeCalculatorTest | tc_LF_C_006_goldPaysNoFee |
| TC-LF-C-007 | LateFeeCalculatorTest | tc_LF_C_007_feeRoundsHalfUpToCents |
| TC-LF-V-001 | LateFeeCalculatorTest | tc_LF_V_001_missingPaymentDateIsRejected |
| TC-LF-V-002 | LateFeeCalculatorTest | tc_LF_V_002_paymentBeforeIssueDateIsRejected |

Gaps: none

## Traceability

BR-001 → TC-LF-C-002, 003, 004 → LateFeeCalculator.lateFee ✓
BR-002 → TC-LF-C-005 → LateFeeCalculator.lateFee (CAP) ✓
BR-003 → TC-LF-C-006 → LateFeeCalculator.lateFee (tier check) ✓
BR-004 → TC-LF-C-001 ✓ · BR-005 → TC-LF-C-007 ✓ · BR-006 → TC-LF-C-002 ✓
VAL-001 → TC-LF-V-001 ✓ · VAL-002 → TC-LF-V-002 ✓
Uncovered: none · Orphans: none
