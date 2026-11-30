# HTMLPPT Open Format Specification 1.0

**Status:** Draft 1.0 (implementation-derived)  
**Date prepared:** 2026-11-30  
**Current format identifier:** `classpage/1`  
**File extensions:** `.htmlppt` and `.html`  
**Reference implementation:** <https://github.com/BooksBoss17/Keye>

## 1. Scope and terminology

This document describes the single-file HTML presentation format currently implemented by Keye. It is intended to make independent implementations possible.

The words **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, and **MAY** express requirements or recommendations in this draft. They do not imply approval by a standards organization.

The file extension `.htmlppt` is a convenient association for an editable presentation file. The same container structure may also be saved with the `.html` extension for browser playback. The extension does not change the internal format identifier.

The current document model uses the string `classpage/1` in the deck's `format` property. Implementations MUST NOT silently replace this identifier with a different value when reading or writing this version.

## 2. Container structure

An exported presentation is a UTF-8 HTML document containing:

1. A JSON data block in a `<script>` element whose `type` is `application/json` and whose `id` is `classpage-data`.
2. An inline player presentation surface.
3. Inline player styles and JavaScript runtime code.

The JSON block is the authoritative presentation data. Its top-level value is an object with two members:

```json
{
  "deck": { "...": "presentation document" },
  "assets": { "...": "embedded assets" }
}
```

`deck` contains the presentation model. `assets` maps SHA-256 identifiers to data URLs.

The Keye exporter escapes `<`, `>`, and `&` in the serialized JSON as Unicode escapes before embedding it in HTML. Writers SHOULD apply equivalent safe serialization so that data cannot terminate the JSON script element unexpectedly.

A reader that only needs to inspect or import a presentation SHOULD parse the `classpage-data` JSON block without executing unrelated scripts in the HTML document. Opening the exported HTML in a browser is different: the embedded player runtime is executed to provide playback.

## 3. Asset model

### 3.1 Asset identifiers

An asset identifier is the lowercase hexadecimal SHA-256 digest of the raw asset bytes, exactly 64 hexadecimal characters.

The digest is calculated over the decoded bytes, not over the textual data URL.

### 3.2 Asset map

Each value in `assets` is a data URL in the form:

`data:<media-type>;base64,<base64-data>`

The current Keye implementation accepts these media types:

- `image/png`
- `image/jpeg`
- `image/webp`
- `image/gif`
- `video/mp4`
- `video/webm`
- `audio/mpeg`
- `audio/wav`
- `audio/ogg`

A reader SHOULD verify that the SHA-256 digest of the decoded bytes matches the asset-map key. A writer MUST use the digest of the exact bytes it embeds.

A deck may refer to assets through page `reference` or `backdrop` fields and object `asset` or `poster` fields. Every non-empty reference MUST resolve to an entry in `assets`.

The current Keye store limits an individual asset to 256 MiB. This is an implementation limit for the current reference implementation, not a promise that every future implementation must use the same resource ceiling.

## 4. Deck object

The `deck` object contains:

| Member | Type | Requirement | Meaning |
|---|---|---|---|
| `format` | string | Required; value `classpage/1` | Format identifier |
| `title` | string | Required; at most 160 characters, non-empty after trimming | Presentation title |
| `width` | number | Required; 20–10000 | Logical canvas width |
| `height` | number | Required; 20–10000 | Logical canvas height |
| `theme` | object | Required | Theme colors |
| `slides` | object | Required; 1–2000 pages | Page map keyed by stable page IDs |
| `order` | array of strings | Required | Page order; MUST contain each page ID exactly once |

`theme` contains:

- `accent`: six-digit hexadecimal color, e.g. `#177866`.
- `paper`: six-digit hexadecimal color, e.g. `#FAF8F0`.

Page IDs and object IDs use 1–80 characters from `[A-Za-z0-9_-]`. The identifiers `__proto__`, `constructor`, and `prototype` are reserved and MUST NOT be used.

For `slides`, the set of keys MUST exactly equal the set of values in `order`; duplicates and missing IDs are invalid.

## 5. Slide object

Each value in `slides` is a slide object with the following members:

| Member | Type | Requirement | Meaning |
|---|---|---|---|
| `title` | string | Required | Page title; current implementation limit 500 characters |
| `notes` | string | Required | Speaker notes |
| `background` | color string | Required | Six-digit hexadecimal background color |
| `reference` | string | Optional; defaults to empty in the Keye slide factory | Optional asset ID for a full-page reference image |
| `backdrop` | string | Optional; defaults to empty in the Keye slide factory | Optional asset ID for a page background image |
| `transition` | string | Required | Page transition identifier |
| `transitionDuration` | number | Optional; default 0.3; range 0–20 seconds | Page transition duration |
| `elements` | object | Required | Object map keyed by stable object IDs |
| `order` | array of strings | Required | Back-to-front object order |
| `steps` | array | Required | Ordered animation and action sequence |

