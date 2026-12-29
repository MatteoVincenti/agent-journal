# Check the page that visitors receive

## After a first publication or a change of address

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
