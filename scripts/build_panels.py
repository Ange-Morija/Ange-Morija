"""Draws the animated dark panels of the profile, in English and French.

    python scripts/build_panels.py <barlow>/files <jetbrains-mono>/files <lucide>/icons assets

Colours: "Polar racing" from kit_couleurs, 60 % polar white, 30 % glacier and navy, 10 % racing red.
Icons: Lucide (ISC). Typefaces: Barlow and JetBrains Mono (OFL), drawn as outlines.
"""
import re
import sys
from pathlib import Path

from fontTools.ttLib import TTFont

from drawing import text

W = 1200
POLAR, NAVY, GLACIER, RED = "#F1F3F4", "#16324A", "#9CC6E0", "#E4002B"
SOFT = "#466278"      # navy lightened, still 5.8:1 on polar white
DEPTH = [NAVY, "#2C587C", "#4A83AC", "#74A9CC", GLACIER]
F, ICONS = {}, None

STYLE = """
@keyframes flow{to{stroke-dashoffset:-48}}
@keyframes left{to{transform:translateX(var(--w))}}
@keyframes beam{0%{transform:translateX(0);opacity:1}80%{transform:translateX(var(--d));opacity:1}86%,100%{transform:translateX(var(--d));opacity:0}}
@keyframes turn4{0%,23%{opacity:1}25%,98%{opacity:0}100%{opacity:1}}
@keyframes turn3{0%,31%{opacity:1}34%,97%{opacity:0}100%{opacity:1}}
@keyframes type{0%{transform:scaleX(0)}12%,100%{transform:scaleX(1)}}
@keyframes rise{0%,100%{transform:translateY(0)}50%{transform:translateY(-250px)}}
@keyframes blink{0%,100%{opacity:1}50%{opacity:.25}}
.flow{stroke-dasharray:4 12;animation:flow 1.6s linear infinite}
.later{opacity:0}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}
"""


def t(s, x, y, size, fill=NAVY, font="bold", anchor="start"):
    return f'<path fill="{fill}" d="{text(F[font], s, x, y, size, anchor)[0]}"/>'


def width(s, size, font="bold"):
    return text(F[font], s, 0, 0, size)[1]


def icon(name, x, y, size, color):
    body = re.search(r"<svg[^>]*>(.*)</svg>", (ICONS / f"{name}.svg").read_text(), re.S)[1]
    body = re.sub(r"\s+", " ", body)
    return (f'<g transform="translate({x} {y}) scale({size / 24})" fill="none" stroke="{color}" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{body}</g>')


def frame(h, body, label, defs="", stripes=True):
    race = (f'<path d="M1010 0H1100L{1100 - h * .36:.0f} {h}H{1010 - h * .36:.0f}Z" fill="{GLACIER}" opacity=".28"/>'
            f'<path d="M1118 0H1130L{1130 - h * .36:.0f} {h}H{1118 - h * .36:.0f}Z" fill="{RED}" opacity=".9"/>') if stripes else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" role="img" aria-label="{label}">'
            f'<style>{STYLE}</style><defs><clipPath id="f"><rect width="{W}" height="{h}" rx="20"/></clipPath>{defs}</defs>'
            f'<g clip-path="url(#f)"><rect width="{W}" height="{h}" fill="{POLAR}"/>{race}{body}</g>'
            f'<rect x="1.5" y="1.5" width="{W - 3}" height="{h - 3}" rx="19" fill="none" stroke="{GLACIER}" stroke-width="3"/></svg>')


def title(s, y=80):
    """Centred heading with the red mark."""
    w = width(s, 46)
    return (t(s, W / 2, y, 46, NAVY, "bold", "middle")
            + f'<path d="M{W / 2 - 60} {y + 20}H{W / 2 + 68}L{W / 2 + 62} {y + 28}H{W / 2 - 66}Z" fill="{RED}"/>')