For `elements`, the set of keys MUST exactly equal the set of values in `order`. The current implementation allows up to 5000 objects per page and 10000 animation steps per page.

The transition identifier set is defined by the current Keye transition catalogue in `ui/motion.json`, together with the base values `none`, `fade`, `push`, and `zoom`. Implementations SHOULD treat the catalogue as versioned data rather than hard-coding a localized display label.

## 6. Element object

Every element contains the following common members:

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

Current validation limits are: `x`, `y`, and `rotation` from -100000 to 100000; `w`, `h`, and `size` from 0.01 to 100000; `name` up to 500 characters; `text` up to 200000 characters; and `font` up to 150 characters.

The currently recognized element types are:

- `ink`
- `text`
- `rect`
- `ellipse`
- `arrow`
- `line`
- `image`
- `formula`
- `table`
- `chart`
- `audio`
- `video`
- `component`

Additional optional members include `asset`, `poster`, `original`, `ink`, `html`, `parameters`, and `actions`. Their use is described below.

### 6.1 Images and media

`asset` identifies the main image, audio, or video asset. `poster` identifies an optional preview image, commonly used for video or interactive components.

The `type` determines the rendering mode. Media playback depends on the browser's decoder and media support. An implementation MUST NOT assume that every browser can decode every codec.

### 6.2 Tables

For `type: "table"`, `text` is a tab-separated table:

- Newline separates rows.
- Tab separates cells.

### 6.3 Charts

For `type: "chart"`, each line in `text` contains a label, a tab, and a numeric value. The current reference player renders this as a basic horizontal bar chart. This is not a general-purpose chart interchange model.

### 6.4 Formulas

For `type: "formula"`, `text` may contain MathML. The current player recognizes a restricted subset of MathML elements: `math`, `mrow`, `mi`, `mn`, `mo`, `mtext`, `mfrac`, `msqrt`, `mroot`, `msub`, `msup`, `msubsup`, `mover`, `munder`, `munderover`, `mtable`, `mtr`, `mtd`, and `mspace`.

Unsupported or malformed MathML may be displayed as text by the reference implementation.

### 6.5 Original rendering metadata

`original` may store original rendering attributes used by an importer to preserve the appearance of imported native objects when their editable representation has not changed. Its internal structure is implementation-specific in this draft.

### 6.6 Ink objects

For `type: "ink"`, the `ink` member contains:

- `view`: `[x, y, width, height]`, the original sampling coordinate frame.
- `points`: a non-empty array of point objects, each with numeric `x` and `y`.
- `masks`: an array of eraser-mask objects.

Each mask contains:

- `points`: a non-empty array of `{ "x": number, "y": number }`.
- `width`: eraser stroke width.
- `matrix`: six-number affine transform `[a, b, c, d, e, f]`.

The element's `color` and `size` describe the stroke appearance. The sampling coordinate frame is retained so that resizing and transforms do not destroy the original stroke and eraser geometry.

### 6.7 Interactive components

For `type: "component"`:

- `html` is a self-contained HTML fragment/string; current Keye validation limit is 2,000,000 characters.
- `parameters` is an object with at most 128 entries. Values are booleans, finite numbers, or strings of up to 8192 characters.
- `actions` is an array of at most 128 unique action-name strings, each up to 80 characters.
- `poster` MAY identify a preview image.

The current Keye player runs interactive component HTML in an iframe with `sandbox="allow-scripts"` and an opaque origin. Its Content Security Policy blocks network connections (`connect-src 'none'`) and limits other resource types. Component code receives initial values through `window.studioParams` and may listen for `studio-action` messages from the parent.

This is a reference-implementation security design, not a guarantee that all third-party players are equally safe. Implementers SHOULD treat component HTML as executable, potentially untrusted content and isolate it accordingly. A metadata reader SHOULD NOT execute component code merely to inspect a document.

## 7. Animation and action steps

Each entry in a slide's `steps` array contains:

| Member | Type | Meaning |
|---|---|---|
| `target` | string | ID of an element on the same page |
| `effect` | string | Effect identifier |
| `trigger` | string | `click`, `with`, or `after` |
| `duration` | number | Duration in seconds; current range 0–20 |
| `delay` | number | Delay in seconds; current range 0–120 |

Optional members include:

- `path`: custom motion path.
- `direction`: effect-specific direction.
- `unit`: text animation unit such as object, paragraph, word, or `char`.
- `action`: component action name when `effect` is `component`.
- `bookmark`: media start time in seconds; current range 0–86400.

Trigger timing in the current player:

