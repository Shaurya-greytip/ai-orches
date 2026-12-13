package com.acme.billing;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.List;

public record Invoice(long id, Customer customer, List<LineItem> items, String coupon,
                      LocalDate issuedOn, LocalDate dueOn, BigDecimal total) {}
