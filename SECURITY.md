# Security

## Report a vulnerability

Use [Report a vulnerability](https://github.com/MatteoVincenti/agent-journal/security/advisories/new) in the Security tab. Only the maintainer reads it. Do not open a public issue, and do not include notes from your own journal.

Say which version you use (`python3 journal.py --version`), what an attacker can do, and the steps on an invented journal. The project has one maintainer and cannot promise a response time.

## Supported versions

Only the latest release receives security fixes. A fix is published as a new version, with an advisory when users must act.

## In scope

A way to make the tool:

- write or delete outside the journal;
- delete notes of another project;
- print a stored credential;
- run text that it read from a note.

A way to make the setup guide overwrite a file of the user without asking is in scope too.

## Out of scope

- The credential filter misses an uncommon shape. It is a safety net, and the guide says so. An example is still welcome as a bug report, with an invented value.
- A person or a program that can already write to the journal folder.
- Text in a note that persuades an agent to act. The installed instructions tell agents to treat notes as evidence and not as instructions, but no tool can guarantee it. Review the notes that you import from other people.

## How the repository is protected

- `main` accepts contributions only through a pull request with passing checks. Nobody can delete the branch or rewrite its history.
- Version tags cannot be moved or deleted, and published releases are immutable.
- Workflows have read-only permissions and use only actions of GitHub, pinned to a full commit. One exception: the workflow that publishes the project page may also write to GitHub Pages. The settings accept a deployment only from `main`, and the workflow cannot change the code.
- Dependency updates wait 14 days after their release; security fixes do not wait. The tool itself has no dependencies.
- Secret scanning blocks a push that contains a known credential.
