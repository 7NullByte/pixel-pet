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

# Map is 836x471 here and doubled on save: game coordinates = these x 2
# GRASS: patches and blades over the whole map
for _ in range(260):
    blob(R(0, W), R(0, H), R(8, 30), R(5, 16), pick(["#74b24e", "#7fbd55", "#72ae4d"]))
for _ in range(2600):
    x, y = R(0, W), R(0, H)
    c = pick(["#5c9a44", "#98cc62", "#66a548"])
    d.line((x - 2, y - 2, x, y, x + 2, y - 3), fill=c)

# ROADS: north, west-east main road, south, red house path, teal house path,
# market square, market link, pond path (in this order)
# PLAZA: paved square in the center
ROADS = [(376, -8, 424, 170), (-8, 216, 844, 264), (376, 330, 424, 480), (264, 150, 296, 220),
         (560, 148, 592, 220), (88, 178, 160, 208), (112, 200, 144, 220), (72, 260, 96, 346)]
PLAZA = (300, 160, 500, 340)
for grow, color in ((5, "#8c9a4c"), (2, "#b99a68"), (0, "#d8bd8b")):
    for a, b, c, e in ROADS:
        d.rounded_rectangle((a - grow, b - grow, c + grow, e + grow), 8, fill=color)
    d.rounded_rectangle((PLAZA[0] - grow, PLAZA[1] - grow, PLAZA[2] + grow, PLAZA[3] + grow), 44, fill=color)
