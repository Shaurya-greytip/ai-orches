# DevFlow

Commands for Cursor that help you change Spring Boot services without surprises.

```text
   you say what you want
            │
            ▼
     AGREE on one page  ◄── you approve
            │
            ▼
   BUILD in small slices ◄── you see a report after each one
            │
            ▼
     PROVE that it works ◄── you approve
```

That is all of it. You decide twice, and look in between as closely as you like.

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

**3. It builds**, slice by slice, and reports after each one:

```text
Slice 1 of 2 is done: large orders wait for approval.
Changed:  ApprovalPolicy.java (+12), 1 new test class
Cases:    C1, C2, C3 passed. C3 failed first with CONFIRMED.
Look at:  ApprovalPolicy.java:12, the comparison. This is the risky line.
Assumed:  nothing
Next:     slice 2, the answer callers see
```

Say `next`, or `this is wrong: …`. Want fewer stops? Say `pace: approvals`.

**4. It proves.** This is what you can show your manager:

| Story says | Rule | Cases | Ran and passed | Caught a deliberate break |
| --- | --- | --- | --- | --- |
| Orders over ₹10,000 need approval | R1 | C1, C2, C3 | 3 of 3 | yes: `>` changed to `>=` |

The last column is the important one. The code was broken on purpose, and a test noticed. A test that never fails protects nothing.

**5. You approve.** It commits or opens a pull request only if you ask.

## The commands

**See every workflow as a picture, with an example: [WORKFLOWS.md](WORKFLOWS.md).**

**Two for every day:**

| Type | When |
| --- | --- |
| `/story <anything>` | Any work: a story, bug, refactor, experiment or production problem |
| `/devflow-help` | Where am I: done, left, waiting for me. With a question: ask anything, from any chat, without disturbing the work |

**The others, when you need just that:**

| Type | When |
| --- | --- |
| `/impact <change>` | "If I rename this field, who breaks?" |
| `/prove` | "Is this ready?" Also for code you wrote by hand |
| `/review-pr <number>` | Someone else's pull request, with the same checks |
| `/setup-repo` | Once per service |

## Step in at any time

Just write, in the middle of the work, in your own words. It says first what your words change, and waits:

```text
You:  by "customer" I mean the company, not the person who orders

It:   Understood. That changes rule R2 and case C4 (limit per company, was per person).
      Slice 1 is built already and must be opened again. Slice 2 is not reached.
      Go on like this?
```

A question gets an answer and changes nothing. A correction gets a failing test first. A new wish: in this story, or its own? Afterwards it goes on where it was.

## You stay in control

| You think | Do this |
| --- | --- |
| What is it doing right now? | `/devflow-help`, in this or another chat |
| I have a question, but don't want to interrupt | Open a second chat: `/devflow-help …`. It only reads. It can leave a note that the building chat picks up at its next stop |
| Why is this line here? | `/devflow-help why OrderService.java:42` → slice, case, rule, and the sentence in the story |
| How do I debug this? | `/devflow-help debug C3` → the test, the command, and where to put a breakpoint |
| This is wrong | `this is wrong: …`. It finds out whether the code, the case or the story is wrong, and shows it with a test before it fixes it |
| Undo that | `go back to slice 1`. It shows first what would go, and keeps a copy |
| I'll write this part myself | `I'll do this slice myself`. It checks your code like its own |
| Our team works differently | One line under "Our way" in `AGENTS.md` |

When it cannot solve something, it stops after three tries and says what is wrong, the evidence, what it tried, and your choices. More: [the guide](skills/devflow-help/references/guide.md).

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
| `skills/` | the commands, and `_shared/` with the Java notes they read |
| `agents/` | the four helpers: planner, builder, checker, reviewer |
| `examples/shop/` | three small services and a library to try it on |
| `evals/` | the test for real Cursor |
| `tests/` | checks of this repo: `make test` |
| `original/`, `examples/billing-dry-run/`, `MATURITY.md` | history from version 1 |
