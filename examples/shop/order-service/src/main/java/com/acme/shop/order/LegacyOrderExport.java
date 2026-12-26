package com.acme.shop.order;

/** Old code with an old PMD problem: it must never be blamed on a new change. */
public class LegacyOrderExport {

    private int unusedCounter;

    public String header() {
        return "id;customer;total";
    }
}
