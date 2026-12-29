# Correct or withdraw the page

- **A deployment fails.** Read the log of the job and check which version is online. Correct the cause, then run the workflow again.
- **A wrong page is online.** Revert the commit through a pull request. The merge publishes the previous files.
- **The page has to go.** Remove the DNS record of a custom domain and disable the workflow, because [a new run publishes the site again](https://docs.github.com/en/pages/getting-started-with-github-pages/unpublishing-a-github-pages-site). Then choose **Unpublish site** in **Settings > Pages**. Remove the address from the README and from the repository description.
