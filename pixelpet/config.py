import re
from .sprites import SPECIES

DEFAULTS = {"name": "Byte", "species": "cat", "color": "", "theme": "dark", "accessory": "auto", "stats": "on", "pet": "", "face": "on", "hide": "", "excited": "classic",
            "mood_thresholds": {"excited": 40, "happy": 15, "ok": 6, "bored": 3, "sad": 1}}

EXCITED_FACES = ("classic", "wink", "stars", "love", "tongue", "bigeyes", "cool", "grin", "shock")
HIDEABLE = ("name", "mood", "level", "xp", "streak", "week", "effects", "season")
RETIRED = ("achievements", "progress")

def validate(cfg):
    for key, allowed in (("species", (*SPECIES, "custom")), ("face", ("on", "off")), ("theme", ("dark", "light", "neon", "ocean", "forest", "transparent", "sunset", "candy", "retro")),
                         ("accessory", ("auto", "none", "bow", "crown", "glasses", "tophat", "headphones",
                                       "flower", "halo", "scarf", "partyhat", "cap", "monocle",
                                       "wizard", "santa", "shades", "eyepatch",
                                       "chef", "graduate", "cowboy", "viking", "antenna", "tie", "medal", "mustache")),
                         ("excited", EXCITED_FACES),
                         ("stats", ("on", "off"))):
        if cfg[key] not in allowed:
            raise ValueError(f"{key}: allowed values are {allowed}")
    if cfg["species"] == "custom" and not re.fullmatch("[.xodw]{140}", cfg["pet"]):
        raise ValueError("pet: draw your pet in the builder to get a valid code")
    hidden = set(filter(None, cfg["hide"].split(",")))
    if hidden - set(HIDEABLE) - set(RETIRED):
        raise ValueError(f"hide: allowed values are {HIDEABLE}")
    color = cfg["color"]
    if color and not re.fullmatch("#[0-9a-fA-F]{6}", color):
        raise ValueError("color: use e.g. ff8800 or leave it empty")
    return cfg
