package com.acme.billing;

import java.util.Collection;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

public class InvoiceRepository {
    private final Map<Long, Invoice> store = new LinkedHashMap<>();

    public Invoice save(Invoice invoice) {
        store.put(invoice.id(), invoice);
        return invoice;
    }

    public Optional<Invoice> find(long id) {
        return Optional.ofNullable(store.get(id));
    }

    public Collection<Invoice> all() {
        return store.values();
    }
}
