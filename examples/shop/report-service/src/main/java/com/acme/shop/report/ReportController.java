package com.acme.shop.report;

import java.math.BigDecimal;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class ReportController {

    private final SalesReport sales;

    public ReportController(SalesReport sales) {
        this.sales = sales;
    }

    @GetMapping("/reports/orders/total")
    public BigDecimal total() {
        return sales.confirmedTotal();
    }
}
