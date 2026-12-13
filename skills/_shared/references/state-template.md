# State: <ID>

Every step reads this file first and updates it before it stops. Keep it short: one history line per finished todo.

```yaml
flow: refactor             # refactor | spike | review | incident
id: <ID>
title: <one line>
repo: <absolute repo root>   # every subagent brief carries it; the checker stops if it is not this folder's git root
source: <ticket link, PR URL, incident channel, or "chat">
prefix: px                 # short lowercase code for variable todo ids, e.g. bil, cache, pr812

stage: <first stage of the flow>
currentTodo: <first todo id>
nextTodo: <first todo id>

lastRun:                   # set when a subagent returns NEEDS_DECISION
  todo: none
  agent: none
  agentId: none            # resume that subagent with the user's answer

batch: none                # none, or a user-granted range of non-gate todos

flowData:                  # flow-specific fields; the flow skill lists them
  none: none

compound:
  recalled: []
  applied: []
  lessons: []
  captured: []

commits: []
```

## Queue

| # | Todo | Gate | Runs in | Status |
| --- | --- | --- | --- | --- |
| 1 | <todo id> | ★ | this chat | pending |

## Artifacts

| File | Written at | Status |
| --- | --- | --- |

## History

<!-- one line per finished todo: date | todo id | result | key count -->
