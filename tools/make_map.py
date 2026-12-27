"""Draws assets/map.png (original pixel art, 418x236 scaled 4x). Needs Pillow."""
import random
from PIL import Image, ImageDraw

random.seed(7)
OUT = "#1d3b33"
im = Image.new("RGB", (418, 236), "#58ad5c")
d = ImageDraw.Draw(im)
R = random.randint

for _ in range(2600):
    x, y = R(0, 417), R(0, 235)
    d.line((x, y, x, y - R(0, 2)), fill=random.choice(["#4a9a53", "#6cc068", "#4a9a53"]))

# paths: green kerb first, then cobbles
PATHS = [(188, 0, 212, 80), (0, 108, 417, 132), (150, 80, 250, 170), (188, 170, 212, 235), (132, 76, 148, 108), (280, 74, 296, 108), (44, 88, 80, 104), (56, 104, 72, 108), (36, 132, 48, 172)]
for a, b, c, e in PATHS:
    d.rectangle((a - 3, b - 3, c + 3, e + 3), fill="#b9d8a0", outline="#3f8a4c")
for a, b, c, e in PATHS:
    d.rectangle((a, b, c, e), fill="#d9ccb0")
for y in range(0, 236, 6):
    for x in range(-6 + (y // 6 % 2) * 4, 418, 8):
        cx, cy = x + 3, y + 2
        if any(a <= cx - 3 and cx + 3 <= c and b <= cy - 2 and cy + 2 <= e for a, b, c, e in PATHS):
            d.rectangle((x, y, x + 6, y + 4), fill=random.choice(["#e8dcc0", "#e2d4b6", "#ede3ca"]))

# river on the east side with a bridge
left = [(330 + R(-4, 4), y) for y in range(-10, 260, 18)]
shore = left + [(x + 34, y) for x, y in reversed(left)]
d.polygon(shore, fill="#2b86d0", outline="#8a6a48", width=3)
for _ in range(45):
    x, y = R(337, 354), R(2, 232)
    d.line((x, y, x + 2, y - 1, x + 4, y), fill="#9ad8f5")
d.rectangle((320, 104, 376, 136), fill="#b57a42", outline="#4b2d1c", width=2)
for x in range(326, 374, 7):
    d.line((x, 106, x, 134), fill="#8a5830")
for y in (102, 134):
    d.rectangle((318, y, 378, y + 4), fill="#d09556", outline="#4b2d1c")

def house(x, y, roof, dark):
    d.rectangle((x + 4, y + 26, x + 52, y + 54), fill="#ead9ae", outline="#4b2d1c", width=2)
    d.polygon([(x - 2, y + 30), (x + 28, y - 4), (x + 58, y + 30)], fill=roof, outline=OUT, width=2)
    for i in range(6, 30, 6):
        d.line((x + 28 - i * 0.85, y + i, x + 28 + i * 0.85, y + i), fill=dark)
    d.rectangle((x + 40, y + 2, x + 46, y + 14), fill="#b7bcc0", outline=OUT)
    d.rounded_rectangle((x + 22, y + 36, x + 34, y + 54), 5, fill="#a8652f", outline="#4b2d1c")
    for wx in (x + 9, x + 39, x + 24):
        wy = y + 17 if wx == x + 24 else y + 36
        d.rectangle((wx, wy, wx + 9, wy + 9), fill="#3fa9e8", outline="#4b2d1c")
        d.line((wx + 4, wy, wx + 4, wy + 9), fill="#4b2d1c")

house(112, 22, "#c94a3d", "#96302b")
house(260, 20, "#2b9a95", "#1c6f72")
house(62, 144, "#8a5bb5", "#62408a")

def flower(x, y):
    d.point([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], fill=random.choice(["#fff", "#ff9ccf", "#c59bff", "#ffb347"]))
    d.point((x, y), fill="#ffe14d")

# farm with fence
d.rectangle((232, 152, 308, 204), fill="#7a5134", outline="#4b2d1c")
for y in range(160, 202, 12):
    for x in range(242, 304, 14):
        d.ellipse((x - 4, y - 4, x + 4, y + 3), fill="#3f9a4a", outline=OUT)
        d.point((x, y - 1), fill=random.choice(["#ff5a4d", "#ffb347", "#c59bff"]))
for y in (148, 208):
    d.line((228, y, 312, y), fill="#b57a42", width=2)
    for x in range(228, 313, 12):
        d.rectangle((x - 1, y - 6, x + 2, y + 3), fill="#d09556", outline="#4b2d1c")

# pond
d.ellipse((12, 176, 56, 212), fill="#2b86d0", outline="#b7bcc0", width=3)
for x, y in ((24, 190), (40, 201), (38, 186)):
    d.ellipse((x, y, x + 7, y + 4), fill="#5cc25a", outline=OUT)

# fountain
d.ellipse((179, 101, 221, 128), fill="#aab0b6", outline="#454c58", width=2)
d.ellipse((184, 104, 216, 122), fill="#3fa9e8")
d.rectangle((197, 98, 203, 114), fill="#d5d9dd", outline="#454c58")
d.ellipse((193, 95, 207, 101), fill="#d5d9dd", outline="#454c58")
for dx in (-9, -5, 5, 9):
    d.line((200, 90, 200 + dx, 100 + abs(dx)), fill="#d8f4ff")

for x, y in ((178, 76), (255, 76), (178, 196), (222, 196)):  # lamps
    d.rectangle((x - 1, y - 14, x + 1, y), fill="#2c4a6b")
    d.rectangle((x - 3, y - 20, x + 3, y - 14), fill="#ffe58a", outline="#1f3350")
for x, y in ((84, 96), (116, 138), (268, 138)):  # benches
    d.rectangle((x, y, x + 20, y + 6), fill="#d09556", outline="#4b2d1c")
    d.line((x + 2, y + 6, x + 2, y + 9), fill="#4b2d1c")
    d.line((x + 18, y + 6, x + 18, y + 9), fill="#4b2d1c")

def tree(x, y):
    d.ellipse((x - 9, y + 5, x + 9, y + 11), fill="#3f8a4c")
    d.rectangle((x - 2, y, x + 2, y + 9), fill="#7a5134", outline="#4b2d1c")
    if x % 3:
        for i, w in enumerate((12, 10, 7)):
            top = y - 8 - i * 6
            d.polygon([(x - w, top + 11), (x, top - 3), (x + w, top + 11)], fill=("#1f7a55", "#27906a", "#35a878")[i], outline=OUT)
    else:
        pink = x % 2 == 0
        d.ellipse((x - 11, y - 18, x + 11, y + 2), fill="#f08cc4" if pink else "#35964c", outline=OUT)
        d.ellipse((x - 7, y - 16, x + 3, y - 8), fill="#ffb8dc" if pink else "#55b85a")

trees = [(x + R(-3, 3), y + R(-2, 2)) for x in range(8, 420, 20) for y in (20, 232)]
trees += [(x + R(-3, 3), y + R(-3, 3)) for x, y in ((14, 46), (16, 72), (38, 60), (140, 40), (160, 56), (232, 46), (234, 70),
          (396, 48), (398, 78), (392, 158), (398, 188), (374, 208), (146, 206), (168, 214), (20, 156), (40, 160))]
for x, y in sorted(trees, key=lambda t: t[1]):
    if not any(u - 14 < x < u + 70 and v - 8 < y < v + 90 for u, v in ((112, 22), (260, 20), (62, 144))) and not any(a - 14 < x < c + 14 and b - 6 < y < e + 22 for a, b, c, e in PATHS) and not 316 < x < 376:
        tree(x, y)

for _ in range(260):
    x, y = R(2, 314), R(2, 233)
    if im.getpixel((x, y)) == (88, 173, 92):
        flower(x, y)

# details
def box(x, y, w, h, fill, edge="#4b2d1c"):
    d.rectangle((x, y, x + w, y + h), fill=fill, outline=edge)

for x, color in ((43, "#c94a3d"), (64, "#2b9a95")):  # market stalls
    box(x, 76, 18, 11, "#b57a42")
    for i in range(0, 19, 4):
        box(x + i - 1, 68, 3, 7, color if i % 8 == 0 else "#fff6df", OUT)
    for i in range(3, 17, 4):
        d.ellipse((x + i - 1, 77, x + i + 2, 80), fill=random.choice(["#ff5a4d", "#ffb347", "#ffe14d"]))
box(38, 172, 8, 18, "#b57a42")  # pier
for y in range(175, 190, 4):
    d.line((39, y, 45, y), fill="#8a5830")
for x, y in ((14, 184), (16, 208), (52, 205), (55, 186), (331, 60), (362, 170), (330, 200)):  # reeds
    for i in (-2, 0, 2):
        d.line((x + i, y, x + i, y - 5 - (i == 0) * 2), fill="#2f7a3c")
    d.point((x, y - 8), fill="#7a5134")
for x, y in ((345, 50), (340, 176), (349, 188)):  # ducks
    d.ellipse((x - 4, y, x + 4, y + 4), fill="#ffd93b", outline=OUT)
    box(x + 2, y - 3, 3, 3, "#ffd93b", OUT)
    d.point((x + 6, y - 1), fill="#ff7b39")
# well
box(300, 86, 16, 10, "#aab0b6", "#454c58")
for x in (301, 314):
    box(x, 74, 1, 12, "#7a5134")
d.polygon([(296, 76), (308, 66), (320, 76)], fill="#96302b", outline=OUT)
# windmill
d.polygon([(362, 92), (367, 52), (381, 52), (386, 92)], fill="#ead9ae", outline="#4b2d1c")
box(370, 78, 8, 14, "#a8652f")
d.polygon([(364, 53), (374, 40), (384, 53)], fill="#8a5bb5", outline=OUT)
for dx, dy in ((-18, -18), (18, -18), (-18, 18), (18, 18)):
    d.line((374, 56, 374 + dx, 56 + dy), fill="#4b2d1c", width=2)
    d.line((374 + dx // 3, 56 + dy // 3 + 3, 374 + dx, 56 + dy + 4), fill="#fff6df", width=4)
# tent and campfire
d.polygon([(362, 164), (377, 140), (392, 164)], fill="#ff7b54", outline=OUT)
d.polygon([(372, 164), (377, 148), (382, 164)], fill="#4b2d1c")
for x, y in ((134, 156), (142, 152), (150, 156), (148, 163), (136, 163)):
    d.ellipse((x - 2, y - 2, x + 2, y + 1), fill="#aab0b6", outline="#454c58")
d.polygon([(137, 161), (142, 146), (147, 161)], fill="#ff7b39")
d.polygon([(140, 161), (142, 152), (145, 161)], fill="#ffe14d")
for x, y in ((122, 158), (156, 158)):
    box(x, y, 8, 4, "#7a5134")
# haystacks, barrels, crates
for x, y in ((316, 158), (318, 190)):
    d.pieslice((x - 8, y - 8, x + 8, y + 10), 180, 360, fill="#f2c14e", outline="#8a5830")
for x, y in ((116, 66), (122, 68), (258, 64), (66, 190)):
    box(x, y, 5, 8, "#a8652f")
    d.line((x, y + 3, x + 5, y + 3), fill="#454c58")
# signpost
box(172, 92, 1, 12, "#7a5134")
box(165, 88, 15, 6, "#d09556")
# rocks, mushrooms, tufts on free grass
grass = (88, 173, 92)
for i in range(130):
    x, y = R(4, 410), R(6, 228)
    if all(im.getpixel((x + a, y + b)) == grass for a in (-4, 0, 4) for b in (-4, 0, 3)):
        if i % 3 == 0:
            d.ellipse((x - 3, y - 2, x + 3, y + 2), fill="#aab0b6", outline="#454c58")
        elif i % 3 == 1:
            box(x - 1, y, 2, 3, "#fff6df", OUT)
            d.pieslice((x - 4, y - 3, x + 4, y + 3), 180, 360, fill="#e0453a", outline=OUT)
        else:
            d.ellipse((x - 4, y - 3, x + 4, y + 3), fill="#35964c", outline=OUT)
            d.point([(x - 1, y - 1), (x + 2, y)], fill="#ff5a4d")

im.resize((1672, 944), Image.NEAREST).save("assets/map.png", optimize=True)
