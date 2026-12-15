# Rich text and equations

[Specification](../SPECIFICATION.md) · [Rich text vector](../validation/valid/rich-text.json) · [Editable fraction](../examples/mathematics.htmlppt)

## Authoritative content

For `text` and `formula` objects with `richText`, read `richText.paragraphs` in order and then read each paragraph's `runs` in order. The integer `version` is 1. The common `text` property remains required for readers that only understand plain text. Recompute it and any whole-object `omml` projection from the structured content after editing. Render the content once.

Both paragraphs and runs have a stable `id` in the same object-local namespace. Use the element ID character and reserved-name rules. Preserve unrelated IDs during edits. The reference limits one box to 1–5000 paragraphs, 30000 paragraph and run IDs combined, and 2,000,000 characters of content, counting a break as one character and counting math by its XML string length.

| Run kind | Payload |
|---|---|
| `text` | A `text` string. Tabs are allowed. Express a line break as its own run and a paragraph boundary as a new paragraph. |
| `break` | An explicit line break within the current paragraph |
| `math` | An `omml` string carrying an Office Math expression |

Runs may specify `font`, `latin`, `size`, `color`, `bold`, `italic`, `underline`, `tracking` and `shift`. Paragraphs may specify `align` including `justify`, `line`, `linePt`, `before`, `after`, `indent`, `left` and `right`. A box can set `wrap`, `vertical` and four `insets`. Preserve importer-specific `office` metadata as opaque data. See the [schema](../schemas/classpage-1.schema.json) for numeric bounds.

## Grids

A `grid` has positive `rows` and `columns` dimensions and a row-major `cells` array of length `rows.length × columns.length`, at most 5000. Each paragraph needs a zero-based `cell` index. The indices MUST be nondecreasing and cover every cell at least once. A cell can carry `insets`, `vertical`, `border` and `fill`. Retain empty cells through empty paragraphs.

## Equations

Use the namespace `http://schemas.openxmlformats.org/officeDocument/2006/math` and an `oMath` or `oMathPara` root. For example, the following expression stores the numerator and denominator separately.

```xml
<m:oMath xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math">
  <m:f>
    <m:num><m:r><m:t>3</m:t></m:r></m:num>
    <m:den><m:r><m:t>4</m:t></m:r></m:den>
  </m:f>
</m:oMath>
```

A standalone `formula` may carry whole-object `omml` and a linear `text` projection. A legacy document may contain only formula text or MathML. The reference editor converts supported legacy expressions to Office Math when read and saved. Compare mathematical structure when testing this migration. A reader unable to perform the conversion should preserve the input and offer the text fallback.

Disable DTDs and external entities. The reference limits a math run to 200000 XML characters and fewer than 90 nested levels. The bundled checker covers common structures and fraction operands. It does not implement the full Office Math grammar or evaluate expressions.
