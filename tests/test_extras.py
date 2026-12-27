import unittest, xml.dom.minidom
from api.pet import build

EV = [{"id": "1", "type": "PushEvent", "created_at": "2026-12-27T02:00:00Z"}]

class ExtrasTest(unittest.TestCase):
    def test_hide_battle_team(self):
        for q in ("user=a&hide=achievements,xp,season", "user=a&vs=b", "user=a&vs=b&stats=off", "team=o/r"):
            xml.dom.minidom.parseString(build(q, fetch=lambda u: EV))
        for q in ("user=a&hide=zzz", "team=../x", "team=o/.."):
            with self.assertRaises(ValueError):
                build(q, fetch=lambda u: EV)
