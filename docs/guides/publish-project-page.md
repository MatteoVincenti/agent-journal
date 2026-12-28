---
type: guide
status: stable
description: Prepare, publish, check and withdraw the project page on GitHub Pages.
read_when: Creating, publishing or withdrawing the project page
tags: [github, hosting, website]
requires: [references/github-pages.md, rules/design/write-web-pages.md, rules/development/test-web-pages.md]
related: [rules/github/keep-github-files-current.md, rules/content/keep-project-page-current.md, research/content/search-and-sharing.md]
verified: 2026-12-25
stale_after: 2027-03-25
---

# Publish the project page

The page has been online since 25 December 2026, when its first deployment passed the [checks below](#check-what-visitors-receive). The [page](../../site/README.md), its tests and the workflow are in the repository.

## Get four decisions first

The owner decides each one separately. For the project page, on 25 December 2026:

| Decision | State |
| --- | --- |
| The [story](../stories/understand-and-install-from-the-page.md): who opens the page and what that person can do there | Draft, waits for the owner |
| The [design](../rules/design/keep-approved-designs.md), described in [DESIGN.md](../../DESIGN.md) | [Approved](../../site/README.md#approval), and renewed on 27 December 2026 |
| The [test package](../rules/development/test-web-pages.md#keep-the-tools-in-one-folder), which adds Node.js to one folder | Approved |
| The publication | Approved. The critique had ended at 31 out of 40, and the owner chose to publish the page as it was |

## Lay out the files

```text
site/
  public/        the files that visitors receive
    index.html
    404.html
    style.css
    page.js
    fonts/       with their licences
    social.png   image of a shared link
    icon.svg     icon of the tab, for light and dark browsers
    icon.png     the same for a browser that reads no SVG
    touch-icon.png  icon for the home screen of a phone
    sitemap.xml  the name that crawlers look for
    sitemap-agent-journal.xml  the same text, for Search Console
    llms.txt     short text for agents
    google*.html proof for Search Console that the owner controls the page
  source/        templates, drawings and the script that writes the pages
  tests/         browser tests
  serve.py       local server with the same path as GitHub
  playwright.config.mjs
  package.json   test tools only, with its lock file
```

Publish only `site/public`. Publishing from a branch accepts [the root or `docs/`](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site), which would put contributor documents online. An Actions workflow accepts any folder and does not run Jekyll.

The pages are committed after [the script](../../site/README.md#change-it) writes them, so the workflow builds nothing. Write relative addresses, such as `style.css`, because the site lives under `/agent-journal/`. In `404.html` write the complete path, such as `/agent-journal/style.css`: GitHub returns [that file](https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-custom-404-page-for-your-github-pages-site) for a missing address at any depth.

## The workflow

[pages.yml](../../.github/workflows/pages.yml) publishes `site/public` after a merge into `main` that changes that folder or the workflow. A person with write access can also start it by hand from the **Actions** tab. It checks nothing: the [tests](../../.github/workflows/test.yml) of the pull request have already run on the same files.

- The deploy action needs [write permission for Pages, an identity token and the environment](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages). Give them to this job only.
- Each action is pinned to the full commit of the newest release that is [at least 14 days old](../../SECURITY.md#how-the-repository-is-protected), unless a newer one corrects a security problem. The settings of the repository refuse an unpinned action.
- `main` does not require the `Page` job of the tests. Read its result before a merge, because a failed job that is not required does not stop one.

## Turn it on

This is needed once for each repository. The steps change the public repository. Ask the owner before each one.

1. In **Settings > Pages**, choose **GitHub Actions** as the source.
2. In **Settings > Environments > github-pages**, allow deployments only from `main`. Create the environment if it is missing.
3. Merge the approved pull request. The workflow starts by itself.
4. Add the address to the repository description and to the README after the checks below pass.

## Check what visitors receive

```sh
curl -sSI https://matteovincenti.github.io/agent-journal/ | head -1
curl -sSI https://matteovincenti.github.io/agent-journal/missing | head -1
```

Expect status 200, then 404. GitHub also answers 404 with its own page, so open `/agent-journal/missing/page` in a browser and look for the project's page with its style. Open the first page with an empty profile. Follow every link, look for failed requests and compare the page with the approved design. GitHub says that a change can take [up to 10 minutes](https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site) to appear. The cache can keep the previous file for 10 minutes more.

## Check it after a release

Run this from an up-to-date `main` when the workflow has ended. The check reads the downloaded file and compares its version, date, commands and links with the repository.

```sh
page=$(mktemp)
curl -fsS https://matteovincenti.github.io/agent-journal/ -o "$page" && python3 -m scripts.check_page "$page"
rm "$page"
```

Expect `every marked fact matches.` A line for each old fact means that the page is still the previous one. Allow for the delay and the cache described above, then read the log of the workflow.

## Let search engines and shared links find it

The [search research](../research/content/search-and-sharing.md) explains the choice of words and tags. After the page is online:

1. Open the address of the social image. Then paste the address of the page in a private message and look at the preview.
2. The owner adds `https://matteovincenti.github.io/agent-journal/` to [Search Console](https://support.google.com/webmasters/answer/34592) as a URL prefix, with the final slash, and chooses the HTML file. Publish that file unchanged beside `index.html`, then the owner presses **Verify**. Keep the file: [removing it ends the verification](https://support.google.com/webmasters/answer/9008080). This worked on 27 December 2026 with the file under the path of the page and no user site, although Google does not describe that case. If a new verification fails, try the HTML tag in the `head` of the page.
3. Submit `sitemap-agent-journal.xml` there and ask for the page to be indexed. On 28 December 2026 Search Console answered “Couldn't fetch” for `sitemap.xml`, although its live test could read the file. Owners of other GitHub Pages sites report the same error, and [one of them](https://github.com/orgs/community/discussions/199426#discussioncomment-19308312) had an identical copy with another name accepted. It has not been tried here yet, and it did not work for everyone. The page can be indexed without a sitemap.
4. Use the same address and description in the About box of the repository. Set `social.png` as its social preview if the owner approves it.

## Correct or withdraw it

- **A deployment fails.** Read the log of the job and check which version is online. Correct the cause, then run the workflow again.
- **A wrong page is online.** Revert the commit through a pull request. The merge publishes the previous files.
- **The page has to go.** Remove the DNS record of a custom domain and disable the workflow, because [a new run publishes the site again](https://docs.github.com/en/pages/getting-started-with-github-pages/unpublishing-a-github-pages-site). Then choose **Unpublish site** in **Settings > Pages**. Remove the address from the README and from the repository description.
