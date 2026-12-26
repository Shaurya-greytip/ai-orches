package com.acme.shop.report;

import java.math.BigDecimal;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;

@Component
public class PaymentClient {

    private final RestClient http;

    public PaymentClient(@Value("${payment.base-url}") String baseUrl) {
        this.http = RestClient.builder().baseUrl(baseUrl).build();
    }

    public BigDecimal due(long orderId) {
        return http.get().uri("/payments/due/{id}", orderId).retrieve().body(BigDecimal.class);
    }
}
