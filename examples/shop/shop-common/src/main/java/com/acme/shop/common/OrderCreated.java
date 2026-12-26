package com.acme.shop.common;

import java.math.BigDecimal;

/** Sent on the order.created topic. */
public record OrderCreated(long orderId, BigDecimal totalAmount) {
}
