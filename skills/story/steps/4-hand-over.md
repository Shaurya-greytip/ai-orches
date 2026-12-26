# Steps 4 and 5: prove it, then hand it over

**4. Prove.** Set `Status: prove`. `story_check.py check docs/stories/<ID> --for prove` passes. Then follow the [prove skill](../../prove/SKILL.md) for this story. A problem found → back to step 3 with a new or corrected slice, then prove again from the start: an old result says nothing about new code.

**Stop here.** Show the first table of `proof.md`, the checks, what the real run showed, and `Not proven`. Ask the user to approve. After a clear yes:

```bash
python3 "<this skill>/scripts/story_check.py" approve docs/stories/<ID> proof
python3 "<this skill>/scripts/story_check.py" check docs/stories/<ID> --for done
```

**5. Hand over.** Set `Status: done`. Then offer, and do only what the user asks for:

- **Commit:** in the repo's own format. Never commit what the story did not touch.
- **Pull request:** goal, contract change, the proof table, `Not proven`, and the safe order if other services must move first. Show the text before you create it.
- **The API document:** if the repo keeps one, it matches the contract ([../../_shared/stacks/java/api-docs.md](../../_shared/stacks/java/api-docs.md)).
- **A lesson:** something went wrong twice, or a check could have caught it → [../../_shared/references/lesson-to-check.md](../../_shared/references/lesson-to-check.md).
- **Save points:** once the work is committed, offer `slices.py clean docs/stories/<ID>`. They are local, and nothing depends on them any more.
- **Follow-ups** from `## Decisions`, as new stories.
