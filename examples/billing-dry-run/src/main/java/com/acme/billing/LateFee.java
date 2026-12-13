package com.acme.billing;

import java.math.BigDecimal;

/** The late fee on an invoice and the amount due with it. */
public record LateFee(BigDecimal fee, BigDecimal amountDue) {}
