---
name: publish-page
description: Change the text or the facts of the project page, publish it on GitHub Pages, check it online, register it in Search Console, or correct and withdraw it. Use when the page says something old, a deployment fails, the sitemap or a shared link does not work, or another repository needs a page. Skip a new version of the journal and a change of the design.
metadata:
  internal: "true"
---

# Publish the project page

The page is in [site/](../../../site/README.md). A merge into `main` that changes `site/public` puts it online at once. The owner decides each publication.

| Case | Open |
| --- | --- |
| A sentence, a command or a number is old | [The rule on the page](../../../docs/rules/content/keep-project-page-current.md) says which part to review, then all the steps |
| The check reports a fact, or a new fact needs a mark | [Facts and build](references/facts-and-build.md) |
| A file, an address or the workflow changes | [Files and workflow](references/files-and-workflow.md) |
| A deployment failed, or a wrong page is online | [Correct or withdraw](references/correct-or-withdraw.md) |
| Search Console, the sitemap or the preview of a link | [Search engines](references/search-engines.md) |
| A page for another repository, or the first publication | [Turn it on](references/turn-on.md), with the [limits of GitHub Pages](../../../docs/references/github-pages.md) |

## Steps

1. Edit `site/source/page.html` for the text, and `style.css` or `page.js` in `site/public` for the look and the behaviour. For HTML, CSS or browser code follow the [page rule](../../../docs/rules/design/write-web-pages.md). A new design goes through [build-page](../build-page/SKILL.md).
2. Build and compare. Correct and repeat until every marked fact matches:

   ```sh
   python3 site/source/make.py
   python3 -m scripts.check_page
   ```

3. Read the changed sentences on the page. Run the [browser tests](../../../DEVELOPMENT.md#test-the-project-page) if more than the marked facts changed.
4. Open the pull request and say what changed on the page. Merge only after the owner's yes, when `Linux`, `macOS` and `Page` have passed on that commit. `main` does not require `Page`, so read it yourself.
5. When the Pages workflow ends, [check the page online](references/check-online.md#check-it-after-a-release).

## Easy to miss

- The page describes the latest release. A feature that exists only on `main` waits for the release that contains it, with [publish-release](../publish-release/SKILL.md).
- The list “Recent changes” is written by hand.
- The cache can show the old page for 20 minutes.
- Only the owner submits an address or a sitemap in Search Console.
- `google*.html` proves who controls the page. Never delete it.

Report the pull request, the result of the online check and the browsers that you did not try.
