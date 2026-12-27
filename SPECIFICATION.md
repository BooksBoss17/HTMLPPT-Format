# HTMLPPT Open Format Specification 1.0

**Technical draft 4** · 27 December 2026 · [Keye 1.26.36 reference snapshot](https://github.com/BooksBoss17/Keye/tree/623f991a24b7876094ce879e8d7425d5cfda3692)

## 1. Scope and terminology

HTMLPPT supports a native working file and a self-contained HTML presentation. Both use the same editable slide model. The native file delegates rendering to a compatible application. The HTML profile includes its player. Detect the container before choosing the document generation.

**MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT** and **MAY** indicate requirements, prohibitions, recommendations and options within this draft. Sections 2–11 and the linked chapters specify the interchange profile. Clearly marked reference behavior, tool limits and examples are informative. The prose governs where the schemas cannot express a rule. [Conformance](CONFORMANCE.md) separates claims for readers, players, writers and editors.

### 1.1 Choose the document generation

| `deck.format` | Condition at write time | Schema for the complete JSON payload |
|---|---|---|
| `classpage/1` | No component has a `dependencies` member | [Generation 1](schemas/classpage-1.schema.json) |
| `classpage/2` | One or more components reference locked offline libraries | [Generation 2](schemas/classpage-2.schema.json) |

The generation MUST match this table. A writer MUST omit empty dependency arrays. Only a component can carry dependencies. Adding the first lock selects `classpage/2`. Removing the last lock returns the next export to `classpage/1`. A reader MUST report an unknown generation or a generation mismatch before editing. It MUST NOT guess a version from a file name, a library string inside HTML or the presence of a binary asset.

Either generation can carry web pages, interactive HTML, diagrams, rich text, equations, ink, boards and import metadata. A generation check alone gives no assurance that a player renders every feature. `v1.0.0-draft.4` identifies this publication. It never appears in `deck.format`.

## 2. Container structure

For a ZIP signature readers MUST follow the [native working file profile](specifications/native.md), including its version, limits and asset closure. A binary presentation uses `.htmlppt`. Reject malformed ZIP input. Detect legacy text independently of its `.htmlppt` or `.html` suffix. An extension change cannot convert a native file.

The text profile MUST be a UTF-8 HTML document with one inline data element, a presentation surface and a local player with styles and code. See [minimal.html](examples/minimal.html).

```html
<script id="classpage-data" type="application/json">
{"deck": { "format": "classpage/1", "...": "..." }, "assets": {}}
</script>
```

The JSON object contains the required `deck` and `assets` maps. The data element MUST have a unique ID, MUST NOT use `src` and MUST contain a single JSON object. Object names must be unique within each object. Numeric values must be finite. Writers MUST prevent data from closing the script. Keye writes `<`, `>` and `&` as `\u003c`, `\u003e` and `\u0026` in JSON. HTML entities in script text would change the payload.

An importing reader MUST parse that element as inert data, without executing wrapper scripts or components. It MUST use the JSON as the source of truth. A payload-only `.json` file is useful for tooling. Browser playback requires a wrapper and a player. Ordinary HTML without the data element can be imported as content through [webPage](specifications/assets.md).

## 3. Asset model

Each key MUST be 64 lowercase hexadecimal digits of SHA-256 over the original asset. The native profile stores each asset in a ZIP member. The HTML profile stores the same bytes once as `data:<media-type>;base64,<base64-data>`. Every reference MUST resolve inside the file. Readers MUST NOT fill missing assets from a cache, companion folder or network request.

[Assets and web pages](specifications/assets.md) defines the media types, reference locations and byte boundaries. [Offline libraries](specifications/offline-libraries.md) defines the additional identity, order and integrity checks for executable libraries.

## 4. Deck object

These fields define a deck.

| Member | Type | Requirement | Meaning |
|---|---|---|---|
| `format` | string | Required, see `deck.format` in section 1.1 | Format identifier |
| `title` | string | Required, at most 160 characters, non-empty after trimming | Presentation title |
| `width` | number | Required, 20–10000 | Logical canvas width |
| `height` | number | Required, 20–10000 | Logical canvas height |
| `theme` | object | Required | Theme colors |
| `slides` | object | Required, 1–2000 pages | Page map keyed by stable page IDs |
| `order` | array of strings | Required | Page order, MUST contain each page ID exactly once |
| `boards` | array | Optional, 0–2000 | [Saved writing surfaces](specifications/ink-and-boards.md) |
| `pptFonts` | array | Optional, 0–24 | [Embedded font faces](specifications/ppt-extensions.md) |

`theme.accent` and `theme.paper` are six-digit hexadecimal colors, for example `#177866` and `#FAF8F0`.

Page IDs and object IDs use 1–80 characters from `[A-Za-z0-9_-]`. The identifiers `__proto__`, `constructor`, and `prototype` are reserved and MUST NOT be used.

For `slides`, the set of keys MUST exactly equal the set of values in `order`. Duplicates and missing IDs are invalid.

## 5. Slide object

Each value in `slides` describes one slide.

| Member | Type | Requirement | Meaning |
|---|---|---|---|
| `title` | string | Required | Page title, current implementation limit 500 characters |
| `notes` | string | Required | Speaker notes |
| `background` | color string | Required | Six-digit hexadecimal background color |
| `reference` | string | Optional, defaults to empty in the Keye slide factory | Optional asset ID for a full-page reference image |
| `backdrop` | string | Optional, defaults to empty in the Keye slide factory | Optional asset ID for a page background image |
| `webPage` | string | Optional | SHA-256 of a complete embedded UTF-8 HTML page |
| `transition` | string | Required | Page transition identifier |
| `transitionDuration` | number | Optional, default 0.3, range 0–20 seconds | Page transition duration |
| `elements` | object | Required | Object map keyed by stable object IDs |
| `order` | array of strings | Required | Back-to-front object order |
| `steps` | array | Required | Ordered animation and action sequence |

For `elements`, the set of keys MUST exactly equal the set of values in `order`. The current implementation allows up to 5000 objects per page and 10000 animation steps per page.

The transition MUST be an ID in the [frozen motion catalogue](catalogues/motion.json). The [animation chapter](specifications/motion.md) describes timing and fallback.

## 6. Element object

All element types share these fields. Only `font` is optional in this table.

| Member | Type | Meaning |
|---|---|---|
| `type` | string | Element type |
| `name` | string | Human-readable name |
| `text` | string | Text or type-specific textual payload |
| `x`, `y` | number | Top-left position in logical canvas units |
| `w`, `h` | number | Width and height in logical canvas units |
| `rotation` | number | Clockwise rotation in degrees |
| `size` | number | Font size or drawing width, depending on type |
| `color` | string | Six-digit hexadecimal foreground/drawing color |
| `fill` | string | Six-digit hexadecimal fill color or `transparent` |
| `align` | string | `left`, `center`, or `right` |
| `bold` | boolean | Bold text flag |
| `font` | string | Font-family name |

The reference limits `x`, `y` and `rotation` to ±100000 and `w`, `h` and `size` to 0.01–100000. The respective limits for `name`, `text` and `font` are 500, 200000 and 150 characters.

The recognized types are `text`, `rect`, `ellipse`, `arrow`, `line`, `image`, `formula`, `table`, `chart`, `audio`, `video`, `component` and `ink`. Coordinates use a top-left origin, with x increasing rightwards and y downwards. Scale the entire logical canvas uniformly for playback.

### 6.1 Images and media

`asset` identifies the main image, audio, or video asset. `poster` identifies an optional preview image, commonly used for video or interactive components.

The `type` determines the rendering mode. Media playback depends on the browser's decoder and media support. An implementation MUST NOT assume that every browser can decode every codec.

### 6.2 Tables

A `table` stores rows separated by newlines in `text`. Tabs separate cells within each row. Retain empty cells.

### 6.3 Charts and imported rendering

A simple `chart` stores one label and one number per line, separated by a tab. A `pptChart` can have multiple series. Retain trailing tabs to distinguish missing data from zero. [PPT import extensions](specifications/ppt-extensions.md) describes chart fields, media, fonts, navigation, drawing hints and preservation of `original`.

### 6.4 Structured text and formulas

A `text` or `formula` element MAY include `richText`. When present, its ordered paragraphs and runs are authoritative. Keep compatibility projections in sync. [Rich text and equations](specifications/rich-text.md) covers stable run IDs, grids, Office Math and legacy inputs.

### 6.5 Ink

An `ink` element MUST include the original sampling view, points and eraser masks. The same model describes annotations on a slide and writing on a separate board. See [Ink and boards](specifications/ink-and-boards.md).

### 6.6 Interactive components

A `component` MUST carry `html`. It MAY declare parameters, actions, a preview poster, playback controls and locked libraries. Follow [Component playback](specifications/components.md) to isolate an instance and deliver actions. Follow [Offline libraries](specifications/offline-libraries.md) before enabling any declared dependency.

## 7. Animation and action steps

The slide stores the ordered `steps` array. Each step MUST reference an element on that slide. See [Motion](specifications/motion.md) for the required fields, triggers, custom paths and supported action semantics. The [ID catalogue](catalogues/motion.json) fixes the accepted vocabulary for this draft.

## 8. Morphing hints

A `morphKey` MAY match corresponding objects across adjacent slides. Use a distinct value per matched object on each slide. A player may fall back to the transition without interpolation if matching fails. Editing a hint must leave the element ID and animation targets intact.

## 9. Delivery

Both profiles carry all referenced assets and the document. The HTML profile also carries the player. A Keye ZIP delivery can additionally contain page images such as `images/001.png`. An archive of this specification contains documentation, tools and examples. These two delivery archives are distinct from the native working file.

## 10. Validation

Validate the container, select the local schema by `deck.format`, then check references, exact order arrays, action targets, paths, digests and library closure. Schema validation alone cannot prove those relationships. The [validator](validation/README.md) documents its scope and implementation limits. Readers SHOULD report limits and give a location or reason on rejection.

## 11. Compatibility and editing

Editors MUST preserve stable IDs for retained objects, order, asset bytes and the meaning of fields they claim to support. Preserve unrecognized optional fields and their associated data when possible. If an edit could invalidate unsupported content, report the limitation and keep the original available. A player unable to run a component SHOULD use its poster or an explicit placeholder. Replacing executable content with a preview during playback MUST NOT silently change the saved model.

## 12. Security considerations

Treat the player, component source, embedded libraries and web pages as executable input. Parsing data does not authenticate a publisher. A digest stored beside an asset can detect damaged bytes. It cannot establish a trusted source for a script. Apply independent trust decisions, isolation, strict resource budgets and a restrictive content policy. Never evaluate imported expressions as code. Disable external XML entities and avoid external resolution when inspecting Office Math. Opening a downloaded HTML document directly executes its wrapper.

## 13. Open questions

Independent implementation testing, font and glyph metrics, rendering tolerances, exact interpolation, unsupported Office extensions and adversarial playback tests remain open. This draft makes no general claim of lossless PPT or PPTX interchange, full Office object support, macro execution or independent certification.

## 14. Reference and publication history

[Sources](SOURCES.md) identifies the reference revision. [Changes](CHANGELOG.md) tracks technical publications. The [publication record](DEFENSIVE-PUBLICATION-RECORD.md) retains historical evidence. [Conformance](CONFORMANCE.md) defines the current test scope.
