# Running the service and calling it

Tests replace parts of the system. This shows the parts together: security, JSON, transactions, SQL, events.

## Before starting: where would it write?

Read the effective settings for the profile you will use (`application.yml`, `application-<profile>.yml`, `.env`, the run command): database, broker, and the address of every other service.

- Everything on `localhost`, in memory, or in a container → go on.
- **Any shared, test, staging or production address → do not start it.** Say which address, and ask. Override it for this run (`SPRING_DATASOURCE_URL=…`) only with a local one.

Start with the first of these that works here: the project's own way (`AGENTS.md`, `compose.yml`, a `local` profile) → the test application with containers (`./gradlew bootTestRun`, needs Docker) → an in-memory database (say so in `Not proven`: it hides differences in SQL and locking).

## Start, call, stop

Choose a free port, start it in the background, wait until it answers, and stop only the process you started:

```bash
LOG=$(mktemp)
SERVER_PORT=18081 ./gradlew bootRun --console=plain > "$LOG" 2>&1 &
APP=$!
for i in $(seq 60); do curl -s -o /dev/null localhost:18081/ && break; kill -0 $APP 2>/dev/null || break; sleep 1; done
grep -E "Started .* in|APPLICATION FAILED|Caused by" "$LOG" | tail -3

curl -s -i -X POST localhost:18081/orders -H 'Content-Type: application/json' \
  -d '{"customer":"Asha","totalAmount":10000.01}'

kill $APP
```

With Maven: `./mvnw spring-boot:run -Dspring-boot.run.arguments=--server.port=18081`. Check afterwards that the port is free again; the build tool may leave the Java process running (`lsof -ti tcp:18081`: stop it only when it is the one you started).

## What to send

1. The main path of each new or changed endpoint, with the exact values of a case.
2. One request that must be refused: wrong input, no login, someone else's data.
3. The same request twice, when a duplicate matters.
4. Every case that a mock hides: a real query, a real constraint, a real event.

Local test users only. Never a real password or token. Log-in needs one → ask for the project's local test user.

## What to look at

- **Status, body and content type**, compared with the contract field by field. Extra fields are findings too.
- **The row:** `psql`, `mysql` or the container's own client, read-only. In memory: read it back through the API.
- **The message:** the broker's console consumer in the container, or the service's log.
- **The log:** errors, stack traces, warnings, and personal data that should not be there. For a list, count the SQL statements (`SPRING_JPA_SHOW_SQL=true`): one per row is a problem.

Write request, expected, got, and row or message into `proof.md`, as they were. A surprise is a new case, not something to explain away.
