import json
import unittest
from pathlib import Path
from unittest.mock import patch

from api.pet import build
from pixelpet import store, world

ROOT = Path(__file__).resolve().parent.parent


class FixTests(unittest.TestCase):
    def test_failed_read_does_not_overwrite_progress(self):
        calls = []

        def command(*args):
            calls.append(args[0])
            if args[0] == "GET":
                raise store.StoreError("timeout")

        with patch.object(store, "command", command):
            self.assertIn("<svg", build("user=x", lambda source: []))
        self.assertEqual(calls, ["GET"])

    def test_saved_pets_expire(self):
        with patch.object(store, "command") as command:
            store.save("X", {})
        command.assert_called_once_with("SET", "pet:x", "{}", "EX", store.KEEP_SECONDS)

    def test_chat_filter(self):
        clean = "good night knight from Nigeria"
        self.assertEqual(world.clean(clean), clean)
        self.assertEqual(world.clean("fuuuck n1gg4"), "*** ***")

    def test_browser_walk_area_matches_server(self):
        lines = (ROOT / "assets/walk.js").read_text(encoding="utf-8").splitlines()
        walk, pond = (json.loads(line.split("= ", 1)[1].rstrip(";")) for line in lines)
        self.assertEqual(walk, [list(r) for r in world.WALK])
        self.assertEqual(pond, list(world.POND))

    def test_readme_graphics_hide_eyelids(self):
        for path in (ROOT / "docs").glob("*.svg"):
            text = path.read_text(encoding="utf-8")
            if 'class="lid"' in text:
                self.assertIn(".lid{opacity:0}", text, path.name)
