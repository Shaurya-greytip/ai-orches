---
name: impact
description: Shows which other microservices a change affects, where in their code, what happens to them and how sure that is. Reads a folder of cloned Spring Boot services and links REST calls, Kafka and RabbitMQ messages, shared database tables and shared libraries. Use when you type /impact, or ask what breaks if an endpoint, field, topic, table or library changes, who calls a service, or how the services are connected.
---

# Impact: who else does this change touch?

**Mode: Agent.** Read-only for every service: never edit, pull, fetch, check out or commit in any of them.

## 1. Find the services folder

The folder that holds the cloned services, usually the parent of the current repo. `Services folder:` in the repo's `AGENTS.md` wins. If the parent holds only this one project, ask for the folder.

## 2. Run the script

`S` is this skill's folder. Every run reads the folder again, so the answer is never older than the clones.

```bash
python3 "$S/scripts/service_map.py" scan   <folder>                                  # the whole map
python3 "$S/scripts/service_map.py" impact <folder> --service <name> --diff          # what is on this branch
python3 "$S/scripts/service_map.py" impact <folder> --service <name> \
  --endpoint "GET /orders/{id}" --field totalAmount --topic order.created --table orders   # a planned change
python3 "$S/scripts/service_map.py" impact <folder> --library shop-common             # a shared library
```

Turn the user's words into those filters. Only the service is known → give no filter and show everything that uses it. With `/impact` alone on a branch that has changes, use `--diff`. The map is saved to `<folder>/.service-map/map.md`, beside the services and not inside them.

## 3. Check what the script only suspects

Open the caller's file at the given line, and read only what is needed, for rows that say `check`, `likely`, or `safe only if`. Settle each one: does this caller use the changed field, code, column or meaning? Correct the row, and keep the file and line as evidence. Do the same for unresolved calls that could plausibly reach this service.

A change of **meaning** breaks callers without changing any name: a new status value, a different rounding, null where there was always a value, a new error code, a second message for one event. The script cannot see these. If the change is of that kind, read every caller's handling of it.

## 4. Answer

| Service | Where | Why | What happens | How sure |
| --- | --- | --- | --- | --- |

Breaking rows first. Then, always:

- **Could not be resolved:** the calls that no scan could follow, and who to ask (owner, if known).
- **Clones to check:** the repos that are behind, on another branch or not fetched lately. Suggest `git fetch`; do not run it.
- **Outside this folder:** mobile apps, web front ends, partners, reports and scheduled jobs are not in the map. Ask about them when the endpoint is public.

Never write "no impact". With no rows, write "none found", and the number of unresolved calls.

## 5. If something breaks, give the safe order

1. **Add** the new field, endpoint, column or topic beside the old one. Deploy.
2. **Move** each caller in the table, one service at a time. Name them in order.
3. **Remove** the old one, only when no caller is left and its traffic is seen to be zero.

For a column: add it, write both, copy old rows, read the new one, then drop the old one. For an event: consumers must accept both shapes before any producer changes. For a library: publish a new version, and move services one by one; report the version each one uses now.