def building(x, base, fw, dx, dy, fl, floors, r=4.4, cols=10):
    """A building drawn as a point cloud, dark at the foot and glacier blue at the top."""
    out = []
    for n in range(floors):
        y, c = base - n * fl, DEPTH[min(4, n * 5 // floors)]
        dots = [(x + fw * i / cols, y) for i in range(cols + 1)] + [(x + fw + dx * i / 6, y - dy * i / 6) for i in range(7)]
        if n == floors - 1:
            dots += [(x + dx + fw * i / cols, y - dy) for i in range(cols + 1)] + [(x + dx * i / 6, y - dy * i / 6) for i in range(7)]
        else:
            steps = max(2, round(fl / 11))
            for j in range(1, steps):
                dots += [(x + fw * i / cols, y - fl * j / steps) for i in range(0, cols + 1, 2)]
                dots += [(x + fw + dx * i / 6, y - dy * i / 6 - fl * j / steps) for i in (3, 6)]
        out.append(f'<path fill="none" stroke="{c}" stroke-width="{r}" stroke-linecap="round" d="{"".join(f"M{a:.0f} {b:.0f}h0" for a, b in dots)}"/>')
    return "".join(out)


def chips(labels, y, seconds, reverse):
    x, out = 0, []
    for n, s in enumerate(labels):
        w = width(s, 25, "medium") + 54
        out.append(f'<rect x="{x}" y="{y}" width="{w:.0f}" height="46" rx="8" fill="#FFFFFF" stroke="{GLACIER}" stroke-width="2.5"/>'
                   f'<circle cx="{x + 21}" cy="{y + 23}" r="5" fill="{RED if n % 3 == 0 else "#4A83AC"}"/>' + t(s, x + 35, y + 32, 25, NAVY, "medium"))
        x += round(w) + 14
    one = "".join(out)
    style = f"--w:-{x}px;animation:left {seconds}s linear infinite" + (" reverse" if reverse else "")
    return f'<g style="{style}">{one}<g transform="translate({x})">{one}</g></g>'


def header(L):
    h, base = 460, 392
    roles = []
    for n, r in enumerate(L["roles"]):
        w, d = width(r, 31, "mono"), n * 4 - 16 if n else 0
        roles.append(f'<clipPath id="r{n}"><rect x="50" y="216" width="{w + 4:.0f}" height="48" style="transform-origin:50px 0;transform-box:view-box;'
                     f'animation:type 16s steps({len(r)}) {d}s infinite"/></clipPath>'
                     f'<g{" class=" + chr(34) + "later" + chr(34) if n else ""} style="animation:turn4 16s linear {d}s infinite"><g clip-path="url(#r{n})">{t(r, 50, 250, 31, RED, "mono")}</g></g>')
    city = (building(890, base - 44, 74, 40, 22, 38, 7, 3.4, 8) + building(1010, base - 26, 64, 36, 20, 36, 5, 3.4, 8)
            + building(676, base, 84, 44, 24, 40, 4, 3.8, 8) + building(800, base + 6, 62, 34, 19, 38, 6, 3.8, 8)
            + building(954, base + 14, 92, 44, 24, 38, 3, 3.8, 8))
    # street lights on the network line
    lamps = "".join(f'<path d="M{x} {base + 30}v-46h16" fill="none" stroke="{NAVY}" stroke-width="3" stroke-linecap="round"/>'
                    f'<circle cx="{x + 17}" cy="{base - 11}" r="5" fill="{RED}" style="animation:blink 3s ease-in-out {n * -0.7:.1f}s infinite"/>' for n, x in enumerate((652, 776, 928, 1112)))
    net = f"M640 {base + 30}H1160"
    defs = ('<clipPath id="c"><rect x="50" y="284" width="550" height="130"/></clipPath>'
            f'<linearGradient id="b" x1="0" x2="1"><stop stop-color="{RED}" stop-opacity="0"/><stop offset="1" stop-color="{RED}" stop-opacity=".28"/></linearGradient>')
    body = (t("ANGE-MORIJA", 48, 112, 84) + t("KOUAMENAN", 48, 190, 84) + "".join(roles)
            + f'<g clip-path="url(#c)">{chips(L["chips"][0], 288, 30, False)}{chips(L["chips"][1], 350, 34, True)}</g>' + city
            + f'<path d="{net}" stroke="{GLACIER}" stroke-width="3"/><path class="flow" d="{net}" stroke="{NAVY}" stroke-width="5" stroke-linecap="round"/>' + lamps
            + f'<g style="--d:500px;animation:beam 7s linear infinite"><rect x="586" y="66" width="70" height="{base - 40}" fill="url(#b)"/><rect x="655" y="66" width="3.5" height="{base - 40}" fill="{RED}"/></g>')
    return frame(h, body, "Ange-Morija Kouamenan. " + ", ".join(L["roles"]), defs)


def pcard(x, y, w, h, ic, a, lines, hot=False):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#FFFFFF" stroke="{RED if hot else GLACIER}" stroke-width="2.5"/>'
            + icon(ic, x + 20, y + 20, 42, RED if hot else "#2C587C") + t(a, x + 76, y + 51, 30)
            + "".join(t(s, x + 22, y + 94 + n * 32, 24, SOFT, "medium") for n, s in enumerate(lines)))


def pipeline(L):
    h, cw, ch = 670, 352, 146
    ys = (138, 310, 482)
    out = [title(L["ptitle"])]
    bx, base, fw, dx, dy, fl = 508, 582, 126, 66, 38, 46
    links = []
    for y in ys:
        m = y + ch / 2
        links.append(f"M{40 + cw} {m}C{450} {m} {450} 360 {bx - 8} 360")
        links.append(f"M{bx + fw + dx + 8} 360C{755} 360 {755} {m} {W - 40 - cw} {m}")
    d = "".join(links)
    out.append(f'<path d="{d}" fill="none" stroke="{GLACIER}" stroke-width="3"/><path class="flow" d="{d}" fill="none" stroke="{RED}" stroke-width="5" stroke-linecap="round"/>')
    out.append(building(bx, base, fw, dx, dy, fl, 9, 4.6))
    sl = f"M{bx - 14} {base - 60}H{bx + fw}L{bx + fw + dx + 14} {base - 60 - dy - 8}"
    out.append(f'<path d="{sl}" fill="none" stroke="{RED}" stroke-width="4" style="animation:rise 6s ease-in-out infinite"/>')
    out.append(t(L["twin"], W / 2, 636, 27, NAVY, "mono", "middle"))
    for y, (ic, a, b) in zip(ys, L["left"]):
        out.append(pcard(40, y, cw, ch, ic, a, b))
    for y, (ic, a, b) in zip(ys, L["right"]):
        out.append(pcard(W - 40 - cw, y, cw, ch, ic, a, b, True))
    return frame(h, "".join(out), L["ptitle"], stripes=False)


def work(L):
    h = 560
    out = [t(L["wtitle"], 50, 84, 46), t(L["wsub"], 50, 124, 25, SOFT, "medium"),
           f'<rect x="72" y="156" width="560" height="318" rx="16" fill="{NAVY}"/>'
           f'<path d="M34 474H670L646 506H58Z" fill="{GLACIER}"/><rect x="302" y="474" width="100" height="10" rx="5" fill="{NAVY}"/>'
           + "".join(f'<circle cx="{98 + 22 * i}" cy="180" r="6" fill="{c}"/>' for i, c in enumerate((RED, GLACIER, POLAR)))]
    for n, (ic, a, sub, code) in enumerate(L["stages"]):
        show = (' class="later"' if n else "") + f' style="animation:turn3 12s linear {n * 4 - 12 if n else 0}s infinite"'
        lines = "".join(t(s, 96, 232 + i * 38, 22, (POLAR if s.startswith("$") else GLACIER), "mono") for i, s in enumerate(code))
        y = 156 + n * 118
        out.append(f"<g{show}>{lines}</g>" + f'<rect x="712" y="{y}" width="440" height="102" rx="10" fill="#FFFFFF" stroke="{GLACIER}" stroke-width="2.5"/>'
                   f'<rect{show} x="712" y="{y}" width="440" height="102" rx="10" fill="{RED}" fill-opacity=".07" stroke="{RED}" stroke-width="4"/>'
                   + icon(ic, 734, y + 28, 46, "#2C587C") + t(a, 800, y + 46, 31) + t(sub, 800, y + 80, 24, SOFT, "medium"))
    return frame(h, "".join(out), L["wtitle"])


def axes(L):
    h = 590
    out = [title(L["etitle"], 76)]
    for n, (ic, a, b) in enumerate(L["axes"]):
        x, y = 44 + (n % 2) * 564, 128 + (n // 2) * 182
        out.append(f'<rect x="{x}" y="{y}" width="548" height="164" rx="10" fill="#FFFFFF" stroke="{GLACIER}" stroke-width="2.5"/>'
                   f'<path d="M{x + 24} {y + 26}h76l-10 76h-76z" fill="{NAVY}"/>' + icon(ic, x + 32, y + 39, 50, POLAR)
                   + t(a, x + 124, y + 54, 33) + "".join(t(s, x + 124, y + 94 + i * 34, 25, SOFT, "medium") for i, s in enumerate(b)))
    out.append(f'<path d="M0 506H{W}V590H0Z" fill="{NAVY}"/><path d="M0 506H250L220 590H0Z" fill="{RED}"/><path d="M264 506H290L260 590H234Z" fill="{GLACIER}"/>')
    out.append(t(L["bye"], 720, 559, 33, POLAR, "bold", "middle"))
    return frame(h, "".join(out), L["etitle"], stripes=False)


LANG = {
    "en": dict(
        roles=["Digital twins", "Smart city", "Building intelligence", "Energy performance"],
        chips=[["BIM", "IFC", "Building automation", "IoT", "Laser scanning"], ["Python", "Smart lighting", "Maintenance", "Energy data", "Web GIS"]],
        ptitle="FROM THE BUILDING TO THE CITY", twin="digital twin",
        left=[("scan-line", "3D capture", ["Laser scanning, GNSS", "Point clouds"]), ("box", "BIM and IFC", ["Revit, scan-to-BIM", "Model checks"]), ("cpu", "IoT sensors", ["ESP32, LoRa, MQTT", "InfluxDB, Grafana"])],
        right=[("building-2", "Smart building", ["Automation, maintenance", "Operating data"]), ("zap", "Energy", ["Monitoring", "Measured savings"]), ("map-pin", "Smart city", ["Connected lighting", "Environment, GIS"])],
        wtitle="How I feed a digital twin", wsub="Commands from my own public tools",
        stages=[("ruler", "Measure", "Laser scan to dimensions", ["$ python main.py", "ID  Width  Height  Length (m)", "21  2.82   3.81    13.12"]),
                ("layers", "Model", "Read and check IFC files", ["$ python bim.py info model.ifc", "$ python bim.py tree model.ifc", "$ python bim.py counts model.ifc"]),
                ("wrench", "Operate", "Build the asset inventory", ["$ python bim.py extract \\", "    model.ifc \\", "    --classes IfcDoor,IfcWall"])],
        etitle="MY FOUR FIELDS",
        axes=[("boxes", "Digital twins", ["BIM, sensors and 3D on the web", "From capture to daily use"]), ("map-pin", "Smart city", ["Connected lighting, IoT, GIS", "Focus on West Africa"]),
              ("building-2", "Building intelligence", ["Audits, automation, maintenance", "Data to run a building"]), ("zap", "Energy performance", ["Monitoring and KPIs", "Measurement and verification"])],
        bye="Thanks for stopping by. Let's talk!"),
    "fr": dict(
        roles=["Jumeaux numériques", "Smart city", "Intelligence du bâtiment", "Performance énergétique"],
        chips=[["BIM", "IFC", "GTB", "IoT", "Scan laser", "Jumeaux numériques"], ["Python", "Éclairage connecté", "Maintenance", "Données d'énergie", "SIG web"]],
        ptitle="DU BÂTIMENT À LA VILLE", twin="jumeau numérique",
        left=[("scan-line", "Capture 3D", ["Scan laser, GNSS", "Nuages de points"]), ("box", "BIM et IFC", ["Revit, scan-to-BIM", "Contrôle de maquettes"]), ("cpu", "Capteurs IoT", ["ESP32, LoRa, MQTT", "InfluxDB, Grafana"])],
        right=[("building-2", "Smart building", ["GTB, maintenance", "Données d'exploitation"]), ("zap", "Énergie", ["Suivi des consommations", "Économies mesurées"]), ("map-pin", "Smart city", ["Éclairage connecté", "Environnement, SIG"])],
        wtitle="Comment je nourris un jumeau", wsub="Commandes tirées de mes outils publics",
        stages=[("ruler", "Mesurer", "Du scan laser aux cotes", ["$ python main.py", "ID  Width  Height  Length (m)", "21  2.82   3.81    13.12"]),
                ("layers", "Modéliser", "Lire et contrôler des IFC", ["$ python bim.py info maq.ifc", "$ python bim.py tree maq.ifc", "$ python bim.py counts maq.ifc"]),
                ("wrench", "Exploiter", "Inventorier les équipements", ["$ python bim.py extract \\", "    maquette.ifc \\", "    --classes IfcDoor,IfcWall"])],
        etitle="MES QUATRE AXES",
        axes=[("boxes", "Jumeaux numériques", ["BIM, capteurs et 3D sur le web", "De la capture à l'usage quotidien"]), ("map-pin", "Smart city", ["Éclairage connecté, IoT, SIG", "Regard sur l'Afrique de l'Ouest"]),
              ("building-2", "Intelligence du bâtiment", ["Audits, GTB, maintenance", "Les données pour exploiter"]), ("zap", "Performance énergétique", ["Suivi et indicateurs", "Mesure et vérification"])],
        bye="Merci de votre visite. On en parle ?"),
}

if __name__ == "__main__":
    barlow, mono, ICONS, dest = map(Path, sys.argv[1:5])
    F.update(bold=TTFont(barlow / "barlow-latin-700-normal.woff2"), medium=TTFont(barlow / "barlow-latin-500-normal.woff2"),
             mono=TTFont(mono / "jetbrains-mono-latin-500-normal.woff2"))
    for lang, L in LANG.items():
        for name, svg in (("header", header(L)), ("pipeline", pipeline(L)), ("work", work(L)), ("axes", axes(L))):
            (dest / f"panel-{name}-{lang}.svg").write_text(svg)
