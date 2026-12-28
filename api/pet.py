import os, re, sys, urllib.error
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pixelpet import config, game, github, store, tz
from pixelpet.font import pixel_text
from pixelpet.render import render, MOODS

def card(q, fetch):
    user, team = q.get("user", ""), q.get("team", "")
    if team:
        if not re.fullmatch(r"[A-Za-z0-9-]{1,39}(/[A-Za-z0-9_.-]{1,100})?", team) or team.endswith(("/.", "/..")):
            raise ValueError("team: use ORG or OWNER/REPO")
        source = ("repos/" if "/" in team else "orgs/") + team
    elif re.fullmatch(r"[A-Za-z0-9-]{1,39}", user):
        source = user
    else:
        raise ValueError("Add ?user=YOUR_USERNAME")
    cfg = settings(q)
    auto = cfg["species"] == "auto"
    if auto:
        cfg["species"] = "cat"
    cfg = config.validate(cfg)
    online = fetch is github.fetch_events
    live = online and not team
    with ThreadPoolExecutor(5) as pool:
        events_job = pool.submit(fetch, source)
        saved_job = pool.submit(store.load, source)
        zone_job = pool.submit(tz.user_timezone, user) if live else None
        calendar_job = pool.submit(github.fetch_calendar, user) if live else None
        species_job = pool.submit(github.pet_for_language, user) if auto and not team else None
        events = events_job.result()
        now = datetime.now(zone_job.result() if zone_job else tz.DEFAULT)
        try:
            state, writable = saved_job.result() or game.new_state(), True
        except store.StoreError:
            state, writable = game.new_state(), False
        calendar = calendar_job.result() if calendar_job else None
        if species_job:
            cfg["species"] = species_job.result()
    state = game.update(state, events, cfg, now)
    if writable:
        store.save(source, state)
    if calendar:
        game.use_calendar(state, calendar, cfg, now.date())
    return render(state, cfg, now)

STAGE_LEVELS = {"egg": 1, "baby": 2, "adult": 5, "legend": 10}

def demo(q):
    stage, mood = q["demo"], q.get("mood", "happy")
    if stage not in STAGE_LEVELS or mood not in MOODS:
        raise ValueError("demo: use egg, baby, adult or legend and a known mood")
    cfg = settings(q)
    if cfg["species"] == "auto":
        cfg["species"] = "cat"
    cfg = config.validate(cfg)
    level = STAGE_LEVELS[stage]
    state = dict(game.new_state(), stage=stage, level=level, mood=mood, xp=50 * (level - 1) ** 2 + 20)
    mark = pixel_text(8, 172, "DEMO", 1, "#ff5c8a")
    return render(state, cfg, datetime.now(tz.DEFAULT)).replace("\n</svg>", mark + "\n</svg>")

def settings(q):
    color = q.get("color", "").lstrip("#")
    return {**config.DEFAULTS,
            **{k: q[k] for k in ("species", "theme", "accessory", "stats", "pet", "face", "hide", "excited") if k in q},
            "name": q.get("name", "Byte")[:16], "color": "#" + color if color else ""}

def build(query, fetch=github.fetch_events):
    if not isinstance(query, str) or len(query) > 4096:
        raise ValueError("Query is too long")
    try:
        q = {k: v[0] for k, v in parse_qs(query, max_num_fields=40).items()}
    except ValueError as exc:
        raise ValueError("Too many query parameters") from exc
    if q.get("demo"):
        return demo(q)
    if not q.get("vs"):
        return card(q, fetch)
    with ThreadPoolExecutor(2) as pool:
        left, right = pool.map(lambda side: card(side, fetch), (q, {**q, "user": q["vs"], "name": q["vs"], "team": ""}))
    for a, b in ((".pet{", ".pet2{"), ('class="pet"', 'class="pet2"'), ("animation:move ", "animation:move2 "),
                 ("@keyframes move{", "@keyframes move2{")):
        right = right.replace(a, b)
    w = int(re.search(r'viewBox="0 0 (\d+)', left)[1])
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{4 * w}" height="360" viewBox="0 0 {2 * w} 180">'
            + left.replace("<svg ", f'<svg x="0" ', 1).replace(f'width="{2 * w}" height="360"', f'width="{w}" height="180"', 1)
            + right.replace("<svg ", f'<svg x="{w}" ', 1).replace(f'width="{2 * w}" height="360"', f'width="{w}" height="180"', 1)
            + "</svg>")

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            status, kind, body = 200, "image/svg+xml", build(urlparse(self.path).query)
        except ValueError as e:
            status, kind, body = 400, "text/plain", str(e)
        except urllib.error.HTTPError as e:
            status, kind, body = 502, "text/plain", f"GitHub API: error {e.code}"
        except OSError:
            status, kind, body = 502, "text/plain", "GitHub API: unreachable"
        self.send_response(status)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'")
        self.send_header("Cache-Control", "public, max-age=1800, s-maxage=3600, stale-while-revalidate=86400" if status == 200 else "no-store")
        self.end_headers()
        self.wfile.write(body.encode())
