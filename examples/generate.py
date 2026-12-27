"""Build one-slide fixtures. All input is local. See examples/README.md."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import io
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
LIB = "three@0.160.0"
PREVIEW = HERE / "three-dimensional.htmlppt"
WIDTH, HEIGHT = 960, 540
INK, ACCENT = "#123445", "#087367"


def read_library(path=None):
    if path:
        binary = path.read_bytes()
    else:
        # Recover the exact bundled data URL from the committed sample.
        raw = PREVIEW.read_text(encoding="utf8")
        match = re.search(r'data:application/octet-stream;base64,([A-Za-z0-9+/=]+)', raw)
        if not match:
            raise ValueError("Use --three-gzip to bootstrap the three-dimensional sample")
        binary = base64.b64decode(match[1], validate=True)
    lock = json.loads((ROOT / "catalogues/resources.json").read_bytes())["libraries"][LIB]
    digest = hashlib.sha256(binary).hexdigest()
    if digest != lock["asset"] or len(binary) != lock["bytes"]:
        raise ValueError("Expected the catalogue's exact compressed Three.js file")
    return digest, "data:application/octet-stream;base64," + base64.b64encode(binary).decode()


def element(kind, name, x, y, w, h, size, **fields):
    return dict(type=kind, name=name, x=x, y=y, w=w, h=h, size=size, rotation=0,
                font="system-ui", align="left", bold=False, color=INK,
                fill="transparent", text="") | fields


def layout(number, title, note, item):
    items = {
        "section": element("text", "Series", 62, 42, 840, 34, 16,
                           text=f"HTMLPPT     /     {number:02d}     +     OPEN FORMAT", color=ACCENT, bold=True),
        "title": element("text", "Title", 60, 88, 850, 72, 44, text=title, bold=True),
        "example": item,
        "caption": element("text", "Note", 62, 464, 843, 40, 17, text=note, color="#405B68"),
    }
    page = dict(title=title, notes=note, background="#F5F6F0", transition="none",
                elements=items, order=list(items), steps=[])
    return dict(deck=dict(format="classpage/1", title=title, width=WIDTH, height=HEIGHT,
                          theme=dict(accent=ACCENT, paper=page["background"]),
                          slides={"s": page}, order=["s"]), assets={})


INTERACTION = """<style>
body{margin:0;background:#153848;color:white;font:5vmin system-ui;padding:9vmin 7vw}
input{width:100%;margin:7vmin 0;accent-color:#68ebc6}
output{display:block;color:#85f2d7;font-size:11vmin;font-weight:700}
</style>
<label for="rate">每月产量 · Units per month</label>
<input type="range" id="rate" min="0" max="200" step="10" value="80">
<output for="rate"></output>
<script>
const slider=document.querySelector('input'), output=document.querySelector('output');
const price=window.studioParams.unitPrice;
function update(){
  output.value=slider.value+' × '+price+' = '+slider.value*price;
}
slider.addEventListener('input',update);
update();
</script>"""

THREE = """<style>
body{margin:0;display:grid;grid-template-columns:55% 1fr;align-items:center;background:#102F40;
color:white;font:6vmin system-ui;height:100vh}
canvas{width:100%;height:100vh}input{width:90%;accent-color:#78ebc9;display:block;margin:6vmin 0}
output{color:#78ebc9;font-size:14vmin}
</style>
<canvas width="920" height="540"></canvas>
<label>旋转 · Rotate<input type="range" min="0" max="360" value="32"><output></output></label>
<script>
const c=document.querySelector('canvas').getContext('2d'), r=document.querySelector('input');
const vs=Array.from({length:8},(_,i)=>new THREE.Vector3(i&1?1:-1,i&2?1:-1,i&4?1:-1));
const faces=[[0,2,3,1],[4,5,7,6],[0,1,5,4],[2,6,7,3],[0,4,6,2],[1,3,7,5]];
function draw(){
  document.querySelector('output').value=r.value+'°';
  const rotation=new THREE.Euler(.42,Number(r.value)*Math.PI/180,0);
  const p=vs.map(v=>v.clone().applyEuler(rotation));
  c.clearRect(0,0,920,540);
  const z=f=>f.reduce((a,i)=>a+p[i].z,0);
  const colors=['#FFAE63','#32BAA5','#237C94','#86ECD5','#F8D77C','#3C8FDF'];
  for(const f of faces.slice().sort((a,b)=>z(a)-z(b))){
    c.beginPath();
    for(const i of f){const v=p[i], k=840/(5.8-v.z); c.lineTo(460+v.x*k,270-v.y*k)}
    c.closePath();c.fillStyle=colors[faces.indexOf(f)];c.fill();
    c.strokeStyle='#102F40';c.lineWidth=5;c.stroke();
  }
}
r.addEventListener('input',draw);draw();
</script>"""

# This small player supports only the five examples in this directory.
HEADER = """<!doctype html>
<html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; frame-src 'self' about:; connect-src 'none'; base-uri 'none'; form-action 'none'">
<title>HTMLPPT</title>
<style>
body{margin:0;background:#132b36;display:grid;height:100vh;place-items:center;font-family:system-ui,sans-serif}
main{position:relative;width:min(100vw,177.777778vh);aspect-ratio:16/9;container-type:inline-size;overflow:hidden}
main>*{position:absolute;display:flex;align-items:center;white-space:pre-wrap}
iframe{width:100%;height:100%;border:0;border-radius:2cqw}
table{width:98%;text-align:left;border-collapse:collapse}
td,th{padding:.96cqw;border-bottom:1px solid #c7d6d3}
td:not(:first-child){width:36%;font-variant-numeric:tabular-nums}
i{display:inline-block;height:1.25cqw;margin-right:1cqw;border-radius:.28cqw}
</style>
<main></main>
<script id="classpage-data" type="application/json">"""

PLAYER = r"""</script>
<script>
'use strict';
const {deck,assets}=JSON.parse(document.querySelector('#classpage-data').textContent);
const slide=deck.slides[deck.order[0]], main=document.querySelector('main');
document.title=deck.title;
main.style.background=slide.background;
const add=(parent,tag,content)=>{const node=document.createElement(tag);
  if(content!==undefined)node.textContent=content;
  parent.append(node);return node};
const htmlSafe=o=>JSON.stringify(o).replace(/</g,'\\u003c');
async function render(box,obj){
  if(obj.type==='chart'){
    const table=add(box,'table'), head=add(table,'tr');
    for(const s of ['季度 / Quarter',...obj.pptChart.series])add(head,'th',s);
    const rows=obj.text.split('\n').map(s=>s.split('\t'));
    const max=Math.max(1,...rows.flatMap(row=>row.slice(1).map(Number)));
    for(const [label,...values] of rows){
      const tr=add(table,'tr');add(tr,'td',label);
      values.forEach((value,j)=>{
        const td=add(tr,'td');
        if(value===''){td.textContent='—';return}
        const bar=add(td,'i');bar.style.width=75*Number(value)/max+'%';
        bar.style.background=obj.pptChart.colors[j];add(td,'span',value);
      });
    }
  }else if(obj.type==='component'){
    const frame=add(box,'iframe');
    frame.title=obj.name;frame.setAttribute('sandbox','allow-scripts');
    let imports='';
    for(const ref of (obj.dependencies||[])){
      const bytes=Uint8Array.from(atob(assets[ref.asset].split(',')[1]),v=>v.charCodeAt(0));
      const digest=new Uint8Array(await crypto.subtle.digest('SHA-256',bytes));
      if(Array.from(digest,b=>b.toString(16).padStart(2,'0')).join('')!==ref.asset ||
          ref.asset!=='@LOCK@' || ref.id!=='three@0.160.0')throw Error('Unexpected library');
      const stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
      const text=await new Response(stream).text();
      imports+='<script>'+text.replace(/<\/script/gi,'<\\/script')+'\n<\/script>';
    }
    frame.srcdoc='<!doctype html><meta charset="utf-8"><script>window.studioParams='+
      htmlSafe(obj.parameters)+';<\/script>'+imports+'<body>'+obj.html;
  }else if(obj.type==='formula'){
    const xml=new DOMParser().parseFromString(obj.omml,'application/xml');
    const m='http://www.w3.org/1998/Math/MathML';
    const math=document.createElementNS(m,'math'), frac=document.createElementNS(m,'mfrac');
    for(const s of ['num','den']){
      const n=document.createElementNS(m,'mn');
      n.textContent=xml.getElementsByTagNameNS('*',s)[0].textContent;frac.append(n);
    }
    math.append(frac);box.append(math);
  }else box.textContent=obj.text;
}
for(const key of slide.order){
  const obj=slide.elements[key], box=add(main,'section');
  Object.assign(box.style,{left:obj.x*100/deck.width+'%',top:obj.y*100/deck.height+'%',
    width:obj.w*100/deck.width+'%',height:obj.h*100/deck.height+'%',
    fontSize:obj.size*100/deck.width+'cqw',color:obj.color,fontWeight:obj.bold?'700':'400'});
  render(box,obj).catch(e=>{box.textContent='Preview unavailable. '+e.message});
}
</script></html>
"""


def emit(pkg, digest=""):
    data = json.dumps(pkg, ensure_ascii=False, indent=2, allow_nan=False)
    for char in "<>&":
        data = data.replace(char, "\\u%04x" % ord(char))
    return (HEADER + data + PLAYER.replace("@LOCK@", digest)).encode()


def generate(path=None):
    minimal = json.loads((HERE / "minimal-deck.json").read_bytes())
    yield "minimal", emit(minimal)
    interactive = element("component", "Revenue", 60, 181, 840, 249, 20,
                          playbackMode="interactive", actions=[], parameters={"unitPrice": 12},
                          html=INTERACTION)
    yield "interactive", emit(layout(2, "试算销售额 · Revenue", "拖动滑杆改变产量。 Move the slider to change the quantity.", interactive))
    chart = element("chart", "Two series", 60, 174, 840, 262, 19,
                    text="Q1\t16\t0\nQ2\t20\t\nQ3\t24\t15",
                    pptChart=dict(kind="column", title="Units", series=["A", "B"],
                                  colors=["#087367", "#CB612A"], legend=True, stacked=False, values=True))
    yield "chart", emit(layout(3, "零和空值 · Zero and missing", "B 系列第二季度未记录。 Series B has no Q2 reading.", chart))
    frac = ('<m:oMath xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math">'
            '<m:f><m:num><m:r><m:t>3</m:t></m:r></m:num>'
            '<m:den><m:r><m:t>4</m:t></m:r></m:den></m:f></m:oMath>')
    math = element("formula", "Three quarters", 67, 175, 620, 263, 74, text=r"\frac{3}{4}", omml=frac,
                   richText={"version": 1, "paragraphs": [{"id": "p", "runs": [
                       {"id": "m", "kind": "math", "omml": frac}]}]})
    yield "mathematics", emit(layout(4, "分式 · A fraction", "分子与分母可以单独编辑。 The numerator and denominator are distinct nodes.", math))
    digest, data = read_library(path)
    obj = element("component", "Rotating cube", 60, 174, 840, 270, 20, actions=[], parameters={},
                  html=THREE, playbackMode="interactive", dependencies=[{"id": LIB, "asset": digest}])
    pkg = layout(5, "旋转立方体 · Rotate a cube", "离线资源 · Three.js r160 · MIT © 2010–2023 three.js authors", obj)
    pkg["deck"]["format"] = "classpage/2"
    pkg["assets"][digest] = data
    yield "three-dimensional", emit(pkg, digest)


def encode_json(obj):
    return json.dumps(obj, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode()


def native_example(html):
    """Package the generator's own trusted fixture data, without running its HTML."""
    match = re.search(rb"""<script[^>]*id=['"]classpage-data['"][^>]*>(.*?)</script>""", html, re.S)
    if not match:
        raise ValueError("missing example payload")
    payload = json.loads(match[1])
    data = encode_json(payload["deck"])
    manifest = {"format": "keye-htmlppt/1", "deckSha256": hashlib.sha256(data).hexdigest(), "assets": {}}
    members = {}
    for digest, url in sorted(payload["assets"].items()):
        header, body = url.split(",", 1)
        raw = base64.b64decode(body, validate=True)
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError("example asset digest mismatch")
        manifest["assets"][digest] = header[5:-7]
        members["assets/" + digest] = raw
    buf = io.BytesIO()
    # STORE even the two small JSON records for identical bytes across zlib versions.
    with zipfile.ZipFile(buf, "w", allowZip64=False) as out:
        for name, raw in {"manifest.json": encode_json(manifest), "deck.json": data, **members}.items():
            info = zipfile.ZipInfo(name)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            out.writestr(info, raw)
    return buf.getvalue()


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--three-gzip", type=Path, help="Optional exact r160 gzip from the pinned catalogue")
    (HERE / "native").mkdir(exist_ok=True)
    for name, raw in generate(cli.parse_args().three_gzip):
        (HERE / (name + ".htmlppt")).write_bytes(raw)
        (HERE / (name + ".html")).write_bytes(raw)
        (HERE / "native" / (name + ".htmlppt")).write_bytes(native_example(raw))
