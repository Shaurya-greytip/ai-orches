package com.acme.shop.order;

import java.math.BigDecimal;

/** Orders over the limit wait for a manager. */
public class ApprovalPolicy {

    private static final BigDecimal LIMIT = new BigDecimal("10000");

    public OrderStatus statusFor(BigDecimal totalAmount) {
        return totalAmount.compareTo(LIMIT) > 0 ? OrderStatus.WAITING_FOR_APPROVAL : OrderStatus.CONFIRMED;
    }
}
