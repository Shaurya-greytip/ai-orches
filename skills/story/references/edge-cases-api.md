# The edge-case grid for an API

Thirteen kinds, one column per endpoint, listener or job. Every box holds case numbers, a question, or `n/a: reason`. A reason says why it **cannot** happen, not that it is unlikely.

| Row | Ask | Typical cases |
| --- | --- | --- |
| **Input** | What if a field is missing, null, blank, too long, the wrong type or unknown? | 400 and which field is named; does a blank string count as missing? |
| **Limits** | What happens just below, exactly at, and just above each number, date or size? | three cases per limit, with the exact value; zero and negative |
| **Not found** | What if the thing, or something it points to, does not exist? | 404 for the main one; 404, 409 or 422 for a related one? |
| **Duplicate** | What if the same request arrives twice, or the thing already exists? | client retry after a timeout: one row or two? 409 or the first answer? |
| **Access** | Not logged in, wrong role, someone else's data? | 401, 403, and 403 or 404 for another customer's order |
| **Wrong state** | What if it is already paid, cancelled or closed? | each state that forbids the action; what the answer says |
| **Two at once** | What if two requests change the same row together? | last one wins, version check with 409, or a lock; stock never below zero |
| **Lists** | Empty, one, many, the last page? | empty list is 200 with `[]`; page size limit; stable order |
| **Dates** | Whose time zone? Midnight, month end, leap day? | the day boundary in the business's zone, not the server's |
| **Money** | Which scale, which rounding, which currency? | a value that rounds; the sum of rounded parts against the rounded sum |
| **Other service** | What if a called service is slow, down, or answers nonsense? | timeout, 503; is anything saved? is it retried? |
| **Events** | What if the message comes twice, late, out of order, or cannot be read? | second one changes nothing; the bad one does not block the queue; sent only after commit |
| **Old data** | What about rows written before this change? | null in the new column, an old status value, a migration on a full table |

## Where each kind is best tested

| Kind | Cheapest test that really shows it |
| --- | --- |
| Limits, Money, Dates, Wrong state | plain unit test on the rule, with a fixed `Clock` |
| Input, Not found, Access | web test through the controller, with security switched on |
| Duplicate, Two at once, Old data, Lists | test on the real database engine; an in-memory one hides these |
| Other service | a stub server that is slow or returns 503 |
| Events | a real broker in a test container, or the listener called twice |
