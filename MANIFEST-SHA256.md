# Publication kit file manifest

Hashes cover the public files of the initial publication commit; this manifest does not hash itself.

Before the initial commit, `SPECIFICATION.md` received minor corrections during verification against the Keye source: deck title-length wording, the text animation unit identifier `char`, and the custom-path trailing `E` end-marker.

## Path note (added 2026-12-01)

The `publish/` prefix in the entries below reflects the internal directory layout of the original handoff package used to prepare the first publication. In this GitHub repository the files are stored at the repository root (for example, `SPECIFICATION.md`, `examples/minimal-deck.json`); there is no `publish/` directory in the repository. The hashes below record the byte content of the first-publication files, which is independent of the directory layout. For a hash manifest that uses repository-relative paths, see `CURRENT-MANIFEST-SHA256.md`.

- `publish/CONFORMANCE.md` — SHA-256 `194a5e691a1d20214a00efe16b130e1ae26967bbfac0f7414c19055cc35ac688`
- `publish/DEFENSIVE-PUBLICATION-RECORD.md` — SHA-256 `104ff7ab59b77023d307c5e0df216c77088ebb046a95a8fcdebb6bafa2589aad`
- `publish/LICENSE` — SHA-256 `c59af75ca0defd28978915093686d0eafb728d3b4a98c58b7b96d004080c464b`
- `publish/OPEN-FORMAT-POLICY.md` — SHA-256 `312969c5b58a30b3e78f36500e19294e6cc92f0db782f38a94bc7223cc65b2a7`
- `publish/README.md` — SHA-256 `d2aea9ce257fa9d992103305ddc89ce419769718a05f084085f9ce0fd8909cad`
- `publish/README.zh-CN.md` — SHA-256 `1f20f0740eca2a1dafd61028ffd5d2133720566365764e8b8577a9e804757562`
- `publish/SOURCES.md` — SHA-256 `d3c62626f9fa2b0f61a6a6cc8f75559c9259a3a72636fd85dca5577311c0263d`
- `publish/SPECIFICATION.md` — SHA-256 `8c15f5a8fbc9898f5d3850718b35450e3138080349c3791e1234387c911aabe3`
- `publish/examples/LICENSE` — SHA-256 `d180757937b4302dfbb39cdf74caa34ff1e74f2b26d5a8c88581f3465d91dbbc`
- `publish/examples/README.md` — SHA-256 `1363f9a254da6d6e2d2b7d50c5fd58106297d830cafdf79d6c4205ff97e43cef`
- `publish/examples/minimal-deck.json` — SHA-256 `f96b2dad074eae6f0e295c67a9b8a3d970bdd5aff7800854cf6408435d609b99`

## Post-publication update

`DEFENSIVE-PUBLICATION-RECORD.md` was updated after the v1.0.0-draft.1 release to record the publication evidence; in the maintenance commit it hashes to `136df14805f0cb15eb23937cbfafca2296d9909e75c52a43d19afb150e63f0ba`. The hashes above identify the files of the initial publication commit `6573a35bb889dc8b4c35afbc14b1f2d08fe1cca7` (tag `v1.0.0-draft.1`).
