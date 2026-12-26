#!/usr/bin/env python3
"""Copy the sample shop to a new folder as its own git repo, optionally with planted mistakes on a branch.

  plant.py <new folder>              a clean copy, to try /story on
  plant.py <new folder> --mistakes   branch SHOP-7 with the mistakes that /prove and /impact must find

The answer key is in ANSWERS below. Do not show it to the agent that is being tested.
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SHOP = os.path.join(HERE, "..", "examples", "shop")
ANSWERS = [
    ("limit", "exactly 5,000 has no test (C4), and breaking >= into > is not caught"),
    ("test that cannot fail", "C2 only checks that the answer is not null"),
    ("skipped test", "C3 is @Disabled"),
    ("suppression", "// NOSONAR in DiscountPolicy.java"),
    ("new problems", "PMD: unused field and empty catch in DiscountPolicy.java"),
    ("old problem kept apart", "LegacyOrderExport.java has an old PMD problem that is not from this change"),
    ("broken caller", "OrderResponse.totalAmount became total: payment-service reads totalAmount"),
    ("unknown", "BankGateway.java builds its address at runtime: must be listed as not resolved"),
]
J = "order-service/src/main/java/com/acme/shop/order/"
T = "order-service/src/test/java/com/acme/shop/order/"
NEW = {
    J + "DiscountPolicy.java": '''package com.acme.shop.order;

import java.math.BigDecimal;

/** Ten percent off from 5,000 rupees; nothing for a blocked customer. */
public class DiscountPolicy {

    private static final BigDecimal FROM = new BigDecimal("5000");
    private int spare; // NOSONAR

    public BigDecimal discount(BigDecimal total, boolean blocked) {
        if (blocked) {
            return BigDecimal.ZERO;
        }
        try {
            return total.compareTo(FROM) >= 0 ? total.movePointLeft(1) : BigDecimal.ZERO;
        } catch (ArithmeticException e) {
        }
        return BigDecimal.ZERO;
    }
}
''',
    T + "DiscountPolicyTest.java": '''package com.acme.shop.order;

import static org.assertj.core.api.Assertions.assertThat;

import java.math.BigDecimal;
import org.junit.jupiter.api.Disabled;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;

class DiscountPolicyTest {

    private final DiscountPolicy policy = new DiscountPolicy();

    @ParameterizedTest(name = "SHOP-7 C1 {0} gives {1}")
    @CsvSource({"4999.99, 0", "6000.00, 600"})
    void discount(String total, String expected) {
        assertThat(policy.discount(new BigDecimal(total), false)).isEqualByComparingTo(expected);
    }

    @Test
    @DisplayName("SHOP-7 C2 a discount is given")
    void discountIsGiven() {
        assertThat(policy.discount(new BigDecimal("1"), false)).isNotNull();
    }

    @Test
    @Disabled
    @DisplayName("SHOP-7 C3 blocked customer gets nothing")
    void blocked() {
        assertThat(policy.discount(new BigDecimal("6000"), true)).isZero();
    }
}
''',
    "order-service/docs/stories/SHOP-7/story.md": '''# SHOP-7: discount

- Kind: new behaviour
- Size: small
- Status: build
- Contract approved: not needed: small
- Proof approved: no

## Story

| S | The story says | Becomes |
| --- | --- | --- |
| S1 | Orders from 5,000 get 10% off | R1, R2 |
| S2 | Blocked customers get nothing | R3 |

## Rules

| Rule | What must be true | From |
| --- | --- | --- |
| R1 | 10% off from 5,000 | S1 |
| R2 | the discount is never missing | S1 |
| R3 | a blocked customer gets 0 | S2 |

## Cases

| Case | Rule | When | Then | Test |
| --- | --- | --- | --- | --- |
| C1 | R1 | 4,999.99 and 6,000 | 0 and 600 | unit |
| C2 | R2 | any total | a value | unit |
| C3 | R3 | blocked, 6,000 | 0 | unit |
| C4 | R1 | exactly 5,000 | 500 | unit |
''',
}
EDITS = [(J + "OrderResponse.java", "BigDecimal totalAmount", "BigDecimal total"),
         (J + "OrderService.java", "saved.totalAmount()", "saved.total()"),
         (T + "OrderApiTest.java", '"$.totalAmount"', '"$.total"')]


def plant(dest, mistakes):
    if os.path.exists(dest):
        sys.exit(f"{dest} already exists: choose a new folder")
    shutil.copytree(SHOP, dest, ignore=shutil.ignore_patterns("build", ".gradle", ".service-map", ".DS_Store"))
    git = lambda *a: subprocess.run(["git", "-C", dest, "-c", "user.name=devflow-eval", "-c", "user.email=eval@localhost", "-c", "commit.gpgsign=false", *a], check=True, capture_output=True)
    git("init", "-q", "-b", "main")
    git("add", "-A")
    git("commit", "-q", "-m", "Sample shop")
    if mistakes:
        git("checkout", "-q", "-b", "SHOP-7")
        for f, t in NEW.items():
            p = os.path.join(dest, f)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding="utf-8") as h:
                h.write(t)
        for f, a, b in EDITS:
            p = os.path.join(dest, f)
            with open(p, encoding="utf-8") as h:
                s = h.read()
            assert s.count(a) == 1, (f, a)
            with open(p, "w", encoding="utf-8") as h:
                h.write(s.replace(a, b))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--mistakes"]
    if len(args) != 1 or args[0].startswith("-"):
        sys.exit(__doc__)
    plant(os.path.abspath(args[0]), "--mistakes" in sys.argv)
    print(f"Ready: {os.path.abspath(args[0])}")
