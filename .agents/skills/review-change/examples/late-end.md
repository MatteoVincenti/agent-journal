# The end of one action erased the result of another

Each copy button on the project page wrote "Copied" in a shared status line and cleared it 2.6 seconds later.

- **Case.** A visitor copies the command, then the prompt within that time.
- **Result.** The timer of the first button clears the message of the second one at once, so a screen reader can miss it.
- **Why nobody saw it.** It depends on the speed of the computer. The CI job found it because its machine is slower.
- **Correction.** `5bbd63d`: a button clears the message only if no other button was used after it. A test copies both in a row.

A good finding names the order of the events and the moment. "Possible race condition" would not have been enough to correct it.
