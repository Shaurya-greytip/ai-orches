---
name: documenting-the-api
description: TDD stage 7 (p12-openapi). Once every locked test case is GREEN, asks whether OpenAPI/Swagger documentation is needed and, if yes, has the orch-implementer subagent add it in the project's existing annotation style. Use when test-driven-ticket hands off p12-openapi.
---

# TDD Stage 7: Document the API (p12-openapi)

**Mode: Agent.** The question is asked here; the writing runs in **orch-implementer**.

Start every reply with `━━ TDD · <TICKET> · Stage 7/10 API docs · p12-openapi ━━`, then `This step:` and `You get:` lines. End with the Result footer (Done, Files, Checker, Next with mode and where it runs).

**Done when:** state.md says `openapi: implemented` or `openapi: deferred`.

1. Check state.md: `progress.green` must equal `approvedTcCount`. If not, name the remaining slices and stop.
2. **Ask:** "Do you need OpenAPI/Swagger updates for these endpoints?" STOP and wait. Never skip this question.
3. **No:** set `openapi: deferred`, `nextTodo: p13-regression`.
4. **Yes:** send orch-implementer the brief for `p12-openapi` with `answer:` the endpoints and any wishes. Its instructions for this todo: follow the existing annotations (`@Tag`, `@Operation`, `@Parameter`, `@Schema`, `@ExampleObject`, example constants); allowable values for enumerated parameters; several request and response examples when behavior branches; large example JSON in constants; compile afterwards. Post its RESULT, set `openapi: implemented`, ask "Commit the OpenAPI changes?".

STOP before p13.
