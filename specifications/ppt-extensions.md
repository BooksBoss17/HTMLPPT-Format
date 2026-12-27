# PPT import extensions

[Specification](../SPECIFICATION.md) · [Multi-series example](../examples/chart.htmlppt) · [Motion](motion.md)

These fields preserve information that an importer can recover from an Office presentation. They are optional in both generations. The original Office file and a running Office suite are unnecessary for reading the embedded model. A reader can preserve an extension even when it cannot reproduce its appearance. Report those two capabilities separately.

## Charts

A simple `chart` uses `label<TAB>number` per line. With `pptChart`, keep one category per line and one tab-separated column per series following the label. The example stores this exact JSON string.

```json
"Q1\t16\t0\nQ2\t20\t\nQ3\t24\t15"
```

Series B has a recorded zero in Q1 and no value in Q2. Keep the final tab of that second row. Updating a value changes `text`. Draw from the current rows without consulting a workbook.

`pptChart.kind` describes the presentation, for example `column`, `bar`, `line`, `area`, `scatter`, `pie` or `doughnut`. `series` supplies names in column order. `title`, `colors`, `palette`, `pointColors`, `legend`, `values` and `stacked` provide presentation hints. The reference renderer accepts up to 4096 categories, 32 series and 16000 numeric positions. Missing or unusable cells remain gaps. The renderer requires at least one usable number.

## Navigation and slide content

| Field | Reference behavior |
|---|---|
| `deck.pptEngine`, `pptImportVersion`, `pptFormat` | Import provenance. Preserve known values without changing `deck.format`. |
| `slide.pptSkip` | Skip during ordinary forward and backward navigation. Retain the slide and its ID. |
| `slide.pptAdvanceMs` | A nonnegative interval in milliseconds. Keye waits until no later click group is pending and allows the last group to finish. Manual control may cancel the timer. |
| `pptJumpId` | Resolve a link to a stable slide ID before considering a legacy numeric `pptJump`. |
| `pptBackground`, `pptTile` | Imported background and tiling hints |
| `pptDrawing`, `pptCrop`, `pptFlip`, `shape` | Paths and paint, image crop, mirroring and shape presets |
| `original`, `pptText` | Implementation-specific appearance data. Do not let a stale rendering obscure an edit. |

## Fonts and media

`deck.pptFonts` holds up to 24 faces with nonblank `family`, boolean `bold` and `italic`, and an `asset` digest for EOT bytes. Older imports used budgets of 24 MiB per face and 72 MiB combined. Keye 1.26.36 preserves existing faces, maps newly imported text to bundled open fonts and embeds required fallbacks in browser HTML. Built-in fallback fonts are separate from document-owned assets. Keep fonts scoped to the document and respect the original permissions. Use fallback fonts if loading is unavailable.

A transcoded video may point `asset` at a playback copy and `pptOriginalMedia` at the untouched source bytes. Preserve both plus any `poster`. Deduplicate shared bytes by digest. Do not copy local converter commands or paths into the document.

## Imported timing

The optional step member `pptMotion` records a preset `effect`, an optional numeric `direction` from 0 to 64 and at least one applicable parameter.

| Effect | Additional fields |
|---|---|
| `in-Fly`, `out-Fly`, `in-Crawl`, `out-Crawl`, `in-Peek`, `out-Peek` | `x` or `y` as a pair of anchor (`object`, `start` or `end`) and factor in ±100, or a `wipe` |
| `in-Wipe`, `out-Wipe` | `wipe` with `up`, `down`, `left` or `right` |
| `accent-Spin` | `rotation` in ±36000 |
| `accent-GrowShrink` | Two `scale` factors, each 0–100 |
| `accent-Transparency` | `opacity` in 0–1 |

Some imports carry `pptMediaDuration` for long media, `pptShowAt` for a reveal offset, or `pptTrigger` for an event. Preserve these hints when unsupported. This profile leaves the full source timing tree, specific path drawing details and Office export fidelity implementation-dependent.
