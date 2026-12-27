"""Draws assets/map.png (original pixel art, 836x471 scaled 2x). Needs Pillow."""
import math, random
from PIL import Image, ImageDraw

random.seed(11)
W, H = 836, 471
R, pick = random.randint, random.choice
OUT = "#2b2a3a"
im = Image.new("RGB", (W, H), "#79b851")
d = ImageDraw.Draw(im)

def blob(x, y, rx, ry, fill, outline=None):
    d.ellipse((x - rx, y - ry, x + rx, y + ry), fill=fill, outline=outline)

def shadow(x, y, rx, ry):
    layer = Image.new("L", (W, H), 0)
    ImageDraw.Draw(layer).ellipse((x - rx, y - ry, x + rx, y + ry), fill=70)
    im.paste((30, 55, 45), (0, 0), layer)

# meadow: soft patches and grass blades
for _ in range(260):
    blob(R(0, W), R(0, H), R(8, 30), R(5, 16), pick(["#74b24e", "#7fbd55", "#72ae4d"]))
for _ in range(2600):
    x, y = R(0, W), R(0, H)
    c = pick(["#5c9a44", "#98cc62", "#66a548"])
    d.line((x - 2, y - 2, x, y, x + 2, y - 3), fill=c)

# roads with ragged earthy edges and rounded stones
ROADS = [(376, -8, 424, 170), (-8, 216, 844, 264), (376, 330, 424, 480), (264, 150, 296, 220),
         (560, 148, 592, 220), (88, 178, 160, 208), (112, 200, 144, 220), (72, 260, 96, 346)]
PLAZA = (300, 160, 500, 340)
for grow, color in ((5, "#8c9a4c"), (2, "#b99a68"), (0, "#d8bd8b")):
    for a, b, c, e in ROADS:
        d.rounded_rectangle((a - grow, b - grow, c + grow, e + grow), 8, fill=color)
    d.rounded_rectangle((PLAZA[0] - grow, PLAZA[1] - grow, PLAZA[2] + grow, PLAZA[3] + grow), 44, fill=color)
