package com.acme.billing;

import java.math.BigDecimal;

public enum Tier {
    STANDARD("1.00", 30), SILVER("0.95", 30), GOLD("0.90", 45);

    private final BigDecimal priceFactor;
    private final int paymentTermDays;

    Tier(String priceFactor, int paymentTermDays) {
        this.priceFactor = new BigDecimal(priceFactor);
        this.paymentTermDays = paymentTermDays;
    }

    /** Multiplier applied to the subtotal before coupons. */
    public BigDecimal priceFactor() { return priceFactor; }

    public int paymentTermDays() { return paymentTermDays; }
}
