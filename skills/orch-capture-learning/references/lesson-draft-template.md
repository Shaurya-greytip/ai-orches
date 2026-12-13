# Lesson draft

Written by a subagent **at the moment** a belief was corrected, into `<work folder>/lessons/<NN-slug>.md` (TDD: `ticketDir`; other flows: `workDir`) (NN = next number). Short and factual: this is raw evidence for the curator, not the final learning. It is fine to be rough; it is not fine to be late.

```markdown
# <one line: what we believed vs what is true>

id: <ticket or work item ID>
todo: <todo id where it showed up>
kind: failed-approach | defect | wrong-assumption | review-finding | requirement-gap
verified: yes — <the test, command or file:line that proves it>

## We believed
<the assumption, plan or first diagnosis>

## What actually happens
<the verified behavior, with file and function that define it>

## What did not work
<attempts and why they failed; this is the part nobody can recover later>

## What fixed it
<the change, pointing to files; no code dumps>

## Where it could bite again
<modules, situations, other callers>
```
