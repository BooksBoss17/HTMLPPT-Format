# HTMLPPT Open Format

**An independent, royalty-free-by-policy presentation file format initiative.**

HTMLPPT is the human-facing name for a single-file HTML presentation format currently implemented by Keye. The current implementation identifies its document model as `classpage/1`.

This repository publishes an implementation-derived specification so that independent developers can build readers, players, writers, converters, and editors without depending on Keye.

> **Status: Draft 1.0 — implementation-derived, not yet a ratified industry standard.**
>
> The specification describes the current Keye `classpage/1` implementation. Independent interoperability has not yet been certified. See [CONFORMANCE.md](CONFORMANCE.md).

## Goals

- Make the file structure and document model publicly understandable.
- Permit independent implementations, including commercial implementations.
- Avoid requiring Keye source code, account registration, or services to read or write the format.
- Preserve the distinction between the open file format and the AGPL-licensed Keye application.
- Publish versioned, citable records of the specification and its changes.

## Documents

- [Specification](SPECIFICATION.md) — the current implementation-derived technical description.
- [Open Format Policy](OPEN-FORMAT-POLICY.md) — project policy for independent implementations.
- [Defensive Publication Record](DEFENSIVE-PUBLICATION-RECORD.md) — source history and publication evidence.
- [Conformance Notes](CONFORMANCE.md) — current limits and verification status.
- [Sources](SOURCES.md) — authoritative legal and archival references.

## Relationship to Keye

Keye is the reference implementation, not a required runtime or service. Its public source is at <https://github.com/BooksBoss17/Keye>.

The current source snapshot used to prepare this draft includes:

- `FORMAT.md`
- `deck.py`
- `portable.py`
- `motion.py`
- `ui/player.js`
- `ui/component.js`
- `ui/ink.js`
- `package_deck.py`

The format identifier remains `classpage/1` for compatibility. The specification document version (`Draft 1.0`) is not a replacement for that identifier.

## Licensing

- Specification prose: **CC BY 4.0**.
- Example payloads and test fixtures in `examples/`: **CC0 1.0**.
- Keye application source code remains separately licensed under **AGPL-3.0-only** in the Keye repository.
- The documentation licenses do not themselves grant patent rights. No signed HTMLPPT patent non-assertion instrument is included in this public draft.

Independent software may implement the format under a license chosen by its author. Implementing the format does not, by itself, require copying or linking Keye source code.

## Important status note

This repository is a technical publication, not legal advice, a patent clearance opinion, or a guarantee that every implementation is free of third-party intellectual-property claims. The project intends to pursue a clear, royalty-free patent policy for rights it actually owns or controls; see [OPEN-FORMAT-POLICY.md](OPEN-FORMAT-POLICY.md).
