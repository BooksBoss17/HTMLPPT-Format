#!/usr/bin/env python3
"""Check an HTMLPPT file or JSON payload locally, without opening a browser."""
import argparse
import base64
import binascii
from functools import lru_cache
import hashlib
from html.parser import HTMLParser
import json
import math
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

try:
    from jsonschema import Draft202012Validator
except ImportError:
    raise SystemExit("Install dependencies with python -m pip install -r validation/requirements.txt")

ROOT = Path(__file__).resolve().parents[1]
MAX_DOCUMENT = 512 * 1024**2
MAX_ASSET = 256 * 1024**2
MATH = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"
FORMATS = {"classpage/1": 1, "classpage/2": 2}
BINARY = "application/octet-stream"


class Invalid(ValueError):
    """An input failed a structural or semantic check."""


def require(condition, message):
    if not condition:
        raise Invalid(message)


def object_pairs(pairs):
    result = {}
    for key, val in pairs:
        require(key not in result, "duplicate JSON key")
        result[key] = val
    return result


def finite(value):
    num = float(value)
    require(math.isfinite(num), "non-finite JSON number")
    return num


def parse_json(raw):
    try:
        obj = json.loads(raw, object_pairs_hook=object_pairs, parse_constant=finite, parse_float=finite)
    except json.JSONDecodeError as err:
        raise Invalid(f"JSON at line {err.lineno}, column {err.colno}: {err.msg}") from err
    require(isinstance(obj, dict), "expected a JSON object")
    return obj


