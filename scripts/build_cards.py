"""Draws the project cards, the stack and the buttons of the profile.

    python scripts/build_cards.py Profile_sanner/output <barlow>/files <simple-icons>/icons assets

The LiDAR and point cloud cards use real scans from Profile_sanner.
Icons: Simple Icons (CC0). Typeface: Barlow (OFL).
"""
import re
import sys
from pathlib import Path

import numpy as np
from fontTools.ttLib import TTFont

from build_header import THEMES, load, text

CARD = {"light": ("#F3F7F6", "#C9D8D5"), "dark": ("#111C1F", "#2B3F42")}
STACK = [
    ("python", "Python"), ("javascript", "JavaScript"), ("typescript", "TypeScript"), ("react", "React"),
    ("nodedotjs", "Node.js"), ("postgresql", "PostgreSQL"), ("docker", "Docker"), ("qgis", "QGIS"),
    ("arcgis", "ArcGIS"), ("autodeskrevit", "Revit"), ("autocad", "AutoCAD"), ("espressif", "ESP32"),
    ("raspberrypi", "Raspberry Pi"), ("mqtt", "MQTT"), ("influxdb", "InfluxDB"), ("grafana", "Grafana"),
]


def points(px, py, color, r=2.6):
    p = np.unique(np.round(np.c_[px, py], 1), axis=0)
    d = "".join(f"M{a:.1f} {b:.1f}h0" for a, b in p)
    return f'<path fill="none" stroke="{color}" stroke-width="{r}" stroke-linecap="round" d="{d}"/>'


def banded(px, py, h, ramp, r=2.6):
    band = np.clip((h / 3.9 * len(ramp)).astype(int), 0, len(ramp) - 1)
    return "".join(points(px[band == b], py[band == b], c, r) for b, c in enumerate(ramp) if (band == b).any())


def art_lidar(clouds, F, theme):
    out = []
    for n, i in enumerate([19, 1, 22, 15]):
        _, h, z = load(clouds, i)
        out.append(banded(40 + (n % 2) * 380 + z * 23, 128 + (n // 2) * 122 - h * 23, h, THEMES[theme][2], 2.6))
    return "".join(out)


def art_section(clouds, F, theme):
    """Every sweep of the hero truck's trailer seen from behind: a cross-section."""
    ink, soft, ramp = THEMES[theme]
    x, h, z = load(clouds, 21)
    m = (z > 2) & (z < 8.5)
    s, ox, oy = 57, 42, 242
    X = ox + (x - x[m].min()) * s
    w = np.ptp(x[m])
    label, lw = text(F["medium"], f"{w:.2f} m", ox + w * s / 2, 272, 24, "middle")
    c = ox + w * s / 2
    return banded(X[m], oy - h[m] * s, h[m], ramp, 3) + (
        f'<path stroke="{soft}" stroke-width="2" fill="none" d="M{ox} 256v16M{ox + w * s:.1f} 256v16'
        f'M{ox} 264H{c - lw / 2 - 10:.1f}M{c + lw / 2 + 10:.1f} 264H{ox + w * s:.1f}"/><path fill="{soft}" d="{label}"/>')


def art_tree(clouds, F, theme):
    ink, soft, ramp = THEMES[theme]
    out = []
    for n, name in enumerate(["IfcProject", "IfcSite", "IfcBuilding", "IfcBuildingStorey", "IfcWall"]):
        x, y = 44 + n * 62, 62 + n * 48
        out.append(f'<path fill="{ramp[4 - n]}" d="{text(F["medium"], name, x, y, 32)[0]}"/>')
        if n:
            out.append(f'<path fill="none" stroke="{soft}" stroke-width="2" d="M{x - 48} {y - 38}V{y - 11}H{x - 10}"/>')
    return "".join(out)


def art_floors(clouds, F, theme):
    ramp = THEMES[theme][2]
    out = []
    for n in range(5):
        y = 254 - n * 42
        out.append(f'<path fill="{ramp[n]}" fill-opacity=".22" stroke="{ramp[n]}" stroke-width="2.5" '
                   f'stroke-linejoin="round" d="M42 {y}H402L502 {y - 50}H142Z"/>')
    return "".join(out)


CARDS = {
    "bimpy": ("bimpy", "Python command line for IFC models", "Outil Python pour maquettes IFC", art_tree),
    "lidar": ("LiDAR vehicle profiles", "Measures trucks from laser scans", "Mesure des camions au laser", art_lidar),
    "viewer": ("BIM viewer", "Building models in the browser", "Des maquettes dans le navigateur", art_floors),
    "toolkit": ("Point Cloud Toolkit", "Web tool for scans, in development", "Outil web pour scans, en développement", art_section),
}


def card(name, clouds, F, theme, lang):
    title, en, fr, art = CARDS[name]
    ink, soft, _ = THEMES[theme]
    bg, line = CARD[theme]
    sub = fr if lang == "fr" else en
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 420">'
            f'<rect x="1.5" y="1.5" width="797" height="417" rx="16" fill="{bg}" stroke="{line}" stroke-width="3"/>'
            f'{art(clouds, F, theme)}<path fill="{ink}" d="{text(F["bold"], title, 40, 342, 46)[0]}"/>'
            f'<path fill="{soft}" d="{text(F["medium"], sub, 40, 388, 32)[0]}"/></svg>')


def stack(icons, F, theme, mobile):
    ink, soft, ramp = THEMES[theme]
    cols, W, rh, s, fs = (4, 640, 128, 50, 23) if mobile else (8, 1280, 142, 54, 24)
    cw = W / cols
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {rh * -(-len(STACK) // cols)}">']
    for n, (slug, label) in enumerate(STACK):
        cx, y = (n % cols + 0.5) * cw, (n // cols) * rh + 14
        d = re.search(r' d="([^"]+)"', (icons / f"{slug}.svg").read_text())[1]
        out.append(f'<path fill="{ink}" transform="translate({cx - s / 2} {y}) scale({s / 24})" d="{d}"/>'
                   f'<path fill="{soft}" d="{text(F["medium"], label, cx, y + s + 32, fs, "middle")[0]}"/>')
    return "".join(out) + "</svg>"


def button(label, F):
    _, w = text(F["bold"], label, 0, 0, 17)
    W = round(w + 36)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="38" viewBox="0 0 {W} 38">'
            f'<rect width="{W}" height="38" rx="8" fill="#006D71"/>'
            f'<path fill="#fff" d="{text(F["bold"], label, W / 2, 25, 17, "middle")[0]}"/></svg>')


if __name__ == "__main__":
    clouds, fonts, icons, dest = map(Path, sys.argv[1:5])
    F = {k: TTFont(fonts / f"barlow-latin-{w}-normal.woff2") for k, w in (("bold", 700), ("medium", 500))}
    for theme in THEMES:
        for name in CARDS:
            for lang in ("en", "fr"):
                (dest / f"card-{name}-{lang}-{theme}.svg").write_text(card(name, clouds, F, theme, lang))
        for mobile in (False, True):
            (dest / f"stack-{theme}{'-mobile' if mobile else ''}.svg").write_text(stack(icons, F, theme, mobile))
    for slug, label in {"linkedin": "LinkedIn", "repos-en": "All repositories", "repos-fr": "Tous mes dépôts",
                        "francais": "Lire en français", "english": "Read in English"}.items():
        (dest / f"button-{slug}.svg").write_text(button(label, F))
