package com.acme.shop.order;

import com.acme.shop.common.OrderCreated;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Component;

@Component
public class OrderEvents {

    private static final Logger LOG = LoggerFactory.getLogger(OrderEvents.class);

    private final KafkaTemplate<String, Object> kafka;
    private final String topic;
    private final boolean enabled;

    public OrderEvents(KafkaTemplate<String, Object> kafka,
            @Value("${shop.topics.order-created}") String topic,
            @Value("${shop.events.enabled}") boolean enabled) {
        this.kafka = kafka;
        this.topic = topic;
        this.enabled = enabled;
    }

    public void created(OrderCreated event) {
        if (enabled) {
            kafka.send(topic, String.valueOf(event.orderId()), event);
        } else {
            LOG.info("events off, not sent: {}", event);
        }
    }
}