- `click` begins a new click group.
- `with` starts at the previous effect's start time, plus this step's delay.
- `after` starts at the previous effect's end time, plus this step's delay.

A component action step MUST target a component element and its `action` MUST be listed in that element's `actions`.

Effect identifiers are defined by the current effect catalogue in `ui/motion.json`, with base compatibility effects including `appear`, `fade`, `rise`, `zoom`, `pulse`, `exit`, `flyout`, `component`, and `custom-path`. The exact catalogue can evolve; a format revision MUST document any incompatible change.

### 7.1 Custom paths

The current specification describes normalized path coordinates relative to the slide dimensions. Supported path commands are based on SVG-like `M`, `L`, `C`, `Q`, and `Z` commands, including relative forms; the current validator additionally accepts an optional trailing `E` end-marker, which the reference player strips before playback. Path coordinates are finite numbers within the range -10000 to 10000. A custom path is stored on the step and is interpreted by the player.

The precise path grammar and edge cases should be covered by a future machine-readable grammar and conformance vectors before this draft is declared stable.

## 8. Morphing hints

An element MAY include `morphKey` as a cross-slide matching hint. Matching keys are intended to help the player interpolate corresponding objects across slide transitions. This member is an implementation feature and is not required for basic reading or playback.

## 9. Exported HTML and ZIP packages

A single-file HTMLPPT document embeds its data and required assets in the HTML file.

Keye can also export a separate ZIP delivery package. The ZIP package contains a presentation directory with the single-file HTML and per-slide PNG images under `images/001.png`, `images/002.png`, and so on. The ZIP is a delivery bundle, not the `.htmlppt` container itself.

## 10. Validation and resource limits

The current Keye reference implementation validates, among other things:

- `format` equals `classpage/1`.
- Canvas dimensions are within 20–10000 units.
- Deck contains 1–2000 slides.
- Each slide has no more than 5000 elements and 10000 steps.
- IDs are unique, correctly formed, and consistent with order arrays.
- Asset references are 64-character lowercase SHA-256 IDs.
- Colors are `#RRGGBB` or `transparent` where allowed.
- Object geometry and size are finite and within the ranges specified above.
- Component parameters/actions and ink data meet their documented bounds.

These limits describe the current Keye implementation. An implementation SHOULD reject malformed or unsafe input with a clear error and SHOULD avoid silently discarding unknown fields when performing a read-modify-write cycle.

## 11. Versioning and compatibility

The `format` value identifies the data-model generation. The current value is `classpage/1`.

A compatible implementation SHOULD:

1. Preserve stable page and object IDs.
2. Preserve page and object order.
3. Preserve asset bytes and verify asset digests.
4. Preserve unknown optional fields when editing, where practical.
5. Avoid changing the meaning of an existing field within `classpage/1`.
6. Use a new format identifier for an incompatible data-model change.

The animation and transition catalogue is separately versioned with the reference implementation. Catalogue identifiers are data, not localized labels.

## 12. Security considerations

- Parse the `classpage-data` block as JSON; do not execute HTML scripts during metadata extraction.
- Verify SHA-256 asset identifiers against decoded bytes.
- Treat embedded component HTML as executable code.
- Isolate components in a sandbox and apply a restrictive Content Security Policy.
- Do not automatically fetch external resources referenced by arbitrary HTML.
- Limit file, asset, object, and nesting sizes to avoid resource-exhaustion attacks.
- Treat presentation text, notes, and component content as untrusted input.

## 13. Known limitations of this draft

This draft does not define a complete general-purpose replacement for PowerPoint. The current reference implementation does not claim full PPTX round-trip fidelity, complete slide-master support, macro execution, all SmartArt/chart types, or native 3D mesh import.

The following areas need additional normative detail and independent test vectors before a stable 1.0 release:

- Complete JSON Schema for all element subtypes.
- Exact custom-path grammar.
- Full effect and transition catalogue snapshot and compatibility rules.
- Detailed morphing rules.
- Cross-implementation rendering tolerances.
- Security test vectors for interactive components.
- Independent reader/writer interoperability tests.

## 14. Reference implementation

- Repository: <https://github.com/BooksBoss17/Keye>
- Current implementation-derived format note: <https://github.com/BooksBoss17/Keye/blob/main/FORMAT.md>
- Deck validation: <https://github.com/BooksBoss17/Keye/blob/main/deck.py>
- HTML import/export: <https://github.com/BooksBoss17/Keye/blob/main/portable.py>
- Player: <https://github.com/BooksBoss17/Keye/blob/main/ui/player.js>
- Component sandbox: <https://github.com/BooksBoss17/Keye/blob/main/ui/component.js>
- Animation catalogue: <https://github.com/BooksBoss17/Keye/blob/main/ui/motion.json>
