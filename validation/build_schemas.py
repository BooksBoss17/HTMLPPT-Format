"""Build two self-contained Draft 2020-12 schemas using only Python 3.10+."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
ID = "https://github.com/BooksBoss17/HTMLPPT-Format/raw/v1.0.0-draft.4/schemas/"
BOOL = {"type": "boolean"}
POS = {"type": "number", "minimum": 0.01, "maximum": 100000}
HEX = {"type": "string", "pattern": "^#[0-9a-fA-F]{6}$", "maxLength": 7}
DIGEST = {"type": "string", "pattern": "^[a-f0-9]{64}$", "maxLength": 64}
IDENT = {"type": "string", "pattern": "^[A-Za-z0-9_-]{1,80}$", "not": {
    "anyOf": [{"enum": ["constructor", "prototype", "__proto__"]}, {"pattern": "[^A-Za-z0-9_-]"}]}}
TYPES = "text rect ellipse arrow line image formula table chart audio video component ink".split()


def ref(key):
    return {"$ref": "#/$defs/" + key}


def num(lo, hi):
    return {"type": "number", "minimum": lo, "maximum": hi}


def string(n, lo=0):
    return {"type": "string", "minLength": lo, "maxLength": n}


def enum(words):
    return {"enum": words.split()}


def seq(item, lo=0, hi=None, **fields):
    if hi is not None:
        fields["maxItems"] = hi
    return {"type": "array", "items": item, "minItems": lo, **fields}


def record(required, fields, **kw):
    return {"type": "object", "required": required.split(), "properties": fields, **kw}


def mapping(entry, lo, hi):
    return {"type": "object", "propertyNames": ref("id"), "minProperties": lo,
            "maxProperties": hi, "additionalProperties": ref(entry)}


def branch(name, kind, *required):
    return {"if": {"properties": {name: {"const": kind}}, "required": [name]},
            "then": {"required": list(required)}}


def defs():
    scalar = {"anyOf": [BOOL, num(-1e12, 1e12), string(8192)]}
    coord = num(-100000, 100000)
    optional_asset = {"anyOf": [{"const": ""}, ref("digest")]}
    point = record("x y", {"x": num(-1e7, 1e7), "y": num(-1e7, 1e7)})
    points = seq(point, 1)
    mask = record("width matrix points", {"width": POS, "points": points,
                                           "matrix": seq(num(-1e14, 1e14), 6, 6)})
    view = {"type": "array", "minItems": 4, "maxItems": 4,
            "prefixItems": [num(-1e7, 1e7)] * 2 + [num(.01, 1e7)] * 2}
    ink = record("view points masks", {"view": view, "points": points, "masks": seq(mask)})
    lock = record("id asset", {"id": {**string(100), "pattern": "^[a-z0-9-]+@[0-9]+[.][0-9]+[.][0-9]+$"},
                               "asset": ref("digest")}, additionalProperties=False)
    font = {**string(150), "pattern": r"^[^\x00-\x1f;{}]*$"}
    run = record("id kind", {
        "id": ref("id"), "kind": enum("text math break"),
        "text": {"type": "string", "not": {"pattern": r"[\x00-\x08\x0a-\x1f\ud800-\udfff]"}},
        "omml": string(200000, 1), "font": font, "latin": font, "size": POS, "color": HEX,
        "bold": BOOL, "italic": BOOL, "underline": BOOL, "tracking": num(-1000, 1000),
        "shift": num(-10, 10)}, allOf=[branch("kind", "text", "text"), branch("kind", "math", "omml")])
    space = num(-10000, 10000)
    paragraph = record("id runs", {
        "id": ref("id"), "runs": seq(ref("run"), 0, 30000),
        "align": enum("left center right justify"), "line": num(.1, 20),
        "linePt": num(0, 10000), "cell": {"type": "integer", "minimum": 0},
        **dict.fromkeys("before after indent left right".split(), space)})
    grid_sizes = seq(num(.001, 100000), 1, 5000)
    layout = {"vertical": enum("top middle bottom"), "insets": seq(space, 4, 4)}
    cell = {"type": "object", "properties": {**layout, "border": HEX, "fill": HEX}}
    grid = record("rows columns cells", {"rows": grid_sizes, "columns": grid_sizes,
                                         "cells": seq(cell, 1, 5000)})
    rich = record("version paragraphs", {**layout, "version": {"const": 1}, "wrap": BOOL,
                  "grid": grid, "paragraphs": seq(ref("paragraph"), 1, 5000)})
    element = record("type name text x y w h rotation size color fill align bold", {
        "type": {"enum": TYPES}, "name": string(500), "text": string(200000),
        "x": coord, "y": coord, "rotation": coord, "w": POS, "h": POS, "size": POS,
        "color": HEX, "fill": {"anyOf": [HEX, {"const": "transparent"}]},
        "align": enum("left center right"), "bold": BOOL, "font": string(150),
        "asset": optional_asset, "poster": optional_asset, "pptOriginalMedia": optional_asset,
        "ink": ref("ink"), "richText": ref("richText"), "dependencies": seq(ref("lock"), 1, 32, uniqueItems=True)
    }, allOf=[
        branch("type", "ink", "ink"),
        {"if": {"required": ["richText"]}, "then": {"properties": {"type": enum("text formula")}}},
        {"if": {"properties": {"type": {"const": "component"}}}, "then": ref("component"),
         "else": {"not": {"required": ["dependencies"]}}}
    ])
    component = record("html", {
        "html": string(16000000), "playbackMode": enum("auto step interactive hybrid"),
        "localPlayback": enum("pause replay basic full"), "rememberState": BOOL,
        "entryAction": string(80, 1), "actions": seq(string(80, 1), 0, 128, uniqueItems=True),
        "parameters": {"type": "object", "maxProperties": 128, "propertyNames": string(80),
                       "additionalProperties": scalar}})
    step = record("target effect trigger duration delay", {
        "target": ref("id"), "effect": string(150, 1), "trigger": enum("click with after"),
        "duration": num(0, 20), "delay": num(0, 120), "bookmark": num(0, 86400),
        "path": string(32768, 1), "action": string(80, 1)},
        allOf=[branch("effect", "component", "action"), branch("effect", "custom-path", "path")])
    order = seq(ref("id"), 0, 5000, uniqueItems=True)
    slide = record("title notes background transition elements order steps", {
        "title": string(500), "notes": string(200000), "background": HEX, "transition": string(150, 1),
        "transitionDuration": num(0, 20), "webPage": ref("digest"), "reference": optional_asset,
        "backdrop": optional_asset, "steps": seq(ref("step"), 0, 10000),
        "elements": mapping("element", 0, 5000), "order": order})
    board_ink = {"allOf": [ref("element"), {"properties": {"type": {"const": "ink"}},
        "not": {"anyOf": [{"required": [n]} for n in "asset html pptText original poster pptOriginalMedia".split()]}}]}
    board = record("elements order", {"width": num(1, 100000), "height": num(1, 100000),
                   "order": order, "elements": mapping("boardInk", 0, 5000)},
                   additionalProperties=False, dependentRequired={"width": ["height"], "height": ["width"]})
    face = record("family bold italic asset", {"family": {**string(128, 1), "pattern": r"\S"},
                                             "bold": BOOL, "italic": BOOL, "asset": ref("digest")})
    return dict(id=IDENT, digest=DIGEST, lock=lock, ink=ink, component=component, step=step, slide=slide,
                element=element, boardInk=board_ink, board=board, face=face, run=run,
                paragraph=paragraph, richText=rich)


def build(generation):
    # A map has an entry with X iff it is not the case that all entries lack X.
    no_libraries = {"additionalProperties": {"properties": {
        "elements": {"additionalProperties": {"not": {"required": ["dependencies"]}}}}}}
    slides = mapping("slide", 1, 2000)
    slides["allOf"] = [no_libraries if generation == 1 else {"not": no_libraries}]
    deck = record("format title width height theme slides order", {
        "format": {"const": f"classpage/{generation}"}, "title": {**string(160, 1), "pattern": r"\S"},
        "width": num(20, 10000), "height": num(20, 10000),
        "theme": record("accent paper", {"accent": HEX, "paper": HEX}), "slides": slides,
        "order": seq(ref("id"), 1, 2000, uniqueItems=True), "boards": seq(ref("board"), 0, 2000),
        "pptFonts": seq(ref("face"), 0, 24)})
    mime = r"^data:(?:image/(?:png|jpeg|webp|gif)|video/(?:mp4|webm)|audio/(?:mpeg|wav|ogg)|application/octet-stream);base64,"
    assets = {"type": "object", "propertyNames": ref("digest"),
              "additionalProperties": {"type": "string", "pattern": mime}}
    return {"$schema": "https://json-schema.org/draft/2020-12/schema",
            "$id": ID + f"classpage-{generation}.schema.json",
            "title": f"HTMLPPT classpage/{generation} payload (draft.4)",
            "description": "Validate decoded JSON. Check IDs, asset bytes, dependency closure and motion paths with validation/validate.py.",
            **record("deck assets", {"deck": deck, "assets": assets}), "$defs": defs()}


def source(generation):
    return (json.dumps(build(generation), ensure_ascii=False, indent=2) + "\n").encode()


if __name__ == "__main__":
    for gen in (1, 2):
        (ROOT / f"schemas/classpage-{gen}.schema.json").write_bytes(source(gen))
