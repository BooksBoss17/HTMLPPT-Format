# Locked offline libraries

[Specification](../SPECIFICATION.md) · [Resource catalogue](../catalogues/resources.json) · [Working Three.js file](../examples/three-dimensional.htmlppt)

A component can use ordinary inline JavaScript in either document generation. A declared offline library adds an exact, ordered reference and selects `classpage/2` for the whole deck. The following value is the complete `dependencies` array of the cube example.

```json
[
  {
    "id": "three@0.160.0",
    "asset": "b3a5bd260f0e2a1df920f522dad19ad1db258e48b0dde58f9cd33828d135e3e1"
  }
]
```

## Writing and verification

1. Resolve authoring names to a pinned catalogue before writing. Short names, file paths and URLs MUST NOT appear as saved references. Each entry contains exactly `id` and `asset`.
2. Walk requested libraries in order. Insert prerequisites in their `needs` order before the requesting library, once per component. Reject cycles, unknown IDs and conflicting versions. Omit the member on a component with no libraries. Keye accepts up to 32 references per component.
3. In native files, store the original gzip bytes in the matching asset member with MIME `application/octet-stream`. In HTML, store each distinct gzip stream under its SHA-256 digest in `assets` using `data:application/octet-stream;base64,`. Preserve the compressed bytes, including license notices. Recompressing identical source can change the key.
4. On read, require the saved order to be complete, with no duplicates. Verify the ID, asset key, compressed byte count and digest against an independently trusted copy of the [catalogue](../catalogues/resources.json). Reject unknown locks and missing bytes. Do not replace a version or fall back to a CDN.
5. A player that supports these libraries verifies the bytes before loading, bounds decompression, checks the decoded size and loads scripts in order in the isolated component before running its markup. Give each component its own runtime state. A reader that only validates the data need not decompress or execute libraries.

For example, requesting OrbitControls and GLTFLoader yields the order `three@0.160.0`, `orbit-controls@0.160.0`, `gltf-loader@0.160.0`. Two components using the same library have two references and one asset.

## Draft 3 catalogue

Draft 4 keeps these same six locks for both containers.

| Locked ID | Prerequisite | Browser API | License |
|---|---|---|---|
| `three@0.160.0` | None | `THREE` | MIT |
| `orbit-controls@0.160.0` | Three.js r160 | `THREE.OrbitControls` | MIT |
| `gltf-loader@0.160.0` | Three.js r160 | `THREE.GLTFLoader` | MIT |
| `echarts@6.0.0` | None | `echarts` | Apache-2.0 |
| `d3@7.9.0` | None | `d3` | ISC |
| `matter-js@0.20.0` | None | `Matter` | MIT |

The catalogue records identity and integrity data. Only the cube example distributes a library. The [reference resources](https://github.com/BooksBoss17/Keye/tree/44d6ba496ca86acd4d768334f85a822083803edf/resources) include the other streams and their notices. Check the applicable notices when redistributing software.
