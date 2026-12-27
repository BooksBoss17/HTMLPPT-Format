# Validate an HTMLPPT file

Use Python 3.10 or newer. The checker runs locally without Keye or a browser. After installation, it needs no network access. Run from the repository root, preferably in a virtual environment.

```sh
python -m pip install -r validation/requirements.txt
python validation/validate.py examples/minimal-deck.json examples/three-dimensional.htmlppt
python validation/validate.py --json validation/valid/board.json validation/invalid/missing-asset.json
```

The second validation command deliberately includes a broken file. The process checks every input and exits with 0 on success, 1 when at least one file fails, or 2 for command-line syntax errors. With `--json` each line of standard output is one result. An accepted cube reports `classpage/2`, one slide, one asset and one library reference.

## Containers · 文件识别

`python validation/validate.py --json examples/native/three-dimensional.htmlppt examples/interactive.html examples/chart.htmlppt`

The `container` result distinguishes `keye-htmlppt/1`, `legacy-htmlppt`, `offline-html` and `payload-json`. The two text labels describe conventional file names after parsing the same HTML structure. The separate `format` field describes the document generation. Use `inspect_file(path)` for streaming checks. `load_file(path)` materializes a data URL payload for editing, capped at 512 MiB of decoded native members. Run `validate(payload)` for logical checks.

命令行每个文件输出一行，失败会保留原因并继续检查后续文件。普通网页不能冒充可编辑的 HTMLPPT。二进制文件检测清单、实际素材和引用的对应关系，不执行任何脚本，不借用其他库的素材。结构通过不代表能安全运行或播放效果完全一致。

## What the checks cover

1. Verify ZIP32 metadata, CRC, hashes, MIME types and complete native references. For text, extract an inline `classpage-data` JSON script from a UTF-8 HTML file, or accept a standalone JSON payload. Reject duplicate JSON names, nonfinite numbers and ambiguous payload scripts.
2. Apply the matching [schema](../schemas) from the local checkout. Unknown document versions fail. Extra optional fields can survive a read.
3. Compare map keys with order arrays, resolve step targets and declared actions, check motion IDs and paths, and check selected rich text, grid, equation and ink constraints.
4. Decode and hash embedded bytes, follow document references and check component locks against the [pinned catalogue](../catalogues/resources.json). Reject missing data even when the same digest exists in another file.

The CLI limits text inputs to 512 MiB and each decoded asset to 256 MiB. Native files have [separate bounds](../specifications/native.md). The CLI streams native asset bytes and holds document JSON in memory. Apply tighter limits in a constrained environment. It does not run scripts, decompress libraries, evaluate formulas, test codecs, check the complete Office XML grammar, exhaustively validate importer metadata or certify that a wrapper is safe to execute. Its HTML extractor targets conventional exported wrappers, without browser error recovery. See [conformance roles](../CONFORMANCE.md).

## Reproduce the checks

```sh
python -m unittest discover -s validation -v
python validation/check_manifest.py
```

The test suite rebuilds both schemas and five examples in memory, checks all [positive](valid) and [negative](invalid) payloads and exercises the CLI. It checks lock order separately from asset presence. Test vectors include an isolated missing web page, a digest mismatch, an invalid ink view, duplicate rich text IDs and an undeclared component action.

`python validation/build_schemas.py` rewrites both generated schemas from a shared definition. `python examples/generate.py` rebuilds the samples. The manifest check verifies published file bytes and checks index coverage when run inside the repository. Verify an unmodified release before regenerating anything.
