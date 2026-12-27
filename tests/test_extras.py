import unittest, xml.dom.minidom
from datetime import date, timedelta
from pixelpet import config, game
from api.pet import build

EV = [{"id": "1", "type": "PushEvent", "created_at": "2026-12-27T02:00:00Z"}]

class ExtrasTest(unittest.TestCase):
    def test_hide_battle_team(self):
        for q in ("user=a&hide=achievements,xp,season", "user=a&vs=b", "user=a&vs=b&stats=off", "team=o/r"):
            xml.dom.minidom.parseString(build(q, fetch=lambda u: EV))
        for q in ("user=a&hide=zzz", "team=../x", "team=o/.."):
            with self.assertRaises(ValueError):
                build(q, fetch=lambda u: EV)

class CalendarTest(unittest.TestCase):
    def test_week_and_streak(self):
        today = date(2026, 12, 27)
        calendar = {today - timedelta(days=i): n for i, n in enumerate([0, 5, 3, 2, 0, 1, 1, 9])}
        s = game.use_calendar(game.new_state(), calendar, config.DEFAULTS, today)
        self.assertEqual((s["week"], s["streak"], s["mood"]), (12, 3, "ok"))
