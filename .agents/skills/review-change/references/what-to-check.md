# What to check in a change

Give one verdict for each area that the change touches: what you read or ran, and what you found. "It is fine" is not a verdict. Name the areas that the change does not touch in one line.

| Area | Ask | Rule |
| --- | --- | --- |
| Result | What do the closest neighbouring input, an empty value and an explicit `false` give? | [Code design](../../../../docs/rules/development/code-design.md) |
| Files of the owner | If the write stops after the first file, what is left? What does a second run do? | [Architecture](../../../../docs/rules/development/architecture.md) |
| Private text | Can a prompt, a path or a key reach a log, an error, the vault or the network? | [Code design](../../../../docs/rules/development/code-design.md) |
| Hooks | Does the hook stay silent on an error, keep its time limit and add no request to a model or a server? | [Hook behaviour](../../../../README.md#hooks) |
| Other projects and approvals | Can a note of another project, a Draft rule or expired evidence pass? | [Schema](../../../../skills/journal/SCHEMA.md#rules-that-do-not-change) |
| Installed copy | Does the script still run alone, with the standard library and Python 3.9? Do the setup blocks work twice? | [Architecture](../../../../docs/rules/development/architecture.md) |
| Existing journals | Do old notes, settings and vocabulary still pass? | [Schema](../../../../skills/journal/SCHEMA.md) |
| Cost | Which inputs multiply each other, and what happens with ten times as many notes? | [Complexity](../../../../docs/rules/development/computational-complexity.md) |
| Dependencies | Is a new package or action needed, pinned and used where it belongs? | [Packages](../../../../docs/rules/development/packages.md) |
| Tests | Would the new test fail without the change? | [Test the result](../../../../docs/rules/development/test-the-stories.md#prove-the-assertion) |
| Words | Do the help, the guide, the changelog and the page still say what the code does? | [Editorial rules](../../../../docs/rules/content/editorial-direction.md) and [the page](../../../../docs/rules/content/keep-project-page-current.md) |

For a large change give the first six areas to one reviewer and the others to a second one. Give both the same diff.
