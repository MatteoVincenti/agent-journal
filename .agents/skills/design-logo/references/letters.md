# Adapt professional letters

The sources were read on 25 December 2026. Most are advice from type and logo designers. Where a number is a starting value of this guide, the text says so. Correct it by eye.

Start from the outlines of a professional typeface and change a few details. Draw a name from scratch only when someone with experience in type design can review it. Uneven weight and awkward curves are easy to see in a word and slow to correct.

1. Compare the name in several heavy typefaces. Choose one whose stroke weight suits the symbol.
2. Check the licence of the font file. The SIL Open Font License [allows use in graphics](https://openfontlicense.org/how-to-use-ofl-fonts/) without an acknowledgement. Other licences can restrict changes to the outlines.
3. Convert the text to outlines. Shorten ascenders and descenders if the word needs to be [more compact](https://ohnotype.co/blog/type-to-logotype).
4. Change one place in the word, and take its shape from the symbol. A cut angle, a stroke end or a joined pair is enough.

VectorCraft can outline a font that is installed. In this example `Inter` and `on` are placeholders. Set `VECTORCRAFT` to its `vectorcraft-cli` file.

```bash
"$VECTORCRAFT" run --cmd file.new --params '{"width":600,"height":300}' --cmd text.create --params '{"x":20,"y":200,"text":"on","size":200,"font":"Inter","style":"SemiBold"}' --cmd select.all --cmd type.createOutlines --params '{}' --export word.svg
```

New or changed strokes must follow the letters around them:

| Decision | Starting value | Reason |
| --- | --- | --- |
| Level strokes | Copy those of the typeface | [Horizontal strokes look heavier](https://frerejones.com/blog/typeface-mechanics-002) than vertical ones of the same width, so the typeface already makes them thinner. |
| Overshoot of round letters | 1% to 3% of the x-height, above and below | A round shape of the same height [looks smaller](https://en.wikipedia.org/wiki/Overshoot_%28typography%29) than a flat one. |
| Curve points | At the highest, lowest, leftmost and rightmost points, with level or upright handles | Curves with [few points at the extremes](https://ohnotype.co/blog/drawing-vectors) are easier to correct. |
| Corners and stroke ends | One rule for all letters | Rounding [a few corners at random](https://ohnotype.co/blog/type-to-logotype) looks like a mistake. |
| Heights | Either equal or clearly different | Two tops that almost align look like an error. |

## Join letters for a reason

A joined pair should improve the spacing or carry the idea of the symbol. [Ohno Type](https://ohnotype.co/blog/type-to-logotype) warns against a ligature that only asks to be noticed. Use one continuous join in the word before trying a second.

Read the joined word without knowing the name. Check these failures in particular:

- `r` followed closely by `n` reads as `m`.
- `u` and `r` sharing one wave read as `s` or `v`.
- `a` running into `l` reads as `d`.
- `t` without the left part of its bar reads as `h`.

Keep the features that identify each letter, such as the dot of the `j` and both sides of the bar of the `t`. Prepare a second version with fewer joins to compare legibility.

## Calculate the spacing, then look

Equal distances between letters do not look equal. [Glyphs](https://glyphsapp.com/learn/spacing) starts from `n` and `o`: the space beside an `o` is about a third of its inner width, less for large sizes, and the space beside an `n` is about 1.5 times that of the `o`.

For a single word you can calculate the white between letters instead:

1. For each letter, measure the empty area on its left and right within the x-height. Ignore anything deeper than a fixed limit, so that the opening of an `r` or `e` does not count in full. A limit of 12% of the x-height is our starting value.
2. Tighten the spacing of the typeface, then take the mean of all pairs as the goal. About 18% of the x-height gives a tight, heavy word.
3. Open or close each pair until it holds that mean.
4. Set a smallest distance, about 10% of the x-height, for pairs that would almost touch, such as `n` and `t`.
5. Look at the word at the size where it will be used. Zooming in [leads to spacing that is too tight](https://glyphsapp.com/learn/spacing). Correct the limit or the average before moving a single letter.

## Merge the outlines

Overlapping pieces are convenient while drawing. Merge them before an export so that every letter is one outline plus its counters. With VectorCraft installed, its command-line tool does this without opening a window.

```bash
"$VECTORCRAFT" run --in word.svg --cmd select.all --cmd object.pathfinder.unite --export word.vectorcraft --export word-merged.svg
```

Count the contours in the result. The word `on` needs three: two outlines and one counter. More means that an overlap survived. Fewer means that a counter was filled.

The exported SVG replaces `currentColor` with a fixed colour, removes `role` and `aria-label`, and moves the origin of the `viewBox` to zero. Copy the merged path into your own SVG with the right attributes. Keep the `.vectorcraft` file as the editable source.
