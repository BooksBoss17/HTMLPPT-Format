# HTMLPPT 开放文件格式

[English](README.md) · [技术规范](SPECIFICATION.md) · [下载草案 3 完整包](https://github.com/BooksBoss17/HTMLPPT-Format/releases/download/v1.0.0-draft.3/HTMLPPT-Format-1.0.0-draft.3.zip) · [版本变化](CHANGELOG.md)

**一份文件，既能继续编辑，也能离线放映。** HTMLPPT 把幻灯片数据、素材、交互组件和播放器保存在同一个 HTML 文件中。编辑器可以直接读取数据来改图表、公式和笔迹。把可信文稿另存为 `.html`，用浏览器就能播放。

这里提供规范、两套 JSON Schema、可播放样例和独立校验工具。开发者可以自行实现读取器、播放器、编辑器和转换器，无需安装可页、注册账号或连接在线服务。

> **技术草案 3** · 参考版本 [可页 1.22.7](https://github.com/BooksBoss17/Keye/tree/44d6ba496ca86acd4d768334f85a822083803edf) · GitHub 账号 [BooksBoss17](https://github.com/BooksBoss17)
>
> 本草案根据已发布实现整理，跨软件互操作能力仍待[独立验证](CONFORMANCE.md)。

## 先试一份文稿

下载并解压完整包，在 [examples 目录](examples/README.md)里把 `interactive.htmlppt` 复制一份，改名为 `interactive.html`，用浏览器打开。将滑杆从 80 拖到 120，销售额会从 960 变为 1440。再试试[旋转立方体](examples/three-dimensional.htmlppt)，断网时也可以转动模型。

如果只想检查文件，可以用 Python 3.10 或更高版本在仓库根目录执行以下命令。校验过程不会运行文稿里的脚本。

```sh
python -m pip install -r validation/requirements.txt
python validation/validate.py examples/interactive.htmlppt examples/three-dimensional.htmlppt
```

## 如何选用文稿版本

读取 `script#classpage-data` 中的 JSON，按 `deck.format` 选择 Schema。校验范围包括整个 `{deck, assets}` 对象。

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
