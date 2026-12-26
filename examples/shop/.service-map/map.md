# Service map

Made 2026-12-26T21:50 from `/Users/shauryapratapsinghtomar/Desktop/skill/ai-orchestrator/examples/shop`. 4 projects, 8 links.

Read from source text. A missing link means "not found", not "does not exist".

| Uses | Depends on | How | What | Where | How sure |
| --- | --- | --- | --- | --- | --- |
| payment-service | order-service | Kafka | `order.created` | payment-service/src/main/java/com/acme/shop/payment/OrderCreatedListener.java:14 | seen in code |
| payment-service | order-service | REST | `GET /orders/{}` | payment-service/src/main/java/com/acme/shop/payment/OrderClient.java:10 | seen in code |
| report-service | order-service | table | `orders` | report-service/src/main/java/com/acme/shop/report/SalesReport.java:11 | seen in code |
| report-service | payment-service | REST | `GET /payments/due/{}` | report-service/src/main/java/com/acme/shop/report/PaymentClient.java:18 | seen in code |
| order-service | report-service | table | `orders` | order-service/src/main/java/com/acme/shop/order/Order.java:13 | seen in code |
| order-service | shop-common | library | `shop-common 1.4.0` | order-service/build.gradle:17 | seen in code |
| payment-service | shop-common | library | `shop-common 1.4.0` | payment-service/build.gradle:15 | seen in code |
| report-service | shop-common | library | `shop-common 1.2.0` | report-service/build.gradle:13 | seen in code |

## Could not be resolved (1)

- **payment-service** · REST call · payment-service/src/main/java/com/acme/shop/payment/BankGateway.java:13 · `bankUrl + "/status/" + reference`

## Clones to check (4)

- order-service: not a git repo of its own, so its age is unknown
- payment-service: not a git repo of its own, so its age is unknown
- report-service: not a git repo of its own, so its age is unknown
- shop-common: not a git repo of its own, so its age is unknown
