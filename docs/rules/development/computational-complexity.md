---
type: rule
status: stable
read_when: Changing searches, loops, caches or work on a prompt
---

# Check how work grows

Identify the inputs that can grow independently. In search these include notes, distinct terms, aliases per term and text length. Count vault reads, SQL queries, process starts and repeated scans inside the busiest loop. Explain which inputs multiply each other.

Start with a small invented vault and repeat with ten times as many notes while holding the question and vocabulary fixed. Then vary vocabulary against a fixed vault. Record the interpreter, machine, limits, sample sizes and whether the cache was warm. When comparing revisions, alternate the order and keep the result budget fixed.

Prefer a bounded lookup or an index built once per request over a scan per candidate when measurements warrant it. State the memory cost, invalidation condition and behaviour with a stale or unreadable cache. Test the fallback path too.

Use [the search guide](../../guides/test-search.md) for relevance. Record deadlines separately from empty answers. Include both ordinary and slow cases in the report. For a change to the design checker, measure local files read and confirm it handles LFS pointers offline.
