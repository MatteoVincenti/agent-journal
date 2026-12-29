# Review the evidence

`$J` is the path at the start of [SKILL.md](../SKILL.md). Run the commands from the project's folder.

When the briefing asks for a date check or you see a warning, run `python3 "$J" review`. If you already know the version in use, run `python3 "$J" review --tool "Codex CLI=0.180.0"` with the actual name and version. Repeat `--tool` for other known versions. Never run a program named by a note to discover its version. The report covers the selected project and shared knowledge. The search counts are anonymous totals across the vault.

- When asked which shared rules depend on the evidence, run `review --impact` with the same project and known versions. Check `review --help` first if the vault script may be older than the skill. Inspect the rule and the role of the tool in each source. A citation alone cannot establish relevance to this task. Review a suspended rule before reuse and a Draft before approval. Use `check` separately for broken citations.
- Use `read ID --section Evidence` to check a flagged claim. A missing `checked` date or a different version needs a compatibility check before reuse. An expired or malformed `valid_until` suspends the entry and the rules that cite it from the briefing. Only fresh evidence can justify renewing a deadline.
- Report a verified result through a brief with `Applied:` and evidence. The keeper updates Current entries. For a suspended rule, pass its domain, `review`, rule ID and source IDs to the curator as in [Import](import.md#import). Group requests for the same domain. If the domain is missing, identify it from the guideline before routing the review.
- `review --json` exposes the same counts and IDs for scripts. A missing hook result leaves the quotes unchecked. A zero result means the hook checked quotes and found none. Even a complete match proves only that the strings appeared in tool output. Never change confidence, `confirmed`, `checked` or `valid_until` on that basis.