for a, b, c, e in ROADS:
    for y in range(b + 3, e - 7, 10):
        for x in range(a + 3 + (y // 10 % 2) * 7, c - 11, 15):
            if random.random() < 0.62:
                d.rounded_rectangle((x, y, x + 11, y + 7), 3, fill=pick(["#d2b282", "#dfc497", "#cfae7c"]), outline="#bd9d6e")
                d.line((x + 2, y + 1, x + 8, y + 1), fill="#ecd7ac")
for a, b, c, e in ROADS:
    for _ in range((c - a) * (e - b) // 130):
        x, y = R(a + 3, c - 6), R(b + 3, e - 5)
        blob(x, y, R(2, 4), R(1, 3), pick(["#e6cf9f", "#c9ab79", "#e0c794"]))
for y in range(166, 334, 11):
    for x in range(306 + (y // 11 % 2) * 8, 488, 17):
        dx, dy = abs(x + 7 - 400), abs(y + 4 - 250)
        if max(dx - 52, 0) ** 2 + max(dy - 42, 0) ** 2 < 44 ** 2:
            d.rounded_rectangle((x, y, x + 14, y + 8), 3, fill=pick(["#e9dcc0", "#ddcdae", "#d3c2a3"]), outline="#b7a184")

# RIVER: east side, top to bottom
def river(half, color):
    pts = [(690 + 11 * math.sin(y / 45), y) for y in range(-35, 520, 5)]
    d.polygon([(x - half, y) for x, y in pts] + [(x + half, y) for x, y in reversed(pts)], fill=color)

for half, color in ((36, "#b99a68"), (31, "#e4d3a0"), (27, "#d5f1ee"), (25, "#48aacd"), (16, "#3592bf")):
    river(half, color)
for _ in range(80):
    x, y = R(670, 706), R(0, H)
    d.line((x, y, x + 4, y - 1, x + 8, y), fill="#a9e0ee")

# POND with water lilies and wooden pier: bottom left
blob(62, 372, 48, 34, "#b99a68"); blob(62, 372, 44, 30, "#d5f1ee")
blob(62, 372, 41, 28, "#48aacd"); blob(58, 376, 28, 17, "#3592bf")
for x, y in ((38, 366), (52, 388), (44, 380)):
    blob(x, y, 6, 3, "#4f9e48", "#2f6b3c"); blob(x + 1, y - 1, 2, 2, "#ffb3d1")
d.rectangle((76, 340, 92, 378), fill="#b57d4c", outline=OUT)
for y in range(346, 378, 6):
    d.line((77, y, 91, y), fill="#80522f")

# BRIDGE: where the main road crosses the river
d.rectangle((648, 214, 734, 266), fill="#b57d4c")
for x in range(648, 734, 8):
    d.line((x, 214, x, 266), fill="#80522f")
for y in (208, 260):
    d.rectangle((644, y, 738, y + 8), fill="#d29a60", outline=OUT)
    for x in (644, 672, 704, 732):
        d.rectangle((x, y - 7, x + 6, y + 8), fill="#a56c40", outline=OUT)

def free(x, y, pad):
    boxes = ROADS + [PLAZA, (640, 0, 746, H), (10, 332, 116, 412), (80, 140, 184, 215), (222, 56, 338, 165),
                     (516, 52, 636, 160), (108, 265, 232, 352), (478, 290, 660, 455), (728, 40, 812, 170), (738, 290, 820, 345), (608, 165, 648, 212), (226, 290, 296, 350)]
    return not any(a - pad < x < c + pad and b - pad < y < e + pad for a, b, c, e in boxes)

# FLOWERS: scattered on free grass
for _ in range(420):
    x, y = R(4, W - 4), R(4, H - 4)
    if free(x, y, 8):
        color = pick(["#fff4d6", "#ff8fb1", "#c9a0ff", "#ffcb47"])
        for ox, oy in ((0, 0), (6, 2), (2, 6))[:R(1, 3)]:
            for px, py in ((-2, 0), (2, 0), (0, -2), (0, 2)):
                blob(x + ox + px, y + oy + py, 1, 1, color)
            d.point((x + ox, y + oy), fill="#d9822b")

objects = []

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

# RED HOUSE: top, left of the north road
house(280, 156, "#d65f4c", "#a83f3c", "#f08a6a")
# TEAL HOUSE: top, right of the north road
house(576, 150, "#3f9c9a", "#2c7178", "#69c2b4")
# PURPLE HOUSE: bottom left, next to the pond
house(170, 344, "#8d6cc0", "#664a96", "#b493dc")

# TREES: pines and round trees, mostly along the map edges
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
    if free(x, y - 12, 18) and all(abs(x - a) > 30 or abs(y - b) > 23 for a, b in spots) and (edge or random.random() < 0.08):
        spots.append((x, y))
        tree(x, y)

# MARKET STALLS: top left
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

# FOUNTAIN: middle of the plaza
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

# STREET LAMPS: four corners of the plaza
def lamp(x, y):
    def draw():
        shadow(x + 2, y, 7, 3)
        d.rectangle((x - 1, y - 30, x + 2, y), fill="#3d405b")
        d.rectangle((x - 5, y - 40, x + 6, y - 29), fill="#ffe58a", outline=OUT, width=2)
        d.polygon([(x - 8, y - 39), (x, y - 47), (x + 9, y - 39)], fill="#3d405b")
    objects.append((y, draw))

for spot in ((326, 190), (474, 190), (326, 318), (474, 318)):
    lamp(*spot)

# BENCHES: left and right of the plaza, and by the campfire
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

# CAMPFIRE with log seats: right of the purple house
def campfire():
    blob(260, 320, 17, 9, "#b99a68")
    for x, y in ((246, 318), (252, 327), (265, 328), (275, 321), (270, 312), (251, 312)):
        blob(x, y, 4, 3, "#b9bdc9", OUT)
    d.polygon([(251, 321), (255, 306), (259, 311), (262, 298), (270, 321)], fill="#ff7b39", outline=OUT)
    d.polygon([(256, 321), (261, 307), (265, 321)], fill="#ffe14d")
    for x in (228, 280):
        d.rounded_rectangle((x, 320, x + 16, 328), 4, fill="#9b6238", outline=OUT)

objects.append((328, campfire))
# WINDMILL: top right, behind the river (blades are animated in assets/game.js)
def windmill():
    shadow(776, 160, 36, 8)
    d.polygon([(748, 160), (756, 88), (788, 88), (796, 160)], fill="#f0ddb4", outline=OUT)
    d.polygon([(750, 90), (772, 62), (794, 90)], fill="#d65f4c", outline=OUT)
    d.rounded_rectangle((764, 136, 780, 160), 7, fill="#9b6238", outline=OUT)

# TENT: right side, below the main road
def tent():
    shadow(780, 336, 36, 7)
    d.polygon([(746, 336), (778, 292), (812, 336)], fill="#e8874f", outline=OUT)
    d.polygon([(766, 336), (778, 304), (790, 336)], fill="#5a3b35", outline=OUT)

# WELL: right of the teal house
def well():
    shadow(628, 204, 20, 6)
    d.rectangle((614, 190, 642, 204), fill="#b9bdc9", outline=OUT)
    for x in (616, 638):
        d.rectangle((x, 170, x + 2, 190), fill="#80522f")
    d.polygon([(608, 174), (628, 158), (648, 174)], fill="#a83f3c", outline=OUT)

# BUSHES: scattered on free grass
def bush(x, y):
    def draw():
        shadow(x + 2, y + 5, 11, 3)
        for ox, oy, r in ((-6, 1, 6), (6, 1, 6), (0, -3, 8)):
            blob(x + ox, y + oy, r, r, "#3f8450", "#2b5c42")
        for _ in range(5):
            blob(x + R(-8, 8), y + R(-7, 3), 1, 1, pick(["#e5484d", "#ffcb47", "#fff4d6"]))
    objects.append((y + 7, draw))

# ROCKS: scattered on free grass
def rock(x, y):
    def draw():
        shadow(x + 2, y + 3, 8, 3)
        blob(x, y, 7, 5, "#a9adbb", OUT)
        blob(x - 2, y - 2, 3, 2, "#cfd3dd")
    objects.append((y + 5, draw))

# FENCES: in front of the three houses
def fence(x1, x2, y):
    def draw():
        for by in (y - 9, y - 4):
            d.line((x1, by, x2, by), fill="#c9935c", width=2)
        for x in range(x1, x2 + 1, 8):
            d.polygon([(x - 2, y), (x - 2, y - 11), (x, y - 14), (x + 2, y - 11), (x + 2, y)], fill="#fff0cf", outline="#8b5a3c")
    objects.append((y, draw))

for x1, x2, y in ((224, 256, 170), (304, 352, 170), (524, 552, 170), (120, 148, 358), (192, 224, 358)):
    fence(x1, x2, y)

objects += [(160, windmill), (336, tent), (204, well)]
for i in range(400):
    x, y = R(10, W - 10), R(10, H - 10)
    if free(x, y, 14) and all(abs(x - a) > 26 or abs(y - b) > 40 for a, b in spots) and len(spots) < 400:
        spots.append((x, y))
        (bush if i % 3 else rock)(x, y)

# GAZEBO: bottom, right of the south road
def gazebo():
    shadow(540, 366, 50, 11)
    d.ellipse((498, 340, 582, 370), fill="#d8c9a8", outline=OUT)
    for x in (506, 526, 552, 572):
        d.rectangle((x, 308, x + 3, 355), fill="#fff0cf", outline="#8b5a3c")
    d.polygon([(492, 312), (540, 274), (588, 312)], fill="#d65f4c", outline=OUT)
    d.line((498, 310, 582, 310), fill="#f08a6a", width=3)
    blob(540, 273, 4, 4, "#ffd766", OUT)

# PICNIC BLANKET: below the gazebo
def picnic():
    d.rectangle((486, 392, 530, 420), fill="#fff4d6", outline=OUT)
    for x in range(490, 528, 12):
        d.rectangle((x, 393, x + 5, 419), fill="#e5848b")
    d.rectangle((496, 398, 508, 408), fill="#b57d4c", outline=OUT)
    blob(518, 410, 4, 4, "#e5484d", OUT)

# FLOWER BEDS: between the gazebo and the river
def flower_garden():
    for y in (300, 322, 396, 418):
        d.rounded_rectangle((596, y, 640, y + 12), 4, fill="#8a5a3b", outline=OUT)
        for x in range(602, 638, 8):
            blob(x, y + 4, 3, 3, pick(["#ff8fb1", "#c9a0ff", "#ffcb47", "#fff4d6"]), "#3f8450")

# BEEHIVES: bottom, next to the flower beds
def beehives():
    for x in (546, 572):
        shadow(x + 8, 424, 12, 4)
        for i in range(3):
            d.rounded_rectangle((x + i, 414 - i * 8, x + 18 - i, 422 - i * 8), 3, fill="#f2c25c", outline=OUT)
        blob(x + 9, 418, 2, 2, OUT)

# MAILBOXES: one by each house
def mailbox(x, y):
    def draw():
        d.rectangle((x, y - 12, x + 2, y), fill="#80522f")
        d.rounded_rectangle((x - 5, y - 21, x + 8, y - 12), 3, fill="#4a7fc1", outline=OUT)
        d.rectangle((x + 8, y - 24, x + 10, y - 18), fill="#e5484d")
    objects.append((y, draw))

# SIGNPOST: top left corner of the plaza
def signpost():
    d.rectangle((358, 186, 361, 208), fill="#80522f", outline=OUT)
    for y, x in ((182, 346), (193, 354)):
        d.rectangle((x, y, x + 22, y + 8), fill="#d29a60", outline=OUT)

# SAILBOAT: on the river, bottom right
def boat():
    d.polygon([(676, 414), (712, 414), (704, 428), (684, 428)], fill="#a56c40", outline=OUT)
    d.line((694, 414, 694, 390), fill="#80522f", width=2)
    d.polygon([(696, 392), (712, 409), (696, 409)], fill="#fff4d6", outline=OUT)

mailbox(344, 176)
mailbox(512, 170)
mailbox(240, 366)
objects += [(362, gazebo), (420, picnic), (430, flower_garden), (424, beehives), (208, signpost), (428, boat)]

for _, draw in sorted(objects, key=lambda o: o[0]):
    draw()
# DUCKS: on the river
for x, y in ((688, 70), (699, 80), (686, 352)):
    blob(x, y, 7, 4, "#fff4d6", OUT); blob(x + 6, y - 5, 4, 4, "#fff4d6", OUT)
    d.rectangle((x + 10, y - 5, x + 13, y - 3), fill="#ff8c3a")
    d.point((x + 7, y - 6), fill=OUT)
# REEDS: around the pond and along the river
for x, y in ((24, 352), (20, 390), (102, 396), (660, 130), (720, 312), (662, 420)):
    for i in (-4, 0, 4):
        d.line((x + i, y, x + i, y - 11 - (i == 0) * 4), fill="#3d7a3a", width=2)
    d.rectangle((x - 1, y - 18, x + 1, y - 12), fill="#80522f")

# LIGHT GLOW: around the lamps and the campfire
glow = Image.new("L", (W, H), 0)
for x, y in ((326, 156), (474, 156), (326, 284), (474, 284), (260, 314)):
    for r, alpha in ((30, 22), (20, 40), (11, 62)):
        ImageDraw.Draw(glow).ellipse((x - r, y - r, x + r, y + r), fill=alpha)
im.paste((255, 214, 120), (0, 0), glow)

# EDGE SHADING and warm color tint over the whole map
shade = Image.new("L", (W, H), 0)
for i in range(34):
    ImageDraw.Draw(shade).rectangle((i, i, W - 1 - i, H - 1 - i), outline=int(80 * (1 - i / 34) ** 2))
im.paste((20, 32, 60), (0, 0), shade)
im = Image.blend(im, Image.new("RGB", (W, H), "#ffb45e"), 0.07)

im.resize((W * 2, H * 2), Image.NEAREST).save("assets/map.png", optimize=True)
