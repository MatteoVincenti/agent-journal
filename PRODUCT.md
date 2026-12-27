# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Static HTML, CSS and JavaScript without a library, so that GitHub Pages can serve the files. A Python script computes the drawings and writes the HTML, and the result is committed. The owner confirmed a static page without third-party requests.

## Users

A developer who works alone and moves between Claude Code, Codex and GitHub Copilot CLI on one computer. They repeat the same explanations in every session and lose what the previous session found. They know how to install a skill, read a command and check a change before accepting it.

A person who uses one agent is a secondary user. Teams are not served today.

## Product Purpose

Agent Journal is a memory that coding agents share. An agent searches it before a task, records what it learned after the owner's yes, and turns repeated findings into rules that the owner approves. It works when a later session finds and applies a lesson that an earlier one recorded.

## Positioning

- Rules come from recorded evidence. A new or changed rule stays a draft until the owner approves it, and a rule that fails goes back to review.
- Several agents and projects use the same journal. Notes of another project stay hidden unless an agent asks for them.
- The journal is a folder of Markdown files on the owner's computer. It needs no server and no database file, and it can be read without the tool.

The first two reasons lead.

## Operating Context

The reader arrives from GitHub, a search or a link, usually on a desktop computer with a terminal open. Installation takes one command and one prompt to the agent, which asks its questions before writing. The owner reads the journal with Obsidian or any editor.

## Capabilities and Constraints

- Commands: `find`, `read`, `context`, `add`, `claim`, `review`, `thresholds`, `purge`, `check`. Behaviour is documented in `README.md` and `skills/journal/`.
- An import is due at 40 briefs or after 72 hours by default. The owner can change both.
- The prompt hook of Codex and Claude Code names two results at most and stays silent on unrelated messages.
- Requires macOS or Linux, Git, Python 3.9 or later with FTS5, and Node.js for the installer.
- Terms: brief, inbox, note, rule, draft, approved, keeper, curator, journal. Use them with these meanings.
- Search matches words, not meanings.

Not available today, wanted by the owner, still to be designed. No page may present these as features:

- choosing where the journal is also sent, such as Obsidian through its official CLI, Notion through a connector or a private Git repository, with the local folder as the source;
- sharing one journal between several computers.

## Brand Commitments

- The [logo](design-kit/shared/logo/README.md) shows a stack of rules with a tick on the yellow cover. The name beside it reads “Agent Journal” in Host Grotesk. The sentences on the page write the name as "Agent journal". A new drawing is a decision of the owner.
- Typeface: Host Grotesk, with JetBrains Mono for commands and files. Both are Google fonts served from the site's own files. The owner first named Manrope or a similar font, then approved the page with these two.
- Pages are in English only.

## Evidence on Hand

- Real command output from an invented journal can be shown when it is labelled as such.
- The releases and the changelog on GitHub.
- No testimonials, usage figures, benchmarks or measured benefit exist. Do not invent them.

## Product Principles

- The owner decides. Show who approves and when.
- Say what is proven, and say what is not.
- Teach with one concrete lesson that the reader can follow from start to end.
- Commands on a page must work as printed.

## Accessibility & Inclusion

Pages follow `docs/rules/design/styling.md` and `docs/rules/design/write-web-pages.md`: keyboard use, visible focus, text at 200%, reduced motion, and content that stays complete without JavaScript or WebGL.
