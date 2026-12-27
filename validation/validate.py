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
import stat
import struct
import zipfile
import zlib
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


MAGIC = b"PK\x03\x04"
NATIVE = "keye-htmlppt/1"
MAX_TOTAL = 2**31 - 1
MAX_COUNT = 32768
BLOCK = 512 * 1024
MIMES = {BINARY, "image/png", "image/jpeg", "image/gif", "image/webp",
         "audio/wav", "audio/ogg", "audio/mpeg", "video/mp4", "video/webm"}


def directory(stream):
    """Bound the central directory before allocating ZipInfo records."""
    size = stream.seek(0, 2)
    require(42 <= size <= MAX_TOTAL, "invalid ZIP length")
    stream.seek(-42, 2)
    require(stream.read(4) != b"PK\x06\x07", "ZIP64 is not supported")
    stream.seek(-22, 2)
    sig, disk, start, n, count, length, offset, comment = struct.unpack("<4s4H2IH", stream.read(22))
    require(sig == b"PK\x05\x06" and disk == start == comment == 0 and
            2 <= n == count <= MAX_COUNT + 2 and 46*n <= length <= 128*n and
            offset + length == size-22, "invalid ZIP directory")
    with zipfile.ZipFile(stream) as archive:
        infos = sorted(archive.infolist(), key=lambda item: item.header_offset)
    require(len(infos) == n and infos[0].header_offset == 0, "unexpected ZIP entry count or prefix")
    index, total = {}, 0
    for i, info in enumerate(infos):
        name = info.orig_filename
        require(name == info.filename and name not in index and
                (name in ("manifest.json", "deck.json") or re.fullmatch(r"assets/[a-f0-9]{64}", name)),
                "invalid or duplicate member name")
        require(not info.extra and not info.comment and not info.volume and
                not (info.flag_bits & ~0x808) and not (info.external_attr & 16) and
                stat.S_IFMT(info.external_attr >> 16) in (0, stat.S_IFREG) and
                info.compress_type in (0, 8), "unsupported ZIP member")
        limit = 4*1024**2 if name == "manifest.json" else MAX_ASSET
        total += info.file_size
        require(0 < info.file_size <= limit and total <= MAX_TOTAL and info.compress_size > 0 and
                (info.compress_type != 0 or info.compress_size == info.file_size), "invalid ZIP size")
        stream.seek(info.header_offset)
        tag, _, flags, method, _, _, crc, packed, raw, nlen, extra = struct.unpack(
            "<4s5H3I2H", stream.read(30))
        require(tag == MAGIC and flags == info.flag_bits and method == info.compress_type and
                nlen == len(name) and extra == 0 and stream.read(nlen) == name.encode("ascii"),
                "local header mismatch")
        pos = stream.tell()
        next_offset = infos[i+1].header_offset if i+1 < n else offset
        gap = next_offset - pos - info.compress_size
        expected = (info.CRC, info.compress_size, info.file_size)
        if flags & 8:
            require(gap in (12, 16) and (crc, packed, raw) in ((0, 0, 0), expected),
                    "invalid data descriptor length")
            stream.seek(next_offset-gap)
            if gap == 16:
                require(stream.read(4) == b"PK\x07\x08", "invalid ZIP descriptor signature")
            require(struct.unpack("<3I", stream.read(12)) == expected, "ZIP descriptor mismatch")
        else:
            require(gap == 0 and (crc, packed, raw) == expected, "invalid local size or CRC")
        index[name] = (pos, info)
    require({"manifest.json", "deck.json"} <= index.keys(), "missing manifest.json or deck.json")
    return index


def read_entry(stream, entry, keep):
    """Stream each member exactly once. Reject overlong expansions and trailing DEFLATE bytes."""
    pos, info = entry
    stream.seek(pos)
    decoder = zlib.decompressobj(-15) if info.compress_type == 8 else None
    pending, remaining = b"", info.compress_size
    digest, data, count, crc = hashlib.sha256(), bytearray(), 0, 0
    # zlib can buffer remaining output even when it consumed the last compressed byte.
    while remaining or pending or (decoder and not decoder.eof):
        if not pending and remaining:
            pending = stream.read(min(remaining, BLOCK))
            require(pending, "truncated entry")
            remaining -= len(pending)
        if decoder:
            before = len(pending)
            part = decoder.decompress(pending, min(BLOCK, info.file_size - count + 1))
            require(part or decoder.eof or len(decoder.unconsumed_tail) < before, "truncated DEFLATE stream")
            pending = decoder.unconsumed_tail
            require(not decoder.unused_data and not (decoder.eof and (pending or remaining)),
                    "trailing compressed data")
        else:
            part, pending = pending, b""
        count += len(part)
        require(count <= info.file_size, "declared entry size exceeded")
        digest.update(part)
        crc = zlib.crc32(part, crc)
        if keep:
            data.extend(part)
    require((not decoder or decoder.eof) and count == info.file_size and crc == info.CRC,
            "incomplete member or CRC mismatch")
    return data, digest.hexdigest()


