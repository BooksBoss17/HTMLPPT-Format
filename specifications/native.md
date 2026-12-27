# Native working files · 原生工作文件

[Specification §2](../SPECIFICATION.md#2-container-structure) · [Manifest schema](../schemas/keye-htmlppt-1.schema.json) · [Samples](../examples/README.md)

## 1. Identify the file

The leading bytes `50 4B 03 04` select a ZIP **candidate**. A conforming native working file MUST use the `.htmlppt` suffix (case insensitive) and pass the following checks. An arbitrary ZIP, an image bundle and an installer are not presentations. Never retry a rejected ZIP as HTML. For an older text file, read the one inline `script#classpage-data` payload. A standalone browser export uses `.html`. A raw JSON fixture has no player.

先读文件头。ZIP 文件头只表示需要继续核验。不能把损坏的 ZIP 降级当作网页，也不能凭扩展名断定内部格式。历史文本稿和浏览器版从内嵌数据脚本读取。原生工作文件由可页提供播放器和内置字体，浏览器版自带播放器和所需字体。改名不能完成两种封装的转换。

## 2. ZIP profile

Single disk, ZIP32 only. The first local header MUST start at byte 0. The end record MUST end at EOF. The central directory MUST describe the actual entries with matching local names, sizes, methods and CRC-32 values. Conventional data descriptors following the data are allowed (with or without signature). Entry names are case sensitive ASCII. Only regular files, STORE (0) and raw DEFLATE (8) are permitted. Only flags 3 and 11 may be set. Reject encryption, ZIP64, extra fields, archive or member comments, duplicate names, missing or additional members, overlapping data, malformed streams, directory entries, links and paths outside the grammar below. Entry order is immaterial.

| Member · 条目 | Exact content · 内容 | Limit · 上限 |
| --- | --- | --- |
| `manifest.json` | UTF-8 object, no BOM · 清单 | 4 MiB |
| `deck.json` | UTF-8 object, no BOM · 文稿本身 | 256 MiB |
| `assets/<sha256>` | Nonempty original bytes · 原始字节 | 256 MiB each, 32,768 assets |

Both archive length and the sum of uncompressed lengths MUST be smaller than 2 GiB. Bound counts and sizes before allocating memory and enforce them again on actual output. A reader need not extract members to disk. Writers SHOULD use stable entry order and timestamps. Keye normally deflates the document, stores media directly and may deflate uncompressed font assets. The example generator uses STORE throughout for byte reproducibility.

采用单卷 ZIP32，只接受普通文件，允许存储和无损 DEFLATE 两种方法。总文件与解包总量都必须小于 2 GiB。校验目录、实际长度、CRC、摘要和路径。拒绝多余文件、重复项、链接、目录、加密、ZIP64、注释和扩展字段。读取时无需解包到文件系统。

## 3. Manifest and references

The manifest has exactly three required fields and one optional field. Read the [actual minimal manifest](../examples/native-manifest.json) alongside [its container](../examples/native/minimal.htmlppt).

- `format` MUST be `keye-htmlppt/1`. Reject any other value.
- `deckSha256` MUST equal the lowercase hexadecimal SHA-256 of the exact uncompressed `deck.json` bytes, before JSON parsing or newline conversion.
- `assets` maps each 64-character lowercase hexadecimal SHA-256 to one [supported media type](assets.md). Each key names one member under `assets/`. The key MUST match the uncompressed bytes. A locked script's bytes are its original gzip stream, without a further gzip decoding pass.
- Optional `copyId` contains 32 lowercase hexadecimal characters. It distinguishes copies. It does not prove authorship or confer write access.

Reject duplicate JSON keys, nonfinite numbers and unknown manifest fields. The set of asset IDs MUST agree exactly across members, manifest and the following references: `deck.pptFonts[].asset`, slide `reference`, `backdrop` and `webPage`, element `asset`, `poster`, `pptOriginalMedia` and each `dependencies[].asset`. Ignore absent and empty optional references. A valid cache does not repair a missing entry.

清单只允许上面四个字段。摘要对解包后、解析前的原始字节计算，不能先格式化 JSON。文件条目、清单与文稿中的实际引用必须一一对应，不能从本机缓存补件。组件库保留原 gzip 字节，另核对锁定的版本、摘要和前置依赖。文稿里的 `classpage/1` 和 `classpage/2` 与容器版本各自独立，均可用于新旧封装。

## 4. Conversion and validation

The logical payload is `{deck, assets}`. For the text representation, encode each asset as a data URL after validation. Build a complete offline player and escape script-sensitive characters. To migrate text to native, preserve the model and referenced bytes, excluding player markup and unused material. Keep the original if the model or its dependencies cannot be preserved. A hash checks consistency, not the identity of the author. Never run scripts during validation.

从文本迁移时保留文稿、页序、动作、备注、笔迹和引用的素材原件，剥离单独的播放器。导出网页时再构建完整播放器、样式与所需字体，安全嵌入数据。可页 1.26.36 支持两个方向，旧客户端接收离线 HTML 时仍需支持对应的文稿功能。完整性校验不能证明作者可信或组件运行安全。
