package com.acme.shop.payment;

import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;

/** The bank's address is only known at runtime, so no scan can resolve this call. */
@Component
public class BankGateway {

    private final RestClient http = RestClient.create();

    public String status(String bankUrl, String reference) {
        return http.get().uri(bankUrl + "/status/" + reference).retrieve().body(String.class);
    }
}
