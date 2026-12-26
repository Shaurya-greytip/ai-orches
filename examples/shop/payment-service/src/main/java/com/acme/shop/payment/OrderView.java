package com.acme.shop.payment;

import java.math.BigDecimal;

public record OrderView(long id, BigDecimal totalAmount, String status) {
}
