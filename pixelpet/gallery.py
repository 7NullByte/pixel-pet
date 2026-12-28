import json, os
from . import config, game, world
from .font import pixel_text
from .render import sprite, accessory, render
from .sprites import SPECIES

HEADINGS = ["Quick start", "How it works", "Features", "Parameters", "Pets", "Accessories",
            "Moods", "Growth", "FAQ", "Project layout", "Development", "License", "Self-hosting", "Pet World"]
WEAR = config.ACCESSORIES[2:]  # without "auto" and "none"
SITE = "https://7petpixel.vercel.app/"

def pet(species, x, y, wear="none", mood="happy", scale=1.0):
    state = dict(game.new_state(), stage="adult", mood=mood)
    body = sprite(state, dict(config.DEFAULTS, species=species, accessory=wear))
    return f'<g transform="translate({x} {y}) scale({scale})" shape-rendering="crispEdges">{body}</g>'

def label(x, y, text, size=2, color="#fff7e0"):
    return pixel_text(x, y, text, size, color, center=True)

def title(x, y, text, size):
    return (pixel_text(x + size // 2, y + size // 2, text, size, "#1b1430", True, True)
            + pixel_text(x, y, text, size, "#ffd23f", True, True))

def canvas(name, height, body):
    if 'class="lid"' in body:
        body = "<style>.lid{opacity:0}</style>" + body
    with open(f"docs/{name}.svg", "w", encoding="utf-8") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{height}" viewBox="0 0 900 {height}">'
                f'<defs><pattern id="d" width="24" height="24" patternUnits="userSpaceOnUse"><rect x="10" y="10" width="4" height="4" fill="#fff" opacity=".07"/></pattern></defs>'
                f'<rect width="900" height="{height}" fill="#241b3a"/><rect width="900" height="{height}" fill="url(#d)"/>{body}</svg>')

def logo(x, y, scale):
    with open("assets/logo.svg", encoding="utf-8") as f:
        inner = f.read().split(">", 1)[1].rsplit("</svg>", 1)[0]
    return f'<g transform="translate({x} {y}) scale({scale})">{inner}</g>'

def export_sprites():
    data = {name: "".join(rows).replace("#", "x") for name, (_, rows) in SPECIES.items()}
    colors = {name: color for name, (color, _) in SPECIES.items()}
    with open("assets/sprites.js", "w", encoding="utf-8") as f:
        f.write(f"const SPRITES = {json.dumps(data)};\nconst COLORS = {json.dumps(colors)};\n")

def export_walk():
    with open("assets/walk.js", "w", encoding="utf-8") as f:
        f.write(f"const WALK = {json.dumps(world.WALK, separators=(',', ':'))};\nconst POND = {json.dumps(world.POND)};\n")

def export_options():
    lists = {"species": list(SPECIES), "theme": config.THEMES, "accessory": config.ACCESSORIES,
             "excited": config.EXCITED_FACES, "hide": config.HIDEABLE}
    with open("assets/options.js", "w", encoding="utf-8") as f:
        f.write(f"const LISTS = {json.dumps(lists)};\n")

def build():
    export_sprites()
    export_walk()
    export_options()
    os.makedirs("docs", exist_ok=True)
    slideshow()
    for heading in HEADINGS:
        canvas("title-" + heading.lower().replace(" ", "-"), 64, pixel_text(24, 46, heading, 4, "#ffd23f"))
    parade = "".join(pet(s, -7 + i * 145, 125) for i, s in enumerate(["cat", "fox", "panda", "unicorn", "lion", "alien"]))
    canvas("banner", 300, logo(144, 10, 6) + title(520, 76, "pixel-pet", 9)
           + label(450, 130, "A companion that lives on your GitHub activity") + parade)
    canvas("accessories", 1085, "".join(
        pet("cat", i % 4 * 225 + 18 + 112 * (i // 4 == 5), i // 4 * 175 + 10, w) + label(i % 4 * 225 + 113 + 112 * (i // 4 == 5), i // 4 * 175 + 194, w)
        for i, w in enumerate(WEAR)))
    steps = [("1. You code", "push, review, release"), ("2. We count", "public events only"), ("3. Pet reacts", "mood, XP, level")]
    canvas("how-it-works", 130, "".join(
        f'<rect x="{25 + i * 295}" y="25" width="260" height="80" fill="#30254d"/>'
        + label(155 + i * 295, 60, a, 2, "#ffd23f") + label(155 + i * 295, 88, b, 2)
        for i, (a, b) in enumerate(steps)))
def slideshow():
    names = list(SPECIES)
    total = 2 * len(names)
    frames = "".join(
        f'<g class="f" style="animation-delay:{2 * i}s">{pet(name, 298, -75, scale=1.6)}{label(450, 200, name, 4, "#ffd23f")}</g>'
        for i, name in enumerate(names))
    style = (f"<style>.f{{opacity:0;animation:s {total}s step-end infinite}}"
             f"@keyframes s{{0%{{opacity:1}}{100 / len(names)}%{{opacity:0}}}}</style>")
    canvas("slideshow", 230, style + frames)
