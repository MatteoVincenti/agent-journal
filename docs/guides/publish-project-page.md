---
type: guide
status: draft
description: Prepare, publish, check and withdraw the project page on GitHub Pages.
read_when: Creating, publishing or withdrawing the project page
tags: [github, hosting, website]
requires: [references/github-pages.md, rules/design/write-web-pages.md, rules/development/test-web-pages.md]
related: [rules/github/keep-github-files-current.md, rules/content/keep-project-page-current.md, research/content/search-and-sharing.md, research/design/page-references.md]
verified: 2026-12-25
stale_after: 2027-03-25
---

# Publish the project page

This is a draft. The [page](../../site/README.md) and its tests are in the repository. There is no Pages workflow and nothing is online. The workflow below has not run. Set the status to `stable` after the first verified deployment.

## Get four decisions first

The owner decides each one separately. For the project page, on 25 December 2026:

| Decision | State |
| --- | --- |
| The [story](../stories/understand-and-install-from-the-page.md): who opens the page and what that person can do there | Draft, waits for the owner |
| The [design](../rules/design/keep-approved-designs.md), starting from the [visual references](../research/design/page-references.md) | [Approved](../../site/README.md#approval) |
| The [test package](../rules/development/test-web-pages.md#keep-the-tools-in-one-folder), which adds Node.js to one folder | Approved |
| The publication | Not asked yet |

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
    sitemap.xml
    llms.txt     short text for agents
  source/        templates, drawings and the script that writes the pages
  tests/         browser tests
  serve.py       local server with the same path as GitHub
  playwright.config.mjs
  package.json   test tools only, with its lock file
```

Publish only `site/public`. Publishing from a branch accepts [the root or `docs/`](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site), which would put contributor documents online. An Actions workflow accepts any folder and does not run Jekyll.

The pages are committed after [the script](../../site/README.md#change-it) writes them, so the workflow builds nothing. Write relative addresses, such as `style.css`, because the site lives under `/agent-journal/`. In `404.html` write the complete path, such as `/agent-journal/style.css`: GitHub returns [that file](https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-custom-404-page-for-your-github-pages-site) for a missing address at any depth.

## Add the workflow

Put this in `.github/workflows/pages.yml`. Pin the full commit of the newest release of each action that is [at least 14 days old](../../SECURITY.md#how-the-repository-is-protected), unless a newer one corrects a security problem. The settings of the repository refuse an unpinned action.

```yaml
name: Pages

on:
  push:
    branches: [main]
    paths: [site/public/**, .github/workflows/pages.yml]
  workflow_dispatch:

permissions: {}

concurrency:
  group: pages
  cancel-in-progress: false

jobs:
  publish:
    name: Publish the project page
    runs-on: ubuntu-24.04
    timeout-minutes: 15
    permissions:
      contents: read
      pages: write
      id-token: write
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
      - uses: actions/configure-pages@45bfe0192ca1faeb007ade9deae92b16b8254a0d # v6.0.0
      - uses: actions/upload-pages-artifact@fc324d3547104276b827a68afc52ff2a11cc49c9 # v5.0.0
        with:
          path: site/public
      - id: deployment
        uses: actions/deploy-pages@368f82528645a54fb793d4d04e342629a3f51346 # v5.0.1
```

The deploy action needs [both write permissions and the environment](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages). In the same pull request:

- Correct [SECURITY.md](../../SECURITY.md), which says that workflows have read-only permissions.
- Follow the [GitHub file rule](../rules/github/keep-github-files-current.md) for the new workflow.
- Ask the owner to require the `Page` job of [Tests](../../.github/workflows/test.yml) on `main`. A failed job that is not required does not stop a merge.

## Turn it on

These steps change the public repository. Ask the owner before each one.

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

## Let search engines and shared links find it

The [search research](../research/content/search-and-sharing.md) explains the choice of words and tags. After the page is online:

1. Open the address of the social image. Then paste the address of the page in a private message and look at the preview.
2. The owner adds `https://matteovincenti.github.io/agent-journal/` to [Search Console](https://support.google.com/webmasters/answer/34592) as a URL prefix and chooses the HTML tag. Put that tag in the `head` of the page through a pull request. Google documents a property for a path, and does not say explicitly that the tag of a project page is enough. If verification fails, the host needs a user site.
3. Submit `sitemap.xml` there and ask for the page to be indexed.
4. Use the same address and description in the About box of the repository. Set `social.png` as its social preview if the owner approves it.

## Correct or withdraw it

- **A deployment fails.** Read the log of the job and check which version is online. Correct the cause, then run the workflow again.
- **A wrong page is online.** Revert the commit through a pull request. The merge publishes the previous files.
- **The page has to go.** Remove the DNS record of a custom domain and disable the workflow, because [a new run publishes the site again](https://docs.github.com/en/pages/getting-started-with-github-pages/unpublishing-a-github-pages-site). Then choose **Unpublish site** in **Settings > Pages**. Remove the address from the README and from the repository description.
