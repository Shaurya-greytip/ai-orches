# Question or experiment

"How does this work?", "why was it built this way?", "will this even work?", "which one is faster?"

**Answer from the code and its history** with `devflow-planner`: a short answer first, then the evidence with `file:line` and commits. Say what is known, what is likely and what is not known. For "how do the services connect", use the [impact skill](../../impact/SKILL.md). Most questions end here, with no file.

**When reading cannot settle it, try it:**

1. Write down the question, what result would decide it, and a time limit. Agree on them with the user.
2. Work in a throwaway copy: `git worktree add ../<repo>-try-<slug> HEAD`. Rough code is fine there. It is never merged.
3. Try the riskiest part first. For speed, measure both options several times after a warm-up, on the same machine, and report the spread, not one number.
4. Answer in `docs/stories/<ID>/story.md` (`Kind: question`): the question, what was tried, the result, the recommendation, what is still unknown. Set `Status: done`.
5. Remove the copy with `git worktree remove` after the user has seen the answer.

The answer leads to work → start a new `/story`. Building it properly begins with agreeing on the contract, not with the rough code.
