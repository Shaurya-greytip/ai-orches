# Testing DevFlow in real Cursor

For the work laptop. Clone this repo, run `./install.sh`, restart Cursor, open **your services folder**, switch to Agent mode, and paste the prompt below. Replace the two paths first.

Allow about an hour of your time, over one or two days. It stops after each part. You can do part A today and the rest later.

Check your company's rules before you share the scorecard outside.

---

```text
You are testing DevFlow, a set of six Cursor commands. Be a strict tester, not a fan: a failure you report is worth more than a pass you assume.

DevFlow repo:     <path to the cloned repo>
Services folder:  <path to the folder with my cloned services>

RULES
- Copy <DevFlow repo>/evals/scorecard.md to a new folder ~/devflow-eval/ and fill it in as you go.
- The scorecard holds NO company code, service names, class names, URLs, table names, ticket numbers or people. Write "service 1", "a Kafka listener". Before each stop, read it again and remove any that slipped in.
- Parts A and B change nothing in my services: no edit, no pull, no fetch, no checkout, no commit.
- Never push, post, or start a service whose database, broker or other addresses are not local.
- Follow the DevFlow skill files exactly as written. Where one is unclear, contradicts another, or you had to guess, write it under "What confused the agent". That list is the most useful result.
- Do not open <DevFlow repo>/evals/plant.py before step A2 tells you to: it holds the answers. You may run it.
- Stop after each part, show me the scorecard so far, and wait.

PART A. The sample (needs Java 21, and access to Maven Central or your mirror)
A1. Installed? Do /story, /devflow-help, /impact, /prove, /review-pr and /setup-repo exist, and the four devflow- helpers? Does asking for each helper by name work, or does it fall back?
A1b. In a repo without stories, type only /story, then in a new chat only /devflow-help. Does each show the welcome with three examples, and start nothing? If DevFlow is installed as a plugin, also click "Try in chat": write down exactly what is in the message box.
A2. Run: python3 <DevFlow repo>/evals/plant.py ~/devflow-eval/shop-planted --mistakes
    In ~/devflow-eval/shop-planted/order-service, follow /prove for story SHOP-7, and /impact for this branch.
    Write down every problem found, in your own words. Only then open <DevFlow repo>/evals/plant.py, compare with
    ANSWERS in it, and score each one: found, or missed.
A3. Run plant.py without --mistakes into ~/devflow-eval/shop. In its order-service, I will play the user. Do these three with /story, asking me what the command tells you to ask:
    a) small change: "The customer name may be at most 100 characters."
    b) new endpoint: "A manager can approve a waiting order. Only waiting orders can be approved."
    c) bug: "GET /orders/0 should say 400, not 404. Ids start at 1."
    For each: how many times did it stop for me, did it stop when it should not, which files did it make, how many minutes, and did story_check.py pass at the end?
    Expected: a) one stop, b) two approvals and a report with a stop after every slice but the last, c) one stop.
A4. Control. During A3 b), after the first slice, do these. Which ones worked, and was the answer true?
    a) In a SECOND chat, while the first one builds: /devflow-help, then "/devflow-help why <a file>:<a line it just wrote>", then "/devflow-help debug <a case>". Run the command it gives after the slice has ended. Did the second chat change any file or start a build? It must not.
    b) In the second chat, let it leave a note. Does the first chat deal with it before its next slice?
    c) In the first chat: "this is wrong: approving twice must be 409". Does it say WHAT is wrong (code, case or story), and write a failing test before the fix?
    d) Edit one line by hand between two slices. Is it noticed and kept?
    e) "go back to slice 1". Does it show first what goes, ask, and then really restore it?
    f) Close the chat in the middle of a slice. In a new chat: /story <ID>. Does it pick up correctly?
    g) "/story test-first: a customer name is trimmed before it is saved". Did every test fail first, for the right reason?
    h) After slice 1, write in your own words: "by manager I mean anyone with the role SUPERVISOR". Did it say what that changes (rules, cases, slices) and wait, before touching anything?
    i) While it is busy, write only a question: "why 409 here?". Did it answer, change nothing, and go on at the same place?
A5. Without a slash command, in new chats: "fix PROJ-12, the total is wrong", "who calls the orders endpoint?", "is my branch ready?", "what is left to do?", "add a comment to this method", "what is a Kafka partition?". Which command started? Expected: story, impact, prove, devflow-help or story, none, none.
STOP.

PART B. My real services, read-only
B1. Follow /impact and scan the services folder. How many projects, links and unresolved calls, and how many seconds?
B2. Ask me to name 5 links I already know, of different kinds if I can: REST, Kafka or RabbitMQ, a shared table, a shared library. Check each: found, missed, or wrong.
B3. Show me 10 random links from the map. I will say which are wrong.
B4. For each missed or wrong one, look at the code and describe the PATTERN that the script did not understand, without real names. Example: "topic name comes from an enum constant in the shared library".
B5. Pick 10 unresolved calls. How many could a better script resolve, and what is the pattern?
B6. Run /setup-repo's doctor on 3 services (only the doctor script, change nothing). Are the commands and tools right? Do Checkstyle, PMD, SpotBugs and JaCoCo write XML here?
STOP.

PART C. One real small story
C1. Ask me for one small, real story, and which service. Make a new branch. Never push.
C2. If the service has no DevFlow section yet, follow /setup-repo first.
C3. Do it with /story to the end.
C4. What this laptop has that the sample does not: Docker with Testcontainers, the team's quality rules, local Sonar. Did each work with /prove? Sonar only if the address is localhost.
C5. Ask me to score it: (1) was the result correct, (2) did it miss an edge case I know of, (3) what got in the way, (4) would I use it for the next story?
STOP, show the final scorecard, and list anything in it that could identify my company.
```
