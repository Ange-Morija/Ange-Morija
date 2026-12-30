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
        '<rect x="1.5" y="1.5" width="1197" height="497" rx="19" fill="#F1F3F4" stroke="#9CC6E0" stroke-width="3"/>'
        f'<text x="50" y="82" font-size="44" font-weight="700" fill="#16324A">{title}</text><text x="50" y="122" font-size="25" fill="#466278">{sub}</text>'
    ]
    for n, (v, label, c) in enumerate(zip(values, (total_l, cur_l, best_l), ("#E4002B", "#16324A", "#16324A"))):
        y = 152 + n * 108
        out.append(f'<rect x="50" y="{y}" width="390" height="94" rx="10" fill="#FFFFFF" stroke="#9CC6E0" stroke-width="2.5"/>'
                   f'<text x="72" y="{y + 49}" font-size="44" font-weight="700" fill="{c}">{v}</text><text x="72" y="{y + 80}" font-size="24" fill="#466278">{label}</text>')
    top = max([c for _, c in months] + [1])
    for n, (m, c) in enumerate(months):
        x, h = 486 + n * 56, max(4, 236 * c / top)
        out.append(f'<rect class="b" style="animation-delay:{n * 0.07:.2f}s" x="{x}" y="{424 - h:.0f}" width="38" height="{h:.0f}" rx="6" fill="{'#E4002B' if c == top else '#4A83AC'}"/>'
                   + (f'<text x="{x + 19}" y="{412 - h:.0f}" font-size="21" text-anchor="middle" fill="#16324A">{c}</text>' if c else "")
                   + f'<text x="{x + 19}" y="454" font-size="20" text-anchor="middle" fill="#466278">{names[int(m[5:]) - 1]}</text>')
    return "".join(out) + "</svg>"


if __name__ == "__main__":
    days = [] if "--empty" in sys.argv else fetch()
    for lang in TEXT:
        Path(f"assets/stats-{lang}.svg").write_text(draw(days, lang), encoding="utf-8")
