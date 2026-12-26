package com.acme.shop.report;

import java.math.BigDecimal;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

/** Reads the order service's table directly. */
@Repository
public class SalesReport {

    private static final String TOTAL = """
            select coalesce(sum(o.total_amount), 0)
            from orders o
            where o.status = 'CONFIRMED'
            """;

    private final JdbcTemplate jdbc;

    public SalesReport(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    public BigDecimal confirmedTotal() {
        return jdbc.queryForObject(TOTAL, BigDecimal.class);
    }
}
