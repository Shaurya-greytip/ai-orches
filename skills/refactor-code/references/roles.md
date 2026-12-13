# Refactor: what each subagent does per todo

Each subagent reads only its own section. `<workDir>` = `docs/refactor/<ID>`. Commands come from the `## AI orchestrator` section of AGENTS.md.

## orch-analyst: r02-recon

Read `<workDir>/01-goal.md`, then the target and what touches it. Return, at most 80 lines:

```text
map:       <entry points and callers of the target, with file:line; count of call sites per public member>
depends:   <what the target uses: modules, DB tables, queues, external calls, config, clocks, randomness>
hidden:    <couplings that tools will not show: reflection, string-based lookups, serialization by field name, DI by name, SQL in strings, feature flags>
coverage:  <per behavior of the target: covered by <test file:method> | weak (<why>) | uncovered>
seams:     <places where the code can be split or swapped safely>
hotspots:  <risky areas: shared mutable state, ordering, transactions, error paths, performance-sensitive loops>
invariants at risk: <invariant from 01-goal.md → the code that carries it, file:line>
```

## orch-verifier: r03-baseline

Record `git rev-parse HEAD` in `flowData.base`. Run, from `repo`: compile; the suites recon named for the target (or the full suite when unsure); coverage for the target if AGENTS.md has it; the benchmark if 01-goal.md has a performance invariant and AGENTS.md has a benchmark command (warm-up, at least 5 runs, report median and spread). Set `flowData.netTests` and `netGreen` to the counts of the suites covering the target **without** the pre-existing failures, which go to `flowData.preexisting`. Extra lines:

```text
preexisting: <failing tests before any change, or none>
coverage:    <target line/branch coverage, or not configured>
benchmark:   <command → median, spread, runs | not needed>
```

## orch-implementer: r04-safety-net

Read `01-goal.md`, `02-recon.md` (coverage and invariants sections) and the target code. For every behavior marked `weak` or `uncovered` that an invariant covers, write characterization tests:

- Pin what the code does **today**, oddities included. Name each test after the behavior it pins (`returnsEmptyListWhenCustomerHasNoOrders`), tag the class or test `characterization` in the project's style, and put them beside the existing tests.
- Prefer the public entry point of the target; go lower only when the entry point cannot observe the behavior. No mocks of the target itself.
- Something that looks like a bug: pin it anyway, and add a comment `// pinned as-is: looks wrong because …`; report it in `suspect:`.
- Run the new tests on the unchanged code: all must pass. A test that fails on unchanged code is wrong, not the code.
- **Sabotage check**, for each pinned behavior: make a small temporary change to the target that breaks only that behavior, run the net, confirm a test fails, then restore that file with `git checkout -- <file>` (only that file; the tree was clean at r01) and confirm `git diff` on product code is empty afterwards.

Update `flowData.netTests`, `netGreen`, `caught`. Extra lines:

```text
pinned:     <N behaviors: short names>
caught:     x/y pinned behaviors broke a net test when sabotaged
unpinned:   <behaviors left without a test, with why> | none
suspect:    <pinned behavior that looks like a bug, file:line> | none
```

Product code must be unchanged when you return.

## orch-implementer: <prefix>-NN-<slug> (a refactoring step)

Read the block for your todo id in `04-plan.md` (refactoring, files, expected file count) and the code it names. Then:

- Apply exactly that refactoring. Prefer the IDE-safe mechanical form (rename, move, extract) over hand edits. No behavior change, no new features, no fixing of pinned oddities, no reformatting of untouched lines.
- Tests: a test may change only mechanically, because a name or a path moved (rename, import, package). Its assertions, inputs and expected values never change. A test that would need a different expected value means the step changes behavior: restore the step's files with `git checkout -- <files>` (only those) and return `BLOCKED` with `behavior change: <test> — <why>`.
- Run compile, the net and the scoped suites. Every net test GREEN.
- Update `flowData.netGreen`, `flowData.steps` (done count).

Extra lines:

```text
refactoring: <catalogue name> — <what moved where>
net:         GREEN x/x | RED: <tests>
behavior change: none | <test> — <why>
```

## orch-implementer: <prefix>-NN-drop-pins (only when r99 asked for it)

Delete exactly the characterization tests the user approved by name in `answer:`, nothing else; run the net. This is the only todo where a test may be deleted. Extra line: `deleted: <test names>`.

## orch-analyst: r90-equivalence

Read `01-goal.md` (invariants), `04-plan.md` and `git diff <base>` from `repo` (base sha to the working tree, so uncommitted steps count; untracked files from `git status --porcelain`). Also check the goal's end state and done-when. You are looking for any change a caller, a user, a stored record or another service could observe. Check, for the changed lines:

- signatures and wire formats: public methods, JSON field names and order where it matters, nullability, default values, HTTP status codes, headers
- error behavior: exception types, messages others parse, error codes, which errors are caught where
- ordering and timing: iteration order (hash vs list), sorting stability, lazy vs eager evaluation, transaction boundaries, when events fire, retries
- state: what is persisted, caching, statics and singletons, thread safety
- resources and cost: N+1 queries, extra calls in loops, allocations in hot paths
- logs, metrics and events others depend on
- tests changed beyond mechanical renames

Return:

```text
end state:  met | not met: <what is left>
equivalent: yes | no | unsure
findings:   [sev] file:line — what could be observed differently — by whom — fix (one line each) | none
tests:      <tests whose meaning changed, not just their names> | none
invariants: <invariant → kept ✓ | at risk ✗ (finding #)> (one line each)
```

## orch-verifier: r91-verify

Run, from `repo`: compile, full suite, quality gate, mutation if configured, coverage of the target and the benchmark if r03 ran one (same settings). Compare with the Baseline in `03-safety-net.md`. Extra lines:

```text
gate:      qualityGate pass|fail · mutation <score>% | not configured
compare:   tests <before> → <after> · coverage <before> → <after> · benchmark median <before> → <after> (<+/-%>)
preexisting: <still failing from the baseline> | none
```

FAILED when any net test is RED, the gate fails, or a benchmark moves past the budget in 01-goal.md.
