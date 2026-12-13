package com.acme.billing;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.LocalDate;
import java.time.temporal.ChronoUnit;

/** Late fee for an invoice paid after its due date (PROJ-42). */
public class LateFeeCalculator {

    static final BigDecimal RATE_PER_PERIOD = new BigDecimal("0.02");
    static final BigDecimal CAP = new BigDecimal("0.10");
    static final int PERIOD_DAYS = 30;

    public LateFee lateFee(Invoice invoice, LocalDate paidOn) {
        if (paidOn == null) {
            throw new IllegalArgumentException("paidOn is required");
        }
        if (paidOn.isBefore(invoice.issuedOn())) {
            throw new IllegalArgumentException("paidOn " + paidOn + " is before the issue date " + invoice.issuedOn());
        }
        long daysLate = ChronoUnit.DAYS.between(invoice.dueOn(), paidOn);
        BigDecimal fee = BigDecimal.ZERO;
        if (daysLate > 0 && invoice.customer().tier() != Tier.GOLD) {
            long periods = (daysLate + PERIOD_DAYS - 1) / PERIOD_DAYS;
            BigDecimal rate = RATE_PER_PERIOD.multiply(BigDecimal.valueOf(periods)).min(CAP);
            fee = invoice.total().multiply(rate);
        }
        fee = fee.setScale(2, RoundingMode.HALF_UP);
        return new LateFee(fee, invoice.total().add(fee));
    }
}
