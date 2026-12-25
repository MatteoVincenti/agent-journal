# Blender Lab MCP workflow

Use only the [official Blender Lab setup](https://www.blender.org/lab/mcp-server/) and its [stdio instructions](https://projects.blender.org/lab/blender_mcp/wiki/Setup). This project requires the Blender Lab MCP server and add-on. If either is missing or fails, stop and report the failure. Do not switch to a standalone script, a third-party server, a raw connection or a manual scene edit.

## Before editing

1. Confirm the file, task, allowed changes and destination. Treat any Python example in a specialist guide as a description of the Blender API. Run reviewed operations only through MCP.
2. Inspect the server identity and live tool schemas. See `mcp-tools.md`. A tool that runs code has access to local data. Review it before execution. Keep services local and private files out of requests.
3. For a reference image, complete `reference-analysis-template.md`. Capture a baseline with the approved camera. See `reference-image-match.md`.
4. Query the scene, collections, materials and target objects before changing them. Follow `naming-conventions.md` for new assets. Preserve existing project names, hierarchy, camera, animation and export contracts.

## Execute and check

Work on a copy. Apply changes in small steps and check object counts, transforms, material assignments, triangle counts and rendered views between steps. Compare the final export in its target application.

If a call fails, check the selected file, arguments and returned error. Resolve the cause and inspect the scene before retrying a change. Save the original only within the approved scope. Report what changed, what was verified and what remains uncertain.
