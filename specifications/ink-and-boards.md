# Ink and boards

[Specification](../SPECIFICATION.md) · [Board with eraser mask](../validation/valid/board.json) · [Invalid sampling view](../validation/invalid/ink-bounds.json)

## Two places to write

A slide annotation is an ordinary element with `type` set to `ink` and an ID in that slide's order. An optional `deck.boards` array holds separate white writing surfaces in display order. They do not contribute to slide numbers, the slide order or the animation timeline.

A board MUST contain only `elements` and `order`, optionally accompanied by both `width` and `height`. Use the deck dimensions when the pair is absent. Explicit dimensions are each 1–100000. Up to 2000 boards can be stored. Every board element MUST be ink, with the common geometric and style fields. It MUST omit `asset`, `html`, `pptText`, `original`, `poster` and `pptOriginalMedia`. Apply the normal 5000-element limit and exact ID/order rule.

## Preserve editable strokes

The `ink` object MUST contain these fields.

| Member | Representation |
|---|---|
| `view` | `[x, y, width, height]` in sampling coordinates, each within ±10⁷, width and height at least 0.01 |
| `points` | Nonempty array of objects with finite `x` and `y`, each within ±10⁷ |
| `masks` | Array of eraser paths, empty for a stroke without erasures |

Each mask has a nonempty `points` array with the same bounds, a `width` in 0.01–100000 and a `matrix` of six finite coefficients in ±10¹⁴. For `[a,b,c,d,e,f]`, a mask point maps to `(a·x+c·y+e, b·x+d·y+f)` in the stroke frame.

Draw the stroke with the element's `color` and `size`. Apply each erasure to that stroke in its own frame, then position the view in the element box and apply the element transform. Retain the original points and masks when resizing or moving the box. Flattening a mask against the entire slide would erase unrelated content.
