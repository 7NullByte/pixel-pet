import json, os, secrets, sys, time, urllib.request
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pixelpet import config, github, store, world

def fetch(url, data=None, headers=None):
    req = urllib.request.Request(url, data, {"User-Agent": "pixel-pet", "Accept": "application/json", **(headers or {})})
    with urllib.request.urlopen(req, timeout=8) as r:
        return r.read().decode("utf-8", "replace")

def join(code):
    """OAuth code -> (login, pet). Raises ValueError with a message for the player."""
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
    color = q.get("color", "").lstrip("#")
    species = q.get("species", "cat")
    if species == "auto":
        species = github.pet_for_language(login)
    cfg = config.validate({**config.DEFAULTS, **{k: q[k] for k in ("pet", "face") if k in q},
                           "species": species, "color": "#" + color if color else ""})
    return login, {"species": cfg["species"], "color": cfg["color"], "pet": cfg.get("pet", ""),
                   "name": q.get("name", "Byte")[:16]}

def state(login, x, y):
    now = time.time()
    pet = store.command("GET", "game:pet:" + login)
    if pet and world.walkable(x, y):
        store.command("HSET", "game:players", login, json.dumps({**json.loads(pet), "x": x, "y": y, "t": now}))
    flat = store.command("HGETALL", "game:players") or []
    players = {}
    for name, raw in zip(flat[::2], flat[1::2]):
        p = json.loads(raw)
        if now - p["t"] < 10:
            players[name] = p
        else:
            store.command("HDEL", "game:players", name)
    chat = [json.loads(m) for m in store.command("LRANGE", "game:chat", 0, 29) or []]
    return {"me": login, "players": players, "chat": chat[::-1]}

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
        return all(os.environ.get(k) for k in ("GITHUB_CLIENT_ID", "GITHUB_CLIENT_SECRET", "SESSION_SECRET",
                                               "UPSTASH_REDIS_REST_URL", "UPSTASH_REDIS_REST_TOKEN"))

    def do_GET(self):
        q = {k: v[0] for k, v in parse_qs(urlsplit(self.path).query).items()}
        if not self.configured():
            return self.reply(503, {"error": "setup"})
        if q.get("a") == "login":
            nonce = secrets.token_urlsafe(16)
            url = "https://github.com/login/oauth/authorize?" + urlencode(
                {"client_id": os.environ["GITHUB_CLIENT_ID"], "state": nonce})
            return self.reply(302, headers=[("Location", url), self.set_cookie("oauth", nonce, 600)])
        if not q.get("code") or not q.get("state") or q["state"] != self.cookie("oauth"):
            return self.reply(302, headers=[("Location", "/game.html#error=oauth")])
        try:
            login, pet = join(q["code"])
        except ValueError as e:
            reason = "readme" if str(e) == "readme" else "pet"
            return self.reply(302, headers=[("Location", "/game.html#error=" + reason)])
        except OSError:
            return self.reply(302, headers=[("Location", "/game.html#error=oauth")])
        store.command("SET", "game:pet:" + login, json.dumps(pet))
        session = world.sign(login, os.environ["SESSION_SECRET"])
        self.reply(302, headers=[("Location", "/game.html"), self.set_cookie("session", session, 7 * 86400)])

    def do_POST(self):
        if not self.configured():
            return self.reply(503, {"error": "setup"})
        # JSON content type cannot be sent cross-site without a CORS preflight
        if self.headers.get("Content-Type") != "application/json":
            return self.reply(415)
        try:
            login = world.verify(self.cookie("session"), os.environ["SESSION_SECRET"])
            if not login:
                return self.reply(401, {"error": "login"})
            data = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length", 0)), 1000)))
            if "say" in data:
                text = world.clean(data["say"])
                if text and store.command("SET", "game:wait:" + login, 1, "NX", "EX", 2):
                    store.command("LPUSH", "game:chat", json.dumps({"from": login, "text": text}))
                    store.command("LTRIM", "game:chat", 0, 29)
            self.reply(200, state(login, int(data.get("x", 0)), int(data.get("y", 0))))
        except (ValueError, TypeError, KeyError, AttributeError):
            self.reply(400)
