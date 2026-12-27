import os
from datetime import datetime, timezone
from . import config, game, gallery
from .render import render
from .sprites import SPECIES, FACES

def demo(name, cfg, **values):
    s = game.new_state()
    s.update({"stage": "adult", "level": 5, **values})
    s["xp"] = 50 * (s["level"] - 1) ** 2 + 220
    s["week"] = {"excited": 48, "happy": 22, "ok": 9, "bored": 4, "sad": 1, "sleep": 0}[s["mood"]]
    with open(f"examples/{name}.svg", "w", encoding="utf-8") as f:
        f.write(render(s, cfg, datetime(2026, 6, 1, 12, tzinfo=timezone.utc)))

def main():
    gallery.build()
    cfg = dict(config.DEFAULTS)
    os.makedirs("examples", exist_ok=True)
    for stage, level in (("egg", 1), ("baby", 2), ("adult", 5), ("legend", 10)):
        demo(f"stage-{stage}", cfg, stage=stage, level=level, mood="happy")
    for species in SPECIES:
        demo(f"pet-{species}", dict(cfg, species=species, name=species), mood="happy")
    for mood in FACES:
        demo(f"mood-{mood}", cfg, mood=mood)

main()
