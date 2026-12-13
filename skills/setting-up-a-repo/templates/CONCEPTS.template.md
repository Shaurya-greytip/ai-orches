# Concepts

The words that mean something specific in this codebase. Copied to the repo root as `CONCEPTS.md`; every ai-orchestrator flow, the naming rule and Compound Engineering's recall read it. `/setting-up-a-repo` can seed it from your entities; captures add terms when a lesson hinged on one.

Rules: one sentence per definition (what it means here and how it differs from its neighbours); a second paragraph only for lifecycle or ownership rules; **bold** another defined term when you name it; dropped synonyms go on an *Avoid:* line. No class names, file paths, numbers, owners or dates: those change, the concept does not. Code names live in `.cursor/rules/naming-conventions.mdc`.

## Orders

**Order**: A customer's confirmed request to buy one or more items, created only after payment is authorised.
*Avoid: purchase, cart (a cart becomes an Order at checkout)*

**Settlement**: The payout of a **Merchant**'s collected funds for a period, net of refunds and fees.
*Avoid: payment, transfer*

## Parties

**Merchant**: The seller who lists items and receives **Settlements**.
*Avoid: vendor, seller, user*

**Customer**: The buyer who places **Orders**.
*Avoid: user, client*

## Flagged ambiguities

- "user" had been used for both **Customer** and staff accounts; these are distinct.

<!-- Replace the examples above with your own domain terms. -->
