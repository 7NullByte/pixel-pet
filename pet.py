"""Pixel-pet: rysuje pet.svg na podstawie publicznej aktywności na GitHubie."""
import json, os, sys, urllib.request
from datetime import datetime, timedelta, timezone

USER = os.environ.get("PET_USER", "7NullByte")

# . tło, # obrys, o ciało, e oko, m pyszczek
BODY = [
    "..##......##..",
    ".#oo#....#oo#.",
    ".#ooo####ooo#.",
    "#oooooooooooo#",
    "#oooooooooooo#",
    "#oooooooooooo#",
    "#oooooooooooo#",
    "#oooooooooooo#",
    ".#oooooooooo#.",
    "..##########..",
]

MOODS = {
    #           kolor      oczy: (wiersz, kolumny)    pyszczek                     podpis
    "happy":  ("#7ee787", [(4, (3, 4, 9, 10))],      [(6, (5, 8)), (7, (6, 7))], "szczęśliwy"),
    "ok":     ("#79c0ff", [(4, (4, 9))],             [(7, (6, 7))],              "spokojny"),
    "hungry": ("#ffa657", [(4, (4, 9))],             [(7, (5, 8)), (6, (6, 7))], "głodny"),
    "sleep":  ("#a5a5c0", [(4, (3, 4, 9, 10))],      [(7, (6, 7))],              "śpi"),
}

def fetch_events():
    req = urllib.request.Request(
        f"https://api.github.com/users/{USER}/events/public?per_page=100",
        headers={"User-Agent": "pixel-pet", "Accept": "application/vnd.github+json"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def mood_for(events, now):
    week = sum(
        now - datetime.fromisoformat(e["created_at"].replace("Z", "+00:00")) <= timedelta(days=7)
        for e in events)
    if week >= 15: return "happy", week
    if week >= 4:  return "ok", week
    if week >= 1:  return "hungry", week
    return "sleep", week

def render(mood, week):
    color, eyes, mouth, label = MOODS[mood]
    grid = [list(row) for row in BODY]
    for mark, spots in (("e", eyes), ("m", mouth)):
        for y, xs in spots:
            for x in xs:
                grid[y][x] = mark
    fill = {"#": "#1f2328", "o": color, "e": "#1f2328", "m": "#1f2328"}
    px = "".join(
        f'<rect x="{80 + x * 10}" y="{30 + y * 10}" width="10" height="10" fill="{fill[c]}"/>'
        for y, row in enumerate(grid) for x, c in enumerate(row) if c != ".")
    speed = {"happy": 0.6, "ok": 1.4, "hungry": 2.2, "sleep": 3.5}[mood]
    zzz = '<text x="225" y="35">z Z</text>' if mood == "sleep" else ""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="300" height="180" viewBox="0 0 300 180">
<style>text{{font:14px monospace;fill:#8b949e}}
.pet{{animation:hop {speed}s steps(2) infinite}}
@keyframes hop{{50%{{transform:translateY(-8px)}}}}</style>
<g class="pet" shape-rendering="crispEdges">{px}</g>{zzz}
<text x="150" y="155" text-anchor="middle">Zwierzak {label}</text>
<text x="150" y="173" text-anchor="middle">aktywność z 7 dni: {week}</text>
</svg>
'''

if __name__ == "__main__":
    mood, week = mood_for(fetch_events(), datetime.now(timezone.utc))
    if len(sys.argv) > 1:          # podgląd: python pet.py happy
        mood = sys.argv[1]
    with open("pet.svg", "w", encoding="utf-8") as f:
        f.write(render(mood, week))
    print(mood, week)
