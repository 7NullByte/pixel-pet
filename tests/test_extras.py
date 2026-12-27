import unittest, xml.dom.minidom
from datetime import date, datetime, timedelta
from pixelpet import config, game, tz
from api.pet import build

EV = [{"id": "1", "type": "PushEvent", "created_at": "2026-12-27T02:00:00Z"}]

class ExtrasTest(unittest.TestCase):
    def test_hide_battle_team(self):
        for q in ("user=a&hide=achievements,progress,xp,season", "user=a&vs=b", "user=a&vs=b&stats=off", "team=o/r"):
            xml.dom.minidom.parseString(build(q, fetch=lambda u: EV))
        for q in ("user=a&hide=zzz", "team=../x", "team=o/.."):
            with self.assertRaises(ValueError):
                build(q, fetch=lambda u: EV)

class NewFeaturesTest(unittest.TestCase):
    def test_demo_needs_no_github(self):
        def fetch(u):
            raise AssertionError("demo must not call GitHub")
        for stage in ("egg", "baby", "adult", "legend"):
            xml.dom.minidom.parseString(build(f"demo={stage}&mood=sad&species=auto", fetch=fetch))
        for q in ("demo=god", "demo=adult&mood=zzz", "demo=adult&theme=zzz"):
            with self.assertRaises(ValueError):
                build(q, fetch=fetch)

    def test_new_options(self):
        for q in ("theme=retro", "theme=candy&accessory=wizard", "species=octopus&accessory=santa",
                  "species=bee&accessory=shades", "accessory=eyepatch&theme=sunset"):
            xml.dom.minidom.parseString(build("user=a&" + q, fetch=lambda u: EV))

    def test_every_accessory_has_a_drawing(self):
        for wear in ("bow", "crown", "glasses", "tophat", "headphones", "flower", "halo", "scarf", "partyhat", "cap",
                     "monocle", "wizard", "santa", "shades", "eyepatch", "chef", "graduate", "cowboy", "viking", "antenna", "tie", "medal", "mustache"):
            svg = build(f"demo=adult&accessory={wear}", fetch=lambda u: EV)
            xml.dom.minidom.parseString(svg)
            for round_shape in ("<circle", "<ellipse", "<text", "rx="):
                self.assertNotIn(round_shape, svg)

class FaceTest(unittest.TestCase):
    def test_excited_face_is_only_for_custom_pets(self):
        pet = "species=custom&pet=" + "." * 70 + "o" * 70
        card = lambda q: build(q, fetch=lambda u: EV)
        for face in config.EXCITED_FACES:
            xml.dom.minidom.parseString(card(f"demo=adult&mood=excited&{pet}&excited={face}"))
        self.assertNotEqual(card(f"demo=adult&mood=excited&{pet}&excited=love"), card(f"demo=adult&mood=excited&{pet}"))
        self.assertEqual(card("demo=adult&mood=excited&excited=love"), card("demo=adult&mood=excited"))
        self.assertEqual(card(f"demo=adult&mood=sad&{pet}&excited=love"), card(f"demo=adult&mood=sad&{pet}"))
        with self.assertRaises(ValueError):
            card("demo=adult&excited=zzz")

class CalendarTest(unittest.TestCase):
    def test_week_and_streak(self):
        today = date(2026, 12, 27)
        calendar = {today - timedelta(days=i): n for i, n in enumerate([0, 5, 3, 2, 0, 1, 1, 9])}
        s = game.use_calendar(game.new_state(), calendar, config.DEFAULTS, today)
        self.assertEqual((s["week"], s["streak"], s["mood"]), (12, 3, "ok"))

class TimezoneTest(unittest.TestCase):
    def test_order(self):
        when = datetime(2026, 12, 27, 12)
        hours = lambda html: tz.from_profile(html).utcoffset(when).total_seconds() / 3600
        self.assertEqual(hours('aria-label="Home location: Gdańsk, Poland"'), 1)
        self.assertEqual(hours('aria-label="Home location: Japan" data-hours-ahead-of-utc="1.0"'), 9)
        self.assertEqual(hours('aria-label="Home location: Mars" data-hours-ahead-of-utc="-5.0"'), -5)
        self.assertEqual(hours(""), 1)
