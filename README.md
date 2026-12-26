# DevFlow

Five commands for Cursor that help you change Spring Boot services without surprises.

```text
   you say what you want
            │
            ▼
     AGREE on one page  ◄── you approve
            │
            ▼
   BUILD in small slices
            │
            ▼
     PROVE that it works ◄── you approve
```

That is all of it. You decide twice; the work in between runs by itself.

## The idea

**Spec the edge, test the behaviour, let tools guard the shape, run it to prove it.**

- **Spec the edge.** What callers see (paths, fields, status codes, rules) is agreed first, because it is expensive to change later.
- **Test the behaviour.** Every rule gets tests, written with its slice of code. Bugs always start with a failing test.
- **Let tools guard the shape.** The compiler, Checkstyle, PMD and SpotBugs find what tools can find. Nobody writes tests for getters.
- **Run it.** The service is started and called like a client would call it.

## One story, start to end

You type:

```text
/story PROJ-123 Orders over ₹10,000 need a manager's approval.
```

**1. It asks what the story forgot.** Is exactly ₹10,000 over the limit? What does the caller see while an order waits?

**2. It shows you one page.** The rules, the contract, and the edge cases:

| Edge case | `POST /orders` |
| --- | --- |
| Limits | 9,999.99 → confirmed · 10,000 → confirmed · 10,000.01 → waits |
| Duplicate | question for you: same request twice, one order or two? |
| Dates | n/a: no date in this request |

No box may stay empty. You approve, or correct it.

**3. It builds**, one slice after the other, each with its tests.

**4. It proves.** This is what you can show your manager:

| Story says | Rule | Cases | Ran and passed | Caught a deliberate break |
| --- | --- | --- | --- | --- |
| Orders over ₹10,000 need approval | R1 | C1, C2, C3 | 3 of 3 | yes: `>` changed to `>=` |

The last column is the important one. The code was broken on purpose, and a test noticed. A test that never fails protects nothing.

**5. You approve.** It commits or opens a pull request only if you ask.

## The five commands

| Type | When |
| --- | --- |
| `/story <anything>` | A story, bug, refactor, question or production problem. Alone, it shows where you are. |
| `/impact <change>` | "If I rename this field, who breaks?" |
| `/prove` | "Is this ready?" Also for code you wrote by hand. |
| `/review-pr <number>` | Someone else's pull request, with the same checks. |
| `/setup-repo` | Once per service. |

## Many services? Ask `/impact`

Keep your services cloned in one folder. `/impact` reads them and finds who uses what: REST calls, Kafka and RabbitMQ messages, shared tables, shared libraries.

| Service | Where | What happens | How sure |
| --- | --- | --- | --- |
| payment-service | `OrderClient.java:10` | **breaks**: it reads `totalAmount` | seen in code |
| report-service | `SalesReport.java:11` | same table, check the column | seen in code |
| payment-service | `BankGateway.java:13` | address only known at runtime | **ask the team** |

It never says "no impact". It says what it found, and what it could not follow.

## Start

```bash
./install.sh
```

Restart Cursor, open a service, type `/setup-repo`. More: [INSTALL.md](INSTALL.md). To test it on your own machine: [evals/CURSOR_PROMPT.md](evals/CURSOR_PROMPT.md).

## Good to know

- **It cannot prove that every edge case is covered.** Nothing can. It shows every gap and assumption, so you decide.
- **It never** commits, pushes, posts, touches production, or weakens a test by itself.
- **Quality tools:** it uses those your build has, and counts only problems your change added. Sonar is optional.
- **Models:** it asks once which model to use, and never switches by itself.

## What is where

| Folder | Holds |
| --- | --- |
| `skills/` | the five commands, and `_shared/` with the Java notes they read |
| `agents/` | the four helpers: planner, builder, checker, reviewer |
| `examples/shop/` | three small services and a library to try it on |
| `evals/` | the test for real Cursor |
| `tests/` | checks of this repo: `make test` |
| `original/`, `examples/billing-dry-run/`, `MATURITY.md` | history from version 1 |
