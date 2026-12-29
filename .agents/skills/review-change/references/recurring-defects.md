# Defects that came back in this repository

Each one was found after the code looked finished. Look for the same shape.

| Shape | What happened | Correction |
| --- | --- | --- |
| Input with another shape | `new` stopped with a Python error on valid JSON that was a list or `null` | `f561b3e` |
| Half a write | A write that failed after the first files left an entry without its hub pages, and a second `new` added a copy | `83308c5` |
| A check of one copy | "Find local edits" read the shared folder and reported nothing while Claude Code used an edited copy | `0b03fb6` ([example](../examples/one-copy-of-two.md)) |
| An optional feature that is missing | A Python without `ssl` printed a trace in place of the search result | `0349ad9` |
| Something that ends late | A button cleared the message of another one that a visitor had used after it | `5bbd63d` ([example](../examples/late-end.md)) |
| A name that is also a common word | A project could not be deleted when its name was a word of a settings file | `0c94a39` |
| A step that repeats itself | After `update`, a search of the same day named the release again | `d87ef08` |

Read a correction with `git show <commit>`. Add a row when a review finds a shape that is not here.
