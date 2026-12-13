package com.acme.billing;

import java.math.BigDecimal;

public record LineItem(String sku, int quantity, BigDecimal unitPrice) {
    public LineItem {
        if (quantity <= 0) throw new IllegalArgumentException("quantity must be positive");
        if (unitPrice.signum() < 0) throw new IllegalArgumentException("unitPrice must not be negative");
    }
}
