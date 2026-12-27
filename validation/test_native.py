"""Conformance tests independent of the desktop app or its asset cache."""
import base64
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import warnings
import zipfile

import validate as v


EX = v.ROOT / "examples"
NATIVE = EX / "native"


def encode(model):
    return json.dumps(model, separators=(",", ":"), ensure_ascii=False).encode()


def build(items, method=zipfile.ZIP_STORED, descriptor=False):
    class Pipe(io.BytesIO):
        def seek(self, *args):
            raise io.UnsupportedOperation()
    data = Pipe() if descriptor else io.BytesIO()
    with warnings.catch_warnings(), zipfile.ZipFile(data, "w", method) as archive:
        warnings.simplefilter("ignore", UserWarning)
        for name, raw in items:
            archive.writestr(name, raw)
    return data.getvalue()


class NativeTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "字 样.HTMLPPT"
        with zipfile.ZipFile(NATIVE / "three-dimensional.htmlppt") as z:
            self.rows = {n: z.read(n) for n in z.namelist()}
        self.meta = json.loads(self.rows["manifest.json"])
        self.asset = next(iter(self.meta["assets"]))

    def invalid(self, raw):
        self.path.write_bytes(raw)
        with self.assertRaises(ValueError):
            v.inspect_file(self.path)

    def test_manifest_schema_and_projection(self):
        schema = v.parse_json((v.ROOT / "schemas/keye-htmlppt-1.schema.json").read_text("utf-8"))
        v.Draft202012Validator.check_schema(schema)
        validator = v.Draft202012Validator(schema)
        self.assertEqual(set(schema["properties"]["assets"]["additionalProperties"]["enum"]), v.MIMES)
        for file in NATIVE.glob("*.htmlppt"):
            with zipfile.ZipFile(file) as archive:
                meta = json.loads(archive.read("manifest.json"))
                validator.validate(meta)
                if file.name == "minimal.htmlppt":
                    self.assertEqual(meta, json.loads((EX / "native-manifest.json").read_bytes()))
        for invalid in ({"format": "other"}, {"copyId": "x"}, {"extra": 1}):
            self.assertFalse(validator.is_valid({**self.meta, **invalid}))

    def test_examples_match_across_profiles(self):
        sys.path.insert(0, str(EX))
        self.addCleanup(sys.path.pop, 0)
        import generate
        for legacy in sorted(EX.glob("*.htmlppt")):
            browser = legacy.with_suffix(".html")
            native = NATIVE / legacy.name
            self.assertEqual(legacy.read_bytes(), browser.read_bytes())
            self.assertEqual(native.read_bytes(), generate.native_example(browser.read_bytes()))
            for path, tag in [(native, v.NATIVE), (browser, "offline-html"), (legacy, "legacy-htmlppt")]:
                self.assertEqual(v.inspect_file(path)["container"], tag)
                self.assertEqual(v.load_file(path), v.load_file(legacy))
        self.assertEqual(v.inspect_file(EX / "minimal-deck.json")["container"], "payload-json")

    def test_stream_descriptors_and_compression(self):
        for method in (0, 8):
            for flag in (False, True):
                with self.subTest(method=method, descriptor=flag):
                    raw = build(self.rows.items(), method, flag)
                    self.path.write_bytes(raw)
                    self.assertEqual(v.inspect_file(self.path)["libraryReferences"], 1)
                    self.assertEqual(v.load_file(self.path), v.load_file(EX / "three-dimensional.htmlppt"))
                    if flag:
                        self.invalid(raw.replace(b"PK\x07\x08", b"AAAA", 1))

    def test_exact_media_and_full_blocks(self):
        for n in (1, v.BLOCK, 2*v.BLOCK, 2*v.BLOCK+1):
            blob = b"X"*n
            key = hashlib.sha256(blob).hexdigest()
            payload = v.load_file(EX / "minimal.htmlppt")
            model = payload["deck"]
            model["slides"][model["order"][0]]["reference"] = key
            raw = encode(model)
            meta = {"format": v.NATIVE, "assets": {key: "image/png"}, "copyId": "a"*32,
                    "deckSha256": hashlib.sha256(raw).hexdigest()}
            self.path.write_bytes(build([("deck.json", raw), ("assets/"+key, blob),
                                         ("manifest.json", encode(meta))], 8, True))
            with patch("base64.b64encode", side_effect=AssertionError("unexpected conversion")):
                self.assertEqual(v.inspect_file(self.path)["assets"], 1)
            self.assertEqual(base64.b64decode(v.load_file(self.path)["assets"][key].split(",")[1]), blob)

    def test_corrupt_directory_members_and_crc(self):
        rows = list(self.rows.items())
        raw = build(rows)
        for bad in [raw[:-2], raw+b"X", raw[:20], b"PK\x03\x04"+raw, build(rows+[rows[-1]]),
                    build(rows[1:]), build(rows[:-1]), build(rows, zipfile.ZIP_BZIP2),
                    raw.replace(rows[-1][1], b"\0"*len(rows[-1][1]), 1)]:
            self.invalid(bad)
        for extra in ("../a", "a", "/extra", "assets/Key", "assets/", "assets/"+"0"*64):
            self.invalid(build(rows+[(extra, b"x")]))
        for index in (6, 8, 14, 18, 22, 28, 30):
            damaged = bytearray(raw)
            damaged[index] ^= 1
            self.invalid(damaged)

    def test_digest_and_manifest_semantics(self):
        for extra in [{"format": "other"}, {"assets": []}, {"copyId": None}, {"copyId": "old"},
                      {"deckSha256": "0"*64}, {"optional": 1}, {"assets": {}},
                      {"assets": {self.asset: "image/jpeg"}}, {"assets": {self.asset: "text/html"}}]:
            self.invalid(build({**self.rows, "manifest.json": encode({**self.meta, **extra})}.items()))
        for raw in (b'{"assets":{},'+self.rows["manifest.json"][1:], b"null", b"bad", b"\xff", b'{"n":NaN}'):
            self.invalid(build({**self.rows, "manifest.json": raw}.items()))
        self.invalid(build({**self.rows, "assets/"+self.asset: b"x"}.items()))
        self.invalid(build({**self.rows, "deck.json": b"{}"}.items()))

    def test_missing_even_if_removed_from_manifest_and_orphans(self):
        only_deck = {"deck.json": self.rows["deck.json"],
                     "manifest.json": encode({**self.meta, "assets": {}})}
        self.invalid(build(only_deck.items()))
        deck = encode(v.load_file(EX / "minimal.htmlppt")["deck"])
        self.invalid(build({**self.rows, "deck.json": deck, "manifest.json":
                            encode({**self.meta, "deckSha256": hashlib.sha256(deck).hexdigest()})}.items()))
        for raw in (b'{"format":"classpage/1","format":"classpage/1"}', b'{"width":1e999}', b'{}'):
            self.invalid(build({**self.rows, "deck.json": raw, "manifest.json":
                                encode({**self.meta, "deckSha256": hashlib.sha256(raw).hexdigest()})}.items()))

    def test_negative_limits_and_extensions(self):
        raw = build(self.rows.items())
        for limit in ("MAX_COUNT", "MAX_ASSET", "MAX_TOTAL"):
            with patch.object(v, limit, 0):
                self.invalid(raw)
        self.invalid((EX / "minimal-deck.json").read_bytes())
        self.invalid(b"<html>plain webpage</html>")
        self.path = self.path.with_suffix(".html")
        self.invalid(raw)

    def test_cli_continues_after_rejection(self):
        self.path.write_bytes(b"PK\x03\x04")
        check = subprocess.run([sys.executable, "-B", str(v.ROOT / "validation/validate.py"),
                                "--json", str(self.path), str(NATIVE / "chart.htmlppt"),
                                str(EX / "minimal.html"), str(EX / "minimal.htmlppt")], capture_output=True)
        self.assertEqual(check.returncode, 1)
        rows = [json.loads(item) for item in check.stdout.splitlines()]
        self.assertEqual([row.get("container") for row in rows],
                         [None, v.NATIVE, "offline-html", "legacy-htmlppt"])
        self.assertEqual(check.stderr, b"")


if __name__ == "__main__":
    unittest.main()
