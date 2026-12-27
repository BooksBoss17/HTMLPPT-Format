# Assets and web pages

[Specification](../SPECIFICATION.md) · [Web page vector](../validation/valid/web-page.json) · [Missing asset](../validation/invalid/missing-asset.json)

## Resolve an asset

For [native packages](native.md), look up the MIME type in the manifest and read the actual bytes from the named member. Skip the data URL decoding step. The exact reference set is mandatory for native files. The following procedure describes HTML and the logical JSON representation.

1. Validate a non-empty reference as exactly 64 lowercase hexadecimal characters. Look up that string in the top-level `assets` map.
2. Split at the first comma and check for `data:`, a supported media type and `;base64`. Decode standard base64 without applying URL decoding or a text encoding. A writer emits no whitespace.
3. Hash the resulting nonempty bytes with SHA-256 and compare with the key. Reject a missing key or a digest mismatch. Never hash the textual data URL. Validate every supplied entry, including any unreferenced bytes.
4. Apply the constraints of the referring field before use. Keep a single copy of equal bytes. A later update that changes any bytes needs a new digest and updated references.

The media types for this profile are `image/png`, `image/jpeg`, `image/webp`, `image/gif`, `video/mp4`, `video/webm`, `audio/mpeg`, `audio/wav`, `audio/ogg` and `application/octet-stream`. A media type does not guarantee decoder availability. Keye limits each asset to 256 MiB after base64 decoding. Implementations should also bound the total input and any decoded representation.

## Reference locations

| Location | Meaning |
|---|---|
| `slide.reference`, `slide.backdrop` | Full-page reference and background image. Empty strings mean absent. |
| `slide.webPage` | Complete HTML encoded as UTF-8 bytes, with the binary media type. Omit if absent. |
| `element.asset` | Primary image or playable media |
| `element.poster` | Preview frame or component fallback |
| `element.pptOriginalMedia` | Original media kept beside a playback copy |
| `deck.pptFonts[].asset` | Embedded EOT font bytes, binary media type |
| `element.dependencies[].asset` | Exact compressed library bytes, binary media type, with [extra checks](offline-libraries.md) |

Here the binary media type means `application/octet-stream`. The referring field determines whether the bytes represent a page, font or compressed script. A reader must never use the binary media type alone to select executable code.

## Web page slides

Importing an ordinary HTML page can produce one slide with a `webPage` digest. The original markup is an asset. Render it in an isolated viewport sized to the available canvas. Keep slide elements, ink and their order independent of the page DOM. A static reader can preserve or extract the bytes without opening the page.

Only the embedded HTML is guaranteed to travel with this field. Authors who need offline playback must also embed any required page resources. Do not silently retrieve scripts, fonts or images while importing. An unsupported page should get a visible fallback while retaining its bytes. A web page alone does not select `classpage/2`.