def read_native(stream, materialize):
    try:
        members = directory(stream)
        if materialize:
            require(sum(i.file_size for _, i in members.values()) <= MAX_DOCUMENT,
                    "load_file memory limit exceeded, use inspect_file")
        raw, _ = read_entry(stream, members.pop("manifest.json"), True)
        manifest = parse_json(raw.decode("utf-8"))
        require(manifest.get("format") == NATIVE, "unknown native version")
        require(manifest.keys() <= {"format", "copyId", "deckSha256", "assets"},
                "unexpected manifest field")
        if "copyId" in manifest:
            copy_id = manifest["copyId"]
            require(isinstance(copy_id, str) and re.fullmatch("[a-f0-9]{32}", copy_id),
                    "invalid copyId")
        assets = manifest.get("assets")
        require(isinstance(assets, dict) and len(assets) <= MAX_COUNT, "invalid asset manifest")
        raw, checksum = read_entry(stream, members.pop("deck.json"), True)
        require(checksum == manifest.get("deckSha256"), "deck digest mismatch")
        deck = parse_json(raw.decode("utf-8"))
        del raw
        require(members.keys() == {"assets/" + k for k in assets}, "asset directory mismatch")
        meta, urls = {}, {}
        for key, mime in assets.items():
            require(isinstance(mime, str) and mime in MIMES, "unsupported MIME type")
            entry = members["assets/" + key]
            data, checksum = read_entry(stream, entry, materialize)
            require(checksum == key, "asset digest mismatch")
            meta[key] = (mime, entry[1].file_size)
            if materialize:
                urls[key] = "data:" + mime + ";base64," + base64.b64encode(data).decode("ascii")
        # Bytes have already been checked. Run shared model checks without inflating
        # every media member to a data URL for the command-line inspector.
        result = _validate({"deck": deck, "assets": {}}, meta)
        return {"deck": deck, "assets": urls}, result
    except (zipfile.BadZipFile, zipfile.LargeZipFile, struct.error, zlib.error,
            NotImplementedError, UnicodeError, EOFError) as err:
        raise Invalid("malformed native package") from err


def _read(path, materialize):
    path = Path(path)
    require(path.is_file(), "expected an ordinary file")
    suffix = path.suffix.lower()
    with path.open("rb") as stream:
        if stream.read(4) == MAGIC:
            require(suffix == ".htmlppt", "native ZIP needs a .htmlppt extension")
            package, info = read_native(stream, materialize)
            return NATIVE, package, info
        require(0 < stream.seek(0, 2) <= MAX_DOCUMENT, "text tool limit is 512 MiB")
        stream.seek(0)
        data = stream.read(MAX_DOCUMENT + 1).decode("utf-8-sig")
    if suffix == ".json" or data.lstrip().startswith("{"):
        require(suffix not in (".html", ".htmlppt"), "raw JSON is not a presentation file")
        return "payload-json", parse_json(data), None
    reader = Payload()
    reader.feed(data)
    return ("legacy-htmlppt" if suffix == ".htmlppt" else "offline-html"), reader.payload(), None


def load_file(path):
    """Materialize the logical {deck, assets} representation for smaller files."""
    return _read(path, True)[1]


def inspect_file(path):
    container, package, info = _read(path, False)
    return {"container": container, **(info or validate(package))}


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
    return _validate(pkg)


def _validate(pkg, checked=None):
    require(isinstance(pkg, dict), "expected payload object")
    version = structure(pkg)
    deck = pkg["deck"]
    assets = check_assets(pkg["assets"]) if checked is None else checked
    referenced = set()
    motion = catalogue("motion")
    deps = 0

    def resolve(digest, mime=None):
        referenced.add(digest)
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
                referenced.update(ref["asset"] for ref in obj["dependencies"])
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
    if checked is not None:
        require(referenced == assets.keys(), "unreferenced native asset")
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
            rec = {"file": str(path), **inspect_file(path), "valid": True}
        except (ValueError, OSError, RecursionError, OverflowError, KeyError, TypeError, IndexError) as err:
            rec = {"file": str(path), "valid": False, "error": str(err)[:240]}
            failed = True
        if args.json:
            print(json.dumps(rec))
        elif rec["valid"]:
            print(f"OK {path} ({rec['container']}, {rec['format']}, {rec['slides']} slides, {rec['assets']} assets)")
        else:
            print(f"FAIL {path}: {rec['error']}", file=sys.stderr)
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
