# Conformance and verification

**Technical draft 3. Independent implementations have not been certified.**

A compatibility statement should name the tested draft, document generations, implementation version, role, features, fallbacks and environment. A successful parse establishes a limited reading result. Playback and editing need separate evidence.

| Role | Minimum evidence for the claimed features |
|---|---|
| Reader | Recover the authoritative payload without execution. Check version, map order, stable IDs, references, bytes and locks. Report incomplete data. |
| Player | Show supported slides offline. Exercise the declared timing, component controls, web pages, media and fallbacks. Document platform limits. |
| Writer | Emit an unambiguous UTF-8 container with a playable wrapper, safe JSON embedding, correct generation and all referenced bytes. Reopen it in a clean environment. |
| Editor | Change an identified object and preserve unrelated IDs, order, fields, original bytes and valid actions. Report any migration or unsupported edit. |

## Reproducible checks

Start with the [CLI and tests](validation/README.md). The two schemas describe JSON structure. The validator adds cross-object and byte checks. The [examples](examples/README.md) contain tiny inline players specific to the examples.

1. Check both schemas against the corresponding examples. Check that the other generation is rejected. Try every [positive](validation/valid) and [negative](validation/invalid) vector using a fresh asset store per input.
2. Read [minimal.htmlppt](examples/minimal.htmlppt) without running the player and compare to [minimal-deck.json](examples/minimal-deck.json). Check all nonempty asset references before merging files into a local library. Previously cached bytes can hide a missing asset.
3. Import the five examples and export them again. Compare parsed JSON, preserving array order and all bytes. Compare structured math and regenerated projections separately during legacy migrations. Change a rich text run, a chart cell and a component parameter. Check that unrelated elements survive.
4. Share one locked library between two components, remove one reference and then remove the last reference. Expect one embedded copy while used, then `classpage/1`. Check a wrong version, a missing prerequisite, a reordered lock list and a changed byte.
5. Open trusted HTML copies in a fresh browser context with the network disabled. Check visible slide content, the slider result, cube rotation and network attempts. Test skipped component actions with a sibling reveal. Confirm annotations and boards survive saving independently of slide count.

## Evidence for this publication

The five original files were imported and re-exported through Keye 1.23.0 in isolated storage. The five parsed payloads compared equal after export. An offline Edge run opened the five originals and five re-exports as HTML, checked slide titles, exercised both sliders and observed the cube canvas change. The run recorded no HTTP(S) requests or uncaught page errors. All five positive and thirteen negative JSON vectors agreed with the reference importer using separate empty stores. These are sample checks. The additional interaction and editing scenarios above are a test plan for implementers.

The automated workflow checks file hashes, schema and sample reproducibility, payload validation and unit tests. It does not install Keye or perform browser or pixel comparisons.

## Release rule

Keep releases labelled Draft or Pre-release pending independent reader, writer and player tests, comparison tolerances and broader isolation and rendering tests. Do not describe this publication as a formally ratified standard or as independently certified.
