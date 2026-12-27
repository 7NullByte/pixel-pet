import re
from .sprites import SPECIES

DEFAULTS = {"name": "Byte", "species": "cat", "color": "", "theme": "dark",
            "mood_thresholds": {"excited": 40, "happy": 15, "ok": 6, "bored": 3, "sad": 1}}

def validate(cfg):
    for key, allowed in (("species", tuple(SPECIES)), ("theme", ("dark", "light", "neon"))):
        if cfg[key] not in allowed:
            raise ValueError(f"{key}: allowed values are {allowed}")
    color = cfg["color"]
    if color and not re.fullmatch("#[0-9a-fA-F]{6}", color):
        raise ValueError("color: use e.g. ff8800 or leave it empty")
    return cfg
