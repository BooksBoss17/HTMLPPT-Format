# HTMLPPT 开放文件格式

**一个面向独立实现、开放互操作的演示文稿文件格式项目。**

HTMLPPT 是当前由 Keye 实现的单文件 HTML 演示文稿格式的对外名称。当前实现内部使用的格式标识为 `classpage/1`。

本仓库发布基于现有实现整理的技术规范，使第三方可以独立开发读取器、播放器、写入器、转换器和编辑器，而不必依赖 Keye。

> **状态：Draft 1.0（草案）——基于现有实现整理，尚非经标准组织批准的行业标准。**
>
> 本规范描述当前 Keye `classpage/1` 实现。尚未完成独立实现的互操作认证，见 [CONFORMANCE.md](CONFORMANCE.md)。
>
> 当前仓库版本：`v1.0.0-draft.2`（行政维护版本）。`SPECIFICATION.md` 的技术内容自 `v1.0.0-draft.1` 以来未改变；本版本不改动 `classpage/1` 数据模型。

## 目标

- 公开文件结构和文档数据模型。
- 允许独立实现，包括商业实现。
- 不要求使用 Keye 源代码、账户或在线服务才能读取、写入格式。
- 区分开放文件格式与采用 AGPL 许可的 Keye 软件。
- 对规范及其变更建立可引用、可核验的版本记录。

## 重要文件

- [技术规范](SPECIFICATION.md)
- [开放格式政策](OPEN-FORMAT-POLICY.md)
- [防御性公开记录](DEFENSIVE-PUBLICATION-RECORD.md)
- [兼容性与验证说明](CONFORMANCE.md)
- [参考资料](SOURCES.md)

## 与 Keye 的关系

Keye 是参考实现，不是格式运行所必需的软件或服务。源码仓库：<https://github.com/BooksBoss17/Keye>。

本草案参考了 `FORMAT.md`、`deck.py`、`portable.py`、`motion.py`、`ui/player.js`、`ui/component.js`、`ui/ink.js` 和 `package_deck.py` 等文件。

为保持兼容，当前格式标识继续使用 `classpage/1`。本规范的文档版本 Draft 1.0 不会替换该标识。

## 许可

- 本仓库中的规范文档与说明文件（`README.md`、`README.zh-CN.md`、`SPECIFICATION.md`、`OPEN-FORMAT-POLICY.md`、`CONFORMANCE.md`、`SOURCES.md`、`DEFENSIVE-PUBLICATION-RECORD.md`、`MANIFEST-SHA256.md`、`CURRENT-MANIFEST-SHA256.md` 与 `LICENSE`）采用 **知识共享署名 4.0 国际许可协议（CC BY 4.0）**。根目录 `LICENSE` 文件包含 CC BY 4.0 的完整标准法律文本。
- `examples/` 中的示例数据与测试样例以 **CC0 1.0 通用** 公共领域贡献发布，见 `examples/LICENSE`。
- Keye 应用源代码仍由 Keye 仓库中的 AGPL-3.0-only 许可管理，不受本仓库文档许可约束。
- 文档许可仅覆盖文档的著作权。文档许可本身不授予专利权或商标权，也不构成专利不主张承诺。本草案没有附带已签署的 HTMLPPT 专利不主张协议。

第三方可以自行选择独立软件的许可证。仅仅实现该格式，并不要求复制或链接 Keye 源代码。

## 状态声明

本仓库是技术公开文件，不构成法律意见、专利自由实施意见，也不保证不存在第三方知识产权风险。项目希望为其实际拥有或控制的相关权利制定清晰的免版税专利政策，详见 [OPEN-FORMAT-POLICY.md](OPEN-FORMAT-POLICY.md)。
