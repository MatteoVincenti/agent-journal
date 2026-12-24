---
type: rule
status: stable
description: Choose a command, skill, reviewer or hook and test it across clients.
tags: [workflows, clients, automation]
related: [guides/verify-client-setup.md]
read_when: Automating a repeated task or proposing a new hook
---

# Decide when to automate a repeated task

Describe one actual failure or repeated expense. Identify the inputs, the decision a person still owns and the smallest check that would have prevented the failure. Compare the proposed change against the documented manual procedure using the same examples.

Prefer a single command that can run locally and in CI. Keep setup explicit and scope each write to the checkout or a disposable directory. Specify what a failure leaves behind and how a second run recovers. Avoid reading private vaults, changing global client settings or starting work on every prompt for a repository check.

## Describe one run

Name the trigger and the file or event the command actually sees. Specify the working directory, inputs, allowed writes, time limit, cancellation behaviour, output channel and exit status. Decide what would count as success, refusal, a recoverable failure or an unavailable capability. Include the action a contributor can take if automation is unavailable.

Keep the common procedure in one place. Translate only what differs between clients. For example, both clients can request a reading order using `python3 scripts/docs.py --for PATH`. The guide and script suffice while opening a document cannot establish that its instructions were followed. A hook that records prompts or file-read history would add private state without resolving that question.

## Validate the proposal

Exercise both a real failure and a legitimate exception. Test a retry, an interruption after the first write and a change made concurrently. Verify the [actual client path](../../guides/verify-client-setup.md) for each affected client. Record false alarms, time spent, external dependencies and what remains manual. Keep the procedure when it catches the failure at an acceptable cost. Remove redundant automation and update the directions for running the remaining check.
