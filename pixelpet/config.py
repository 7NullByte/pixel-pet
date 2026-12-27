import re
from .sprites import SPECIES

DEFAULTS = {"name": "Bajt", "species": "cat", "color": "", "theme": "dark", "lang": "pl",
            "mood_thresholds": {"excited": 40, "happy": 15, "ok": 6, "bored": 3, "sad": 1}}

def validate(cfg):
    for key, allowed in (("species", tuple(SPECIES)), ("theme", ("dark", "light", "neon")),
                         ("lang", ("pl", "en"))):
        if cfg[key] not in allowed:
            raise ValueError(f"{key}: dozwolone wartości to {allowed}")
    color = cfg["color"]
    if color and not re.fullmatch("#[0-9a-fA-F]{6}", color):
        raise ValueError("color: podaj np. #ff8800 albo zostaw puste")
    return cfg
