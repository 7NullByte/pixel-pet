import unittest, xml.dom.minidom
from datetime import datetime, timezone
from pixelpet import config, game
from pixelpet.render import render
from api.pet import build
from pixelpet.sprites import SPECIES, FACES

NOW = datetime(2026, 12, 27, 12, tzinfo=timezone.utc)
CFG = dict(config.DEFAULTS)
EV = [{"id": "1", "type": "PushEvent", "created_at": "2026-12-27T10:00:00Z"}]

class GameTest(unittest.TestCase):
    def test_xp_not_counted_twice(self):
        s = game.new_state()
        game.update(s, EV, CFG, NOW)
        game.update(s, EV, CFG, NOW)
        self.assertEqual((s["xp"], s["streak"]), (10, 1))

    def test_duplicate_malformed_and_future_events_are_ignored(self):
        future = dict(EV[0], id="future", created_at="2026-12-28T10:00:00Z")
        duplicate = dict(EV[0])
        malformed = {"id": "broken", "type": "PushEvent"}
        state = game.update(game.new_state(), [EV[0], duplicate, future, malformed, None], CFG, NOW)
        self.assertEqual(state["xp"], 10)
        self.assertEqual(state["week"], 1)
        self.assertEqual(state["streak"], 1)
        self.assertEqual(state["seen"], ["1"])

    def test_old_events_do_not_count_toward_week(self):
        old = dict(EV[0], id="old", created_at="2026-12-19T10:00:00Z")
        state = game.update(game.new_state(), [old], CFG, NOW)
        self.assertEqual(state["week"], 0)
        self.assertEqual(state["streak"], 0)

    def test_moods(self):
        for n, mood in ((0, "sleep"), (1, "sad"), (3, "bored"), (6, "ok"), (15, "happy"), (40, "excited")):
            events = [dict(EV[0], id=str(i)) for i in range(n)]
            self.assertEqual(game.update(game.new_state(), events, CFG, NOW)["mood"], mood)

    def test_link_params(self):
        svg = build("user=octocat&species=fox&name=Rudy", fetch=lambda u: EV)
        self.assertIn("Rudy", svg)
        for bad in ("", "user=a/b", "user=a&species=zzz", "user=a&color=red"):
            with self.assertRaises(ValueError):
                build(bad, fetch=lambda u: EV)

    def test_options(self):
        for wear in ("none", "bow", "crown", "glasses", "tophat", "headphones", "flower", "halo", "scarf", "partyhat", "cap", "monocle"):
            svg = build(f"user=a&accessory={wear}&stats=off&theme=ocean", fetch=lambda u: EV)
            self.assertEqual(xml.dom.minidom.parseString(svg).documentElement.getAttribute("width"), "380")

    def test_query_limits(self):
        for query in ("x" * 4097, "&".join(f"p{i}=x" for i in range(41))):
            with self.assertRaises(ValueError):
                build(query, fetch=lambda u: EV)

    def test_custom_pet(self):
        code = "." * 70 + "o" * 70
        self.assertIn("<rect", build(f"user=a&species=custom&pet={code}&face=off", fetch=lambda u: EV))
        with self.assertRaises(ValueError):
            build("user=a&species=custom&pet=abc", fetch=lambda u: EV)

    def test_all_variants_render(self):
        for species in SPECIES:
            for stage in ("egg", "baby", "adult", "legend"):
                for mood in FACES:
                    self.assertTrue(all(len(r) == 14 for r in SPECIES[species][1]))
                    s = dict(game.new_state(), stage=stage, mood=mood)
                    xml.dom.minidom.parseString(render(s, dict(CFG, species=species, name="<x&>")))

if __name__ == "__main__":
    unittest.main()
