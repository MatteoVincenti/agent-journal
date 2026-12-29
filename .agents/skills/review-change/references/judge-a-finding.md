# Judge a finding

A finding is a claim until an input or a rule proves it.

1. Write the case: this input, this line, this wrong result. For a rule, name the document and the part of the change that breaks it.
2. Trace the input to what a person or a client observes. Look for an earlier guard or a caller that makes the case impossible. Open those files.
3. Run it when a command can answer in seconds, on an invented vault.
4. Drop it if the case cannot happen. Keep it as "Not checked" if you could not find out.
5. Report the smallest correction and the test that would have caught it.

| It looks like a defect | It is one when |
| --- | --- |
| An error that a hook swallows | A person loses data or a message that they need. A hook must not break a session |
| Two pieces of code with the same shape | The same decision would change both |
| A loop inside a loop | Both sizes grow with the notes, the vocabulary or the question |
| A missing suggestion | A reviewed expression matched and the time was enough. Silence is the safe answer |
| An option without a test | A caller can pass it and nothing else covers the result |

Order the findings by what they cost the owner: lost or exposed data first, then a wrong result, then a rule, then readability.
