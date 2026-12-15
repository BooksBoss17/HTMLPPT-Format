# Animation and transitions

[Specification](../SPECIFICATION.md) · [ID catalogue](../catalogues/motion.json) · [Valid path](../validation/valid/path.json) · [Invalid path](../validation/invalid/path-arity.json)

The draft fixes 222 accepted effect IDs and 194 transition IDs, including compatibility names. These counts describe identifiers. Different IDs can share a rendering. Use the case-sensitive ID stored in the file. A localized name is display text. A limited player should report unsupported effects and preserve the original IDs.

## Playback sequence

`slide.transition` selects a page transition. `transitionDuration` defaults to 0.3 seconds and lies between 0 and 20. The ordered `steps` list has up to 10000 entries.

| Required field | Meaning |
|---|---|
| `target` | ID of an element on this slide |
| `effect` | ID in the catalogue's `effects` array |
| `trigger` | `click`, `with` or `after` |
| `duration` | Seconds, 0–20 |
| `delay` | Seconds, 0–120 |

Start with the group played on entry. A `click` starts another group with its clocks reset to zero. A step starts at its delay plus zero for `click`, the previous step's start for `with`, or the previous step's end for `after`. At group entry, the previous start and end are both zero. An overlapping effect may continue beyond the end of the most recent step.

For example, a 2-second click effect starts at 0. A 0.5-second `with` step delayed by 0.25 starts at 0.25. An `after` step delayed by 0.1 then starts at 0.85. The first effect is still running.

A `component` effect MUST contain an `action` declared by its target component. Determine click boundaries before suppressing actions under the [playback mode](components.md). Suppressed actions contribute no delay. Keep sibling effects and omit clicks for emptied groups. Preserve the stored steps. Keye handles imported `pptTrigger` events separately from the ordinary sequence.

A media `bookmark` is a start offset in seconds from 0 to 86400. The optional `unit` selects `object`, `paragraph`, `word` or `char` for compatible text effects. `direction` is effect-specific. See [imported timing](ppt-extensions.md) for extra fields.

## Custom paths

The `custom-path` effect requires `path`. The same syntax applies to an explicit path on another effect. Coordinates are normalized to slide width and height. For example, `M 0 0 L .25 0 E` describes a displacement of one quarter of the slide width. The final `E` is an optional end marker. Strip it before passing the curve to a renderer.

```text
path     = move, { move | line | quadratic | cubic | close }, [ end ]
move     = ("M" | "m"), pair, { pair }
line     = ("L" | "l"), pair, { pair }
quadratic= ("Q" | "q"), pair, pair, { pair, pair }
cubic    = ("C" | "c"), pair, pair, pair, { pair, pair, pair }
close    = "Z" | "z"
end      = "E" | "e"
pair     = number, number
number   = [+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?
```

The last rule is a regular expression. Read successive numeric tokens greedily, allowing whitespace and commas between tokens. An exponent belongs to its number. Use explicit spaces between values when writing. Lowercase drawing commands are relative. Reject unknown characters, incomplete groups, coordinates outside ±10000, paths longer than 32768 characters and commands after the end marker. Parsing these tokens does not certify identical curve sampling or animation easing across players.
