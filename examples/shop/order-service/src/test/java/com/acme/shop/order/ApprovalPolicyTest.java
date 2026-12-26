package com.acme.shop.order;

import static org.assertj.core.api.Assertions.assertThat;

import java.math.BigDecimal;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

class ApprovalPolicyTest {

    private final ApprovalPolicy policy = new ApprovalPolicy();

    @Test
    @DisplayName("TC-001 9,999.99 is confirmed")
    void belowLimit() {
        assertThat(policy.statusFor(new BigDecimal("9999.99"))).isEqualTo(OrderStatus.CONFIRMED);
    }

    @Test
    @DisplayName("TC-002 exactly 10,000 is confirmed")
    void atLimit() {
        assertThat(policy.statusFor(new BigDecimal("10000.00"))).isEqualTo(OrderStatus.CONFIRMED);
    }

    @Test
    @DisplayName("TC-003 10,000.01 waits for approval")
    void aboveLimit() {
        assertThat(policy.statusFor(new BigDecimal("10000.01"))).isEqualTo(OrderStatus.WAITING_FOR_APPROVAL);
    }
}
