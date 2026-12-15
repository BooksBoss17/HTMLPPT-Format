# HTMLPPT Open Format

[简体中文](README.zh-CN.md) · [Specification](SPECIFICATION.md) · [Download draft 3](https://github.com/BooksBoss17/HTMLPPT-Format/releases/download/v1.0.0-draft.3/HTMLPPT-Format-1.0.0-draft.3.zip) · [What changed](CHANGELOG.md)

**One file for editing and playback.** HTMLPPT keeps slide data, media, interactive components and a player in a single HTML document. Extract the JSON to edit a chart or an equation. Open a trusted copy as `.html` to present it offline.

This repository publishes the draft, schemas, examples and a local validator for independent implementations. You can build a reader or writer without an account, a running Keye application or a hosted service.

> **Technical draft 3** · Reference snapshot [Keye 1.22.7](https://github.com/BooksBoss17/Keye/tree/44d6ba496ca86acd4d768334f85a822083803edf) · GitHub account [BooksBoss17](https://github.com/BooksBoss17)
>
> The draft is implementation-derived. Independent interoperability remains [unverified](CONFORMANCE.md).

## Try a file

Download and extract the release. Open [the examples folder](examples/README.md) and copy `interactive.htmlppt` to `interactive.html`. Move the slider from 80 to 120. The displayed product changes from 960 to 1440. Try the [rotating cube](examples/three-dimensional.htmlppt) offline to see a component use the embedded Three.js library.

To inspect a file without running its scripts, use Python 3.10 or newer in the repository root.

```sh
python -m pip install -r validation/requirements.txt
python validation/validate.py examples/interactive.htmlppt examples/three-dimensional.htmlppt
```

## Choose a schema

Extract the inline `script#classpage-data` block. Decode it as JSON, read `deck.format` and apply the matching schema to the entire `{deck, assets}` object.

| Document | When to write it | Examples |
|---|---|---|
| [`classpage/1`](schemas/classpage-1.schema.json) | No component declares a locked library. Inline scripts and interactive content are allowed. | [Minimal](examples/minimal.htmlppt) · [Slider](examples/interactive.htmlppt) · [Chart](examples/chart.htmlppt) · [Equation](examples/mathematics.htmlppt) |
| [`classpage/2`](schemas/classpage-2.schema.json) | At least one component has a nonempty, ordered `dependencies` list. | [Three.js cube](examples/three-dimensional.htmlppt) |

Removing the last library reference returns the next export to `classpage/1`. Both generations support the same slide model. The specification release number and the document generation evolve independently.

## Implementation guide

| Task | Start here |
|---|---|
| Read a document and resolve its bytes | [Container and model](SPECIFICATION.md) · [Assets and web pages](specifications/assets.md) |
| Edit without losing structure | [Rich text and equations](specifications/rich-text.md) · [Ink and boards](specifications/ink-and-boards.md) · [PPT extensions](specifications/ppt-extensions.md) |
| Play an interactive scene | [Components](specifications/components.md) · [Offline libraries](specifications/offline-libraries.md) · [Resource catalogue](catalogues/resources.json) |
| Implement timing | [Motion](specifications/motion.md) · [Effect and transition IDs](catalogues/motion.json) |
| Check an implementation | [Validation CLI](validation/README.md) · [Conformance](CONFORMANCE.md) · [Published hashes](CURRENT-MANIFEST-SHA256.md) |

[Open format policy](OPEN-FORMAT-POLICY.md) · [Sources](SOURCES.md) · [Publication record](DEFENSIVE-PUBLICATION-RECORD.md)

## Licensing

- The specification prose and documentation in this repository (`README.md`, `README.zh-CN.md`, `SPECIFICATION.md`, `specifications/`, `CHANGELOG.md`, `OPEN-FORMAT-POLICY.md`, `CONFORMANCE.md`, `SOURCES.md`, `DEFENSIVE-PUBLICATION-RECORD.md`, `MANIFEST-SHA256.md`, `CURRENT-MANIFEST-SHA256.md`, and `LICENSE`) are licensed under **Creative Commons Attribution 4.0 International (CC BY 4.0)**. The root `LICENSE` file contains the complete standard legal text of CC BY 4.0.
- The original payloads and fixtures in `examples/` carry [CC0 1.0](examples/LICENSE). The cube includes Three.js r160 under its own [MIT notice](examples/THIRD_PARTY_NOTICES.txt).
- Keye application source code remains separately licensed under **AGPL-3.0-only** in the Keye repository and is not covered by this repository's documentation licenses.
- The documentation licenses govern copyright in the documentation only. They do not themselves grant patent rights or trademark rights, and they are not a patent non-assertion commitment. No signed HTMLPPT patent non-assertion instrument is included in this public draft.

Independent software may implement the format under a license chosen by its author. Implementing the format does not, by itself, require copying or linking Keye source code.

## Important status note

This repository is a technical publication, not legal advice, a patent clearance opinion, or a guarantee that every implementation is free of third-party intellectual-property claims. The project intends to pursue a clear, royalty-free patent policy for rights it actually owns or controls. See [OPEN-FORMAT-POLICY.md](OPEN-FORMAT-POLICY.md).