for a, b, c, e in ROADS:
    for _ in range((c - a) * (e - b) // 130):
        x, y = R(a + 3, c - 6), R(b + 3, e - 5)
        blob(x, y, R(2, 4), R(1, 3), pick(["#e6cf9f", "#c9ab79", "#e0c794"]))
# paved plaza in rings around the fountain
for y in range(166, 334, 11):
    for x in range(306 + (y // 11 % 2) * 8, 488, 17):
        dx, dy = abs(x + 7 - 400), abs(y + 4 - 250)
        if max(dx - 52, 0) ** 2 + max(dy - 42, 0) ** 2 < 44 ** 2:
            d.rounded_rectangle((x, y, x + 14, y + 8), 3, fill=pick(["#e9dcc0", "#ddcdae", "#d3c2a3"]), outline="#b7a184")

# winding river: sand, foam, two water depths
def river(half, color):
    pts = [(690 + 11 * math.sin(y / 45), y) for y in range(-35, 520, 5)]
    d.polygon([(x - half, y) for x, y in pts] + [(x + half, y) for x, y in reversed(pts)], fill=color)

for half, color in ((36, "#b99a68"), (31, "#e4d3a0"), (27, "#d5f1ee"), (25, "#48aacd"), (16, "#3592bf")):
    river(half, color)
for _ in range(80):
    x, y = R(670, 706), R(0, H)
    d.line((x, y, x + 4, y - 1, x + 8, y), fill="#a9e0ee")

# pond with lilies and pier
blob(62, 372, 48, 34, "#b99a68"); blob(62, 372, 44, 30, "#d5f1ee")
blob(62, 372, 41, 28, "#48aacd"); blob(58, 376, 28, 17, "#3592bf")
for x, y in ((38, 366), (52, 388), (44, 380)):
    blob(x, y, 6, 3, "#4f9e48", "#2f6b3c"); blob(x + 1, y - 1, 2, 2, "#ffb3d1")
d.rectangle((76, 340, 92, 378), fill="#b57d4c", outline=OUT)
for y in range(346, 378, 6):
    d.line((77, y, 91, y), fill="#80522f")

# bridge
d.rectangle((648, 214, 734, 266), fill="#b57d4c")
for x in range(648, 734, 8):
    d.line((x, 214, x, 266), fill="#80522f")
for y in (208, 260):
    d.rectangle((644, y, 738, y + 8), fill="#d29a60", outline=OUT)
    for x in (644, 672, 704, 732):
        d.rectangle((x, y - 7, x + 6, y + 8), fill="#a56c40", outline=OUT)

def free(x, y, pad):
    boxes = ROADS + [PLAZA, (640, 0, 746, H), (10, 332, 116, 412), (80, 140, 184, 215), (222, 56, 338, 165),
                     (516, 52, 636, 160), (108, 265, 232, 352), (445, 290, 630, 455), (226, 290, 296, 350)]
    return not any(a - pad < x < c + pad and b - pad < y < e + pad for a, b, c, e in boxes)

for _ in range(420):  # flowers in little clumps
    x, y = R(4, W - 4), R(4, H - 4)
    if free(x, y, 8):
        color = pick(["#fff4d6", "#ff8fb1", "#c9a0ff", "#ffcb47"])
        for ox, oy in ((0, 0), (6, 2), (2, 6))[:R(1, 3)]:
            for px, py in ((-2, 0), (2, 0), (0, -2), (0, 2)):
                blob(x + ox + px, y + oy + py, 1, 1, color)
            d.point((x + ox, y + oy), fill="#d9822b")

objects = []  # (base y, draw function), painted back to front

def house(cx, base, roof, dark, light):
    def draw():
        shadow(cx + 8, base, 58, 10)
        d.rectangle((cx + 20, base - 88, cx + 32, base - 58), fill="#9a8f8a", outline=OUT)
        d.rectangle((cx - 42, base - 46, cx + 42, base), fill="#f0ddb4", outline=OUT, width=2)
        d.rectangle((cx - 40, base - 9, cx + 40, base - 2), fill="#a9a1a0")
        for x in (cx - 40, cx + 36):
            d.rectangle((x, base - 46, x + 4, base - 9), fill="#8b5a3c")
        top = [(cx - 54, base - 40), (cx - 28, base - 84), (cx + 28, base - 84), (cx + 54, base - 40)]
        d.polygon(top, fill=roof, outline=OUT, width=2)
        for row, y in enumerate(range(base - 76, base - 42, 8)):
            half = 30 + (y - (base - 84)) * 26 // 44
            d.line((cx - half + 3, y, cx + half - 3, y), fill=dark, width=2)
            for x in range(cx - half + 8 + row % 2 * 5, cx + half - 6, 10):
                d.line((x, y - 6, x, y), fill=dark)
        d.line((cx - 27, base - 82, cx + 27, base - 82), fill=light, width=3)
        d.rounded_rectangle((cx - 10, base - 30, cx + 10, base), 9, fill="#9b6238", outline=OUT, width=2)
        d.rectangle((cx - 10, base - 6, cx + 10, base), fill="#9b6238")
        blob(cx + 5, base - 12, 1, 1, "#ffd766")
        for x in (cx - 33, cx + 18):
            d.rectangle((x, base - 32, x + 15, base - 18), fill="#ffd978", outline=OUT, width=2)
            d.line((x + 7, base - 32, x + 7, base - 18), fill=OUT)
            d.rectangle((x - 2, base - 17, x + 17, base - 12), fill="#8b5a3c")
            for i in range(0, 16, 5):
                blob(x + i, base - 17, 2, 2, pick(["#ff6f91", "#fff4d6"]))
    objects.append((base, draw))

house(280, 156, "#d65f4c", "#a83f3c", "#f08a6a")
house(576, 150, "#3f9c9a", "#2c7178", "#69c2b4")
house(170, 344, "#8d6cc0", "#664a96", "#b493dc")

def tree(x, y):
    pine = random.random() < 0.45
    tone = pick([("#2f6d4c", "#43895a", "#62a866")] * 4 + [("#c8628f", "#e584ac", "#f8b1c9"), ("#b9792f", "#dc9c3f", "#f2c25c")])
    def draw():
        shadow(x + 4, y, 19, 6)
        d.rectangle((x - 3, y - 14, x + 3, y), fill="#80522f", outline=OUT)
        if pine:
            for i, w in enumerate((20, 16, 11)):
                b = y - 10 - i * 12
                d.polygon([(x - w, b), (x, b - 22), (x + w, b)], fill=("#2a5f4a", "#347256", "#438862")[i], outline=OUT)
                d.line((x - w + 5, b - 2, x - 1, b - 18), fill="#62a866", width=2)
        else:
            leaves = ((-10, -20, 11), (10, -20, 11), (0, -34, 14), (0, -20, 12))
            for ox, oy, r in leaves:
                blob(x + ox, y + oy, r + 1, r + 1, OUT)
            for ox, oy, r in leaves:
                blob(x + ox, y + oy, r, r, tone[0])
                blob(x + ox - 2, y + oy - 2, r - 3, r - 3, tone[1])
            for _ in range(14):
                blob(x + R(-13, 9), y + R(-42, -20), 2, 1, tone[2])
    objects.append((y, draw))

spots = []
for _ in range(2500):
    x, y = R(8, W - 8), R(20, H + 20)
    edge = x < 70 or x > 744 or y < 80 or y > 420
    if free(x, y - 12, 18) and all(abs(x - a) > 25 or abs(y - b) > 19 for a, b in spots) and (edge or random.random() < 0.08):
        spots.append((x, y))
        tree(x, y)

def stall(x, color):
    def draw():
        shadow(x + 18, 176, 24, 5)
        d.rectangle((x, 158, x + 34, 176), fill="#b57d4c", outline=OUT)
        for i in range(x + 6, x + 32, 7):
            blob(i, 160, 3, 3, pick(["#e5484d", "#ffb347", "#8ac44a"]), OUT)
        for px in (x + 1, x + 31):
            d.rectangle((px, 138, px + 2, 158), fill="#80522f")
        for i in range(6):
            d.rectangle((x - 3 + i * 7, 136, x + 3 + i * 7, 148), fill=color if i % 2 == 0 else "#fff4d6")
            blob(x + i * 7, 148, 3, 3, color if i % 2 == 0 else "#fff4d6")
    objects.append((176, draw))

stall(88, "#d65f4c"); stall(136, "#3f9c9a")

def farm():
    d.rounded_rectangle((462, 310, 610, 408), 6, fill="#8a5a3b", outline=OUT)
    for y in range(326, 405, 18):
        d.line((468, y + 5, 604, y + 5), fill="#6d432c", width=4)
        for x in range(478, 604, 18):
            for ox in (-4, 4, 0):
                blob(x + ox, y - abs(ox) // 2, 4, 4, "#4f9e48", "#2f6b3c")
            blob(x, y + 2, 2, 2, pick(["#ff8c3a", "#e5484d", "#ffd766"]))
    for y in (308, 412):
        d.line((458, y - 5, 614, y - 5), fill="#c9935c", width=3)
        for x in range(458, 615, 26):
            d.rectangle((x - 2, y - 11, x + 2, y + 2), fill="#d29a60", outline=OUT)

objects.append((300, farm))

def fountain():
    shadow(404, 248, 50, 30)
    blob(400, 236, 45, 30, "#8f93a8", OUT); blob(400, 230, 45, 28, "#cfd3dd", OUT)
    blob(400, 230, 36, 21, "#48aacd", "#6d7188"); blob(400, 234, 24, 11, "#3592bf")
    d.rectangle((395, 204, 405, 232), fill="#cfd3dd", outline=OUT)
    blob(400, 204, 15, 6, "#e6e8ef", OUT); blob(400, 202, 10, 3, "#48aacd")
    for s in (-1, 1):
        d.line([(400, 188), (400 + 10 * s, 190), (400 + 18 * s, 202), (400 + 22 * s, 226)], fill="#e8fbff", width=2)
    d.line((400, 188, 400, 202), fill="#e8fbff", width=3)

objects.append((262, fountain))

def lamp(x, y):
    def draw():
        shadow(x + 2, y, 7, 3)
        d.rectangle((x - 1, y - 30, x + 2, y), fill="#3d405b")
        d.rectangle((x - 5, y - 40, x + 6, y - 29), fill="#ffe58a", outline=OUT, width=2)
        d.polygon([(x - 8, y - 39), (x, y - 47), (x + 9, y - 39)], fill="#3d405b")
    objects.append((y, draw))

for spot in ((368, 154), (433, 154), (368, 376), (433, 376), (318, 180), (482, 180), (318, 326), (482, 326)):
    lamp(*spot)

def bench(x, y):
    def draw():
        shadow(x + 15, y + 9, 18, 4)
        for by in (y - 10, y):
            d.rectangle((x, by, x + 30, by + 6), fill="#d29a60", outline=OUT)
        for bx in (x + 2, x + 26):
            d.rectangle((bx, y + 6, bx + 2, y + 10), fill=OUT)
    objects.append((y + 10, draw))

for spot in ((186, 200), (226, 274), (508, 200)):
    bench(*spot)

def campfire():
    blob(260, 320, 17, 9, "#b99a68")
    for x, y in ((246, 318), (252, 327), (265, 328), (275, 321), (270, 312), (251, 312)):
        blob(x, y, 4, 3, "#b9bdc9", OUT)
    d.polygon([(251, 321), (255, 306), (259, 311), (262, 298), (270, 321)], fill="#ff7b39", outline=OUT)
    d.polygon([(256, 321), (261, 307), (265, 321)], fill="#ffe14d")
    for x in (228, 280):
        d.rounded_rectangle((x, 320, x + 16, 328), 4, fill="#9b6238", outline=OUT)

objects.append((328, campfire))
for _, draw in sorted(objects, key=lambda o: o[0]):
    draw()
for x, y in ((688, 70), (699, 80), (686, 352)):  # ducks
    blob(x, y, 7, 4, "#fff4d6", OUT); blob(x + 6, y - 5, 4, 4, "#fff4d6", OUT)
    d.rectangle((x + 10, y - 5, x + 13, y - 3), fill="#ff8c3a")
    d.point((x + 7, y - 6), fill=OUT)
for x, y in ((24, 352), (20, 390), (102, 396), (660, 130), (720, 312), (662, 420)):  # reeds
    for i in (-4, 0, 4):
        d.line((x + i, y, x + i, y - 11 - (i == 0) * 4), fill="#3d7a3a", width=2)
    d.rectangle((x - 1, y - 18, x + 1, y - 12), fill="#80522f")

im.resize((W * 2, H * 2), Image.NEAREST).save("assets/map.png", optimize=True)
