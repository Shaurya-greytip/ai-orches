# Step 2: agree on what "done" means

Goal: one page the user can check in three minutes. **Spec the edge:** what callers see, and nothing about classes or methods.

1. **Story.** Number every sentence. Each becomes rules, a question, or `not testable: reason`. Leave none out: "fast", "secure" and "as before" are questions until they have a number or an example.
2. **Rules.** One fact each, that can be true or false. A rule nobody wrote down is marked `assumed: why`.
3. **Contract.** Paths, fields and types, status codes, the error body, who may call it, events sent. For a change, show old → new. Now the exact change is known: go through the first list in `## Impact` again with these fields, codes and events, and say for each service **breaks**, **safe** or **ask the team**.
4. **Edge cases.** Fill every box of the grid with [../references/edge-cases-api.md](../references/edge-cases-api.md). Unknown → a question with your suggested answer, never a guess.
5. **Cases.** Each has a rule, an exact input and an exact result. For a limit: just below, exactly at, just above.
6. **Second list.** Not for a small change. Ask `devflow-reviewer` for its own list of cases. Give it only the story text and the contract, never your cases or your grid. Compare. Add what you missed, and write the differences in `## Second list`.
7. **Slices.** Each one adds behaviour that can be seen working, and every case is in exactly one. Order: the main path, then the riskiest rule, then the rest. Database change first when old and new code must run together.
8. Run the check, and fix what it says:

```bash
python3 "<this skill>/scripts/story_check.py" check docs/stories/<ID> --for agree
```

**Stop here (normal size).** Set `Status: agree` and `Pace` (from "Our way", else `slice`). Show: the goal, the contract, the rules with **assumed** ones first, open questions with your suggested answers, services that break, the number of cases, and boxes marked n/a that you are least sure of. Say that you will stop after every slice, and that `pace: approvals` changes that. Ask the user to approve, or to correct you.

Only a clear yes approves. An answer to one question is not an approval. After a yes, write their answers and `confirmed <date>` into the file, then:

```bash
python3 "<this skill>/scripts/story_check.py" approve docs/stories/<ID> contract
```

**Small size:** write `Contract approved: not needed: small`, show the goal, contract and cases in a few lines, and carry on. If an assumed rule or a question is left, it is not small: stop and ask.
