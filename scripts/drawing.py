"""Shared helpers: reading the scans, drawing text as outlines."""
import numpy as np
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

GANTRY = 6.0       # lowest return below the scanners, in metres: the road


def load(folder, i):
    x, depth, z = np.loadtxt(folder / f"Cloud_{i:02d}.txt").T
    return x, GANTRY - depth, z          # across, height, along


def text(font, s, x, y, size, anchor="start"):
    """Text as outlines: GitHub blocks web fonts inside images."""
    glyphs, cmap, k = font.getGlyphSet(), font.getBestCmap(), size / font["head"].unitsPerEm
    names = [cmap[ord(c)] for c in s]
    width = sum(glyphs[n].width for n in names) * k
    x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for n in names:
        glyphs[n].draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += glyphs[n].width * k
    return pen.getCommands(), width

