from html import escape
from functools import lru_cache
from pathlib import Path
from .font import pixel_text
from datetime import datetime, timezone
from .sprites import SPECIES, EGG, FACES

THEMES = {"dark": ("#0d1117", "#c9d1d9", "#30363d"), "light": ("#ffffff", "#24292f", "#d0d7de"),
          "neon": ("#12002b", "#00f5d4", "#f15bb5"),
          "ocean": ("#03253a", "#caf0f8", "#0077b6"), "forest": ("#14281d", "#d8f3dc", "#40916c"),
          "transparent": ("none", "#8b949e", "#8b949e"),
          "sunset": ("#2d1b3d", "#ffd6a5", "#ff7b54"), "candy": ("#ffe5f1", "#6a2c70", "#ff8fc7"),
          "retro": ("#9bbc0f", "#0f380f", "#306230")}
MOODS = {"excited": ("#ff6ac1", 0.4, "translateY(-14px)"), "happy": ("#7ee787", 0.7, "translateY(-8px)"),
         "ok": ("#79c0ff", 1.5, "translateY(-4px)"), "bored": ("#d2a8ff", 3.0, "translateX(9px)"),
         "sad": ("#6e9bd1", 2.5, "translateY(3px)"), "sleep": ("#8b949e", 3.5, "translateY(2px)")}
TEXT = {"excited": "excited!", "happy": "happy", "ok": "calm", "bored": "bored", "sad": "sad",
        "sleep": "sleeping", "level": "Level", "streak": "Day streak", "week": "7-day activity"}
ASSETS = Path(__file__).resolve().parent.parent / "assets"

@lru_cache(maxsize=None)
def art(path):
    """Shapes of a pixel drawing from assets/, without its outer <svg> tag."""
    return (ASSETS / f"{path}.svg").read_text(encoding="utf-8").split(">", 1)[1].rsplit("</svg>", 1)[0]

def stamp(path, x, y, scale, attrs=""):
    """Lay one SVG drawing over the card."""
    return f'<g transform="translate({x} {y}) scale({scale})"><g{attrs}>{art(path)}</g></g>'

def effects(mood):
    fx = ' class="fx"'
    if mood == "excited":
        return "".join(stamp("effects/spark", x, y, 3, fx) for x, y in ((12, 26), (162, 20), (168, 88), (8, 100)))
    if mood == "happy":
        return "".join(stamp("effects/heart", x, y, 3, fx) for x, y in ((12, 24), (159, 40)))
    if mood == "sad":
        return (stamp("effects/cloud", 30, 9, 3)
                + "".join(stamp("effects/drop", x, 27, 3, fx) for x in (36, 48, 60)))
    if mood == "bored":
        return f'<g class="fx">{pixel_text(156, 44, "...", 2, "#8b949e")}</g>'
    if mood == "sleep":
        return f'<g class="fx">{pixel_text(132, 36, "z Z z", 1, "#8b949e")}</g>'
    return ""

def sprite(state, cfg):
    mood, stage = state["mood"], state["stage"]
    if cfg["species"] == "custom":
        code = cfg["pet"].replace("x", "#")
        color, rows = "#f4a259", [code[i:i + 14] for i in range(0, 140, 14)]
    else:
        color, rows = SPECIES[cfg["species"]]
    color = cfg.get("color") or color
    grid = [list(r) for r in (EGG if stage == "egg" else rows)]
    if stage != "egg" and cfg["face"] == "on":
        for part in FACES[mood]:
            for y, xs in part:
                for x in xs:
                    grid[y][x] = "#"
    size = {"egg": 8, "baby": 7, "adult": 9, "legend": 10}[stage]
    left, top = 95 - size * 7, 148 - size * 10
    fills = {"#": "#1f2328", "o": color, "d": "#57606a", "w": "#ffffff"}
    out = "".join(f'<rect x="{left + x * size}" y="{top + y * size}" width="{size}" height="{size}" fill="{fills[c]}"/>'
                  for y, row in enumerate(grid) for x, c in enumerate(row) if c != ".")
    if stage == "egg":
        return out
    if cfg["face"] == "on" and mood != "sleep":
        out += '<g class="lid">' + "".join(
            f'<rect x="{left + x * size}" y="{top + y * size}" width="{size}" height="{size}" fill="{color}"/>'
            for y, xs in FACES[mood][0] if y == 4 for x in xs) + "</g>"
    wear = cfg["accessory"]
    if wear == "auto":
        wear = {"adult": "bow", "legend": "crown"}.get(stage, "none")
    return out + accessory(wear, left, top, size)

