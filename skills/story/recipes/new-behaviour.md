# New behaviour

A new endpoint, field, rule, event, or a change to one.

The full route: [understand](../steps/1-understand.md) → [agree](../steps/2-agree.md) → **you approve** → [build](../steps/3-build.md) → [prove and hand over](../steps/4-hand-over.md) → **you approve**. A small change skips the first approval.

- **Changing** something that callers already use is a breaking change until `/impact` shows otherwise. Prefer adding beside it: add, move the callers, remove.
- **A new field in an answer** is usually safe. A new **required** field in a request, a new value in a status list, and a stricter check are not.
- **A database change** must work with the old version of the service still running during the deploy. Add first, fill, switch, and drop in a later story.
- **Nobody knows if it can work**, or which way is better? Do the [question](question.md) recipe first, then come back with the answer.
