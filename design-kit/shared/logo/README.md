# Logo

Approved on 2026-12-25

- Source [Editable drawing](logo.vectorcraft) `7cadcdaf746bca6dd634aa8746e6d35660a6cafd2d788204661db8b93772ab10`
- Export [Logo](../../../assets/logo.svg) 2456x360 `4f6f2fc6a0af0db5d959826a36ebf4bfa99f36e8144733cf5c1767d9d0ba6566`
- Export [Logo for dark backgrounds](../../../assets/logo-dark.svg) 2456x360 `036f900fa6e59521f8fff7ee7836fff301a4412e7f859ae81d83f706a874a026`
- Export [Logo in one colour](../../../assets/logo-mono.svg) 2456x360 `90591123b5f4dcb6d12e2790ebf71368a7c698f06c047ee4fa1233e26ba376ea`
- Export [Symbol](../../../assets/symbol.svg) 240x360 `fab7f1c3b3ba2004f2b389a47f63868aa8aca4f8c59c45bffdca6b06b6f4e0fe`
- Export [Symbol in one colour](../../../assets/symbol-mono.svg) 240x360 `c2ff467d177829c518fa670ff903c0b1e6e2d84c2e05fe092d504d5b294dcbd7`
- Export [Symbol for 16 pixels](../../../assets/symbol-16.svg) 16x16 `b3f934c1faa3c4f7a5f5a8b29958dbab4275aa4969f210152d2ab7299fcff3cf`

## What it shows

A closed journal that winks. The eyes are two terminal cursors, a block and an underline. The slit of the pages is the mouth and the bookmark is the tongue. In the word, the bar of the `t` continues into the head of the `j`, whose tail ends like the bookmark.

The owner chose the front view over a view at 45 degrees, whose side was too thick. They also chose the square join of `t` and `j` over a curved one. They approved the drawing after seeing it on white, black and yellow, in a sample README in light and dark, and at 96, 48, 32 and 16 pixels.

## Choose a file

| Background or size | File |
| --- | --- |
| Light | `logo.svg` or `symbol.svg` |
| Dark | `logo-dark.svg` |
| Yellow or any other colour | `logo-mono.svg` or `symbol-mono.svg` |
| 16 pixels | `symbol-16.svg`, drawn on whole pixels |

The [project README](../../../README.md) shows `logo.svg` and `logo-dark.svg`, 340 pixels wide.

The bookmark is `#ffc814` and the ink is `#0b0b0b`. The yellow has a contrast of 1.55:1 on white, so nothing that must be read can depend on it.

## Construction

The symbol is 24 by 36 units, ten points each in the files. The module is 6 units: the width of the bookmark, the stems of the letters and the drop below the baseline. The ascenders align with the top of the open eye. The gap between symbol and word is 9 units.

The letters are outlines of Geist ExtraBold 1.800, by [The Geist Project Authors](https://github.com/vercel/geist-font), under the SIL Open Font License 1.1. The licence [allows use in a logo](https://openfontlicense.org/how-to-use-ofl-fonts/) without an acknowledgement. The ascenders and the tail of the `j` are shortened, the join is drawn for this word and the spacing is adjusted pair by pair. No font file is needed to open the source. The symbol was drawn for this project.

## Export it again

The source was made with VectorCraft 0.27.0. It is saved compressed, with `convert IN OUT --compress`: the plain file embeds a PDF preview that fails the whitespace check. Its artboards are, from 0 to 6: `logo`, `logo-dark`, `logo-mono`, `symbol`, `symbol-mono`, `wordmark` and `symbol-16`. The word alone has no approved export. Set `VECTORCRAFT` to the `vectorcraft-cli` file of the application and choose the artboard by number.

```bash
"$VECTORCRAFT" convert design-kit/shared/logo/logo.vectorcraft symbol.svg --artboard 3
```

Delete the object named `background` before exporting `logo-dark`. It is only there to make the white letters visible while editing. VectorCraft writes the same drawing with different markup. Add `role="img"` and `aria-label="Agent Journal"` to the `svg` element, then renew the approval and the hashes. On 2026-12-25 each artboard matched its approved file pixel by pixel.
