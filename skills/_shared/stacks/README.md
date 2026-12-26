# Stack packs

The flows and the four subagents are language-neutral. Everything that depends on the language (test style, build commands, framework pitfalls, evidence to look for) lives in one **stack pack** per stack, so a Java team never reads another language's examples.

| Pack | For | AGENTS.md line |
| --- | --- | --- |
| [java/](java/README.md) | Java 17+, Gradle or Maven, JUnit 5; Spring Boot 3 sections apply when `Spring Boot: yes` | `Stack: java · Spring Boot: yes` |

## How a pack is picked

1. `/setup-repo` detects the stack (the doctor prints `stack: java, Spring Boot: yes|no`) and writes the `Stack:` line into the `## AI orchestrator` section of AGENTS.md.
2. Every subagent reads that line. When it names a pack, the subagent reads the pack's `README.md` and then **only** the files its row lists for the todo being run.
3. `Stack: other` or no line: there is no pack. Follow the repo's own tests, build files and neighbouring code; never fill the gap with examples from another language.

## Rules for every pack

- Examples are in the pack's language only. The skills, rules and agents never carry code examples; they point here.
- A pack file answers "how do I do this step in this stack", not "what is this step"; the step itself is in the skill.
- At most ~150 lines a file, so a subagent can read the one it needs without crowding its context.
- Commands always come from AGENTS.md. A pack shows the usual shape of a command only to explain the AGENTS.md row.

## Adding a pack

Copy `java/` to `<stack>/`, keep the same file names and README table, replace every example, add a row above and teach `orch_doctor.py` to detect it. In the set's repo, `tests/test_consistency.py` checks that every pack has the same files and that no pack carries another language's code.
