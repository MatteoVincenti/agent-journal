# Check a document again

Do this when `python3 scripts/docs.py --check` prints `warning: recheck the sources`, or when you changed or found wrong what a document describes.

1. List what the text claims: numbers, versions, names of files, behaviour, limits and what a command does. Find the other texts that say it with `git grep -n -F "<name>" -- '*.md'`.
2. Check each claim where it comes from. Open the primary source, run the command on invented data or open the file. A page that answers does not prove what it says.
3. Correct only what is different. Leave the other sentences alone, so that a reviewer sees what was wrong. Write "not checked" where you have no evidence.
4. Remove what is no longer true and correct every document that repeats the fact or lists this one in `requires`.
5. Move `verified` and `stale_after` only if you checked every dated claim. If one source did not answer, leave both dates and say which one.

A [fact that changed twice](../examples/fact-that-changed.md) shows how to write what is known and what is not.
