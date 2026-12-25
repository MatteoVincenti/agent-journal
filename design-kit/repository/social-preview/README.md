# Social preview

Approved on 2026-12-25

- Source [Editable drawing](social-preview.svg) `0907f0f95e776c36737b597f763b140fe652126ff806987e8b51436921a2a9c8`
- Export [Social preview](../../../assets/social-preview.png) 1280x640 `c4833e51675ecd3c1d5703e490eb1b9643c69c1e77e39e327ab3f5c32ed9f8da`

## What it shows

The image that appears when someone shares a link to the repository. The symbol of the [logo](../../shared/logo/README.md) stands on the floor as a large journal. Three terminals, the agents, send their sheets into its spine on a belt. The yellow bookmark comes out of the front and brings back two sheets with a tick, which stand for what the owner approved. Beside it are the logo and the sentence "A shared memory for coding agents."

The owner rejected a black journal drawn as a solid and asked for the style of the drawings on the project page. They found the next version, a ring of agents around a box, not good enough. They approved this one after seeing it at full size and in mock-ups of a feed, a chat on a dark ground and thumbnails 300 and 160 pixels wide. At 160 pixels the logo, the journal and the bookmark remain clear. The sheets and the prompts do not.

If the image is used on a page, describe it with this text: "Three terminals send sheets into a large journal. Its yellow bookmark brings back two approved sheets."

## Use it

The file belongs in the repository settings on GitHub, under **Social preview**. GitHub does not read it from this folder: after a change, the owner uploads it again.

## Construction

The drawing is isometric, at 30 degrees, on `#fcfcfc`. Its faces are `#ffffff`, `#eff0f3` and `#d6d9df`, the dark parts are `#2b2d33` and the yellow is `#ffc814`. The terminals, the belt and the sheets come from the drawings of the project page, with thicker lines because the image is seen small. The journal was drawn for this image from the measures of the symbol.

The source is one SVG file without external references. Its groups are named `base`, `journal`, `slit`, `bookmark`, `approved`, `agents`, `belt`, `sheets`, `logo` and `sentence`. The sentence is live text in [Host Grotesk](https://github.com/Element-Type/HostGrotesk) 1.003, by The Host Grotesk Project Authors, under the [SIL Open Font License 1.1](https://openfontlicense.org/). A reduced copy of the font is embedded in the file. A browser uses it. A vector editor may need the font installed.

## Export it again

Set `CHROME` to the program file of Google Chrome and run this command from the root of the repository.

```bash
"$CHROME" --headless --disable-gpu --hide-scrollbars --force-device-scale-factor=1 --window-size=1280,640 \
  --screenshot="$PWD/social-preview.png" "file://$PWD/design-kit/repository/social-preview/social-preview.svg"
```

With Chrome 159 on macOS, 16 of the 819,200 pixels differ from the approved file, by at most 14 levels out of 255, at the tip of the bookmark in the logo. Without `--disable-gpu` the edges are smoothed in another way. The approved file was photographed from an HTML draft with the same drawing. After a change, renew the approval and the hashes.
