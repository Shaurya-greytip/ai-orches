package com.acme.billing;

import static org.junit.Assert.assertEquals;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.List;
import org.junit.Test;

/** PROJ-42 locked test cases; each method name starts with its TC ID. */
public class LateFeeCalculatorTest {
    private static final LocalDate ISSUED = LocalDate.of(2026, 12, 1);
    private static final LocalDate DUE = LocalDate.of(2026, 12, 31);
    private final LateFeeCalculator calculator = new LateFeeCalculator();

    private static Invoice invoice(String total, Tier tier) {
        Customer c = new Customer(1, "Ann", tier);
        return new Invoice(1, c, List.of(new LineItem("A", 1, new BigDecimal(total))), null, ISSUED, DUE, new BigDecimal(total));
    }

    @Test
    public void tc_LF_C_001_paidOnDueDateHasNoFee() {
        LateFee f = calculator.lateFee(invoice("100.00", Tier.STANDARD), DUE);
        assertEquals(new BigDecimal("0.00"), f.fee());
        assertEquals(new BigDecimal("100.00"), f.amountDue());
    }

    @Test
    public void tc_LF_C_002_oneDayLateIsOnePeriod() {
        LateFee f = calculator.lateFee(invoice("100.00", Tier.STANDARD), DUE.plusDays(1));
        assertEquals(new BigDecimal("2.00"), f.fee());
        assertEquals(new BigDecimal("102.00"), f.amountDue());
    }

    @Test
    public void tc_LF_C_003_thirtyDaysLateIsStillOnePeriod() {
        assertEquals(new BigDecimal("2.00"), calculator.lateFee(invoice("100.00", Tier.STANDARD), DUE.plusDays(30)).fee());
    }

    @Test
    public void tc_LF_C_004_thirtyOneDaysLateStartsASecondPeriod() {
        assertEquals(new BigDecimal("4.00"), calculator.lateFee(invoice("100.00", Tier.STANDARD), DUE.plusDays(31)).fee());
    }

    @Test
    public void tc_LF_C_005_feeIsCappedAtTenPercent() {
        assertEquals(new BigDecimal("10.00"), calculator.lateFee(invoice("100.00", Tier.STANDARD), DUE.plusDays(400)).fee());
    }

    @Test
    public void tc_LF_C_006_goldPaysNoFee() {
        LateFee f = calculator.lateFee(invoice("100.00", Tier.GOLD), DUE.plusDays(90));
        assertEquals(new BigDecimal("0.00"), f.fee());
        assertEquals(new BigDecimal("100.00"), f.amountDue());
    }

    @Test
    public void tc_LF_C_007_feeRoundsHalfUpToCents() {
        assertEquals(new BigDecimal("2.01"), calculator.lateFee(invoice("100.25", Tier.STANDARD), DUE.plusDays(1)).fee());
    }

    @Test(expected = IllegalArgumentException.class)
    public void tc_LF_V_001_missingPaymentDateIsRejected() {
        calculator.lateFee(invoice("100.00", Tier.STANDARD), null);
    }

    @Test(expected = IllegalArgumentException.class)
    public void tc_LF_V_002_paymentBeforeIssueDateIsRejected() {
        calculator.lateFee(invoice("100.00", Tier.STANDARD), ISSUED.minusDays(1));
    }
}
