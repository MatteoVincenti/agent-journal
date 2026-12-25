---
type: guide
status: stable
description: Command-line steps for screens, vector art and photos with the ArtCraft programs.
read_when: Drawing a screen, an icon, an illustration or a photo for a page
tags: [design, images, tools, vector]
requires: [rules/design/images.md]
related: [guides/design/prepare-image.md, rules/design/reuse-components.md]
---

# Draw page assets from the command line

FigCraft, VectorCraft, PhotoCraft and LightCraft are optional programs on the maintainer's computer. A contributor can use any editor that keeps an editable source. The commands below ran on 25 December 2026 on invented files with FigCraft 0.21.0, VectorCraft 0.27.0, PhotoCraft 0.24.6 and LightCraft 0.23.0. Check `--version` first and ask the owner before an update.

| Need | Program |
| --- | --- |
| A screen to discuss before the code | FigCraft |
| A logo, an icon, an illustration or a social image | VectorCraft |
| Parts of an image, layers, a cut-out or another format | PhotoCraft |
| Light, colour and crop of a whole photo | LightCraft, then PhotoCraft |

Work in `.design/`, which Git ignores. These commands never drive an open window. Leave the owner's open documents, libraries and preferences alone.

## A screen

A script is a list of steps. A step named with `as` gives its identifier to the next ones.

```json
[
  {"command": "node.create", "as": "card", "params": {"type": "frame", "name": "Card", "width": 320, "height": 200}},
  {"command": "layout.add", "params": {"ids": [{"$ref": "card"}], "direction": "vertical"}},
  {"command": "node.set", "params": {"ids": [{"$ref": "card"}], "props": {"gap": 16, "padding": 24}}}
]
```

```sh
figcraft-cli run .design/screen.json --out .design/screen.figcraft
figcraft-cli info .design/screen.figcraft
```

Without `--out` the work is lost and the command still succeeds. Draw the narrow and the wide screen, and name each frame after the screen in the story. Export a picture and look at it, because a script can succeed and leave a broken layout.

## A library of components

Draw the parts of a page once and place them in the screens. The [component rule](../../rules/design/reuse-components.md) says which parts and with which names. These steps ran on 25 December 2026 with FigCraft 0.21.0.

A long script needs a session that stays open. This one has no window and reads and writes only in the folder that you name:

```sh
figcraft-cli mcp --headless --automation-read-root .design --automation-write-root .design
```

It speaks JSON-RPC on standard input and output. The tool `run_command` takes a `command` and its `params`.

1. Make a collection of variables with `variable.createCollection` and one mode for each width of the design. Fill it with the values read from the built page.
2. Draw each state as a frame with auto layout. In `props` only `fill` and `stroke` take a variable. Bind distances and text sizes afterwards with `variable.bind`.
3. Join the states with `component.createSet`, then name each one `state=rest`, `state=hover` and so on with `node.set`. The first names are placeholders.
4. Add a property to a layer of the first state with `component.addProperty`. Bind the same layer of the other states with `component.bindProperty`.
5. Record the code of the part with `codeConnect.set` and the language `raw`.
6. Export every component as a picture and look at it. Then run `design.assert` with the scope `document` and the preset `accessibility`.

Things that a successful command does not show:

- A text whose font is missing is drawn with another one. Check `text.missingFonts` first.
- An imported SVG loses the slant and the anchor of its lettering. Turn the text into outlines and place them before the import.
- A change to the words of an instance removes the styles of a part of them, such as an underline. Apply them again with `text.style`, `start` and `end`. `node.set` colours the whole text.
- To make a drawing change size and keep the weight of its lines, give every layer inside it the constraint `scale` in both directions.
- A child that fills a parent which hugs its content can leave the parent too small. Give one of the two a fixed size.

## Vector art

```sh
export VECTORCRAFT_NO_PREFS=1
vectorcraft-cli run --commands .design/arrow.json --export .design/arrow.vectorcraft --export .design/arrow.svg
vectorcraft-cli convert .design/arrow.vectorcraft .design/arrow.png --width 240
```

`vectorcraft-cli commands` lists the steps that a script can use. Read each SVG before it enters a page:

- The program writes `#000000` where the original had `currentColor` or a variable. Put the theme colour back in the export.
- It removes `role` and `aria-*`. Add them in the page, or use `alt=""` or `aria-hidden="true"` for decoration.
- Turn text into outlines with `--outline-text` in the export and keep live text in the source.
- An SVG can carry a script. Use only files that you made or read.

## Photos

```sh
lightcraft-cli render .design/photo.jpg -o .design/light.jpg --settings .design/recipe.json \
  --size 2400 --quality 92 --opt colorSpace=srgb --opt metadata=none
photocraft-cli run .design/light.jpg \
  --cmd edit.convertToProfile --params '{"profile":"srgb"}' \
  --cmd image.imageSize --params '{"width":1200}' \
  --out .design/small.jpg --quality 92 --metadata scrub
```

The recipe is a JSON file such as `{"light":{"shadows":20}}`. Remove metadata in every export, because it can hold the place where a photo was taken. In PhotoCraft use `scrub`: `none` keeps the position. `image.imageSize` also enlarges, so read the original width first.

## Hand over the result

Look at each export at its real size, in both themes. Follow the [approval guide](prepare-image.md) before anything enters the kit or a page. A missing program is no reason to install one: keep the brief and name the open step.
