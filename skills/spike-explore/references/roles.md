# Spike: what each subagent does per todo

Each subagent reads only its own section. `<workDir>` = `docs/spike/<ID>`. Commands come from the `## AI orchestrator` section of AGENTS.md.

## orch-analyst: s02-prior-art

Read `<workDir>/01-question.md`. Search the repo (from `repo`) for code, configuration, ADRs, docs and git history related to the question and each option: earlier attempts, abandoned branches named in history, libraries already on the classpath, constraints (Java or runtime version, framework, deployment limits, licences already in use). Return, at most 60 lines:

```text
related:     <file:line — what it shows> (one line each)
attempts:    <earlier attempt: commit or file, what happened> | none found
constraints: <constraint — where it comes from (file:line or config)>
per option:  <option — what the code base already offers for it, or what is missing>
questions:   <what only a person can answer>
```

## orch-implementer: <prefix>-NN-<slug> (an experiment)

Read the block for your todo id in `<workDir>/03-experiments.md` and `01-question.md` (criteria). Work only in the brief's `worktree:` path.

- Build the smallest thing that tests the hypothesis: a test harness, a script, a stub service, a branch of real code. Shortcuts are fine (hard-coded config, no error handling) as long as they do not distort the measurement; list each one in `shortcuts:`.
- Measure exactly what the block says. For timings: warm up, at least 5 runs, report median and spread, the machine and data size. For "does it work": the exact command and its output summary.
- Write `<workDir>/experiments/<todo id>.md` (format: references/artifacts.md "Experiment note").
- Change nothing in the main checkout except `<workDir>/` (its absolute path is in the brief): experiment notes and state.md go there, code goes only in the worktree. Never commit, never push, never install anything globally. A new dependency goes only into the worktree's build file; note it.
- Surprise against the hypothesis or the team's assumption → also a lesson draft.

Extra lines:

```text
hypothesis: <held | failed | unclear> — <one line of evidence>
measured:   <metric = value (median, spread, runs)> (one line each)
shortcuts:  <what was faked or skipped that a real build must do>
```

`tests:` may say `n/a (spike)` when the experiment has no tests.

## orch-verifier: <prefix>-NN-<slug> (a measure row)

Read the block for your todo id in `03-experiments.md`; its `Measures:` line names the experiment. Run the benchmark or load test it names in the brief's `worktree:` with the settings it names (warm-up, runs, data size). Do not change code. Append the numbers to `<workDir>/experiments/<the Measures: id>.md` under "Measurements" (this file only). Extra lines:

```text
measured: <metric = value (median, p95, spread, runs)> (one line each)
setup:    <machine, data size, settings>
noise:    <spread as % of median; over 10% → say the result is not reliable>
```
