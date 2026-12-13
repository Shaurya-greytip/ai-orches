# Experiments: SP-tier-cache

### tc-01-lookup-cost
Hypothesis: a directory lookup costs under 1 µs, so no cache is needed
Build:      TierLookupBench (spike/ in the worktree), 10k customers, 1M random lookups
Measure:    ns per lookup, 3 warm-ups, 5 runs, median and spread
Pass if:    directory median < 1000 ns
Runner:     orch-implementer

### tc-02-remote-cost
Hypothesis: with a remote customer service, a per-invoice call stays under the invoice budget
Build:      stub with a 5 ms delay
Measure:    invoices per second, 5 runs
Pass if:    > 50 invoices/s
Runner:     orch-implementer
