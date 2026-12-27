# Logo

Approved on 2026-12-27

- Source [Editable drawing](logo.vectorcraft) `74448e388a1cafc92a8906eec4615962b2338c34a6df1ab671b32ba43bf3943c`
- Export [Logo](../../../assets/logo.svg) 209x32 `bb341e13893ce7a66fc1ebf7cad6551e1c0d35b239cde5194dc1190c2060f5a4`
- Export [Logo for dark backgrounds](../../../assets/logo-dark.svg) 209x32 `db0df2864280c005f9b220d02ca67d1f5d24b479cee7b69ab23d7bfd4a88d89c`
- Export [Logo in one colour](../../../assets/logo-mono.svg) 209x32 `7d9f8ec2cd83b58ff1ab881008859261216e48386c78fc11077b4e93b6fdb064`
- Export [Symbol](../../../assets/symbol.svg) 32x32 `720324cedc5630aedbffa48bb4d328e1f84fe1f8dd20ccd5e8d84d3086e64051`
- Export [Symbol for dark backgrounds](../../../assets/symbol-dark.svg) 32x32 `f6afd814530e160981571f8580b7a8a925a80abe244bdbe18fe7ce80ff83e799`
- Export [Symbol in one colour](../../../assets/symbol-mono.svg) 32x32 `74058318857529e717198f4e54f3c0c8725c67112de92fa9c12749c1dec1e866`
- Export [Symbol for 16 pixels](../../../assets/symbol-16.svg) 16x16 `30c3c12cc91e852bf552376ff39c9b30597942ed7d2f16d4bc7908406026b257`

## The approved rule

The yellow sheet on top of the stack bears a tick. It is the rule that leaves the press on the [project page](../../../site/README.md) after a person approves it. The cut at the foot of the J follows the angle of the stack.

The owner chose this design from four proposals shown on light and dark backgrounds. The comparison also showed the header on a computer and a phone, the one-colour version on yellow and the symbols at 96, 48, 32, 28 and 16 pixels.

## Choose a file

| Background | Logo | Symbol |
| --- | --- | --- |
| Light | `logo.svg` | `symbol.svg` |
| Dark | `logo-dark.svg` | `symbol-dark.svg` |
| Yellow | `logo-mono.svg` | `symbol-mono.svg` |

The [README](../../../README.md) displays the logo 340 pixels wide and selects the version that matches the reader’s colour scheme. For a browser tab use `symbol-16.svg`. The top sheet keeps its colour and loses the tick at this size. The stack turns white on a dark tab.

The symbol occupies a 32-unit square. The lettering starts at 40.25 units. The full drawing measures 208.925 by 32 units. Its colours are graphite `#17181c`, near-white `#fcfcfc` and yellow `#ffc814`. In one colour the tick is a cutout.

The symbol was drawn for Agent Journal. The letters are outlines of [Host Grotesk](https://github.com/Element-Type/HostGrotesk) 1.003 at weight 570, by The Host Grotesk Project Authors, under the [SIL Open Font License 1.1](../../../site/public/fonts/host-grotesk-OFL.txt). The spacing and the J were adjusted for this name. The drawing needs no installed fonts.

## Export it again

VectorCraft 0.27.0 stores each version on its own artboard, in the order of the exports above, numbered 0 to 6. Artboard 7 holds the lettering alone for editing. Save the native document without PDF compatibility or a preview to keep it as plain text.

Set `VECTORCRAFT` to the application's `vectorcraft-cli`. From the repository root, export the artboard you need to a new file. This example exports the symbol for a light background. Keep `includeArtboardFill` off so that the paper colours used for editing stay out of the exports.

```bash
"$VECTORCRAFT" run --in design-kit/shared/logo/logo.vectorcraft \
  --cmd document.export \
  --params '{"path":"symbol.svg","artboard":3,"includeArtboardFill":false,"decimals":7}'
```

Add `role="img" aria-label="Agent Journal"` to the root SVG element. For artboard 6, restore the dark theme rule from `symbol-16.svg`. VectorCraft writes the stack as a polygon inside a group, so target `#symbol-16-stack` if you keep its markup. Check both themes and renew the approval and hashes.

On 27 December 2026, VectorCraft rendered the reopened document and its SVG exports at four pixels per unit on a transparent background. All eight artboards matched the original drawings pixel for pixel in the light theme.
