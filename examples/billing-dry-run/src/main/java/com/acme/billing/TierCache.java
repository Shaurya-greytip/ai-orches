package com.acme.billing;

import java.util.HashMap;
import java.util.Map;

/** Tier lookups were slow (one remote call per invoice); warm them once at startup. */
public final class TierCache {
    private static final Map<Long, Tier> TIERS = new HashMap<>();

    private TierCache() {}

    public static void warm(CustomerDirectory directory) {
        for (Customer c : directory.all()) {
            TIERS.put(c.id(), c.tier());
        }
    }

    public static Tier tierOf(long customerId) {
        Tier t = TIERS.get(customerId);
        if (t == null) {
            throw new IllegalStateException("no tier cached for customer " + customerId);
        }
        return t;
    }
}
