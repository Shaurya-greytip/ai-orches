package com.acme.shop.payment;

import org.springframework.cloud.openfeign.FeignClient;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;

@FeignClient(name = "order-service", url = "${clients.order.url}", path = "/orders")
public interface OrderClient {

    @GetMapping("/{orderId}")
    OrderView find(@PathVariable("orderId") long orderId);
}
