"""Public checks for both generations. Run from the repository root with unittest."""
import base64
import copy
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest

import build_schemas
import validate as v

ROOT = v.ROOT
HERE = Path(__file__).resolve().parent
EXAMPLES = ROOT / "examples"


def example(name):
    return v.load_file(EXAMPLES / (name + ".htmlppt"))


def slide(pkg):
    deck = pkg["deck"]
    return deck["slides"][deck["order"][0]]


def model():
    return example("three-dimensional")


class FormatTests(unittest.TestCase):
    def test_schemas(self):
        for generation in (1, 2):
            path = ROOT / f"schemas/classpage-{generation}.schema.json"
            self.assertEqual(path.read_bytes(), build_schemas.source(generation))
            v.schema(f"classpage/{generation}").check_schema(json.loads(path.read_bytes()))
            wrong = 3 - generation
            package = example("minimal" if wrong == 1 else "three-dimensional")
            self.assertFalse(v.schema(f"classpage/{generation}").is_valid(package))

    def test_examples(self):
        self.assertEqual(example("minimal"), v.load_file(EXAMPLES / "minimal-deck.json"))
        files = sorted(EXAMPLES.glob("*.htmlppt"))
        self.assertEqual(len(files), 5)
        for path in files:
            info = v.validate(v.load_file(path))
            self.assertEqual(info["libraryReferences"], int(path.stem == "three-dimensional"))

    def test_examples_rebuild(self):
        spec = importlib.util.spec_from_file_location("builder", EXAMPLES / "generate.py")
        builder = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(builder)
        rebuilt = dict(builder.generate())
        self.assertEqual(set(rebuilt), {p.stem for p in EXAMPLES.glob("*.htmlppt")})
        for name, data in rebuilt.items():
            self.assertEqual(data, (EXAMPLES / (name + ".htmlppt")).read_bytes(), name)

    def test_positive_and_negative_vectors(self):
        for folder in ("valid", "invalid"):
            paths = sorted((HERE / folder).glob("*.json"))
            self.assertTrue(paths)
            for path in paths:
                with self.subTest(name=path.stem):
                    data = v.load_file(path)
                    if folder == "invalid":
                        with self.assertRaises(v.Invalid):
                            v.validate(data)
                    else:
                        v.validate(data)

    def test_no_external_payload_or_duplicate_id(self):
        raw = (EXAMPLES / "minimal-deck.json").read_text(encoding="utf-8")
        tag = '<script type="application/json" id="classpage-data">'
        body = tag + raw + "</script>"
        for s in ("", tag + raw, body * 2, body.replace("<script ", '<script src="x" '),
                  body.replace("application/json", "text/javascript"),
                  body.replace("id=", 'id="decoy" id='), '<div id="classpage-data"></div>' + body):
            with self.assertRaises(v.Invalid):
                parser = v.Payload()
                parser.feed(s)
                parser.payload()
        parser = v.Payload()
        parser.feed("<script>throw Error('unrelated')</script>" + body)
        self.assertEqual(parser.payload(), example("minimal"))

    def test_json(self):
        for raw in ('{"v":0,"v":1}', '{"v":NaN}', '{"v":1e999}', '[]', '{}{}'):
            with self.assertRaises(v.Invalid):
                v.parse_json(raw)

    def test_map_order_and_limits(self):
        for key, value in (("width", 19.99), ("height", 10001), ("title", "  "),
                           ("order", ["no_such_page"]), ("format", "classpage/3")):
            data = example("minimal")
            data["deck"][key] = value
            with self.assertRaises(v.Invalid):
                v.validate(data)
        data = example("minimal")
        data["deck"].update(width=20, height=10000)
        v.validate(data)
        page = slide(data)
        page["elements"]["__proto__"] = page["elements"].pop("title")
        page["order"] = ["__proto__"]
        with self.assertRaises(v.Invalid):
            v.validate(data)

    def test_catalogues(self):
        catalog = v.catalogue("motion")
        for field, total in (("effects", 222), ("transitions", 194)):
            self.assertEqual(len(catalog[field]), total)
            self.assertEqual(len(set(catalog[field])), total)
        libs = v.catalogue("resources")["libraries"]
        self.assertEqual(len(libs), 6)
        for spec in libs.values():
            self.assertTrue(set(spec["needs"]) <= libs.keys())
        lock = libs["three@0.160.0"]
        data = model()["assets"][lock["asset"]].split(",", 1)[1]
        raw = base64.b64decode(data, validate=True)
        self.assertEqual(hashlib.sha256(raw).hexdigest(), lock["asset"])
        decoded = gzip.decompress(raw)
        self.assertEqual(len(decoded), lock["decodedBytes"])
        self.assertIn(b"The MIT License", decoded[:1500])

    def test_locks_and_prerequisites(self):
        libs = v.catalogue("resources")["libraries"]
        refs = [{"id": k, "asset": libs[k]["asset"]} for k in
                ("three@0.160.0", "orbit-controls@0.160.0")]
        sizes = {item["asset"]: (v.BINARY, item["bytes"]) for item in libs.values()}
        v.check_locks(refs, sizes)
        for broken in (refs[::-1], refs * 2, refs[1:], [dict(refs[0], asset="0" * 64)]):
            with self.assertRaises(v.Invalid):
                v.check_locks(broken, sizes)

    def test_one_lock_shared_by_two_components(self):
        data = model()
        page = slide(data)
        page["elements"]["second"] = copy.deepcopy(page["elements"]["example"])
        page["order"].append("second")
        result = v.validate(data)
        self.assertEqual((result["libraryReferences"], result["assets"]), (2, 1))
        for obj in ("second", "example"):
            del page["elements"][obj]["dependencies"]
        with self.assertRaises(v.Invalid):
            v.validate(data)
        data["deck"]["format"] = "classpage/1"
        data["assets"].clear()
        v.validate(data)

    def test_asset_tampering_and_missing_bytes(self):
        digest, url = next(iter(model()["assets"].items()))
        for assets in ({}, {digest: url.replace(v.BINARY, "image/png")}, {digest: url + "*"},
                       {digest: "data:application/octet-stream;base64,YQ=="}):
            with self.assertRaises(v.Invalid):
                v.validate(dict(model(), assets=assets))

    def test_chart_and_formula(self):
        chart = slide(example("chart"))["elements"]["example"]
        self.assertEqual(chart["pptChart"]["series"], ["A", "B"])
        self.assertEqual(chart["text"].splitlines()[:2], ["Q1\t16\t0", "Q2\t20\t"])
        data = example("mathematics")
        part = slide(data)["elements"]["example"]["richText"]["paragraphs"][0]["runs"][0]
        source = part["omml"]
        for xml in (source.replace("m:den", "m:num"), "<!DOCTYPE a>" + source, "<fake/>"):
            part["omml"] = xml
            with self.assertRaises(v.Invalid):
                v.validate(data)

    def test_optional_data_and_effects(self):
        data = example("minimal")
        page = slide(data)
        page["x-extra"] = {"keep": [1, 2]}
        before = copy.deepcopy(data)
        v.validate(data)
        self.assertEqual(data, before)
        page["transition"] = "unknown"
        with self.assertRaisesRegex(v.Invalid, "transition"):
            v.validate(data)
        v.check_path("m 0 0 l -1e-2 .4 C 0 0 1 1 1 0 z E")
        for path in ("M 0 0 E L 1 1", "L 1 1", "M 0 10001", "M 0 0 @"):
            with self.assertRaises(v.Invalid):
                v.check_path(path)

    def test_cli_returns_one_result_per_input(self):
        process = subprocess.run([sys.executable, str(HERE / "validate.py"), "--json",
                                  str(HERE / "invalid/digest.json"), str(EXAMPLES / "minimal.htmlppt")],
                                 capture_output=True, check=False)
        self.assertEqual(process.returncode, 1)
        checks = [json.loads(line) for line in process.stdout.splitlines()]
        self.assertEqual([x["valid"] for x in checks], [False, True])
        self.assertIn("digest mismatch", checks[0]["error"])


if __name__ == "__main__":
    unittest.main()
