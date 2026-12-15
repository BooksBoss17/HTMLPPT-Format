# Validate an HTMLPPT file

Use Python 3.10 or newer. The checker runs locally without Keye or a browser. After installation, it needs no network access. Run from the repository root, preferably in a virtual environment.

```sh
python -m pip install -r validation/requirements.txt
python validation/validate.py examples/minimal-deck.json examples/three-dimensional.htmlppt
python validation/validate.py --json validation/valid/board.json validation/invalid/missing-asset.json
```

The second validation command deliberately includes a broken file. The process checks every input and exits with 0 on success, 1 when at least one file fails, or 2 for command-line syntax errors. With `--json` each line of standard output is one result. An accepted cube reports `classpage/2`, one slide, one asset and one library reference.

## What the checks cover

1. Extract an inline `classpage-data` JSON script from a UTF-8 HTML file, or accept a standalone JSON payload. Reject duplicate JSON names, nonfinite numbers and ambiguous payload scripts.
2. Apply the matching [schema](../schemas) from the local checkout. Unknown document versions fail. Extra optional fields can survive a read.
3. Compare map keys with order arrays, resolve step targets and declared actions, check motion IDs and paths, and check selected rich text, grid, equation and ink constraints.
4. Decode and hash embedded bytes, follow document references and check component locks against the [pinned catalogue](../catalogues/resources.json). Reject missing data even when the same digest exists in another file.

The CLI limits files to 512 MiB and decoded assets to 256 MiB each. It parses the input in memory. Apply tighter limits in a constrained environment. It does not run scripts, decompress libraries, evaluate formulas, test codecs, check the complete Office XML grammar, exhaustively validate importer metadata or certify that a wrapper is safe to execute. Its HTML extractor targets conventional exported wrappers, without browser error recovery. See [conformance roles](../CONFORMANCE.md).

## Reproduce the checks

```sh
python -m unittest discover -s validation -v
python validation/check_manifest.py
```

The test suite rebuilds both schemas and five examples in memory, checks all [positive](valid) and [negative](invalid) payloads and exercises the CLI. It checks lock order separately from asset presence. Test vectors include an isolated missing web page, a digest mismatch, an invalid ink view, duplicate rich text IDs and an undeclared component action.

`python validation/build_schemas.py` rewrites both generated schemas from a shared definition. `python examples/generate.py` rebuilds the samples. The manifest check verifies published file bytes and checks index coverage when run inside the repository. Verify an unmodified release before regenerating anything.
