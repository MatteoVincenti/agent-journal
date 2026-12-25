# Blender Lab MCP tools

Use the tools advertised by the [official server](https://projects.blender.org/lab/blender_mcp). Verify their names, parameters and annotations with `tools/list` before calling them. For the full set see the [official tool reference](https://projects.blender.org/lab/blender_mcp/src/branch/main/readme_tools.rst).

| Task | Tool |
|---|---|
| Inspect a saved file | `get_blendfile_summary_datablocks_for_cli`, `get_blendfile_summary_missing_files_for_cli` |
| Inspect the connected scene | `get_blendfile_summary_datablocks`, `get_objects_summary`, `get_object_detail_summary` |
| Check documentation | `get_python_api_docs`, `search_api_docs`, `search_manual_docs` |
| Find and capture a window or area in interactive Blender | `get_screenshot_of_window_as_json`, `get_screenshot_of_window_as_image`, `get_screenshot_of_area_as_image` |
| Render an interactive view | `render_thumbnail_to_path`, `render_viewport_to_path` |
| Run a reviewed operation on a trusted file in the background | `execute_blender_code_for_cli` |
| Run a reviewed operation in the connected instance | `execute_blender_code` |

For changes, prefer the existing project command. Both execution tools are destructive operations. They use Blender's Python API internally and return a dictionary in `result`. Confirm the file and process before editing. A background instance cannot capture an interactive window. Use an MCP render for visual checks there. Stop if the required tool is absent.
