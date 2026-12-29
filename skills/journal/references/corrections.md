# Record a correction

`$J` is the path at the start of [SKILL.md](../SKILL.md). Run the commands from the project's folder.

A correction is something the owner says about your work that a later session on this project would get wrong again, such as a skipped step or a choice they reverse. A new request, a change to this one file or a point that the project's own documents already state is not a correction. Never use `--correction` for a conclusion of your own.

1. Fix the work first.
2. Run `find` with two to six English words. If an Approved rule or a Verified entry already gives the same advice, tell the owner its ID and stop.
3. In the reply that reports the fix, propose one brief: the advice in one sentence and the project. Say that after their yes the keeper imports it at once, and that later sessions on this project can see it for 30 days as “owner said, not verified”. Ask once for each correction. Without a clear yes save nothing and do not ask again, not even when the session closes.
4. After the yes, record it. Describe the correction in your own words, without quotation marks, because the hook looks for quotes in tool output.

   ```bash
   python3 "$J" add --correction --author NAME --project my-app --type Lesson <<'BRIEF'
   What happened: the agent uploaded with Badger CLI 4 without a dry run, and the owner corrected it.
   What to do next time: the owner asked for a dry run before every upload with Badger CLI in this project.
   Evidence: the owner's correction during the work. Unverified: what fails without the dry run.
   BRIEF
   ```

5. Run `review --project NAME --receipt ID`, then `claim --receipt ID`, each in its own call. Launch `journal-keeper` in the background with the claimed path and the words “One brief”. Tell the owner the Brief ID.
6. When the keeper ends, give the owner the entry ID from its `CORRECTION:` line. If it did not start or stopped halfway, say so. The brief stays in its claimed batch, and plain `claim` takes that batch over after an hour.
7. If the line says `against` a rule or an entry, show the owner both texts in your next reply. An Approved rule stays in force until they approve a change. Then follow the `CONSOLIDATE:` line as in [Import](import.md#import).

When the owner says that an earlier correction was wrong, follow the same steps. Name the entry in the brief and say what holds now. The keeper replaces it.
