package com.acme.billing;

import java.math.BigDecimal;

/** Applies a coupon code to an amount that already has the tier discount. */
final class CouponPolicy {
    private static final BigDecimal WELCOME_AMOUNT = new BigDecimal("10.00");

    private CouponPolicy() {}

    static BigDecimal apply(BigDecimal amount, String coupon) {
        if (coupon == null || coupon.isBlank()) {
            return amount;
        }
        if (coupon.equals("WELCOME10")) {
            return amount.subtract(WELCOME_AMOUNT);
        }
        if (coupon.startsWith("PCT")) {
            int pct = Integer.parseInt(coupon.substring(3));
            return amount.multiply(BigDecimal.ONE.subtract(BigDecimal.valueOf(pct).movePointLeft(2)));
        }
        throw new IllegalArgumentException("unknown coupon " + coupon);
    }
}
