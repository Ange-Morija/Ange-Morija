"""Draws the animated dark panels of the profile, in English and French.

    python scripts/build_panels.py Profile_sanner/output <barlow>/files <jetbrains-mono>/files <lucide>/icons assets

The truck in the header is a real scan (vehicle 21 of Profile_sanner).
Icons: Lucide (ISC). Typefaces: Barlow and JetBrains Mono (OFL), drawn as outlines.
"""
import re
import sys
from pathlib import Path

import numpy as np
from fontTools.ttLib import TTFont

from drawing import load, text

W = 1200
INK, SOFT, TEAL, AMBER, CORAL = "#F1FFFC", "#9CC4BD", "#2EE6C8", "#FFC04D", "#FF8A5C"
RAMP = [CORAL, "#FFA552", AMBER, "#7FE3B0", TEAL]
F, ICONS = {}, None

STYLE = """
@keyframes flow{to{stroke-dashoffset:-48}}
@keyframes left{to{transform:translateX(var(--w))}}
@keyframes hit{0%{opacity:1}45%,100%{opacity:.38}}
@keyframes beam{0%{transform:translateX(0);opacity:1}72%{transform:translateX(var(--d));opacity:1}76%,100%{transform:translateX(var(--d));opacity:0}}
@keyframes turn3{0%,31%{opacity:1}34%,97%{opacity:0}100%{opacity:1}}
@keyframes type{0%{transform:scaleX(0)}16%,100%{transform:scaleX(1)}}
@keyframes glow{0%,31%{opacity:1}34%,97%{opacity:0}100%{opacity:1}}
@keyframes wave{to{transform:translateX(-600px)}}
@keyframes rise{0%{transform:translateY(0)}50%{transform:translateY(-250px)}100%{transform:translateY(0)}}
.flow{stroke-dasharray:4 12;animation:flow 1.6s linear infinite}
@media(prefers-reduced-motion:reduce){*{animation:none!important}.later{opacity:0}}
"""


def t(s, x, y, size, fill=INK, font="bold", anchor="start"):
    return f'<path fill="{fill}" d="{text(F[font], s, x, y, size, anchor)[0]}"/>'


def width(s, size, font="bold"):
    return text(F[font], s, 0, 0, size)[1]


def icon(name, x, y, size, color):
    body = re.search(r"<svg[^>]*>(.*)</svg>", (ICONS / f"{name}.svg").read_text(), re.S)[1]
    body = re.sub(r"\s+", " ", body)
    return (f'<g transform="translate({x} {y}) scale({size / 24})" fill="none" stroke="{color}" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{body}</g>')


def frame(h, body, label, defs=""):
    c, m = 34, 14
    corners = "".join(
        f'M{x} {y + sy * c}V{y}H{x + sx * c}' for x, y, sx, sy in
        ((m, m, 1, 1), (W - m, m, -1, 1), (m, h - m, 1, -1), (W - m, h - m, -1, -1)))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" role="img" aria-label="{label}">'
            f'<style>{STYLE}</style><defs>'
            '<radialGradient id="g" cx=".78" cy=".35" r=".8"><stop stop-color="#0B4A44"/><stop offset=".55" stop-color="#062522"/>'
            '<stop offset="1" stop-color="#03110F"/></radialGradient>'
            '<pattern id="d" width="30" height="30" patternUnits="userSpaceOnUse"><circle cx="15" cy="15" r="1.1" fill="#2EE6C8" opacity=".22"/></pattern>'
            f'<clipPath id="f"><rect width="{W}" height="{h}" rx="20"/></clipPath>{defs}</defs>'
            f'<g clip-path="url(#f)"><rect width="{W}" height="{h}" fill="url(#g)"/><rect width="{W}" height="{h}" fill="url(#d)"/>{body}</g>'
            f'<path d="{corners}" fill="none" stroke="{TEAL}" stroke-width="4"/></svg>')


