package com.acme.shop.order;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;

@SpringBootTest
@AutoConfigureMockMvc
class OrderApiTest {

    @Autowired
    private MockMvc mvc;

    @Test
    @DisplayName("TC-004 creating an order returns 201 and its status")
    void create() throws Exception {
        mvc.perform(post("/orders").contentType(MediaType.APPLICATION_JSON)
                        .content("{\"customer\":\"Asha\",\"totalAmount\":250.00}"))
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.totalAmount").value(250.00))
                .andExpect(jsonPath("$.status").value("CONFIRMED"));
    }

    @Test
    @DisplayName("TC-005 a missing customer returns 400")
    void missingCustomer() throws Exception {
        mvc.perform(post("/orders").contentType(MediaType.APPLICATION_JSON)
                        .content("{\"totalAmount\":250.00}"))
                .andExpect(status().isBadRequest());
    }

    @Test
    @DisplayName("TC-006 an unknown order returns 404")
    void unknown() throws Exception {
        mvc.perform(get("/orders/999999")).andExpect(status().isNotFound());
    }
}
