package com.acme.shop.common;

import java.math.BigDecimal;
import java.math.RoundingMode;

/** Rupee amounts with two decimals. */
public final class Money {

    private Money() {
    }

    public static BigDecimal rupees(BigDecimal amount) {
        return amount.setScale(2, RoundingMode.HALF_UP);
    }
}
