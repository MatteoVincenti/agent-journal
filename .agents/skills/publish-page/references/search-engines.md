# Let search engines and shared links find the page

The [search research](../../../../docs/research/content/search-and-sharing.md) explains the choice of words and tags. After the page is online:

1. Open the address of the social image. Then paste the address of the page in a private message and look at the preview.
2. The owner adds `https://matteovincenti.github.io/agent-journal/` to [Search Console](https://support.google.com/webmasters/answer/34592) as a URL prefix, with the final slash, and chooses the HTML file. Publish that file unchanged beside `index.html`, then the owner presses **Verify**. Keep the file: [removing it ends the verification](https://support.google.com/webmasters/answer/9008080). This worked on 27 December 2026 with the file under the path of the page and no user site, although Google does not describe that case. If a new verification fails, try the HTML tag in the `head` of the page.
3. Submit `sitemap-agent-journal.xml` there and ask for the page to be indexed. On 28 December 2026 Search Console answered “Couldn't fetch” for `sitemap.xml`, although its live test could read the file. Owners of other GitHub Pages sites report the same error, and [one of them](https://github.com/orgs/community/discussions/199426#discussioncomment-19308312) had an identical copy with another name accepted. It has not been tried here yet, and it did not work for everyone. The page can be indexed without a sitemap.
4. Use the same address and description in the About box of the repository. Set `social.png` as its social preview if the owner approves it.