def accessory(wear, left, top, size):
    # every accessory is a drawing on the pet's own pixel grid: assets/accessories/<name>.svg
    return "" if wear == "none" else stamp(f"accessories/{wear}", left, top, size)

def season(now):
    out = ""
    if now.month in (12, 1, 2):
        out += "".join(stamp("effects/snow", 12 + i * 23, 8, 3, f' class="snow" style="animation-delay:-{i * .7:.1f}s"') for i in range(8))
    if now.month == 10:
        out += stamp("effects/pumpkin", 10, 150, 3)
    if now.hour >= 22 or now.hour < 6:
        out += stamp("effects/moon", 164, 10, 3)
    return out

def frame(width, bg, line):
    """Card background with stepped pixel corners."""
    w = width
    return (f'<path shape-rendering="crispEdges" fill="{bg}" stroke="{line}" stroke-width="2" '
            f'd="M9 1H{w - 9}V5H{w - 5}V9H{w - 1}V171H{w - 5}V175H{w - 9}V179H9V175H5V171H1V9H5V5H9z"/>')

def render(state, cfg, now=None):
    now = now or datetime.now(timezone.utc)
    hide = set(cfg.get("hide", "").split(","))
    bg, fg, line = THEMES[cfg["theme"]]
    t, (accent, speed, move) = TEXT, MOODS[state["mood"]]
    level = state["level"]
    low, high = 50 * (level - 1) ** 2, 50 * level ** 2
    bar = max(0, min(240, round(240 * (state["xp"] - low) / (high - low))))
    width = 480 if cfg["stats"] == "on" else 190
    name = str(cfg["name"])
    level_text = " · ".join(x for k, x in (("level", f'{t["level"]} {level}'), ("xp", f'XP {state["xp"]}/{high}')) if k not in hide)
    lines = [(k, y, x) for k, y, x in (("mood", 60, t[state["mood"]]), ("level", 86, level_text),
             ("streak", 124, f'{t["streak"]}: {state["streak"]}'), ("week", 144, f'{t["week"]}: {state["week"]}'))
             if x and (k == "level" or k not in hide)]
    panel = "".join(pixel_text(200, y, x, 2, fg) for _, y, x in lines)
    if "name" not in hide:
        panel += pixel_text(200, 38, name, 3 if len(name) <= 14 else 2, fg)
    if "xp" not in hide:
        panel += (f'<rect x="200" y="94" width="240" height="8" fill="{line}"/>'
                  f'<rect x="200" y="94" width="{bar}" height="8" fill="{accent}"/>')
    extras = ("" if "effects" in hide else effects(state["mood"])) + ("" if "season" in hide else season(now))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width * 2}" height="360" viewBox="0 0 {width} 180">
<title>{escape(str(cfg["name"]))}</title>
<style>
.pet{{animation:move {speed}s steps(4) infinite}}.fx{{animation:blink 1.6s step-end infinite}}
.lid{{opacity:0;animation:lid 4s step-end infinite}}@keyframes lid{{92%{{opacity:1}}96%{{opacity:0}}}}
.snow{{animation:fall 5s steps(40) infinite}}@keyframes fall{{to{{transform:translateY(52px)}}}}
@keyframes move{{50%{{transform:{move}}}}}@keyframes blink{{50%{{opacity:.25}}}}</style>
{frame(width, bg, line)}
<g class="pet" shape-rendering="crispEdges">{sprite(state, cfg)}</g>{extras}
{panel if cfg["stats"] == "on" else ""}
</svg>
'''
