import os
from . import config, game
from .render import sprite, accessory, render
from .sprites import SPECIES

WEAR = ["bow", "crown", "glasses", "tophat", "headphones", "flower", "halo", "scarf", "partyhat", "cap", "monocle"]
SITE = "https://7petpixel.vercel.app/"

def pet(species, x, y, wear="none", mood="happy", scale=1.0):
    state = dict(game.new_state(), stage="adult", mood=mood)
    body = sprite(state, dict(config.DEFAULTS, species=species, accessory=wear))
    return f'<g transform="translate({x} {y}) scale({scale})" shape-rendering="crispEdges">{body}</g>'

def label(x, y, text, size=16, color="#fff7e0"):
    return f'<text x="{x}" y="{y}" text-anchor="middle" font-family="monospace" font-size="{size}" font-weight="bold" fill="{color}">{text}</text>'

def canvas(name, height, body):
    with open(f"docs/{name}.svg", "w", encoding="utf-8") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{height}" viewBox="0 0 900 {height}">'
                f'<rect width="900" height="{height}" rx="20" fill="#241b3a"/>{body}</svg>')

def build():
    os.makedirs("docs", exist_ok=True)
    os.makedirs("pets", exist_ok=True)
    parade = "".join(pet(s, 20 + i * 145, 125) for i, s in enumerate(["cat", "fox", "panda", "unicorn", "lion", "alien"]))
    canvas("banner", 300, label(450, 80, "pixel-pet", 64, "#ffd23f")
           + label(450, 115, "A companion that lives on your GitHub activity", 20) + parade)
    canvas("accessories", 540, "".join(
        pet("cat", i % 4 * 225 + 18, i // 4 * 175, w) + label(i % 4 * 225 + 113, i // 4 * 175 + 172, w)
        for i, w in enumerate(WEAR)))
    steps = [("1. You code", "push, review, release"), ("2. We count", "public events only"), ("3. Pet reacts", "mood, XP, level")]
    canvas("how-it-works", 130, "".join(
        f'<rect x="{25 + i * 295}" y="25" width="260" height="80" rx="12" fill="#30254d"/>'
        + label(155 + i * 295, 58, a, 18, "#ffd23f") + label(155 + i * 295, 86, b, 14)
        for i, (a, b) in enumerate(steps)))
    names = list(SPECIES)
    for i, name in enumerate(names):
        with open(f"pets/{name}.md", "w", encoding="utf-8") as f:
            f.write(f'<div align="center">\n\n{carousel(names, i, "", "../examples/")}\n\n[Back to README](../README.md) · [Use this pet]({SITE}#species={name})\n\n</div>\n')

def carousel(names, i, pages, images):
    name, prev, nxt = names[i], names[i - 1], names[(i + 1) % len(names)]
    return (f"### {name.title()}\n\n![{name}]({images}pet-{name}.svg)\n\n"
            f"[◀ {prev}]({pages}{prev}.md) &nbsp; **{i + 1} / {len(names)}** &nbsp; [{nxt} ▶]({pages}{nxt}.md)")