def chips(labels, y, seconds, reverse):
    x, out = 0, []
    for n, s in enumerate(labels):
        w = width(s, 25, "medium") + 54
        c = RAMP[(n * 2) % 5]
        out.append(f'<rect x="{x}" y="{y}" width="{w:.0f}" height="46" rx="23" fill="#0A3530" stroke="{c}" stroke-opacity=".55" stroke-width="2"/>'
                   f'<circle cx="{x + 21}" cy="{y + 23}" r="5" fill="{c}"/>' + t(s, x + 35, y + 32, 25, INK, "medium"))
        x += round(w) + 14
    one = "".join(out)
    style = f"--w:-{x}px;animation:left {seconds}s linear infinite" + (" reverse" if reverse else "")
    return f'<g style="{style}">{one}<g transform="translate({x})">{one}</g></g>'


def header(clouds, L):
    h = 440
    X0, Y0, s = 664, 302, 34
    x, ht, z = load(clouds, 21)
    x = x - x.min()
    px, py = X0 + s * (z + 0.36 * x), Y0 - s * (ht + 0.3 * x)
    band = np.clip((ht / np.ptp(ht) * 5).astype(int), 0, 4)
    zs, run, loop = np.unique(z), s * np.ptp(z), 7
    truck = []
    for zi in zs:
        d = (zi / zs[-1]) * loop * 0.72 - loop
        paths = "".join(
            f'<path stroke="{c}" d="{"".join(f"M{a:.0f} {b:.0f}h0" for a, b in np.unique(np.round(np.c_[px[m], py[m]]), axis=0))}"/>'
            for k, c in enumerate(RAMP) if (m := (z == zi) & (band == k)).any())
        truck.append(f'<g style="animation:hit {loop}s linear {d:.2f}s infinite">{paths}</g>')
    bx, by, bw, bh, k = X0 - 16, Y0 - 178, 512, 196, 26
    box = "".join(f"M{a} {b + sy * k}V{b}H{a + sx * k}" for a, b, sx, sy in
                  ((bx, by, 1, 1), (bx + bw, by, -1, 1), (bx, by + bh, 1, -1), (bx + bw, by + bh, -1, -1)))
    roles = []
    for n, r in enumerate(L["roles"]):
        w = width(r, 29, "mono")
        st = f"animation:turn3 12s linear {n * 4 - 12 if n else 0}s infinite"
        ty = f"transform-origin:50px 0;transform-box:view-box;animation:type 12s steps({len(r)}) {n * 4 - 12 if n else 0}s infinite"
        roles.append(f'<clipPath id="r{n}"><rect x="50" y="214" width="{w + 4:.0f}" height="48" style="{ty}"/></clipPath>'
                     f'<g {"class=%slater%s" % (chr(34), chr(34)) if n else ""} style="{st}"><g clip-path="url(#r{n})">{t(r, 50, 248, 29, TEAL, "mono")}</g></g>')
    defs = ('<clipPath id="c"><rect x="50" y="280" width="566" height="130"/></clipPath>'
            f'<linearGradient id="b" x1="0" x2="1"><stop stop-color="{TEAL}" stop-opacity="0"/><stop offset="1" stop-color="{TEAL}" stop-opacity=".5"/></linearGradient>')
    body = (t("ANGE-MORIJA", 48, 112, 84) + t("KOUAMENAN", 48, 190, 84) + "".join(roles)
            + f'<g clip-path="url(#c)">{chips(L["chips"][0], 284, 26, False)}{chips(L["chips"][1], 346, 30, True)}</g>'
            + f'<g fill="none" stroke-width="3.4" stroke-linecap="round">{"".join(truck)}</g>'
            + f'<g style="--d:{run:.0f}px;animation:beam {loop}s linear infinite"><rect x="{X0 - 46}" y="{by + 6}" width="46" height="{bh - 12}" fill="url(#b)"/>'
              f'<rect x="{X0 - 2}" y="{by + 6}" width="3" height="{bh - 12}" fill="{TEAL}"/></g>'
            + f'<path d="{box}" fill="none" stroke="{AMBER}" stroke-width="3.5"/>'
            + t(L["scan"], bx, by + bh + 40, 25, AMBER, "mono") + t(L["scan2"], bx, by + bh + 74, 23, SOFT, "mono"))
    return frame(h, body, "Ange-Morija Kouamenan. " + L["roles"][0], defs)


