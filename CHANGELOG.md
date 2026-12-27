# HTMLPPT specification changes

## 1.0.0-draft.4 · 2026-12-27

- Add native ZIP32 working files and an independent manifest schema alongside legacy HTML and offline browser exports.
- Validate directory and local metadata, exact asset closure and streamed media hashes. Keep both document generations.
- Add reproducible binary and HTML counterparts for the five original fixtures. Align the component source limit with Keye 1.26.36.
- 新增二进制工作文件、双语兼容说明和检查器。保留全部旧样例，浏览器可直接打开配套 HTML。


## v1.0.0-draft.3 · 2026-12-15

This technical draft documents two existing document generations. Older files without locked component libraries keep `classpage/1`.

- Defined `classpage/2`, dependency ordering, digest verification, binary assets, web pages and the return to generation 1.
- Documented structured paragraphs and equations, editable ink and boards, component playback and temporary state, path syntax, chart gaps and selected PPT import extensions.
- Pinned 222 effect IDs, 194 transition IDs and six offline library records. Added two [JSON Schemas](schemas), a [local validator](validation), five [playable files](examples), positive and negative vectors and automated checks.
- Kept the original minimal payload, original publication manifest, licensing documents and previous release tags intact.

## [v1.0.0-draft.2](https://github.com/BooksBoss17/HTMLPPT-Format/releases/tag/v1.0.0-draft.2) · 2026-12-01

Administrative maintenance and release records. The initial technical specification stayed byte-identical.

## [v1.0.0-draft.1](https://github.com/BooksBoss17/HTMLPPT-Format/releases/tag/v1.0.0-draft.1) · 2026-11-30

Initial public draft covering the original `classpage/1` model. See the [publication record](DEFENSIVE-PUBLICATION-RECORD.md).
