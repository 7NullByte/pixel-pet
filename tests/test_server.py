import io
import json
import time
import unittest
from unittest.mock import patch

from api import game as server
from pixelpet import github, store, world

ENV = {"GITHUB_CLIENT_ID": "id", "GITHUB_CLIENT_SECRET": "secret", "SESSION_SECRET": "key",
       "UPSTASH_REDIS_REST_URL": "https://redis.invalid", "UPSTASH_REDIS_REST_TOKEN": "token"}
README = "![pet](https://example.com/api/pet?user=Alice&species=fox&name=Foxy)"


class FakeRedis:
    def __init__(self):
        self.data = {}

    def command(self, name, key, *args):
        if name == "GET":
            return self.data.get(key)
        if name == "SET":
            if "NX" in args and key in self.data:
                return None
            self.data[key] = args[0]
            return "OK"
        if name == "HSET":
            table = self.data.setdefault(key, {})
            new = args[0] not in table
            table[args[0]] = args[1]
            return int(new)
        if name == "HGETALL":
            return [x for item in self.data.get(key, {}).items() for x in item]
        if name == "HDEL":
            self.data.get(key, {}).pop(args[0], None)
        if name == "LPUSH":
            self.data.setdefault(key, []).insert(0, args[0])
        if name == "LRANGE":
            return self.data.get(key, [])
        return 1

    def pipeline(self, *commands):
        return [self.command(*c) for c in commands]


class ServerTests(unittest.TestCase):
    def setUp(self):
        self.redis = FakeRedis()
        self.readme = README
        for patcher in (patch.dict("os.environ", ENV),
                        patch.object(store, "command", self.redis.command),
                        patch.object(store, "pipeline", self.redis.pipeline),
                        patch.object(server, "fetch", self.fetch),
                        patch.object(github, "fetch_events", lambda user: [])):
            patcher.start()
            self.addCleanup(patcher.stop)

    def fetch(self, url, data=None, headers=None):
        if url.endswith("access_token"):
            return json.dumps({"access_token": "t"})
        if url.endswith("/user"):
            return json.dumps({"login": "Alice"})
        return self.readme

    def request(self, method, path="/api/game", cookie="", body=None, kind="application/json"):
        raw = json.dumps(body or {}).encode()
        handler = server.handler.__new__(server.handler)
        handler.path, handler.rfile, handler.wfile = path, io.BytesIO(raw), io.BytesIO()
        handler.headers = {"Cookie": cookie, "Content-Type": kind, "Content-Length": str(len(raw))}
        sent = {"headers": []}
        handler.send_response = lambda status: sent.update(status=status)
        handler.send_header = lambda *header: sent["headers"].append(header)
        handler.end_headers = lambda: None
        getattr(handler, "do_" + method)()
        output = handler.wfile.getvalue()
        return sent["status"], sent["headers"], json.loads(output) if output else None

    def login(self):
        return self.request("GET", "/api/game?code=c&state=n", "oauth=n")

    def session(self):
        return "session=" + world.sign("Alice", "key")

    def test_login_redirects_to_github_with_state(self):
        status, headers, _ = self.request("GET", "/api/game?a=login")
        headers = dict(headers)
        nonce = headers["Set-Cookie"].split(";")[0].split("=", 1)[1]
        self.assertEqual(status, 302)
        self.assertIn("state=" + nonce, headers["Location"])

    def test_login_saves_pet_and_sets_session(self):
        _, headers, _ = self.login()
        self.assertIn(("Location", "/game"), headers)
        self.assertTrue(any(v.startswith("session=") for k, v in headers if k == "Set-Cookie"))
        self.assertEqual(json.loads(self.redis.data["game:pet:Alice"])["name"], "Foxy")

    def test_login_rejects_wrong_state(self):
        _, headers, _ = self.request("GET", "/api/game?code=c&state=x", "oauth=n")
        self.assertIn(("Location", "/game#error=oauth"), headers)
        self.assertEqual(self.redis.data, {})

    def test_login_needs_own_pet_link(self):
        self.readme = README.replace("Alice", "Bob")
        _, headers, _ = self.login()
        self.assertIn(("Location", "/game#error=readme"), headers)

    def test_sync_needs_session_and_json(self):
        self.assertEqual(self.request("POST")[0], 401)
        self.assertEqual(self.request("POST", cookie=self.session(), kind="text/plain")[0], 415)

    def test_sync_shares_position_and_chat(self):
        self.login()
        status, _, data = self.request("POST", cookie=self.session(),
                                       body={"x": 800, "y": 580, "say": "hello"})
        self.assertEqual((status, data["sent"]), (200, True))
        self.assertEqual(data["players"]["Alice"]["x"], 800)
        self.assertEqual(data["chat"][-1]["text"], "hello")
        again = self.request("POST", cookie=self.session(), body={"x": 800, "y": 580, "say": "spam"})[2]
        self.assertFalse(again["sent"])

    def test_sync_ignores_blocked_position_and_drops_idle_players(self):
        self.login()
        self.redis.data["game:players"] = {"Old": json.dumps({"t": time.time() - 60})}
        data = self.request("POST", cookie=self.session(), body={"x": 0, "y": 0})[2]
        self.assertEqual(data["players"], {})
        self.assertEqual(self.redis.data["game:players"], {})
