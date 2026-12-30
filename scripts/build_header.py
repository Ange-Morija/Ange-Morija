"""Draws the profile header from the LiDAR scans of the Profile_sanner project.

    git clone https://github.com/Ange-Morija/Profile_sanner
    npm pack @fontsource/barlow   # then extract it
    python scripts/build_header.py Profile_sanner/output <barlow>/files assets

Every dot is a point of the published clouds: nothing is drawn by hand.
Requires numpy, fonttools and brotli.
"""
import sys
from pathlib import Path

import numpy as np
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERO = 21          # truck shown in the header
GANTRY = 6.0       # lowest return below the scanners, in metres: the road
THEMES = {
    # ink, secondary ink, height ramp from road to roof
    "light": ("#12302F", "#4F6664", ["#7A3413", "#A65A24", "#B8801A", "#1E8079", "#006D71"]),
    "dark": ("#EAF2F0", "#9DB2AF", ["#B96A3B", "#D08A4A", "#DAAB3A", "#5DB7A9", "#7FD6CB"]),
}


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


def dots(px, py):
    return "".join(f"M{a:.1f} {b:.1f}h0" for a, b in zip(px, py))


def hero(folder, bold, medium, theme, mobile):
    ink, soft, ramp = THEMES[theme]
    x, h, z = load(folder, HERO)
    length, width, height = np.ptp(z), np.ptp(x), np.ptp(h)
    x = x - x.min()
    if mobile:
        W, H, s, ox, oy, r = 640, 480, 43, 6, 394, 3.4
    else:
        W, H, s, ox, oy, r = 1280, 600, 84, 8, 522, 4.8
    kx, ky = 0.36, 0.30                  # oblique projection of the width
    X = ox + s * (z + kx * x)
    Y = oy - s * (h + ky * x)

    band = np.clip((h / height * len(ramp)).astype(int), 0, len(ramp) - 1)
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" '
        f'aria-label="Ange-Morija Kouamenan. Point cloud of a truck, {length:.1f} m long.">',
        "<style>g.s{animation:a .25s backwards}@keyframes a{from{opacity:0}}"
        "@media(prefers-reduced-motion:reduce){g.s{animation:none}}</style>",
    ]
    names = ["Ange-Morija", "Kouamenan"] if mobile else ["Ange-Morija Kouamenan"]
    size, y = (92, 84) if mobile else (115, 102)
    for n in names:
        out.append(f'<path fill="{ink}" d="{text(bold, n, ox - 4, y, size)[0]}"/>')
        y += size * 0.92
    out.append(f'<g fill="none" stroke-width="{r}" stroke-linecap="round">')
    slices = np.unique(z)
    for i, zi in enumerate(slices):      # one group per laser sweep, in scan order
        out.append(f'<g class="s" style="animation-delay:{i * 0.045:.2f}s">')
        for b in range(len(ramp)):
            m = (z == zi) & (band == b)
            if m.any():
                out.append(f'<path stroke="{ramp[b]}" d="{dots(X[m], Y[m])}"/>')
        out.append("</g>")
    out.append("</g>")

    # Dimension line, as on a survey drawing
    x0, x1, yd, t = ox, ox + s * length, oy + (34 if mobile else 40), 8
    fs = 30 if mobile else 32
    label, lw = text(medium, f"{length:.1f} m", (x0 + x1) / 2, yd + fs * 0.34, fs, "middle")
    c = (x0 + x1) / 2
    out.append(
        f'<path fill="none" stroke="{soft}" stroke-width="2" d="M{x0} {yd - t}v{2 * t}M{x1:.1f} {yd - t}v{2 * t}'
        f'M{x0} {yd}H{c - lw / 2 - 14:.1f}M{c + lw / 2 + 14:.1f} {yd}H{x1:.1f}"/><path fill="{soft}" d="{label}"/></svg>'
    )
    return "".join(out), (length, width, height)


if __name__ == "__main__":
    clouds, fonts, dest = map(Path, sys.argv[1:4])
    bold = TTFont(fonts / "barlow-latin-700-normal.woff2")
    medium = TTFont(fonts / "barlow-latin-500-normal.woff2")
    dest.mkdir(exist_ok=True)
    for theme in THEMES:
        for mobile in (False, True):
            svg, dims = hero(clouds, bold, medium, theme, mobile)
            (dest / f"hero-{theme}{'-mobile' if mobile else ''}.svg").write_text(svg)
    print("Vehicle %d: %.2f m long, %.2f m wide, %.2f m high" % (HERO, *dims))