def pcard(x, y, w, h, ic, title, lines, c):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#062B27" fill-opacity=".92" stroke="{c}" stroke-opacity=".5" stroke-width="2"/>'
            + icon(ic, x + 20, y + 20, 42, c) + t(title, x + 76, y + 51, 30)
            + "".join(t(s, x + 22, y + 94 + n * 32, 24, SOFT, "medium") for n, s in enumerate(lines)))


def pipeline(L):
    h, cw, ch = 660, 338, 146
    ys = (128, 300, 472)
    out = [t(L["ptitle"], W / 2, 76, 46, INK, "bold", "middle")]
    bx, base, fw, dx, dy, fl = 506, 566, 130, 72, 40, 46    # the building
    links = []
    for y in ys:
        m = y + ch / 2
        links.append(f"M{40 + cw} {m}C{440} {m} {440} 350 {bx - 8} 350")
        links.append(f"M{bx + fw + dx + 8} 350C{770} 350 {770} {m} {W - 40 - cw} {m}")
    out.append(f'<path d="{"".join(links)}" fill="none" stroke="{TEAL}" stroke-opacity=".25" stroke-width="2"/>'
               f'<path class="flow" d="{"".join(links)}" fill="none" stroke="{TEAL}" stroke-width="5" stroke-linecap="round"/>')
    for n in range(9):
        y = base - n * fl
        c = RAMP[min(4, n * 5 // 9)]
        dots = ([(bx + fw * i / 10, y) for i in range(11)] + [(bx + fw + dx * i / 6, y - dy * i / 6) for i in range(7)])
        if n == 8:
            dots += [(bx + dx + fw * i / 10, y - dy) for i in range(11)] + [(bx + dx * i / 6, y - dy * i / 6) for i in range(7)]
        else:
            for i in range(0, 11, 2):
                dots += [(bx + fw * i / 10, y - fl * j / 4) for j in range(1, 4)]
            for i in (3, 6):
                dots += [(bx + fw + dx * i / 6, y - dy * i / 6 - fl * j / 4) for j in range(1, 4)]
        out.append(f'<path stroke="{c}" stroke-width="4.6" stroke-linecap="round" d="{"".join(f"M{a:.0f} {b:.0f}h0" for a, b in dots)}"/>')
    sl = f"M{bx - 14} {base - 60}H{bx + fw}L{bx + fw + dx + 14} {base - 60 - dy - 8}"
    out.append(f'<path d="{sl}" fill="none" stroke="{INK}" stroke-width="3.5" style="animation:rise 6s ease-in-out infinite"/>')
    out.append(t(L["twin"], W / 2, 622, 27, AMBER, "mono", "middle"))
    for y, (ic, a, b), c in zip(ys, L["left"], (TEAL, "#7FE3B0", AMBER)):
        out.append(pcard(40, y, cw, ch, ic, a, b, c))
    for y, (ic, a, b), c in zip(ys, L["right"], (AMBER, "#FFA552", CORAL)):
        out.append(pcard(W - 40 - cw, y, cw, ch, ic, a, b, c))
    return frame(h, "".join(out), L["ptitle"])


def work(L):
    h = 560
    out = [t(L["wtitle"], 50, 84, 46), t(L["wsub"], 50, 124, 25, SOFT, "medium"),
           '<rect x="72" y="156" width="560" height="318" rx="16" fill="#02100E" stroke="#1C5A52" stroke-width="3"/>'
           f'<path d="M34 474H670L646 506H58Z" fill="#0D3F39" stroke="#1C5A52" stroke-width="3" stroke-linejoin="round"/><rect x="302" y="474" width="100" height="10" rx="5" fill="#03110F"/>'
           + "".join(f'<circle cx="{98 + 22 * i}" cy="180" r="6" fill="{c}"/>' for i, c in enumerate((CORAL, AMBER, TEAL)))]
    for n, ((ic, title, sub, code), c) in enumerate(zip(L["stages"], (TEAL, AMBER, CORAL))):
        cls = ' class="later"' if n else ""
        d = n * 4 - 12 if n else 0
        show = f'{cls} style="animation:turn3 12s linear {d}s infinite"'
        lines = "".join(t(s, 96, 232 + i * 38, 22, (TEAL if s.startswith("$") else SOFT), "mono") for i, s in enumerate(code))
        out.append(f"<g{show}>{lines}</g>")
        y = 156 + n * 118
        out.append(f'<rect x="712" y="{y}" width="440" height="102" rx="12" fill="#062B27" stroke="{c}" stroke-opacity=".35" stroke-width="2"/>'
                   f'<rect{show[:-1]}" x="712" y="{y}" width="440" height="102" rx="12" fill="{c}" fill-opacity=".14" stroke="{c}" stroke-width="3"/>'
                   + icon(ic, 734, y + 28, 46, c) + t(title, 800, y + 46, 31) + t(sub, 800, y + 80, 24, SOFT, "medium"))
    return frame(h, "".join(out), L["wtitle"])


def expertise(L):
    h = 640
    out = [t(L["etitle"], W / 2, 78, 46, INK, "bold", "middle")]
    for n, (ic, a, b) in enumerate(L["skills"]):
        x, y, c = 44 + (n % 3) * 378, 116 + (n // 3) * 184, RAMP[4 - n % 5]
        out.append(f'<rect x="{x}" y="{y}" width="356" height="164" rx="12" fill="#062B27" fill-opacity=".92" stroke="{c}" stroke-opacity=".5" stroke-width="2"/>'
                   + icon(ic, x + 20, y + 20, 44, c) + t(a, x + 78, y + 52, 29)
                   + "".join(t(s, x + 22, y + 100 + i * 32, 24, SOFT, "medium") for i, s in enumerate(b)))
    wave = "M0 {0}" + "".join(f"q75 -{{1}} 150 0t150 0t150 0t150 0" for _ in range(3)) + "V640H0Z"
    for y, a, c, o, sec in ((574, 30, TEAL, .22, 14), (592, 24, AMBER, .22, 10), (608, 18, TEAL, .4, 18)):
        out.append(f'<path d="{wave.format(y, a)}" fill="{c}" fill-opacity="{o}" style="animation:wave {sec}s linear infinite"/>')
    out.append(t(L["bye"], W / 2, 536, 33, INK, "bold", "middle"))
    return frame(h, "".join(out), L["etitle"])


LANG = {
    "en": dict(
        roles=["Building operations engineer", "Surveyor and 3D capture", "I code tools for BIM"],
        chips=[["Laser scanning", "Point clouds", "BIM", "IFC", "Digital twins"], ["Python", "Maintenance", "Smart lighting", "IoT", "Smart cities"]],
        scan="Truck 21: 13.1 m long", scan2="3,752 points, real scan",
        ptitle="FROM THE FIELD TO OPERATIONS", twin="digital twin",
        left=[("scan-line", "Laser scanning", ["Total station, GNSS", "Point clouds"]), ("box", "BIM and IFC", ["Revit, scan-to-BIM", "Model checks"]), ("cpu", "Sensors", ["ESP32, Raspberry Pi", "MQTT, InfluxDB"])],
        right=[("clipboard-check", "Audits", ["Technical condition", "Maintenance contracts"]), ("wrench", "Maintenance", ["Performance tracking", "Building systems"]), ("chart-line", "Data and AI", ["Python, dashboards", "Document extraction"])],
        wtitle="How I work", wsub="Commands from my own public tools",
        stages=[("ruler", "Measure", "LiDAR to dimensions", ["$ python main.py", "ID  Width  Height  Length (m)", "21  2.82   3.81    13.12"]),
                ("layers", "Model", "Read and check IFC files", ["$ python bim.py info model.ifc", "$ python bim.py tree model.ifc", "$ python bim.py counts model.ifc"]),
                ("wrench", "Operate", "Build the asset inventory", ["$ python bim.py extract \\", "    model.ifc \\", "    --classes IfcDoor,IfcWall"])],
        etitle="AREAS OF EXPERTISE",
        skills=[("scan-line", "3D capture", ["Scanning, topography", "Photogrammetry"]), ("building-2", "BIM", ["Revit, IFC", "Scan-to-BIM"]), ("wrench", "Building operations", ["Audits, contracts", "Performance"]),
                ("lightbulb", "Smart lighting", ["Road tunnels, DALI", "Commissioning"]), ("cpu", "IoT", ["ESP32, LoRa, MQTT", "Grafana dashboards"]), ("bot", "Applied AI", ["Python automation", "3D and documents"])],
        bye="Thanks for stopping by. Let's talk!"),
    "fr": dict(
        roles=["Exploitation du bâtiment", "Topographie et capture 3D", "Je code des outils BIM"],
        chips=[["Scan laser", "Nuages de points", "BIM", "IFC", "Jumeaux numériques"], ["Python", "Maintenance", "Éclairage intelligent", "IoT", "Ville intelligente"]],
        scan="Camion 21 : 13,1 m de long", scan2="3 752 points, scan réel",
        ptitle="DU TERRAIN À L'EXPLOITATION", twin="jumeau numérique",
        left=[("scan-line", "Scan laser", ["Station totale, GNSS", "Nuages de points"]), ("box", "BIM et IFC", ["Revit, scan-to-BIM", "Contrôle de maquettes"]), ("cpu", "Capteurs", ["ESP32, Raspberry Pi", "MQTT, InfluxDB"])],
        right=[("clipboard-check", "Audits", ["État technique", "Marchés de maintenance"]), ("wrench", "Maintenance", ["Suivi de performance", "Systèmes du bâtiment"]), ("chart-line", "Données et IA", ["Python, tableaux de bord", "Extraction de documents"])],
        wtitle="Ma façon de travailler", wsub="Commandes tirées de mes outils publics",
        stages=[("ruler", "Mesurer", "Du LiDAR aux dimensions", ["$ python main.py", "ID  Width  Height  Length (m)", "21  2.82   3.81    13.12"]),
                ("layers", "Modéliser", "Lire et contrôler des IFC", ["$ python bim.py info maq.ifc", "$ python bim.py tree maq.ifc", "$ python bim.py counts maq.ifc"]),
                ("wrench", "Exploiter", "Inventorier les équipements", ["$ python bim.py extract \\", "    maquette.ifc \\", "    --classes IfcDoor,IfcWall"])],
        etitle="DOMAINES D'EXPERTISE",
        skills=[("scan-line", "Capture 3D", ["Scan, topographie", "Photogrammétrie"]), ("building-2", "BIM", ["Revit, IFC", "Scan-to-BIM"]), ("wrench", "Exploitation", ["Audits, marchés", "Performance"]),
                ("lightbulb", "Éclairage", ["Tunnels routiers, DALI", "Mise en service"]), ("cpu", "IoT", ["ESP32, LoRa, MQTT", "Tableaux Grafana"]), ("bot", "IA appliquée", ["Automatisation Python", "3D et documents"])],
        bye="Merci de votre visite. On en parle ?"),
}

if __name__ == "__main__":
    clouds, barlow, mono, ICONS, dest = map(Path, sys.argv[1:6])
    F.update(bold=TTFont(barlow / "barlow-latin-700-normal.woff2"), medium=TTFont(barlow / "barlow-latin-500-normal.woff2"),
             mono=TTFont(mono / "jetbrains-mono-latin-500-normal.woff2"))
    for lang, L in LANG.items():
        for name, svg in (("header", header(clouds, L)), ("pipeline", pipeline(L)), ("work", work(L)), ("expertise", expertise(L))):
            (dest / f"panel-{name}-{lang}.svg").write_text(svg)
