#!/usr/bin/env python3
"""Build CSSM Mono from the original Noto Mono."""

import hashlib
import urllib.request
from pathlib import Path

import pathops
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "build"
DIST = ROOT / "dist"

FAMILY = "CSSM Mono"
VERSION = "1.00"
COPYRIGHT = (
    "Copyright 2007 Google Inc. All Rights Reserved. "
    "Copyright 2027 The CSSM Mono Project Authors"
)

# Noto Mono 1.00, pinned to tag v2017-10-24-phase3-second-cleanup
SOURCE_URL = (
    "https://raw.githubusercontent.com/notofonts/noto-fonts/"
    "8ef14e6c606a7a0ef3943b9ca01fd49445620d79/hinted/NotoMono-Regular.ttf"
)
SOURCE_SHA256 = "41fd7ccc82375e2a1e47f0cc2c941c14d7c99ba2f57cf69c9f738d07fb257686"


def fetch_source():
    """Return the path to the verified source font, downloading it if needed."""
    path = CACHE / "NotoMono-Regular.ttf"
    if path.exists():
        data = path.read_bytes()
    else:
        with urllib.request.urlopen(SOURCE_URL, timeout=60) as response:
            data = response.read()
    digest = hashlib.sha256(data).hexdigest()
    if digest != SOURCE_SHA256:
        raise SystemExit(f"Checksum mismatch for {path.name}: {digest}")
    CACHE.mkdir(exist_ok=True)
    path.write_bytes(data)
    return path


# Rectangles (x0, y0, x1, y1) removed from "S" to make each half of the ligature
CUTS = {
    "uniE000": (0xE000, (340, 1110, 2048, 2048)),  # first S: top terminal
    "uniE001": (0xE001, (0, -512, 905, 381)),  # second S: bottom terminal
}

# Outward offset of every contour in the synthetic Bold, in font units
BOLD_OFFSET = 24

FEATURES = """
languagesystem DFLT dflt;
languagesystem latn dflt;

lookup FIRST_S { sub S by uniE000; } FIRST_S;
lookup SECOND_S { sub S by uniE001; } SECOND_S;

feature calt {
    sub S' lookup FIRST_S S;
    sub uniE000 S' lookup SECOND_S;
} calt;

feature ss01 { lookup FIRST_S; } ss01;
feature ss02 { lookup SECOND_S; } ss02;
"""


def glyph_path(font, name):
    """Return the outline of a glyph, with components resolved."""
    path = pathops.Path()
    glyphs = font.getGlyphSet()
    glyphs[name].draw(path.getPen(glyphSet=glyphs))
    return path


def set_glyph(font, name, path, advance):
    """Store a path as a TrueType glyph."""
    pen = TTGlyphPen(None)
    path.draw(pen)
    glyph = pen.glyph()
    glyph.recalcBounds(font["glyf"])
    font["glyf"][name] = glyph
    font["hmtx"][name] = (advance, getattr(glyph, "xMin", 0))


def rectangle(x0, y0, x1, y1):
    path = pathops.Path()
    path.moveTo(x0, y0)
    path.lineTo(x0, y1)
    path.lineTo(x1, y1)
    path.lineTo(x1, y0)
    path.close()
    return path


def add_ligature(font):
    """Add the two cut "S" glyphs and the features that substitute them."""
    source = glyph_path(font, "S")
    advance = font["hmtx"]["S"][0]
    for name, (codepoint, box) in CUTS.items():
        cut = pathops.op(
            source, rectangle(*box), pathops.PathOp.DIFFERENCE, clockwise=True
        )
        font.setGlyphOrder(font.getGlyphOrder() + [name])
        set_glyph(font, name, cut, advance)
        for table in font["cmap"].tables:
            if table.isUnicode():
                table.cmap[codepoint] = name
    addOpenTypeFeaturesFromString(font, FEATURES)


def thicken(path):
    """Offset a path outwards by BOLD_OFFSET."""
    stroke = pathops.Path(path)
    stroke.stroke(
        2 * BOLD_OFFSET, pathops.LineCap.BUTT_CAP, pathops.LineJoin.MITER_JOIN, 4
    )
    stroke.convertConicsToQuads()
    return pathops.op(path, stroke, pathops.PathOp.UNION, clockwise=True)


def embolden(font):
    """Turn the Regular outlines into a synthetic Bold."""
    names = font.getGlyphOrder()
    # Read every outline first, so composites don't pick up thickened parts
    paths = {name: glyph_path(font, name) for name in names}
    for name in names:
        if list(paths[name].segments):
            set_glyph(font, name, thicken(paths[name]), font["hmtx"][name][0])
    font["OS/2"].usWeightClass = 700
    font["OS/2"].fsSelection = (font["OS/2"].fsSelection & ~0x40) | 0x20
    font["head"].macStyle |= 0x01


def remove_hinting(font):
    """Drop hinting, which no longer matches the modified outlines."""
    for tag in ("fpgm", "prep", "cvt "):
        if tag in font:
            del font[tag]
    for name in font.getGlyphOrder():
        font["glyf"][name].removeHinting()


def rename(font, style):
    """Replace the name table entries that identify the original font."""
    names = font["name"]
    names.removeNames(nameID=7)  # Noto trademark notice
    postscript = f"{FAMILY.replace(' ', '')}-{style}"
    values = {
        0: COPYRIGHT,
        1: FAMILY,
        2: style,
        3: f"{FAMILY} {style} {VERSION}",
        4: f"{FAMILY} {style}",
        5: f"Version {VERSION}",
        6: postscript,
        16: FAMILY,
        17: style,
    }
    for name_id, value in values.items():
        names.removeNames(nameID=name_id)
        names.setName(value, name_id, 3, 1, 0x409)


def build(source, style):
    font = TTFont(source, recalcTimestamp=False)
    add_ligature(font)
    remove_hinting(font)
    if style == "Bold":
        embolden(font)
    rename(font, style)
    DIST.mkdir(exist_ok=True)
    output = DIST / f"CSSMMono-{style}.ttf"
    font.save(output)
    print(f"Built {output.relative_to(ROOT)}")


def main():
    source = fetch_source()
    for style in ("Regular", "Bold"):
        build(source, style)


if __name__ == "__main__":
    main()
