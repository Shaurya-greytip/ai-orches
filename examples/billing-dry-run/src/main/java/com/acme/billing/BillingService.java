package com.acme.billing;

import java.time.LocalDate;
import java.util.List;

public class BillingService {
    private final CustomerDirectory directory;
    private final PricingService pricing;
    private final InvoiceRepository invoices;
    private long nextId = 1;

    public BillingService(CustomerDirectory directory, PricingService pricing, InvoiceRepository invoices) {
        this.directory = directory;
        this.pricing = pricing;
        this.invoices = invoices;
    }

    public synchronized Invoice bill(long customerId, List<LineItem> items, String coupon, LocalDate day) {
        Customer known = directory.get(customerId);
        Customer priced = new Customer(known.id(), known.name(), TierCache.tierOf(customerId));
        return invoices.save(pricing.price(nextId++, priced, items, coupon, day));
    }
}
