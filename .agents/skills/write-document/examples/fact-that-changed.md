# A fact changed twice in two days

The guide to publish the project page said how to confirm its owner in Google Search Console and which sitemap to submit. Both sentences came from documentation. Two commits corrected them after a real attempt.

| Commit | Before | After |
| --- | --- | --- |
| `2ee72b6` | "Google does not say explicitly that a file under the path of a project page is enough", with a last resort | "This worked on 27 December 2026 with the file under the path of the page and no user site, although Google does not describe that case." |
| `e3fa508` | "Submit `sitemap.xml` there" | The error that Search Console gave on 28 December, another name for the same file, and "It has not been tried here yet, and it did not work for everyone." |

What makes them good corrections:

- They say what happened, on which day and under which conditions.
- They keep what the source says apart from what was seen here.
- They write that an attempt has no result yet, instead of presenting it as a solution.
- They change only the sentence that was wrong. The other steps of the guide stayed as they were.
