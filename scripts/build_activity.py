"""Draws the last year of contributions, one dot per contribution level and per day.

Runs in GitHub Actions with the built-in token. Standard library only.
"""
import json
import os
import urllib.request
from pathlib import Path

USER = os.environ.get("PROFILE_USER", "Ange-Morija")
THEMES = {  # empty day, then low to high, same ramp as the header
    "light": ("#D5DFDD", ["#7A3413", "#A65A24", "#B8801A", "#006D71"]),
    "dark": ("#2B3F42", ["#B96A3B", "#D08A4A", "#DAAB3A", "#7FD6CB"]),
}
LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
QUERY = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
weeks{contributionDays{weekday contributionLevel}}}}}}"""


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
    return body["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]


def draw(weeks, theme):
    """Oblique view, like the truck: weeks along, weekdays in depth, activity in height."""
    empty, ramp = THEMES[theme]
    paths = {empty: [], **{c: [] for c in ramp}}
    for w, week in enumerate(weeks):
        for day in week["contributionDays"]:
            back = 6 - day["weekday"]
            x, y = 14 + w * 21.6 + back * 15, 236 - back * 15
            paths[empty].append(f"M{x:.1f} {y}h0")
            for k in range(LEVELS[day["contributionLevel"]] * 3):
                paths[ramp[k // 3]].append(f"M{x:.1f} {y - 9 * (k + 1)}h0")
    body = "".join(f'<path stroke="{c}" d="{"".join(p)}"/>' for c, p in paths.items() if p)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 250" fill="none" '
            f'stroke-width="6" stroke-linecap="round">{body}</svg>')


if __name__ == "__main__":
    weeks = fetch()
    for theme in THEMES:
        Path(f"assets/activity-{theme}.svg").write_text(draw(weeks, theme))
