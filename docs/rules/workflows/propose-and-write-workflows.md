---
type: rule
status: stable
read_when: Automating a repeated task or proposing a new hook
---

# Decide when to automate a repeated task

Describe one actual failure or repeated expense. Identify the inputs, the decision a person still owns and the smallest check that would have prevented the failure. Compare the proposed change against the documented manual procedure using the same examples.

Prefer a single command that can run locally and in CI. Keep setup explicit and scope each write to the checkout or a disposable directory. Specify what a failure leaves behind and how a second run recovers. Avoid reading private vaults, changing global client settings or starting work on every prompt for a repository check.

Exercise both a real failure and a legitimate exception. Record false alarms, time spent, external dependencies and what remains manual. Keep the procedure when it catches the failure at an acceptable cost. Remove redundant automation and update the directions for running the remaining check.
