# Evolve a skill

`$J` is the path at the start of [SKILL.md](../SKILL.md). Run the commands from the project's folder.

A skill is worth generating when Approved rules describe a procedure of several steps that sessions keep repeating, such as a release, a migration or a debugging routine. The curator proposes one with an `EVOLVE:` line; the owner can also ask for one. Draft rules, notes and Unverified claims are never a source.

1. **Ask first, generate nothing.** Tell the owner, in one message: the skill's name (lowercase words joined by hyphens), what it does, when an agent would use it, its steps in one line each, the rules it comes from by ID, and the folder it would go to (`~/.agents/skills/<name>/SKILL.md`, which Codex and Copilot read; Claude Code also needs a link to that folder in `~/.claude/skills/`). Then ask whether to generate it. Without a clear yes, stop: a no or no answer leaves everything as it was.
2. **Never overwrite.** If the folder exists, show the difference and ask again. Never edit a skill the owner did not approve in this session, this one included.
3. **Write it** with a frontmatter of `name` and `description`, the description saying when to use it. Each step cites its rule ID. End with: "Generated from the development journal on YYYY-MM-DD from rules <IDs>. When `find` shows a newer version of these rules, the rules win." Write no secret and no private detail of one project.
4. **Record it** with a brief of type Milestone that names the skill and its rules, so that the journal knows the skill exists.
