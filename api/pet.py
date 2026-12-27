"""GET /api/pet?user=LOGIN&species=fox&theme=neon&lang=pl&name=Bajt&color=ff8800"""
import os, re, sys, urllib.error
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pixelpet import config, game, github
from pixelpet.render import render

def build(query, fetch=github.fetch_events):
    q = {k: v[0] for k, v in parse_qs(query).items()}
    user = q.get("user", "")
    if not re.fullmatch(r"[A-Za-z0-9-]{1,39}", user):
        raise ValueError("Podaj ?user=TWOJ_LOGIN")
    color = q.get("color", "").lstrip("#")
    cfg = config.validate({**config.DEFAULTS,
                           **{k: q[k] for k in ("species", "theme", "lang") if k in q},
                           "name": q.get("name", "Bajt")[:16], "color": "#" + color if color else ""})
    state = game.update(game.new_state(), fetch(user), cfg, datetime.now(timezone.utc))
    return render(state, cfg)

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            status, kind, body = 200, "image/svg+xml", build(urlparse(self.path).query)
        except ValueError as e:
            status, kind, body = 400, "text/plain", str(e)
        except urllib.error.HTTPError as e:
            status, kind, body = 502, "text/plain", f"GitHub API: błąd {e.code}"
        self.send_response(status)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Cache-Control", "public, max-age=1800, s-maxage=3600" if status == 200 else "no-store")
        self.end_headers()
        self.wfile.write(body.encode())
