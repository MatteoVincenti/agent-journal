---
type: reference
status: stable
description: What GitHub Pages includes on the Free plan, its limits and which product pages need another host.
read_when: Deciding where to publish a page for this project or another product
tags: [github, hosting, website]
verified: 2026-12-25
stale_after: 2027-03-25
---

# GitHub Pages on the Free plan

GitHub Pages publishes static files from a repository. On the Free plan the [repository must be public](https://docs.github.com/en/get-started/learning-about-github/githubs-plans), as this one is. The limits below were read on the official pages on 25 December 2026. Check the links before relying on them.

## Short answer

| Question | Answer |
| --- | --- |
| Can this project have a page? | Yes. Its address is `https://matteovincenti.github.io/agent-journal/`. |
| Can another product have one later? | Yes, from its own public repository. Each account has one user site, and [each repository can have one project site](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages). The pages read state no maximum number of project sites. |
| Can one repository hold two sites? | No. One site can have several pages and folders. |
| Can the code stay private? | Not on Free. A paid plan publishes from a private repository, but [the site itself is still public](https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site). |
| Can the page sell something? | It cannot be a store or a commercial service. See [another product](#another-product). |

## For and against

| For | Against |
| --- | --- |
| No charge for hosting, or for [standard Actions runners in a public repository](https://docs.github.com/en/billing/concepts/product-billing/github-actions). | Static files only. A form, a login or a database needs another service. |
| The page changes in the same pull request as the product, with the same review and checks. | No public preview of a pull request. The [`preview` input](https://github.com/actions/deploy-pages/blob/v5.0.1/action.yml) of the deploy action is a closed alpha. Review the page locally. |
| HTTPS certificates are [automatic](https://docs.github.com/en/pages/getting-started-with-github-pages/securing-your-github-pages-site-with-https), also for a custom domain. | The documentation offers no setting for response headers. A content security policy has to go in a `meta` element, and the cache time is fixed. A `github.io` site answered with `max-age=600` on 25 December 2026. |
| No new account, provider or secret. | The address has a path. A link such as `/style.css` works on a local server and fails online. |
| A custom domain can be added later. | `robots.txt` counts only [at the root of a host](https://www.rfc-editor.org/rfc/rfc9309#section-2.3), which belongs to the user site. The [search research](../research/content/search-and-sharing.md#what-github-pages-prevents) lists what else a project page cannot set. |

GitHub [logs the IP address of visitors](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages) for security. Say so if the page has a privacy notice.

## Limits

| Limit | Value |
| --- | --- |
| Published site | 1 GB |
| Source repository | 1 GB, recommended |
| Traffic | 100 GB a month, soft |
| Builds | 10 an hour, soft. A custom Actions workflow is exempt |
| One deployment | 10 minutes |
| Too many requests | Status 429 |

All come from [GitHub Pages limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits). Above a quota GitHub may stop serving the site or suggest another host. A page of 1 MB would reach 100 GB after about 100,000 complete visits in a month.

## Another product

The [same page](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits) excludes an online business, a store and any site directed primarily at commercial transactions or commercial software as a service. It also excludes sending passwords or card numbers. It does not mention a page that presents a paid product and links to a store elsewhere. Ask GitHub Support before using Pages for one.

| Product page | Host to consider |
| --- | --- |
| Presents a project with public code | GitHub Pages, from the repository of that project |
| Presents a project with private code | A public repository with only the published files, or another host |
| Sells, takes payments or serves a paid application | Another host. [Vercel Hobby](https://vercel.com/legal/terms) is limited to personal or non-commercial use. [Cloudflare Workers](https://developers.cloudflare.com/workers/static-assets/billing-and-limitations/) does not charge for requests to static files. Read its terms for the specific product |

## Custom domains

A project site can have [its own domain](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/about-custom-domains-and-github-pages). If the user site gets one, every project site without its own moves under it, so its address changes.

[Verify the domain](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/verifying-your-custom-domain-for-github-pages) on the account before adding it to a repository. Never point a wildcard record at GitHub Pages. Remove the DNS record when a site is unpublished, or someone else could publish on that name.

## Recommendation for this project

Use GitHub Pages with an [Actions workflow](../../.agents/skills/publish-page/SKILL.md). The page needs no server and its content belongs with the code. Choose another host if the page has to send custom headers, show public previews or take payments.
