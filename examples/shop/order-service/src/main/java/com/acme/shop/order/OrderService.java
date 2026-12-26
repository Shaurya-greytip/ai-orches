package com.acme.shop.order;

import com.acme.shop.common.Money;
import com.acme.shop.common.OrderCreated;
import java.math.BigDecimal;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class OrderService {

    private final OrderRepository repository;
    private final OrderEvents events;
    private final ApprovalPolicy approval = new ApprovalPolicy();

    public OrderService(OrderRepository repository, OrderEvents events) {
        this.repository = repository;
        this.events = events;
    }

    @Transactional
    public OrderResponse create(CreateOrderRequest request) {
        BigDecimal total = Money.rupees(request.totalAmount());
        OrderResponse saved = repository.save(
                new Order(request.customer(), total, approval.statusFor(total))).toResponse();
        events.created(new OrderCreated(saved.id(), saved.totalAmount()));
        return saved;
    }

    @Transactional(readOnly = true)
    public OrderResponse get(long id) {
        return repository.findById(id).orElseThrow(() -> new OrderNotFoundException(id)).toResponse();
    }
}
