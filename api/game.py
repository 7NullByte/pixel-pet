import json, os, random, re, secrets, sys, time, urllib.request
from datetime import datetime
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from api.pet import settings
from pixelpet import config, game, github, render, store, tz, world

IDLE_SECONDS = 90

def fetch(url, data=None, headers=None):
    req = urllib.request.Request(url, data, {"User-Agent": "pixel-pet", "Accept": "application/json", **(headers or {})})
    with urllib.request.urlopen(req, timeout=8) as r:
        return r.read().decode("utf-8", "replace")

def join(code):
    token = json.loads(fetch("https://github.com/login/oauth/access_token", urlencode({
        "client_id": os.environ["GITHUB_CLIENT_ID"], "client_secret": os.environ["GITHUB_CLIENT_SECRET"],
        "code": code}).encode())).get("access_token")
    if not token:
        raise ValueError("oauth")
    login = json.loads(fetch("https://api.github.com/user", headers={"Authorization": "Bearer " + token}))["login"]
    try:
        readme = fetch(f"https://raw.githubusercontent.com/{login}/{login}/HEAD/README.md")
    except OSError:
        raise ValueError("readme")
    q = world.pet_link(readme, login)
    if q is None:
        raise ValueError("readme")
    cfg = settings(q)
    if cfg["species"] == "auto":
        cfg["species"] = github.pet_for_language(login)
    cfg = config.validate(cfg)
    try:
        grown = store.load(login) or game.new_state()
    except store.StoreError:
        grown = game.new_state()
    try:
        game.update(grown, github.fetch_events(login), cfg, datetime.now(tz.DEFAULT))
    except OSError:
        pass
    return login, {"name": cfg["name"], "cfg": cfg, "stage": grown["stage"], "mood": grown["mood"],
                   "v": int(time.time())}

def sprite_svg(pet):
    size = {"egg": 8, "baby": 7, "adult": 9, "legend": 10}[pet["stage"]]
    left, top = 95 - size * 7, 148 - size * 10
    body = render.sprite(pet, pet["cfg"])
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{18 * size}" height="{14 * size}" '
            f'viewBox="{left - 2 * size} {top - 4 * size} {18 * size} {14 * size}" shape-rendering="crispEdges">'
            f'<style>.lid{{opacity:0}}</style>{body}</svg>')

def trail(points):
    return [[int(n), int(x), int(y)] for n, x, y in points[-25:] if world.walkable(int(x), int(y))]

def state(login, x, y, path=()):
    now = time.time()
    pet = store.command("GET", "game:pet:" + login)
    pet = json.loads(pet) if pet else {}
    if "cfg" not in pet:
        return None
    commands = []
    if world.walkable(x, y):
        entry = {"name": pet["name"], "v": pet["v"], "x": x, "y": y, "t": now, "path": trail(list(path))}
        commands.append(("HSET", "game:players", login, json.dumps(entry)))
    results = store.pipeline(*commands, ("HGETALL", "game:players"), ("LRANGE", "game:chat", 0, 29))
    if (commands and results[0] == 1) or random.random() < 0.15:
        store.pipeline(("EXPIRE", "game:players", IDLE_SECONDS), ("EXPIRE", "game:chat", IDLE_SECONDS))
    flat = results[-2] or []
    players = {}
    for name, raw in zip(flat[::2], flat[1::2]):
        p = json.loads(raw)
        if now - p["t"] < 10:
            players[name] = p
        else:
            store.command("HDEL", "game:players", name)
    chat = [json.loads(m) for m in results[-1] or []]
    return {"me": login, "now": now, "players": players, "chat": chat[::-1]}

class handler(BaseHTTPRequestHandler):
    def reply(self, status, body=None, headers=()):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        for h in headers:
            self.send_header(*h)
        self.end_headers()
        self.wfile.write(json.dumps(body or {}).encode())

    def cookie(self, name):
        c = SimpleCookie(self.headers.get("Cookie", "")).get(name)
        return c.value if c else ""

    def set_cookie(self, name, value, age):
        return ("Set-Cookie", f"{name}={value}; Path=/; Max-Age={age}; HttpOnly; Secure; SameSite=Lax")

    def configured(self):
        keys = ("GITHUB_CLIENT_ID", "GITHUB_CLIENT_SECRET", "SESSION_SECRET")
        return all(os.environ.get(k) for k in keys) and all(store.credentials())

    def do_GET(self):
        q = {k: v[0] for k, v in parse_qs(urlsplit(self.path).query).items()}
        if not self.configured():
            return self.reply(503, {"error": "setup"})
        if q.get("a") == "sprite":
            user = q.get("u", "")
            try:
                raw = re.fullmatch("[A-Za-z0-9-]{1,39}", user) and store.command("GET", "game:pet:" + user)
                body = sprite_svg(json.loads(raw)).encode()
            except (OSError, ValueError, TypeError, KeyError):
                return self.reply(404)
            self.send_response(200)
            self.send_header("Content-Type", "image/svg+xml")
            self.send_header("Cache-Control", "public, max-age=3600")
            self.end_headers()
            return self.wfile.write(body)
        if q.get("a") == "login":
            nonce = secrets.token_urlsafe(16)
            url = "https://github.com/login/oauth/authorize?" + urlencode(
                {"client_id": os.environ["GITHUB_CLIENT_ID"], "state": nonce})
            return self.reply(302, headers=[("Location", url), self.set_cookie("oauth", nonce, 600)])
        if not q.get("code") or not q.get("state") or q["state"] != self.cookie("oauth"):
            return self.reply(302, headers=[("Location", "/game#error=oauth")])
        try:
            login, pet = join(q["code"])
        except ValueError as e:
            reason = "readme" if str(e) == "readme" else "pet"
            return self.reply(302, headers=[("Location", "/game#error=" + reason)])
        except OSError:
            return self.reply(302, headers=[("Location", "/game#error=oauth")])
        try:
            store.command("SET", "game:pet:" + login, json.dumps(pet), "EX", 7 * 86400)
        except store.StoreError:
            return self.reply(302, headers=[("Location", "/game#error=redis")])
        session = world.sign(login, os.environ["SESSION_SECRET"])
        self.reply(302, headers=[("Location", "/game"), self.set_cookie("session", session, 7 * 86400)])

    def do_POST(self):
        if not self.configured():
            return self.reply(503, {"error": "setup"})
        if self.headers.get("Content-Type") != "application/json":
            return self.reply(415)
        try:
            login = world.verify(self.cookie("session"), os.environ["SESSION_SECRET"])
            if not login:
                return self.reply(401, {"error": "login"})
            data = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length", 0)), 4000)))
            sent = False
            if "say" in data:
                text = world.clean(data["say"])
                if text and store.command("SET", "game:wait:" + login, 1, "NX", "EX", 2):
                    store.command("LPUSH", "game:chat", json.dumps({"from": login, "text": text, "t": time.time()}))
                    store.command("LTRIM", "game:chat", 0, 29)
                    store.command("EXPIRE", "game:chat", IDLE_SECONDS)
                    sent = True
            result = state(login, int(data.get("x", 0)), int(data.get("y", 0)), data.get("path", []))
            self.reply(200, {**result, "sent": sent}) if result else self.reply(401, {"error": "login"})
        except store.StoreError as e:
            self.reply(502, {"error": "redis", "code": str(e)})
        except (ValueError, TypeError, KeyError, AttributeError):
            self.reply(400)
