package com.acme.billing;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/** Source of truth for customers (stands in for the customer service). */
public class CustomerDirectory {
    private final Map<Long, Customer> customers = new ConcurrentHashMap<>();

    public void upsert(Customer c) { customers.put(c.id(), c); }

    public Customer get(long id) {
        Customer c = customers.get(id);
        if (c == null) throw new IllegalArgumentException("unknown customer " + id);
        return c;
    }

    public Iterable<Customer> all() { return customers.values(); }
}
