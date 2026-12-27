import unittest
from pixelpet import world

class WorldTest(unittest.TestCase):
    def test_rules(self):
        for bad in ("kurwa", "K U R W A", "ch.u.j", "fuuuck", "sh1t"):
            self.assertIn("***", world.clean(bad), bad)
        self.assertEqual(world.clean("hey, going to the bridge?"), "hey, going to the bridge?")
        self.assertEqual(world.clean("wejdz na http://x.y"), "wejdz na [link]")
        self.assertTrue(world.walkable(800, 580))
        self.assertFalse(world.walkable(800, 460))
        self.assertTrue(world.walkable(560, 380))
        md = '<img src="https://a.app/api/pet?user=Bob&amp;species=dog">'
        self.assertEqual(world.pet_link(md, "bob")["species"], "dog")
        self.assertIsNone(world.pet_link(md, "eve"))
        self.assertEqual(world.verify(world.sign("bob", "k"), "k"), "bob")
        self.assertIsNone(world.verify(world.sign("bob", "k"), "other"))
