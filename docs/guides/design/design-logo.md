---
type: guide
status: stable
description: Construct a symbol on a grid, adapt professional letters and test the logo at real sizes.
read_when: Designing or reviewing a logo, a wordmark or custom letters
tags: [design, logo, lettering, images]
requires: [rules/design/keep-approved-designs.md]
related: [guides/design/prepare-image.md, rules/design/styling.md]
verified: 2026-12-25
stale_after: 2027-12-25
---

# Design a logo and its lettering

Use this guide for a symbol, a wordmark or both. Keep drafts under `.design/`. A finished draft still needs the owner's decision and the [export procedure](prepare-image.md).

The sources were read on 25 December 2026. Most are advice from type and logo designers. Where a number below is a starting value for this guide, the text says so. Correct it by eye.

## Before drawing

Write one sentence that says what the symbol shows and why it belongs to this product. Collect the references the owner likes and name what they share, such as weight, corners, use of empty space or a joined pair of letters. Take the principle and leave the drawing.

Check the idea against three questions attributed to Sagi Haviv in [this summary](https://medium.com/designorex/the-3-rules-of-good-logo-design-9ccc05567310): is it appropriate, is it distinctive and memorable, is it simple? The same page gives a practical test: someone who has seen it once or twice can describe or sketch it. Search for well-known symbols of the same object and list what sets yours apart.

## Construct the symbol

1. Draw about ten small studies that change one thing at a time, such as the view, the size of the face or the thickness of the object. Compare them side by side at large size and at 32 pixels.
2. Start in one colour. Add the accent afterwards and keep a version without it.
3. Redraw the chosen study on a grid of whole units, 32 to 36 for the height. Choose one module, for example the width of the main stroke, and one angle for every slanted line. Repeat them in the details.
4. Try the front view first. Add volume only if the object stays recognisable and keeps its character. A thick side takes weight from the face, and an inner line that ignores the angle of the volume looks like a mistake.
5. Correct by eye. Shapes aligned by their outer limits [can look off centre](https://inkbotdesign.com/designing-logos-grid-system/), and no fixed percentage corrects every mark.
6. Redraw the symbol for 16 pixels on a grid of 16 units. Widen the gaps, remove small notches and align edges with whole units. A reduced copy of the large drawing blurs.

The construction drawing must show measures that were used. Circles added over a finished mark [prove nothing](https://inkbotdesign.com/designing-logos-grid-system/) about it. A circular arc joined to a straight line [changes curvature abruptly](https://www.johndcook.com/blog/2018/02/13/squircle-curvature/). If the join shows at large sizes, use a smoother corner.

## Adapt professional letters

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

## Put symbol and word together

Relate every distance to the module:

- Give the uprights of the letters the width of the module.
- Put the word on the base of the symbol. Align the ascenders with an edge that exists in the symbol.
- If a part of the symbol hangs below the base, end the descenders on the same line.
- Set the gap between symbol and word to one or two modules and record it.
- Define a clear space around the logo. GitLab, for example, uses [the x-height of its wordmark](https://design.gitlab.com/brand-logo/core-logo/).

## Merge the outlines

Overlapping pieces are convenient while drawing. Merge them before an export so that every letter is one outline plus its counters. With VectorCraft installed, its command-line tool does this without opening a window.

```bash
"$VECTORCRAFT" run --in word.svg --cmd select.all --cmd object.pathfinder.unite --export word.vectorcraft --export word-merged.svg
```

Count the contours in the result. The word `on` needs three: two outlines and one counter. More means that an overlap survived. Fewer means that a counter was filled.

The exported SVG replaces `currentColor` with a fixed colour, removes `role` and `aria-label`, and moves the origin of the `viewBox` to zero. Copy the merged path into your own SVG with the right attributes. Keep the `.vectorcraft` file as the editable source.

## Test the result

Ask a reviewer who has not seen the draft to say what the symbol shows and to read the word before you explain either. Repeat with a new reviewer after each round of corrections. An AI reviewer can find defects, but it does not replace a person.

- **Size:** view the symbol at 96, 48, 32 and 16 pixels and the full logo at its smallest width. Inspect an enlarged capture at normal pixel density, because a high-density screen hides blurred edges.
- **One colour:** the logo must stay recognisable in black alone and in white alone. Where two parts now share a colour, leave a gap between them.
- **Dark background:** a white shape on black [looks heavier](https://logogeek.uk/logo-design/optical-corrections/) than the same shape in black on white. Prepare a slightly thinner version if the difference shows.
- **Accent:** calculate its contrast with each background. A vivid yellow can fall below 2:1 on white and exceed 10:1 on black, so do not let it carry a letter or an essential shape on white. WCAG [exempts logotypes](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) from its text contrast requirement. A logo that serves as a control still has to be visible.
- **Reading:** ask someone who does not know the name to read it aloud.
- **Originality:** put the draft beside the references. If a detail is recognisable as theirs, replace it.

The draft passes when the word is read correctly, the symbol is recognised at 16 pixels and the one-colour version works. If it fails at small sizes, simplify the small version first. If the word is misread, remove a join before changing the spacing.

Report which checks you ran and which still need a person.
