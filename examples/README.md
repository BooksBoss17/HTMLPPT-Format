# Playable examples · 可播放样例

Copy a trusted `.htmlppt` file to a file ending in `.html` and open the copy in a recent browser. Each pair uses the same bytes. To edit the data in Keye, open the original `.htmlppt`. No local web server is required.

将可信样例复制一份，扩展名改为 `.html`，用新版浏览器打开。用可页打开原来的 `.htmlppt` 可以继续编辑。每个样例都只有一页，便于查看源码和比对结果。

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
