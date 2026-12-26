package com.acme.shop.payment;

import java.math.BigDecimal;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/payments")
public class PaymentController {

    private final OrderClient orders;

    public PaymentController(OrderClient orders) {
        this.orders = orders;
    }

    @GetMapping("/due/{orderId}")
    public BigDecimal due(@PathVariable long orderId) {
        return orders.find(orderId).totalAmount();
    }
}
