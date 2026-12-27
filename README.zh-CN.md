# HTMLPPT 开放文件格式

[English](README.md) · [技术规范](SPECIFICATION.md) · [下载草案 4 完整包](https://github.com/BooksBoss17/HTMLPPT-Format/releases/download/v1.0.0-draft.4/HTMLPPT-Format-1.0.0-draft.4.zip) · [版本变化](CHANGELOG.md)

**继续编辑用 HTMLPPT，浏览器离线放映用 HTML。** 两种封装共享文稿模型。可页 1.26.36 起能读新旧工作文件。旧版客户端可接收导出的 HTML，仍需支持文稿用到的功能。

| 用途 | 文件 | 内部结构 |
| --- | --- | --- |
| 在新版可页编辑 | [二进制 HTMLPPT](examples/native/interactive.htmlppt) | ZIP32 清单、文稿与素材原件 |
| 在浏览器放映 | [离线 HTML](examples/interactive.html) | 网页内嵌数据、样式与播放器 |
| 读取历史文件 | [文本 HTMLPPT](examples/interactive.htmlppt) | UTF-8 HTML 内含 JSON 数据 |

参阅[中英对照的封装与兼容说明](specifications/native.md)。仅打开旧稿不会改写原件。编辑并保存为 HTMLPPT 将生成新版格式。需要保留旧格式时先另存副本，二进制文件不能直接改扩展名给浏览器使用。

这里提供规范、两套 JSON Schema、可播放样例和独立校验工具。开发者可以自行实现读取器、播放器、编辑器和转换器，无需安装可页、注册账号或连接在线服务。

> **技术草案 4** · 参考版本 [可页 1.26.36](https://github.com/BooksBoss17/Keye/tree/623f991a24b7876094ce879e8d7425d5cfda3692) · GitHub 账号 [BooksBoss17](https://github.com/BooksBoss17)
>
> 本草案根据已发布实现整理，跨软件互操作能力仍待[独立验证](CONFORMANCE.md)。

## 先试一份文稿

下载、解压完整包，直接打开 `examples/interactive.html`，将滑杆从 80 拖到 120，销售额会从 960 变为 1440。用新版可页打开[同内容工作文件](examples/native/interactive.htmlppt)。[立方体网页](examples/three-dimensional.html)支持断网操作。

如果只想检查文件，可以用 Python 3.10 或更高版本在仓库根目录执行以下命令。校验过程不会运行文稿里的脚本。

```sh
python -m pip install -r validation/requirements.txt
python validation/validate.py --json examples/native/interactive.htmlppt examples/interactive.html examples/three-dimensional.htmlppt
```

## 如何选用文稿版本

先检查文件头。二进制包读取[清单](schemas/keye-htmlppt-1.schema.json)及 `deck.json`，文本文件读取内嵌的 `script#classpage-data`。再按 `deck.format` 选择文稿 Schema。检查逻辑对象 `{deck, assets}` 的结构、资源和语义。

| 文稿标识 | 写入条件 | 可播放样例 |
|---|---|---|
| [`classpage/1`](schemas/classpage-1.schema.json) | 没有组件声明锁定版本的离线库。可以包含内联脚本和交互动画。 | [基础文稿](examples/minimal.htmlppt) · [滑杆](examples/interactive.htmlppt) · [图表](examples/chart.htmlppt) · [公式](examples/mathematics.htmlppt) |
| [`classpage/2`](schemas/classpage-2.schema.json) | 至少一个组件有非空的有序 `dependencies` 引用列表。 | [Three.js 立方体](examples/three-dimensional.htmlppt) |

移除最后一次离线库引用后，下次导出回到 `classpage/1`。两代文稿共用页面和对象模型。规范发布号与文稿内部标识各自独立。

## 开发索引

| 要做的事 | 对应资料 |
|---|---|
| 读取页面、核对资源 | [容器与文稿模型](SPECIFICATION.md) · [素材与网页](specifications/assets.md) |
| 编辑时保留结构 | [富文本与公式](specifications/rich-text.md) · [笔迹与黑板](specifications/ink-and-boards.md) · [PPT 导入扩展](specifications/ppt-extensions.md) |
| 播放交互场景 | [组件控制](specifications/components.md) · [离线库规则](specifications/offline-libraries.md) · [资源目录](catalogues/resources.json) |
| 实现动画和切换 | [时间线与路径](specifications/motion.md) · [动画和切换标识](catalogues/motion.json) |
| 验证实现 | [校验命令](validation/README.md) · [兼容性测试](CONFORMANCE.md) · [文件摘要](CURRENT-MANIFEST-SHA256.md) |

[开放格式政策](OPEN-FORMAT-POLICY.md) · [资料来源](SOURCES.md) · [公开记录](DEFENSIVE-PUBLICATION-RECORD.md)

## 许可

- 本仓库中的规范文档与说明文件（`README.md`、`README.zh-CN.md`、`SPECIFICATION.md`、`specifications/`、`CHANGELOG.md`、`OPEN-FORMAT-POLICY.md`、`CONFORMANCE.md`、`SOURCES.md`、`DEFENSIVE-PUBLICATION-RECORD.md`、`MANIFEST-SHA256.md`、`CURRENT-MANIFEST-SHA256.md` 与 `LICENSE`）采用 **知识共享署名 4.0 国际许可协议（CC BY 4.0）**。根目录 `LICENSE` 文件包含 CC BY 4.0 的完整标准法律文本。
- `examples/` 下的原创示例数据与测试样例采用 [CC0 1.0](examples/LICENSE)。立方体样例内含的 Three.js r160 遵循其[原有 MIT 许可](examples/THIRD_PARTY_NOTICES.txt)。
- Keye 应用源代码仍由 Keye 仓库中的 AGPL-3.0-only 许可管理，不受本仓库文档许可约束。
- 文档许可仅覆盖文档的著作权。文档许可本身不授予专利权或商标权，也不构成专利不主张承诺。本草案没有附带已签署的 HTMLPPT 专利不主张协议。

第三方可以自行选择独立软件的许可证。仅仅实现该格式，并不要求复制或链接 Keye 源代码。

## 状态声明

本仓库是技术公开文件，不构成法律意见、专利自由实施意见，也不保证不存在第三方知识产权风险。项目希望为其实际拥有或控制的相关权利制定清晰的免版税专利政策，详见 [OPEN-FORMAT-POLICY.md](OPEN-FORMAT-POLICY.md)。
