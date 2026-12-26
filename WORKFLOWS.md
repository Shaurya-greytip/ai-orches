# Workflows: what you can do, with examples

Every workflow has a picture and an example. The examples use the sample shop in `examples/shop/` (order, payment and report service). They are shortened, and your own output will look a little different.

In the pictures, **yellow boxes are you**. Everything else runs by itself.

## Find yours

| I want to … | Type | You decide |
| --- | --- | --- |
| [build a story](#1-build-a-story) | `/story PROJ-123 <text>` | the page, then the proof |
| [make a small change](#2-make-a-small-change) | `/story <change>` | the proof |
| [fix a bug](#3-fix-a-bug) | `/story <what goes wrong>` | the proof |
| [clean up code](#4-clean-up-code) | `/story refactor <what>` | the steps, then the proof |
| [understand or try something](#5-understand-or-try-something) | `/story <question>` | nothing, or the limits of the experiment |
| [handle a production problem](#6-handle-a-production-problem) | `/story production: <what fails>` | how to stop the harm, then the proof |
| [get only the test cases](#7-get-only-the-test-cases) | `/story only the cases: <story>` | nothing is built |
| [write one rule test-first](#8-write-one-rule-test-first) | `/story test-first: <rule>` | the list of behaviours |
| [clarify or correct in the middle](#9-step-in-while-it-works) | just write it | whether to go on like that |
| [ask without interrupting](#10-ask-from-a-second-chat) | `/devflow-help <question>` | nothing changes |
| [undo, or write a part myself](#11-undo-take-over-or-get-it-unstuck) | `go back to slice 1`, `I'll do this slice myself` | what goes |
| [see which services are affected](#12-see-who-is-affected) | `/impact <change>` | nothing changes |
| [check finished code](#13-check-code-that-is-already-written) | `/prove` | what to do with the gaps |
| [review a pull request](#14-review-a-pull-request) | `/review-pr 42` | run it or not, and what is posted |
| [set up a service](#15-set-up-a-service-or-change-the-flow) | `/setup-repo` | every file it writes |

Not sure? Type `/story` and say it in your own words. It finds the kind of work by itself.

---

## 1. Build a story

```mermaid
flowchart TD
    A["/story PROJ-123 ..."] --> B["Reads the code<br/>and who calls it"]
    B --> C["One page: rules, contract,<br/>edge cases, slices"]
    C --> D["You: is this right?"]
    D -- "correct it" --> C
    D -- "approved" --> E["Build one slice,<br/>with its tests"]
    E --> F["You: read the report"]
    F -- "next" --> E
    F -- "this is wrong / clarify" --> E
    F -- "last slice done" --> G["Prove: all checks, real run,<br/>break the code on purpose"]
    G --> H["You: does the proof<br/>convince you?"]
    H -- "no" --> E
    H -- "approved" --> I["Commit or pull request,<br/>only if you ask"]
    classDef you fill:#ffe08a,stroke:#b8860b,color:#000
    class D,F,H you
```

**Example**

```text
You:  /story PROJ-123 Orders over ₹10,000 need a manager's approval.

It:   Goal: an order over ₹10,000 waits until a manager approves it.
      Contract: POST /orders → 201, status CONFIRMED or WAITING_FOR_APPROVAL
      Assumed:  exactly ₹10,000 needs no approval. Right?
      Question: may a manager approve their own order? I suggest no.
      9 cases, 2 slices. I stop after each slice.

You:  right, and no, not their own. approved

It:   Slice 1 of 2 is done: large orders wait for approval.
      Changed:  ApprovalPolicy.java (+12), 1 new test class
      Cases:    C1, C2, C3 passed. C3 failed first with CONFIRMED.
      Look at:  ApprovalPolicy.java:12, the comparison. This is the risky line.
      Assumed:  nothing
      Next:     slice 2, a manager can approve

You:  next
      …
It:   Ready. 9 of 9 cases passed. I broke 3 rules on purpose, and the tests noticed all 3.
      Not proven: two managers approving at the same moment on a real database.

You:  approved, commit it
```

The last slice does not stop for a report. It goes straight on to the proof.

## 2. Make a small change

One endpoint or rule, nothing breaks, no open question. The first approval is skipped.

```mermaid
flowchart LR
    A["/story ..."] --> B["Says goal, contract<br/>and cases in a few lines"] --> C["Builds and tests"] --> D["Proves"] --> E["You: approve?"]
    B -. "something is unclear" .-> F["You: the full page<br/>as in 1"]
    classDef you fill:#ffe08a,stroke:#b8860b,color:#000
    class E,F you
```

**Example**

```text
You:  /story add createdAt to the answer of GET /orders/{id}

It:   Small change: one new field in an answer, nobody breaks. 2 cases. Building it.
      …
      Ready. Real call: 200, "createdAt": "2026-12-26T10:15:00Z"
```

## 3. Fix a bug

A failing test comes first. It proves that the bug was really found.

```mermaid
flowchart TD
    A["/story the bug"] --> B["Write a test that shows it"]
    B --> C{"Fails with the<br/>reported value?"}
    C -- "cannot reproduce" --> D["You: give the<br/>missing facts"]
    D --> B
    C -- "yes" --> E["Find the cause,<br/>file and line"]
    E --> F["Same mistake elsewhere?"]
    F --> G["Smallest fix"]
    G --> H["Undo the fix on purpose:<br/>the test must fail again"]
    H --> I["You: approve the proof"]
    classDef you fill:#ffe08a,stroke:#b8860b,color:#000
    class D,I you
```

**Example**

```text
You:  /story PROJ-140 an order of exactly 5,000 gets no discount, it should get 10%

It:   Test written, it fails as reported: expected 500, was 0.
      Cause:     DiscountPolicy.java, ">" where the rule says "from 5,000"
      Elsewhere: searched for the same pattern, found nothing
      Fixed:     one character. All tests pass.
      Proof:     with the fix undone, the new test fails.
```

If the fix changes what callers see, it stops and asks first.

## 4. Clean up code

What callers see stays exactly the same.

```mermaid
flowchart TD
    A["/story refactor ..."] --> B["Tests that pin<br/>today's behaviour"] --> C["You: approve goal<br/>and steps"] --> D["One small step,<br/>all tests pass"]
    D --> D
    D --> E["Same answers<br/>before and after?"] --> F["You: approve"]
    classDef you fill:#ffe08a,stroke:#b8860b,color:#000
    class C,F you
```

**Example**

```text
You:  /story refactor PaymentService, every new payment type means four edits

It:   Goal:  a new payment type needs one new class.
      Today: 2 of 5 behaviours had no test. I added them.
      Steps: 1 extract an interface  2 move card  3 move bank transfer  4 remove the switch
      Found on the way: a refund of 0 is accepted. I leave it as it is and note it as a follow-up.
      Go on like this?
```

## 5. Understand or try something

```mermaid
flowchart TD
    A["/story a question"] --> B["Read code and history"]
    B --> C{"Does reading<br/>answer it?"}
    C -- "yes" --> D["Short answer,<br/>then file and line"]
    C -- "no" --> E["You: agree on what<br/>decides it, and a time limit"]
    E --> F["Try it in a throwaway copy"]
    F --> G["Answer and recommendation"]
    G --> H["Remove the copy"]
    classDef you fill:#ffe08a,stroke:#b8860b,color:#000
    class E you
```

**Examples**

```text
/story how does an order get from CREATED to SHIPPED?
/story why does payment-service retry three times?
/story would a cache make GET /orders/{id} faster? spend at most an hour
```

Rough code from an experiment is never merged. A good result starts a new `/story`.

## 6. Handle a production problem

First stop the harm, then find the cause. **It never touches production. You run those steps.**

```mermaid
flowchart TD
    A["/story production: ..."] --> B["Two or three ways to stop the harm,<br/>with cost and how to undo"]
    B --> C["You: choose and run it"]
    C --> D["You: paste logs<br/>and metrics"]
    D --> E["Cause: from trigger<br/>to symptom, with evidence"]
    E --> F["Fix as in 3:<br/>failing test first"]
    F --> G["You: approve the proof"]
    G --> H["What would have<br/>caught it earlier?"]
    classDef you fill:#ffe08a,stroke:#b8860b,color:#000
    class C,D,G you
```

**Example**

```text
You:  /story production: POST /orders gives 500 since the 14:00 release, about 1 in 5

It:   Stop the harm first:
      a) roll back to the version before 14:00. Undo: deploy again.  (my suggestion)
      b) switch the new approval check off. Large orders then pass without approval.
      You run it. Then paste one stack trace, without customer data.
```

## 7. Get only the test cases

For a refinement meeting, or to check a story before anyone builds it.

```mermaid
flowchart LR
    A["/story only the cases: ..."] --> B["Rules and contract"] --> C["Every kind of<br/>edge case checked"] --> D["List of cases<br/>and open questions"] --> E["Stops. Nothing is built"]
```

**Example**

```text
You:  /story only the cases: Orders over ₹10,000 need a manager's approval.

It:   | Case | When            | Then                  |
      | C1   | total 9,999.99  | CONFIRMED             |
      | C2   | total 10,000    | CONFIRMED (assumed)   |
      | C3   | total 10,000.01 | WAITING_FOR_APPROVAL  |
      Questions for the product owner: same request sent twice, one order or two?
```

Want it built afterwards? `/story PROJ-123` goes on from there.

## 8. Write one rule test-first

Strict TDD for one small piece, without a story file.

```mermaid
flowchart TD
    A["/story test-first: ..."] --> B["You: approve the<br/>list of behaviours"] --> C["Red: one test fails"] --> D["Green: least code<br/>that passes"] --> E["Tidy"]
    E -- "next behaviour" --> C
    E -- "list is finished" --> F["Break the code on purpose:<br/>do the tests notice?"]
    classDef you fill:#ffe08a,stroke:#b8860b,color:#000
    class B you
```

**Example**

```text
You:  /story test-first: free delivery from ₹999, but never for bulky items

It:   1  998.99 → 49     2  999 → 0     3  999.01 → 0     4  bulky, 5,000 → 49
      Question: is ₹999 before or after the discount?

You:  after. go

It:   1 of 4 · 998.99 costs 49 · red: expected 49, was 0 · green
      2 of 4 · 999 is free     · red: expected 0, was 49 · green
```

Say `stop after each` to go slower, or `whole suite first` to see all tests fail before any code is written.

---

## 9. Step in while it works

Just write in the chat that builds the story. There is no command to learn.

```mermaid
flowchart TD
    A["You write something"] --> B["Says how it understood you"]
    B --> C["Question"] --> C1["Answers.<br/>Changes nothing"]
    B --> D["Clarification"] --> D1["Shows which rules, cases<br/>and slices it changes"]
    D1 --> D2["You: go on like this?"]
    D2 -- "yes" --> D3["Page, then failing test,<br/>then code"]
    B --> E["Correction"] --> E1["Is the code, the case<br/>or the story wrong?"]
    E1 --> E2["Failing test, then fix"]
    B --> F["New wish"] --> F1["You: this story,<br/>or its own?"]
    B --> G["Wait"] --> G1["Stops. Says what<br/>is half done"]
    C1 --> Z["Goes on where it was"]
    D3 --> Z
    E2 --> Z
    F1 --> Z
    classDef you fill:#ffe08a,stroke:#b8860b,color:#000
    class A,D2,F1 you
```

**Example: a clarification**

```text
You:  by "manager" I mean anyone with the role SUPERVISOR

It:   Understood. That changes rule R3 and cases C6 and C7.
      Slice 1 is not reached. Slice 2 is built already and must be opened again.
      Go on like this?

You:  yes
```

**Example: a correction**

```text
You:  this is wrong: approving twice must give 409

It:   The code does what case C8 says (200). So the case is wrong, not the code.
      C8 old: second approval → 200     new: second approval → 409
      Is the new line right? Then I write the failing test first.
```

**The requirement itself changed?** Write `the requirement changed: the limit is now ₹15,000`. It shows old → new, asks for your approval again, and then changes tests and code.

## 10. Ask from a second chat

The second chat only reads, so the first one keeps working undisturbed.

```mermaid
sequenceDiagram
    actor You
    participant A as Chat 1: /story
    participant B as Chat 2: /devflow-help
    You->>A: next
    activate A
    Note over A: builds slice 2
    You->>B: why is OrderService.java:42 there?
    B-->>You: slice 1, case C3, rule R1, and the sentence in the story
    You->>B: C3 should be 409. Leave a note
    B-->>You: noted
    A-->>You: slice 2 is done, and here is your note
    deactivate A
    You->>A: yes, change it
```

| Ask | You get |
| --- | --- |
| `/devflow-help` | done, left, waiting for you, what you can say next |
| `/devflow-help why OrderService.java:42` | the slice, case, rule and story sentence behind that line |
| `/devflow-help debug C3` | the test, the command to run or debug it, places for a breakpoint |
| `/devflow-help what did slice 2 change?` | its files, cases and tests |
| `/devflow-help what changes if I clarify C3?` | the rules, cases and slices it reaches |

Run a test yourself only when the building chat has stopped. Two builds in one folder disturb each other.

## 11. Undo, take over, or get it unstuck

```mermaid
flowchart TD
    A["Slice 2"] --> B["You: what now?"]
    B -- "go back to slice 1" --> C["Shows what would go"] --> D["You: sure?"] -- "yes" --> E["Files as after slice 1.<br/>A copy of the rest is kept"]
    B -- "I'll do this slice myself" --> F["You: write the code"] --> G["It checks your code<br/>like its own"]
    A -- "three tries failed" --> H["Stops: what is wrong, evidence,<br/>what it tried, your choices"] --> B
    classDef you fill:#ffe08a,stroke:#b8860b,color:#000
    class B,D,F you
```

**Example: stuck**

```text
It:   Stuck in slice 2, case C4.
      What is wrong:  the order is saved although payment-service answers 503
      Evidence:       OrderServiceTest.java:88, expected 0 rows, was 1
      What I tried:   1) … 2) … 3) …
      You can choose: a) call the payment before saving (my suggestion)
                      b) save as PENDING and clean up later
                      c) you do this slice yourself
```

**Chat closed, or a new day?** `/story PROJ-123` in a new chat goes on where it stopped. Everything is in `story.md`.

---

## 12. See who is affected

Keep the services cloned in one folder. It reads them all and changes none.

```mermaid
flowchart LR
    A["/impact rename totalAmount"] --> B["Reads all cloned services"]
    B --> C["REST calls"] --> G["Who breaks,<br/>file and line, how sure"]
    B --> D["Kafka and RabbitMQ"] --> G
    B --> E["Shared tables"] --> G
    B --> F["Shared libraries"] --> G
    G --> H["Safe order:<br/>add, move callers, remove"]
```

**Example**

```text
You:  /impact rename totalAmount to total in GET /orders/{id}
```

| Service | Where | What happens | How sure |
| --- | --- | --- | --- |
| payment-service | `OrderClient.java:10` | **breaks**: it reads `totalAmount` | seen in code |
| payment-service | `BankGateway.java:13` | address only known at runtime | **ask the team** |

```text
Safe order: 1 order-service sends both fields   2 payment-service reads total   3 remove totalAmount
```

## 13. Check code that is already written

Also for code you wrote by hand, without a story.

```mermaid
flowchart TD
    A["/prove"] --> B["All tests and<br/>quality tools"] --> C["Which case<br/>has no test?"] --> D["Break the code<br/>on purpose"] --> E["Real calls to the<br/>running service"] --> F["Who else<br/>is affected?"] --> G["You: ready or not,<br/>and what is not proven"]
    classDef you fill:#ffe08a,stroke:#b8860b,color:#000
    class G you
```

**Example**

```text
You:  /prove

It:   Not ready: no test notices when the limit moves from 10,000 to 10,000.01.
      Checks:     tests 84 passed · Checkstyle 0 new · PMD 1 new · SpotBugs 0 new
      Real run:   POST /orders → 201, unknown product → 404
      Not proven: Sonar was not run
```

## 14. Review a pull request

```mermaid
flowchart TD
    A["/review-pr 42"] --> B["Summary and risks"]
    B --> C["You: run it here,<br/>or read only?"]
    C --> D["Same checks as your own work,<br/>in a separate copy"]
    D --> E["A suspected problem gets<br/>a failing test"]
    E -- "shown" --> F["Blocking comment"]
    E -- "not shown" --> G["A question"]
    F --> H["You: edit the comments"]
    G --> H
    H --> I["You: post, or don't post"]
    classDef you fill:#ffe08a,stroke:#b8860b,color:#000
    class C,H,I you
```

**Example**

```text
It:   Blocking  OrderController.java:31  an unknown id gives 500 instead of 404.
                Shown by a test: expected 404, was 500.
      Question  Why was the check for a blocked customer removed?
      Not checked: the database migration.
      Post it, post as comments only, or don't post?
```

## 15. Set up a service, or change the flow

```mermaid
flowchart LR
    A["/setup-repo"] --> B["Finds build, test and<br/>quality commands"] --> C["You: approve<br/>each file"] --> D["AGENTS.md and<br/>one rule file"]
    D --> E["Optional: checks for mistakes<br/>that happened here twice"]
    classDef you fill:#ffe08a,stroke:#b8860b,color:#000
    class C you
```

Your team works differently? Add lines under `### Our way` in `AGENTS.md`:

```text
Pace: approvals
Whole test suite first
No SpotBugs
```

| Pace | It stops |
| --- | --- |
| `step` | when the failing tests are written, and after every slice |
| `slice` (default) | after every slice |
| `approvals` | only for the page and the proof |

For one story only, say it in the chat: `pace: approvals`.

---

## How they fit together

You start with `/story`. It uses `/impact` and `/prove` by itself, when it knows enough:

```mermaid
flowchart TD
    A["/story: you say what you want"] --> B["Read the story and the code:<br/>which endpoint, event or table is touched?"]
    B --> C["Impact, first look:<br/>who uses it today?"]
    C --> D["Contract: the exact change,<br/>old and new"]
    D --> E["Impact, exact:<br/>who breaks because of it?"]
    E --> F["You: approve the page,<br/>with the services that break"]
    F --> G["Build in slices"]
    G --> H["Prove, with impact again:<br/>did the code change<br/>more than we agreed?"]
    H --> I["You: approve the proof"]
    classDef you fill:#ffe08a,stroke:#b8860b,color:#000
    class A,F,I you
```

| Impact is checked | What is known then | It answers |
| --- | --- | --- |
| after reading the story | the endpoint: `GET /orders/{id}` | payment-service and report-service use it |
| after the contract | the exact change: `totalAmount` becomes `total` | payment-service breaks, report-service is safe |
| after the code | the real diff | only the agreed field changed, or something else did too |

**When do I type `/impact` myself?** When you already know the change but have no story: "what if I rename this field?", "who uses this table?", or before you estimate a ticket. If you don't know what would change yet, start with `/story`.

The others stand beside this: `/setup-repo` once per service, `/devflow-help` at any time from any chat, `/review-pr` for someone else's work, and `/prove` alone for code you wrote by hand.

**Always true:** only your clear yes approves · "not run" is never called a pass · nothing runs against production · nothing is committed, pushed or posted unless you ask.