class Payload(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.active = False
        self.found = False
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if ("id", "classpage-data") not in attrs:
            return
        require(tag == "script", "reserved classpage-data ID outside a script")
        fields = dict(attrs)
        require(not self.found, "multiple classpage-data scripts")
        require(len(fields) == len(attrs), "duplicate script attribute")
        require((fields.get("type") or "").strip().lower() == "application/json"
                and "src" not in fields, "expected an inline application/json script")
        self.active = self.found = True

    def handle_data(self, text):
        if self.active:
            self.parts.append(text)

    def handle_endtag(self, tag):
        if tag == "script":
            self.active = False

    def payload(self):
        self.close()
        require(self.found and not self.active, "missing or incomplete classpage-data script")
        return parse_json("".join(self.parts))


def load_file(path):
    path = Path(path)
    require(path.is_file(), "expected an ordinary file")
    require(0 < path.stat().st_size <= MAX_DOCUMENT, "document outside the 1 byte–512 MiB tool limit")
    data = path.read_text(encoding="utf-8-sig")
    if path.suffix.lower() == ".json" or data.lstrip().startswith("{"):
        return parse_json(data)
    reader = Payload()
    reader.feed(data)
    return reader.payload()


@lru_cache(maxsize=2)
def schema(version):
    raw = (ROOT / "schemas" / f"classpage-{FORMATS[version]}.schema.json").read_bytes()
    val = parse_json(raw)
    Draft202012Validator.check_schema(val)
    return Draft202012Validator(val)


@lru_cache(maxsize=2)
def catalogue(name):
    return parse_json((ROOT / "catalogues" / (name + ".json")).read_bytes())


def structure(pkg):
    deck = pkg.get("deck")
    require(isinstance(deck, dict), "missing deck object")
    version = deck.get("format")
    require(isinstance(version, str) and version in FORMATS, "unknown deck.format")
    # Only local, trusted schemas are compiled. Input fields cannot select a URL.
    err = next(schema(version).iter_errors(pkg), None)
    if err:
        pointer = "".join("/" + str(v).replace("~", "~0").replace("/", "~1")
                          for v in err.absolute_path)
        if list(err.absolute_path) == ["deck", "slides"] and err.validator == "not":
            raise Invalid("/deck/slides: classpage/2 requires library dependencies")
        raise Invalid(f"{pointer[:180] or '/'}: schema constraint {err.validator} failed")
    return version


def check_assets(assets):
    result = {}
    for digest, url in assets.items():
        header, encoded = url.split(",", 1)
        require(len(encoded) <= ((MAX_ASSET + 2) // 3) * 4, "asset too large")
        try:
            raw = base64.b64decode(encoded, validate=True)
        except (binascii.Error, ValueError) as err:
            raise Invalid(f"asset {digest}: invalid base64") from err
        require(0 < len(raw) <= MAX_ASSET, f"asset {digest}: invalid size")
        require(hashlib.sha256(raw).hexdigest() == digest, f"asset {digest}: digest mismatch")
        result[digest] = (header[5:-7], len(raw))
    return result


def check_locks(locks, assets):
    """Each lock must be known, unique and preceded by its prerequisites."""
    registry = catalogue("resources")["libraries"]
    seen = set()
    for ref in locks:
        name = ref["id"]
        spec = registry.get(name)
        require(spec is not None, "unknown library ID or version")
        require(name not in seen and seen.issuperset(spec["needs"]),
                f"{name}: duplicate or missing earlier prerequisite")
        require(ref["asset"] == spec["asset"], f"{name}: unexpected library digest")
        require(assets.get(ref["asset"]) == (BINARY, spec["bytes"]),
                f"{name}: missing or wrongly typed embedded library")
        seen.add(name)


def omml(markup):
    require(isinstance(markup, str) and 0 < len(markup) <= 200000, "invalid OMML length")
    require("<!DOCTYPE" not in markup and "<!ENTITY" not in markup, "DTD in OMML")
    try:
        root = ET.fromstring(markup)
    except ET.ParseError as err:
        raise Invalid("invalid OMML XML") from err
    require(root.tag in (MATH + "oMath", MATH + "oMathPara"), "invalid OMML root")
    stack = [(root, 1)]
    while stack:
        node, level = stack.pop()
        require(level < 90, "OMML nesting limit")
        stack.extend((child, level + 1) for child in node)
        if node.tag == MATH + "f":
            for part in ("num", "den"):
                items = node.findall(MATH + part)
                require(len(items) == 1 and any((e.text or "").strip()
                        for e in items[0].iter(MATH + "t")), f"missing OMML fraction {part}")


def check_runs(rich):
    require(type(rich["version"]) is int, "expected integer richText version")
    ids = set()
    cells = []
    length = 0
    for p in rich["paragraphs"]:
        cells.append(p.get("cell"))
        for part in (p, *p["runs"]):
            require(part["id"] not in ids, "duplicate rich text ID")
            ids.add(part["id"])
            require(len(ids) <= 30000, "too many paragraphs and runs")
        for run in p["runs"]:
            if run["kind"] == "math":
                omml(run["omml"])
                length += len(run["omml"])
            else:
                length += 1 if run["kind"] == "break" else len(run["text"])
        require(length <= 2000000, "rich text exceeds length limit")
    if "grid" in rich:
        grid = rich["grid"]
        count = len(grid["rows"]) * len(grid["columns"])
        require(count == len(grid["cells"]) and all(type(i) is int for i in cells)
                and cells == sorted(cells) and set(cells) == set(range(count)),
                "invalid rich text grid or cell order")


PATH_TOKEN = re.compile(r"[MmLlCcQqZzEe]|[-+]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][-+]?[0-9]+)?")


def check_path(text):
    arities = {"M": 2, "L": 2, "Q": 4, "C": 6, "Z": 0, "E": 0}
    tokens = PATH_TOKEN.findall(text)
    require(tokens and tokens[0].upper() == "M" and
            "".join(tokens) == re.sub(r"[\s,]+", "", text), "invalid path tokens")
    i = 0
    while i < len(tokens):
        cmd = tokens[i].upper()
        i += 1
        require(cmd in arities and (cmd != "E" or i == len(tokens)), "invalid path command")
        start = i
        while i < len(tokens) and not tokens[i].isalpha():
            require(abs(float(tokens[i])) <= 10000, "path coordinate outside range")
            i += 1
        n, unit = i - start, arities[cmd]
        require((n == 0 if unit == 0 else n > 0 and n % unit == 0), "wrong path arity")


def number(value, lo, hi):
    return type(value) in (float, int) and lo <= value <= hi


def check_motion(data):
    require(isinstance(data, dict), "invalid pptMotion")
    effect = data.get("effect")
    require(isinstance(effect, str), "missing pptMotion effect")
    fields = set(data) - {"effect", "direction"}
    allowed = {"accent-Spin": {"rotation"}, "accent-GrowShrink": {"scale"},
               "accent-Transparency": {"opacity"}}
    for scope in ("in-", "out-"):
        for kind in ("Fly", "Crawl", "Peek", "Wipe"):
            allowed[scope + kind] = {"wipe"} if kind == "Wipe" else {"x", "y", "wipe"}
    require(fields and fields <= allowed.get(effect, set()), "invalid pptMotion fields")
    for axis in fields & {"x", "y"}:
        pair = data[axis]
        require(isinstance(pair, list) and len(pair) == 2 and
                pair[0] in ("object", "start", "end") and number(pair[1], -100, 100),
                "invalid pptMotion axis")
    if "scale" in fields:
        pair = data["scale"]
        require(isinstance(pair, list) and len(pair) == 2 and
                all(number(v, 0, 100) for v in pair), "invalid pptMotion scale")
    require(data.get("wipe", "up") in ("up", "down", "left", "right") and
            number(data.get("direction", 0), 0, 64) and number(data.get("opacity", 1), 0, 1) and
            number(data.get("rotation", 0), -36000, 36000), "invalid pptMotion value")


def ordered(container, name):
    objects = container[name]
    order = container["order"]
    require(len(order) == len(objects) and set(order) == set(objects), f"{name}/order mismatch")
    return objects


def validate(pkg):
    """Validate one decoded payload. Does not evaluate scripts or decompress assets."""
    require(isinstance(pkg, dict), "expected payload object")
    version = structure(pkg)
    deck = pkg["deck"]
    assets = check_assets(pkg["assets"])
    motion = catalogue("motion")
    deps = 0

    def resolve(digest, mime=None):
        require(digest in assets, f"missing asset {digest}")
        require(mime is None or assets[digest][0] == mime, "wrong asset MIME type")
        return assets[digest][1]

    for font in deck.get("pptFonts", []):
        resolve(font["asset"], BINARY)
    for board in deck.get("boards", []):
        ordered(board, "elements")
    for slide in ordered(deck, "slides").values():
        require(slide["transition"] in motion["transitions"], "unknown transition")
        for field in ("backdrop", "reference", "webPage"):
            if slide.get(field):
                resolve(slide[field], BINARY if field == "webPage" else None)
        objects = ordered(slide, "elements")
        for obj in objects.values():
            for field in ("asset", "poster", "pptOriginalMedia"):
                if obj.get(field):
                    resolve(obj[field])
            if "dependencies" in obj:
                check_locks(obj["dependencies"], assets)
                deps += len(obj["dependencies"])
            if "entryAction" in obj and obj["type"] == "component":
                require(obj["entryAction"] in obj.get("actions", []), "unknown entryAction")
            if "richText" in obj:
                check_runs(obj["richText"])
            if obj["type"] == "formula" and "omml" in obj:
                omml(obj["omml"])
        for step in slide["steps"]:
            require(step["target"] in objects, "missing step target")
            require(step["effect"] in motion["effects"], "unknown effect")
            if step["effect"] == "component":
                target = objects[step["target"]]
                require(target["type"] == "component" and step["action"] in target.get("actions", []),
                        "undeclared component action")
            if "path" in step:
                check_path(step["path"])
            if "pptMotion" in step:
                check_motion(step["pptMotion"])
    require((deps > 0) == (version == "classpage/2"), "dependency/version mismatch")
    return {"format": version, "slides": len(deck["slides"]), "assets": len(assets),
            "libraryReferences": deps, "boards": len(deck.get("boards", []))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="print one JSON record per file")
    parser.add_argument("files", nargs="+", type=Path)
    args = parser.parse_args()
    failed = False
    for path in args.files:
        try:
            rec = {"file": str(path), **validate(load_file(path)), "valid": True}
        except (ValueError, OSError, RecursionError, OverflowError) as err:
            rec = {"file": str(path), "valid": False, "error": str(err)[:240]}
            failed = True
        if args.json:
            print(json.dumps(rec))
        elif rec["valid"]:
            print(f"OK {path} ({rec['format']}, {rec['slides']} slides, {rec['assets']} assets)")
        else:
            print(f"FAIL {path}: {rec['error']}", file=sys.stderr)
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
