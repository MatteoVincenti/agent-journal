---
type: rule
status: stable
read_when: Writing Python or reviewing a patch
requires: [rules/development/architecture.md]
---

# Make a change easy to verify

Begin with one observable result. Identify its callers and the closest test. For a defect, reproduce the failing input and find a neighbouring input that must keep its current behaviour. A correction to search for one operation must still reject an unrelated operation on the same tool.

- Give each decision one home. If two clients share an eligibility rule, decode their events separately and call the same rule. Keep similar code separate when the reasons to change it differ.
- Use concrete names for inputs and results. Extract a function when it gives a meaningful name to a decision, isolates an effect or removes a repeated rule. Introduce a new parameter, class or interface only for an existing caller.
- Validate external data where it enters the system. Keep private text out of diagnostics. Catch the specific error a caller can handle. An empty result, invalid input and a deadline have different consequences. Check what each client receives.
- Document why an unusual constraint exists. Remove unused branches, arguments and stale comments in the changed path. Run [lint](../../../DEVELOPMENT.md#lint-python) and check the smallest example before the full suite.

For each review finding, trace the failing input to the observable result. Look for an earlier guard or caller that invalidates the finding. Report the smallest correction and the test that would have caught it.
