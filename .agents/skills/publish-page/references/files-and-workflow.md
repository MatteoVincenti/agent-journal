# The files of the page and the workflow that publishes them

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

The pages are committed after [the script](../../../../site/README.md#change-it) writes them, so the workflow builds nothing. Write relative addresses, such as `style.css`, because the site lives under `/agent-journal/`. In `404.html` write the complete path, such as `/agent-journal/style.css`: GitHub returns [that file](https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-custom-404-page-for-your-github-pages-site) for a missing address at any depth.

## The workflow

[pages.yml](../../../../.github/workflows/pages.yml) publishes `site/public` after a merge into `main` that changes that folder or the workflow. A person with write access can also start it by hand from the **Actions** tab. It checks nothing: the [tests](../../../../.github/workflows/test.yml) of the pull request have already run on the same files.

- The deploy action needs [write permission for Pages, an identity token and the environment](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages). Give them to this job only.
- Each action is pinned to the full commit of the newest release that is [at least 14 days old](../../../../SECURITY.md#how-the-repository-is-protected), unless a newer one corrects a security problem. The settings of the repository refuse an unpinned action.
- `main` does not require the `Page` job of the tests. Read its result before a merge, because a failed job that is not required does not stop one.
