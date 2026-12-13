# Concepts

**Invoice** — a priced bill for one **Customer**: its line items, coupon, issue and due dates and the total including tax.
*Avoid:* bill, order.

**Line item** — one SKU on an **Invoice** with a quantity and a unit price.

**Tier** — a **Customer**'s loyalty level (STANDARD, SILVER, GOLD); it sets the tier discount and the payment term.
*Avoid:* level, plan.

**Coupon** — a code on an **Invoice** that lowers its price: a fixed amount (WELCOME10) or a percentage (PCTnn).
