---
type: reference
description: Storage requirements and publishing options for a Markdown journal.
tags: [obsidian, notion, privacy]
status: stable
read_when: Choosing where to read, share or publish journal material
verified: 2026-12-18
stale_after: 2027-01-17
---

# Obsidian or Notion?

The journal is a folder of Markdown files on your computer. The tool reads and writes those files, so the journal itself cannot live in Notion. This page helps you decide whether to open the folder with Obsidian, and when Notion is the better place for a text.

Prices and limits were read on the official pages on 18 December 2026. They change: check the links before you rely on them.

## Short answer

| You want to | Use |
| --- | --- |
| Give your agents a memory | The journal folder alone. No other app is needed |
| Read the notes, follow their links and correct rules | The folder, opened with Obsidian |
| Let other people read, comment and edit | Notion |
| Publish a text, or keep tasks and drafts with a team | Notion |
| Keep notes that must not leave your computer | The folder, without a sync service |

You can use both: agents keep the journal in the folder, and you move a finished text to Notion when people need it.

## When Obsidian is worth it

Open the folder with Obsidian if you read the notes yourself. It shows the links between rules, notes and projects, the notes that link to the open one, and the properties of each note. It works on the same files, so an agent sees your correction in its next search, and nothing needs an import.

- **Cost:** free [for personal and commercial use](https://obsidian.md/license), without an account.
- **Data:** [plain text files in a folder](https://obsidian.md/help/data-storage). If you stop using Obsidian, the journal does not change.
- **Not needed when** only agents read the notes, or when you already have an editor that you like.

Take care with three things:

- Obsidian adds a hidden `.obsidian` folder with its settings. Search and checks ignore it. The deletion of a project reads it, and stops if the list of recent files in `.obsidian/workspace.json` names the project: close Obsidian, remove the name there and run the command again.
- Do not let two computers write to the journal through a sync service. The lock of the tool works on one computer only. [Obsidian Sync](https://obsidian.md/pricing) is a paid add-on and has the same limit for this use.
- Obsidian keeps its own copies of edited notes for recovery. After you delete a project from the journal, clear them in Settings, under File recovery.

## When Notion is worth it

Notion is made for people who work on the same pages: comments, permissions, databases with views, publishing to the web. It also has an [MCP server](https://developers.notion.com/docs/mcp-supported-tools) that agents can use. Choose it for a text that others must read or approve.

It is a poor fit for the memory of an agent, for these reasons:

- **Each search is a request over the network.** The API allows [180 requests a minute](https://developers.notion.com/reference/request-limits) for each connection on the Free and Plus plans, and 600 on Business and Enterprise. The journal answers from local files.
- **The content is on a server of another company.** An agent that reads a note sends it to the provider of its model in both cases, but with the folder there is no second copy.
- **The Free plan has a limit on what you can create, and old content counts.**

### Limits of the Free plan

| Limit | Free plan |
| --- | --- |
| Blocks, one member, workspace created from 23 November 2026 | [5,000 for the life of the workspace](https://developers.notion.com/reference/workspace-block-limits) |
| Blocks, one member, older workspace | No limit |
| Blocks, two or more members | 1,000 for the life of the workspace |
| Size of one uploaded file | [5 MB](https://www.notion.com/pricing) |
| Total file storage | 512 MB |
| Page history | 7 days |
| Guests | 10 |

A block is one piece of content: a paragraph, a heading, a list item, a table row. Deleting blocks [does not give the capacity back](https://www.notion.com/help/understanding-block-usage), and content that arrives through the API or MCP counts too. A second member lowers the limit from 5,000 to 1,000. After the limit and a grace period of three days you can still read and edit, but not add.

An example of what this means: in the journal of the maintainer a note has about 40 lines, and each line would be a block. By that estimate 5,000 blocks hold about 120 notes, and 1,000 blocks about 25. Paid plans have no block limit.

## Move a text between the two

- **From the journal to Notion:** paste the Markdown, or ask an agent that has the Notion MCP server to create the page. Remove private details first.
- **From Notion to files:** [export the page as Markdown and CSV](https://www.notion.com/help/export-your-content). Do not copy the exported files into `wiki/`: give the useful facts to an agent and let it record them with `add`, so that they get a source and a number.
