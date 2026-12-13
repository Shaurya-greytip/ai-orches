package com.acme.billing;

import static org.junit.Assert.assertEquals;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.List;
import org.junit.Test;

public class PricingServiceTest {
    private final PricingService pricing = new PricingService();
    private final LocalDate day = LocalDate.of(2026, 12, 1);

    @Test
    public void standardCustomerPaysListPricePlusTax() {
        Invoice inv = pricing.price(1, new Customer(1, "Ann", Tier.STANDARD),
                List.of(new LineItem("A", 2, new BigDecimal("50.00"))), null, day);
        assertEquals(new BigDecimal("118.00"), inv.total());
        assertEquals(day.plusDays(30), inv.dueOn());
    }

    @Test
    public void goldCustomerGetsTenPercentOff() {
        Invoice inv = pricing.price(2, new Customer(2, "Bo", Tier.GOLD),
                List.of(new LineItem("A", 1, new BigDecimal("100.00"))), null, day);
        assertEquals(new BigDecimal("106.20"), inv.total());
    }

    @Test(expected = IllegalArgumentException.class)
    public void emptyInvoiceIsRejected() {
        pricing.price(3, new Customer(3, "Cy", Tier.STANDARD), List.of(), null, day);
    }

    @Test
    public void bug17_goldWithPercentageCouponGetsTierDiscountOnce() {
        Invoice inv = pricing.price(4, new Customer(4, "Di", Tier.GOLD),
                List.of(new LineItem("A", 1, new BigDecimal("100.00"))), "PCT10", day);
        assertEquals(new BigDecimal("95.58"), inv.total());
    }

    @Test
    public void bug17_silverWithPercentageCouponKeepsTierDiscount() {
        Invoice inv = pricing.price(5, new Customer(5, "Ed", Tier.SILVER),
                List.of(new LineItem("A", 1, new BigDecimal("100.00"))), "PCT10", day);
        assertEquals(new BigDecimal("100.89"), inv.total());
    }
}
