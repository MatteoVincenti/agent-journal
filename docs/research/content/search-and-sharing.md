---
type: research
status: draft
description: Search terms for the project page, the tags that search engines and shared links read, and what GitHub Pages prevents.
read_when: Choosing the title, description, tags or social image of the project page
tags: [content, github, search, website]
requires: [references/github-pages.md]
related: [guides/publish-project-page.md, rules/content/editorial-direction.md, rules/content/keep-project-page-current.md]
verified: 2026-12-25
stale_after: 2027-03-25
---

# Help people find and share the project page

The question was which words and tags let a developer find the page through a search engine or an answer engine, and recognise it in a shared link. The page was not published at that time, so nothing here has been measured on it. Set the status to `stable` after the first check in Search Console.

## Words

Google's suggestions show what people type, without a volume. They were read on 25 December 2026 for English in the United States. The list changes over time.

| Phrase that Google suggests | Place on the page |
| --- | --- |
| "shared memory for coding agents", "persistent memory for coding agents" | Title of the shared link, footer |
| "claude code memory", "codex memory", "copilot cli memory" | Title, description and first paragraph, which name the three clients beside "shared memory" |
| "codex and claude code share memory" | Title, first of the [common questions](#common-questions) |
| "claude code persistent memory across sessions" | The comparison with the instruction file: what one session passes to the next |
| "claude.md vs agents.md", "claude.md vs memory" | Heading and text of the same comparison |
| "claude code obsidian", "markdown agent memory" | The section about the folder |

The suggestions for "agent journal" are about journalists and travel agents. The name cannot bring a stranger to the page by itself, so the title joins it to "shared memory".

Google reads the main heading when it [chooses the title of a result](https://developers.google.com/search/docs/appearance/title-link). The page keeps a heading that explains who does what, and the paragraph beside it starts with "Agent journal is a shared memory for". Repeating the phrases elsewhere would only make the text worse. Google calls that [keyword stuffing](https://developers.google.com/search/docs/essentials/spam-policies#keyword-stuffing).

## Tags

| Tag | Decision |
| --- | --- |
| `title`, `description` | One each. Google sets [no length](https://developers.google.com/search/docs/appearance/snippet) and cuts them to fit the screen. The title measures 598 pixels in 20 px Arial, close to what a desktop result shows. |
| `canonical` | The complete address of the page. Google [recommends it](https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls) on the page itself. |
| `robots` | `max-image-preview:large` only. It [allows a large image](https://developers.google.com/search/docs/crawling-indexing/robots-meta-tag) in a result. |
| Open Graph | The [four required properties](https://ogp.me/) with a description, site name, locale and the size and text of the image. |
| `twitter:card` | `summary_large_image`. The documentation of X refused the request, so its use of the other Open Graph values is unverified. |
| `keywords` | Left out. Google [ignores it](https://developers.google.com/search/docs/crawling-indexing/special-tags). |
| Icon | The symbol of the logo at 16 pixels, for the browser tab. It turns white in a dark browser, where the ink could not be seen. A PNG of 96 pixels serves a browser that reads no SVG, and one of 180 pixels the home screen of a phone. Google shows [one icon for each host](https://developers.google.com/search/docs/appearance/favicon-in-search), so a project page cannot have its own there. |

The social image is a PNG of 1200 by 630 pixels, drawn from the art of the page. LinkedIn asks for [at least 1200 by 627](https://www.linkedin.com/help/linkedin/answer/a521928). It names no release, so it stays true after one.

## Structured data

The page describes itself as [`SoftwareApplication`](https://schema.org/SoftwareApplication) and its repository as [`SoftwareSourceCode`](https://schema.org/SoftwareSourceCode). The build takes the version and date from the changelog, and `scripts/check_page.py` compares them.

This does not produce a richer Google result. That needs [a rating or a review](https://developers.google.com/search/docs/appearance/structured-data/software-app), which the project does not have and must not invent. Results for questions and answers [ended on 7 May 2026](https://developers.google.com/search/updates), so the questions on the page have no `FAQPage` data.

## Common questions

On 27 December 2026 the owner asked for a list of questions, to help answer engines. The page has eight. Each title is a question as a person would type it. The answer starts with yes, no or the fact, and names the product, so that it can be quoted alone. The words are in the HTML also while a row is closed.

An answer repeats nothing that another section already explains. Three of them depend on other companies: the memory of [Claude Code](https://code.claude.com/docs/en/memory), of [Codex](https://learn.chatgpt.com/docs/customization/memories) and of [Copilot](https://docs.github.com/en/copilot/concepts/prompting-and-context/copilot-memory) was read on 27 December 2026. Read the three pages again when this document expires, and correct the month in the answer.

No source here shows that a list of questions brings more citations. Compare the queries in Search Console before adding others.

## Answer engines

Google says that its AI results need [no special markup, no `llms.txt` and no text in small pieces](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide). They use pages that ordinary search can index.

[OpenAI](https://developers.openai.com/api/docs/bots), [Anthropic](https://support.claude.com/en/articles/8896518) and [Perplexity](https://docs.perplexity.ai/guides/bots) each have a crawler for search. They follow `robots.txt`, and none asks for a tag. The complete text of the page is in its HTML, so a crawler that runs no script can read it.

A [2024 study](https://arxiv.org/abs/2311.09735) found that sources, quotations and figures made a text more visible in generated answers, and that repeated keywords did not. It used an engine built by the authors and Perplexity. For this page the useful part is to show real commands, versions, thresholds and limits, which it already does.

The build also writes a short [`llms.txt`](https://llmstxt.org/) beside the page. The proposal allows a file for one path. No search engine above says that it reads it. It gives an agent a text of 5 KB, with the limits and the common questions, instead of a page of 653 KB. Remove it if keeping it current ever costs work.

## What GitHub Pages prevents

- `robots.txt` counts only [at the root of the host](https://developers.google.com/search/docs/crawling-indexing/robots/create-robots-txt), which belongs to the user site. The account has none, so the address answers 404 and [no crawler rule applies](https://developers.google.com/search/docs/crawling-indexing/robots/robots_txt). Blocking one crawler would need a user site.
- A project page cannot have [its own site name](https://developers.google.com/search/docs/appearance/site-names) in Google results, because the name belongs to the host.
- A sitemap can sit beside the page and covers [the addresses under its folder](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap). Without `robots.txt`, submit it in Search Console.

A custom domain would remove the three limits.

## When to decide again

Look at the queries in Search Console three months after publication. Change the title if people arrive with other words. Reconsider the domain if the page brings visitors who search for the name.
