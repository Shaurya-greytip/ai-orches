package com.acme.shop.order;

import java.math.BigDecimal;

public record OrderResponse(long id, String customer, BigDecimal totalAmount, OrderStatus status) {
}
