# Conformance and verification status

**Status: initial test plan; no independent implementation certification has been performed.**

## 1. Conformance roles

An implementation may describe itself as one or more of the following:

- **Reader:** extracts and validates the `classpage-data` JSON payload.
- **Player:** renders the deck and plays supported transitions, effects, and component actions.
- **Writer:** emits a valid single-file HTMLPPT document.
- **Editor:** modifies a document while retaining stable IDs, ordering, assets, and supported data.

Do not claim full conformance merely because a program can open a sample file.

## 2. Initial test vectors

The file `examples/minimal-deck.json` is the JSON payload object used by the minimal fixture. It is not a complete playable HTML file.

A conforming reader should test at least:

1. `deck.format` equals `classpage/1`.
2. `deck.order` contains every slide ID exactly once.
3. Each slide `order` contains every element ID exactly once.
4. IDs conform to the documented pattern and do not use reserved property names.
5. Asset identifiers are 64-character lowercase SHA-256 digests.
6. Decoded asset bytes match their identifiers.
7. Every non-empty asset reference resolves.
8. Element geometry contains finite values within current validation limits.
9. Animation targets exist on the same slide.
10. Component action steps refer to declared component actions.
11. A metadata-only import does not execute arbitrary scripts in the HTML wrapper.
12. Unknown optional fields are not silently discarded by a read-modify-write implementation.

## 3. Reference implementation checks

The Keye repository includes tests under `tests/`. Its README documents:

```bash
python -m unittest discover -s tests -v
```

It also includes browser tests requiring the documented browser test environment.

These are tests of the Keye reference implementation. They do not establish interoperability between independent implementations.

## 4. Draft limitations

Before declaring a stable specification, the project should add:

- a machine-readable JSON Schema;
- invalid and boundary-value fixtures;
- an exact custom-path grammar;
- a fixed catalogue snapshot for each stable specification release;
- a second, independently developed reader or player;
- round-trip tests between independent writer and reader implementations;
- security tests for embedded components.

## 5. Release rule

Until the above work is complete, releases MUST be labelled Draft or Pre-release. Do not describe this draft as a formally ratified international standard or as independently certified.
