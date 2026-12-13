package com.acme.billing;

import static org.junit.Assert.assertEquals;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.List;
import org.junit.Test;

/** characterization (RF-pricing-split): pins what PricingService.price does today. */
public class PricingCharacterizationTest {
    private final PricingService pricing = new PricingService();
    private final LocalDate day = LocalDate.of(2026, 12, 1);

    private Invoice price(Tier tier, int qty, String unit, String coupon) {
        return pricing.price(1, new Customer(1, "X", tier), List.of(new LineItem("A", qty, new BigDecimal(unit))), coupon, day);
    }

    @Test public void tenOrMoreUnitsOfOneSkuGetFivePercentOffThatLine() {
        assertEquals(new BigDecimal("112.10"), price(Tier.STANDARD, 10, "10.00", null).total());
    }

    @Test public void silverWithoutCouponGetsFivePercentOff() {
        assertEquals(new BigDecimal("112.10"), price(Tier.SILVER, 1, "100.00", null).total());
    }

    @Test public void welcomeCouponTakesTenOffAfterTierDiscount() {
        assertEquals(new BigDecimal("106.20"), price(Tier.STANDARD, 1, "100.00", "WELCOME10").total());
    }

    @Test public void discountsNeverMakeTheTotalNegative() {
        assertEquals(new BigDecimal("0.00"), price(Tier.STANDARD, 1, "5.00", "WELCOME10").total());
    }

    @Test public void unknownCouponIsRejectedWithItsCode() {
        try {
            price(Tier.STANDARD, 1, "100.00", "FREE");
        } catch (IllegalArgumentException e) {
            assertEquals("unknown coupon FREE", e.getMessage());
            return;
        }
        throw new AssertionError("expected IllegalArgumentException");
    }

    @Test(expected = NumberFormatException.class)
    public void malformedPercentageCouponFailsToParse() {
        price(Tier.STANDARD, 1, "100.00", "PCTx");
    }

    @Test public void goldPaysWithinFortyFiveDays() {
        assertEquals(day.plusDays(45), price(Tier.GOLD, 1, "100.00", null).dueOn());
    }

    @Test public void totalRoundsHalfUpToCents() {
        assertEquals(new BigDecimal("0.89"), price(Tier.STANDARD, 1, "0.75", null).total());
    }
}
