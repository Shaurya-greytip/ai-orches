package com.acme.shop.payment;

import com.acme.shop.common.OrderCreated;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;

@Component
public class OrderCreatedListener {

    private static final Logger LOG = LoggerFactory.getLogger(OrderCreatedListener.class);

    @KafkaListener(topics = "${payment.topics.orders}", groupId = "payment")
    public void on(OrderCreated event) {
        LOG.info("payment due for order {}", event.orderId());
    }
}
