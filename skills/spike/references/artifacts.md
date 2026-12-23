# Spike artifacts

All in `docs/spike/<ID>/`. Findings are the product; keep them readable by someone who never saw the experiments.

## 01-question.md

```markdown
# <ID>: <question in one sentence>

Decision it feeds: <decision> · decided by: <who> · needed by: <date or event>

## Known already
- …

## Options
| Option | Why it is on the list |
| --- | --- |
| Do nothing / keep current | baseline |

## Criteria
| Criterion | How measured | Must / nice |
| --- | --- | --- |

## Time box
<N experiments> and/or <until date>

## Exit early when
<the answer that is good enough>
```

## 03-experiments.md

One block per experiment, most likely option-killer first:

```markdown
### <prefix>-NN-<slug>
Hypothesis: <if … then …>
Build:      <the smallest thing>
Measure:    <metric, command, runs, data size>
Pass if:    <line>
Runner:     orch-implementer | orch-verifier (measure row)
Measures:   <prefix>-NN-<slug> of the experiment (measure rows only)
```

## Experiment note (`experiments/<todo id>.md`)

```markdown
# <todo id>: <hypothesis held | failed | unclear>

Built: <what, where in the worktree>
Shortcuts: <list>
Ran: <exact commands>

## Measurements
| Metric | Median | Spread | Runs | Setup |
| --- | --- | --- | --- | --- |

## What this means
<two or three sentences>
```

## 04-findings.md

```markdown
# Findings: <question>

**Answer:** <one sentence> · confidence: high | medium | low (why)
**Recommendation:** <what to do>

## Evidence
| Criterion | <option A> | <option B> | Do nothing |
| --- | --- | --- | --- |

Sources: experiment notes, prior art links.

## Risks and unknowns left
- …

## What a production version needs
- Rules and edge cases: …
- Non-functional: …
- Shortcuts in the spike that must be done properly: …

## Follow-ups
- <story or ticket to open> 
```

## ADR draft (optional, for architectural decisions)

`Title · Status: proposed · Context · Decision · Consequences (good, bad) · Alternatives considered (with the evidence link)`.
