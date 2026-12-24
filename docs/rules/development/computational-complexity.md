---
type: rule
status: stable
description: Estimate work per request and measure changes under the same budget.
tags: [performance, testing, search]
related: [guides/test-search.md]
read_when: Changing searches, loops, caches or work on a prompt
---

# Check how work grows

Identify the inputs that can grow independently. In search these include notes, distinct terms, aliases per term and text length. Count vault reads, SQL queries, process starts and repeated scans inside the busiest loop. Explain which inputs multiply each other.

Start with a small invented vault and repeat with ten times as many notes while holding the question and vocabulary fixed. Then vary vocabulary against a fixed vault. Record the interpreter, machine, limits, sample sizes and whether the cache was warm. When comparing revisions, alternate the order and keep the result budget fixed.

Prefer a bounded lookup or an index built once per request over a scan per candidate when measurements warrant it. State the memory cost, invalidation condition and behaviour with a stale or unreadable cache. Test the fallback path too.

## Compare the cost with the result

If `n` notes each scan `a` aliases, that step performs up to `n × a` comparisons. Returning two results only bounds the output. A reverse lookup may save those comparisons at the cost of building and storing a mapping. Include that cost for a new process and test the case where a common word matches almost every note.

Measure elapsed time from the caller, including interpreter startup, parsing and output. Record the median and a tail percentile with the number of observations. Keep timeouts in the denominator. Check whether a speedup changes eligibility, ordering, truncation or duplicate suppression. Preserve a clear implementation if added state cannot justify its cost. If a budget must change, document the affected client, reason, fallback and evidence for the new limit.

Use [the search guide](../../guides/test-search.md) for relevance. Record deadlines separately from empty answers. Include both ordinary and slow cases in the report. For a change to the design checker, measure local files read and confirm it handles LFS pointers offline.
