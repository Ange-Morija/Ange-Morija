"""Draws the GitHub statistics panel. Runs in GitHub Actions with the built-in token.

Standard library only. Without data (--empty) it draws the panel with dashes.
"""
import json
import os
import sys
import urllib.request
from datetime import date
from pathlib import Path

USER = os.environ.get("PROFILE_USER", "Ange-Morija")
QUERY = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date contributionCount}}}}}}"""
TEXT = {
    "en": ("GitHub activity", "Last 12 months, updated every day", "contributions", "day current streak", "day best streak",
           "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()),
    "fr": ("Activité GitHub", "12 derniers mois, mise à jour chaque jour", "contributions", "jours d'affilée en cours", "jours d'affilée au mieux",
           "janv. févr. mars avr. mai juin juil. août sept. oct. nov. déc.".split()),
}


def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"u": USER}}).encode(),
        headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if body.get("errors"):
        raise SystemExit(f"GitHub refused the query: {body['errors']}")
    cal = body["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return [(d["date"], d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"]]


def streaks(counts):
    best = run = 0
    for c in counts:
        run = run + 1 if c else 0
        best = max(best, run)
    if counts and not counts[-1]:        # today may not be over yet
        run = 0
        for c in reversed(counts[:-1]):
            if not c:
                break
            run += 1
    return run, best


def draw(days, lang):
    title, sub, total_l, cur_l, best_l, names = TEXT[lang]
    if days:
        cur, best = streaks([c for _, c in days])
        values = (sum(c for _, c in days), cur, best)
        months = {}
        for d, c in days:
            months[d[:7]] = months.get(d[:7], 0) + c
        months = sorted(months.items())[-12:]
    else:
        y, m = date.today().year, date.today().month
        values = ("–",) * 3
        months = [(f"{y - (m - 12 + i < 0)}-{(m - 12 + i) % 12 + 1:02d}", 0) for i in range(12)]
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 500" role="img" aria-label="{title}" font-family="Segoe UI,Helvetica,Arial,sans-serif">'
        '<style>.b{transform-box:fill-box;transform-origin:bottom;animation:g 1.2s ease-out backwards}@keyframes g{from{transform:scaleY(0)}}'
        '@media(prefers-reduced-motion:reduce){.b{animation:none}}</style>'
        '<defs><radialGradient id="g" cx=".78" cy=".35" r=".8"><stop stop-color="#0B4A44"/><stop offset=".55" stop-color="#062522"/><stop offset="1" stop-color="#03110F"/></radialGradient>'
        '<linearGradient id="h" x1="0" y1="1" x2="0" y2="0"><stop stop-color="#FF8A5C"/><stop offset=".5" stop-color="#FFC04D"/><stop offset="1" stop-color="#2EE6C8"/></linearGradient></defs>'
        '<rect width="1200" height="500" rx="20" fill="url(#g)"/>'
        '<path d="M14 48V14H48M1152 14H1186V48M14 452V486H48M1152 486H1186V452" fill="none" stroke="#2EE6C8" stroke-width="4"/>'
        f'<text x="50" y="82" font-size="44" font-weight="700" fill="#F1FFFC">{title}</text><text x="50" y="122" font-size="25" fill="#9CC4BD">{sub}</text>'
    ]
    for n, (v, label, c) in enumerate(zip(values, (total_l, cur_l, best_l), ("#2EE6C8", "#FFC04D", "#FF8A5C"))):
        y = 152 + n * 108
        out.append(f'<rect x="50" y="{y}" width="390" height="94" rx="12" fill="#062B27" stroke="{c}" stroke-opacity=".5" stroke-width="2"/>'
                   f'<text x="72" y="{y + 49}" font-size="44" font-weight="700" fill="{c}">{v}</text><text x="72" y="{y + 80}" font-size="24" fill="#9CC4BD">{label}</text>')
    top = max([c for _, c in months] + [1])
    for n, (m, c) in enumerate(months):
        x, h = 486 + n * 56, max(4, 236 * c / top)
        out.append(f'<rect class="b" style="animation-delay:{n * 0.07:.2f}s" x="{x}" y="{424 - h:.0f}" width="38" height="{h:.0f}" rx="6" fill="url(#h)"/>'
                   + (f'<text x="{x + 19}" y="{412 - h:.0f}" font-size="21" text-anchor="middle" fill="#F1FFFC">{c}</text>' if c else "")
                   + f'<text x="{x + 19}" y="454" font-size="20" text-anchor="middle" fill="#9CC4BD">{names[int(m[5:]) - 1]}</text>')
    return "".join(out) + "</svg>"


if __name__ == "__main__":
    days = [] if "--empty" in sys.argv else fetch()
    for lang in TEXT:
        Path(f"assets/stats-{lang}.svg").write_text(draw(days, lang), encoding="utf-8")
