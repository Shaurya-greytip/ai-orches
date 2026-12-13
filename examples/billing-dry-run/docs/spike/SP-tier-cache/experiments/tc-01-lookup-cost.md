# tc-01-lookup-cost: hypothesis held (for the in-memory directory)

Built: spike/TierLookupBench.java in the spike worktree
Shortcuts: in-memory directory instead of the customer service; single thread
Ran: javac + java -cp build/classes/java/main TierLookupBench

## Measurements
| Metric | Median | Spread | Runs | Setup |
| --- | --- | --- | --- | --- |
| directory lookup | 17.4 ns | 10.6–22.8 ns | 5 (3 warm-up) | 10k customers, 1M lookups, 2 cores |
| TierCache lookup | 7.1 ns | 5.1–7.4 ns | 5 (3 warm-up) | same |

## What this means
Both are far under 1 µs; the spread on the directory is about 70% of the median, so only the order of magnitude is reliable. The real question is the remote call, which this repo cannot measure.
