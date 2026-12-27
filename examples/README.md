# Playable examples · 可播放样例

Three interchangeable representations of five small decks. Use the native files with Keye 1.26.36+ and open the HTML files directly in a recent browser. The original text samples below retain their historical names and bytes.

每组提供新版工作文件、离线网页和历史文本样例。浏览器请直接打开 HTML。旧样例保留在本目录，供旧读取器对照。立方体内含原始 Three.js r160 脚本，许可随包提供。

| Sample · 主题 | Native · 新工作文件 | Browser · 离线网页 |
| --- | --- | --- |
| Chart · 图表 | [chart.htmlppt](native/chart.htmlppt) | [chart.html](chart.html) |
| Slider · 交互 | [interactive.htmlppt](native/interactive.htmlppt) | [interactive.html](interactive.html) |
| Math · 公式 | [mathematics.htmlppt](native/mathematics.htmlppt) | [mathematics.html](mathematics.html) |
| Hello · 基础 | [minimal.htmlppt](native/minimal.htmlppt) | [minimal.html](minimal.html) |
| Cube · 三维 | [three-dimensional.htmlppt](native/three-dimensional.htmlppt) | [three-dimensional.html](three-dimensional.html) |

## Legacy files · 历史文本样例

| File | Generation | What to check |
|---|---|---|
| [Minimal · 基础](minimal.htmlppt) | 1 | Check for “Hello, HTMLPPT”. The payload matches [minimal-deck.json](minimal-deck.json). |
| [Interactive · 交互](interactive.htmlppt) | 1 | Move the slider from 80 to 120. The unit price stays at 12 and the total changes from 960 to 1440. |
| [Chart · 图表](chart.htmlppt) | 1 | Compare the zero in Q1 with the missing Q2 value for series B. The bundled preview uses labelled bars. |
| [Mathematics · 公式](mathematics.htmlppt) | 1 | Inspect 3 over 4. The data contains an Office Math fraction inside a structured math run. |
| [Three-dimensional · 三维](three-dimensional.htmlppt) | 2 | Rotate the cube from 32° to 121° while offline. Three.js transforms its vertices and Canvas 2D paints the faces. |

The small inline player handles these five known examples. It demonstrates reading the payload without copying the Keye player. A different player can show the same data using a different layout. The preview needs modern browser support for MathML, sandboxed frames, Web Crypto and `DecompressionStream` where used.

## Reproduce the fixtures

From the repository root run `python examples/generate.py`. The generator reads the original JSON and recovers the exact compressed Three.js bytes from the committed cube. To bootstrap the cube separately, supply `--three-gzip PATH` with the [specified gzip file](https://github.com/BooksBoss17/Keye/blob/44d6ba496ca86acd4d768334f85a822083803edf/resources/three-0.160.0.min.js.gz). Both paths verify the digest before building.

See [example dedication](LICENSE) and [third-party notice](THIRD_PARTY_NOTICES.txt). Keep the Three.js copyright and license when redistributing the example.
