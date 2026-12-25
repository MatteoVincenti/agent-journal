---
type: guide
status: draft
description: How to check Blender, build a scene that sits on a white page, keep its file editable and remove personal paths from it.
read_when: Modelling, rendering or saving a Blender scene for a page or an image
tags: [design, blender, images, tools]
requires: [rules/design/images.md]
related: [guides/design/draw-page-assets.md, guides/design/prepare-image.md, rules/design/write-web-pages.md]
---

# Prepare a Blender scene for a page

Blender is optional and runs on the maintainer's computer. [blender-director](../../../.agents/skills/blender-director/SKILL.md) plans the work, [blender-modeler](../../../.agents/skills/blender-modeler/SKILL.md) builds the shapes and [rendering](../../../.agents/skills/rendering/SKILL.md) makes the pictures. The commands below ran on 25 December 2026 with Blender 5.3.1 on an invented scene.

## Check the versions

```sh
blender --version | head -1
git ls-remote --tags --refs --sort=-v:refname https://projects.blender.org/blender/blender.git 'v*' | sed 's#.*/##' | grep -E '^v[0-9.]+$' | head -1
```

If the installed version is behind, ask the owner before an update. The optional [Blender Lab MCP server](https://projects.blender.org/lab/blender_mcp) lets an agent work in an open window. Its add-on and its server must come from the same commit. A script in the background needs neither and leaves the owner's open scene alone:

```sh
blender -b --factory-startup -P .design/scene.py -- 1200 72 .design/scene.png
```

What follows `--` goes to the script.

## Put the scene on the page

- Render the subject and the floor as two layers. Use a transparent film (`render.film_transparent`), a floor with `is_shadow_catcher` and the pass `view_layer.cycles.use_pass_shadow_catcher`. The pass tells how much the floor darkens at each pixel, reflections included. Save the subject with transparency and the floor as an opaque picture on white.
- On the page, lay the floor over the background with `mix-blend-mode: multiply` and put the subject on top. One transparent picture with both draws pale patches where the background is darker, and lossy compression changes the colours of its thin shadows.
- Give the wall and the floor of the page a soft gradient if the reference has one. Few studio pictures have one flat white.
- Use the `Standard` view transform for a picture that must match colours of the page. `AgX` changes them.
- Compare the first render with the reference before you make a second object. Take the largest version of the reference and read its pixels: background, light from left to right, saturation in shadow and in light, widths as parts of the height, and the reflection at growing distance from the feet. Take the same values from the render. Then put the two pictures side by side.
- Find where the light comes from before you place a lamp. Shadows on the floor point away from it, and the lightest side of a round shape faces it. Measure the height of the camera from the outline of the feet.
- Keep each part that moves as its own object, with the pivot at the joint.
- Prefer a smooth surface with sheen and a fine grain to particle hair. On the maintainer's Mac a scene with dense particle hair took minutes for one frame, and one smooth character took about ten seconds at 480 pixels.
- Write text that a reader needs in HTML. Text inside a render is decoration, because it cannot be selected, enlarged or read aloud.

The `Ambient Occlusion` node made the first render wait more than two minutes on Metal, because it needs another shader. The shadow catcher already gives the contact shadow in the right direction.

Time one frame at the final size before you start a sequence. Run one render at a time, because two on the same graphics card can use up its memory.

## Keep the source

Work in `.design/`. Make one file for each asset or scene, with names from [the list of prefixes](../../../vendor/skills/blender-director/references/naming-conventions.md). Keep modifiers editable and textures in a folder beside the file. If a script builds the scene, the script is the source.

Blender writes in the file the folder where it was saved, with the name of the user. Before a file enters the [design kit](../../../design-kit/README.md), run this in it. It writes a second file with the scenes and without the data of the window, which keeps the path:

```python
import bpy

bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.make_paths_relative()
for scene in bpy.data.scenes:
    scene.render.filepath = "x" * 1000  # Overwrites the old path, which would stay behind a shorter one.
    scene.render.filepath = "//"
bpy.data.libraries.write(bpy.path.abspath("//clean.blend"), set(bpy.data.scenes), compress=True)
```

Use `clean.blend` only if this prints `0`, then open it once and check the camera, the objects and the pictures:

```sh
zstd -dcq clean.blend | strings | grep -c "$USER"
```

Delete the backups that end in `.blend1`. Then follow the [approval guide](prepare-image.md).
