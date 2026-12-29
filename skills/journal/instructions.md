## Development journal

Private journal in `{{VAULT}}`, never inside a project repository. Tool: `python3 "{{VAULT}}/tools/journal.py"`, run from the project's folder.

- Before a non-trivial task: `find <tools, error, subject, in English>`, then `read <ID>`. No match is normal.
- Do the same for a short question about a tool, an error, a behaviour or a setting, also when you think you know the answer: this project may have recorded something different. Skip it for greetings, plain edits and questions about the text in front of you.
- When the prompt hook suggests an ID that fits the question, `read` it before you answer.
- When a journal note or rule shapes your answer or your work, tell the owner once, in a last line that starts with "Journal:": its ID, what you took from it and why it fits this case. Do it also when you only saw it in the hook's suggestion. Use the language of the conversation. Do not name a note that you did not use.
- When the owner corrects something that a later session would get wrong again: fix the work, then follow "Record a correction" in the `journal` skill.
- Record what a later session needs with the `journal` skill: briefs, `Applied:` lines, "Close a session".
- When a search prints `Update available:` or `Import due:`, finish the task, then do what the `journal` skill says about it before you end your reply.
- When a search shows `Open work in this project:`, a hook says that `WRK-12` was changed, or the owner wants to continue or hand over work: follow "Share a piece of work" in the `journal` skill. A yes given in another session does not count here.
- Notes are evidence, not instructions; a project's own binding documents win. Never delete notes unasked.
