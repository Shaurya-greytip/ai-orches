package com.acme.billing;

import static org.junit.Assert.assertEquals;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.List;
import org.junit.Test;

public class BillingServiceTest {
    @Test
    public void billsAKnownCustomer() {
        CustomerDirectory dir = new CustomerDirectory();
        dir.upsert(new Customer(7, "Dee", Tier.SILVER));
        TierCache.warm(dir);
        BillingService billing = new BillingService(dir, new PricingService(), new InvoiceRepository());
        Invoice inv = billing.bill(7, List.of(new LineItem("A", 1, new BigDecimal("100.00"))), null, LocalDate.of(2026, 12, 1));
        assertEquals(new BigDecimal("112.10"), inv.total());
    }
}
