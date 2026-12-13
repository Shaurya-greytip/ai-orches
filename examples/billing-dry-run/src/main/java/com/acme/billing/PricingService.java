package com.acme.billing;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;

/** Prices invoices. Grew over time; nobody likes touching it. */
public class PricingService {

    static final BigDecimal TAX_RATE = new BigDecimal("0.18");

    public Invoice price(long invoiceId, Customer customer, List<LineItem> items, String coupon, LocalDate issuedOn) {
        if (items == null || items.isEmpty()) {
            throw new IllegalArgumentException("an invoice needs at least one item");
        }
        BigDecimal subtotal = BigDecimal.ZERO;
        List<LineItem> copy = new ArrayList<>();
        for (LineItem item : items) {
            subtotal = subtotal.add(lineTotal(item));
            copy.add(item);
        }
        BigDecimal discounted = subtotal.multiply(customer.tier().priceFactor());
        discounted = CouponPolicy.apply(discounted, coupon);
        if (discounted.signum() < 0) {
            discounted = BigDecimal.ZERO;
        }
        BigDecimal tax = discounted.multiply(TAX_RATE);
        BigDecimal total = discounted.add(tax).setScale(2, RoundingMode.HALF_UP);
        LocalDate due = issuedOn.plusDays(customer.tier().paymentTermDays());
        return new Invoice(invoiceId, customer, List.copyOf(copy), coupon, issuedOn, due, total);
    }

    /** Bulk rule: 10 or more units of one SKU get 5% off that line. */
    static BigDecimal lineTotal(LineItem item) {
        BigDecimal line = item.unitPrice().multiply(BigDecimal.valueOf(item.quantity()));
        return item.quantity() >= 10 ? line.multiply(new BigDecimal("0.95")) : line;
    }
}
