from html import escape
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
TEXT = {
    "en": {"excited": "excited!", "happy": "happy", "ok": "calm", "bored": "bored", "sad": "sad", "sleep": "sleeping",
           "level": "Level", "streak": "Day streak", "week": "7-day activity", "next": "next",
           "g_streak7": "7-day streak", "g_xp1000": "1000 XP", "g_streak30": "30-day streak",
           "g_legend": "level 10", "g_streak100": "100-day streak"},
    "pl": {"excited": "zachwycony!", "happy": "szczęśliwy", "ok": "spokojny", "bored": "znudzony", "sad": "smutny",
           "sleep": "śpi", "level": "Poz.", "streak": "Seria dni", "week": "Aktywność 7 dni", "next": "cel",
           "g_streak7": "seria 7 dni", "g_xp1000": "1000 XP", "g_streak30": "seria 30 dni",
           "g_legend": "poziom 10", "g_streak100": "seria 100 dni"}}
ICONS = {"hatched": "🐣", "streak7": "🔥", "streak30": "☄️", "xp1000": "💎", "releaser": "🚀", "night": "🦉", "weekend": "🏖️", "explorer": "🧭",
         "reviewer": "🔍", "builder": "🔀", "legend": "👑", "streak100": "🏆"}
HEART = "M0 4q0-5 5-5t5 4q0-4 5-4t5 5q0 5-10 12Q0 9 0 4z"

def effects(mood):
    if mood == "excited":
        return "".join(f'<text class="fx" x="{x}" y="{y}" style="fill:#ffd700;font-size:22px">✦</text>'
                       for x, y in ((14, 40), (162, 32), (170, 100), (10, 112)))
    if mood == "happy":
        return "".join(f'<path class="fx" transform="translate({x} {y})" d="{HEART}" fill="#ff5c8a"/>'
                       for x, y in ((12, 30), (160, 46)))
    if mood == "sad":
        return ('<path d="M40 24q-12 0-8-10 8-12 20-4 12-6 18 4 6 10-6 10z" fill="#8b949e"/>'
                + "".join(f'<rect class="fx" x="{x}" y="28" width="3" height="9" fill="#58a6ff"/>' for x in (38, 49, 60)))
    return {"bored": '<text class="fx" x="158" y="45" style="font-size:22px">…</text>',
            "sleep": '<text class="fx" x="128" y="34" style="font-size:16px">z Z z</text>'}.get(mood, "")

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
    mid = left + 7 * size
    if wear == "bow":
        return f'<path d="M{mid} {top + 9 * size}l-14-7v14zm0 0l14-7v14z" fill="#e5534b"/>'
    if wear == "crown":
        return f'<path d="M{mid - 30} {top + 6}v-18l15 10 15-14 15 14 15-10v18z" fill="#ffd700"/>'
    if wear == "tophat":
        return (f'<path d="M{mid - 20} {top + 8}v-28h40v28z" fill="#22272e" stroke="#8b949e"/>'
                f'<rect x="{mid - 32}" y="{top + 6}" width="64" height="6" fill="#8b949e"/>')
    if wear == "glasses":
        y = top + 3 * size
        boxes = "".join(f'<rect x="{left + c * size}" y="{y}" width="{3 * size}" height="{3 * size}"/>' for c in (2, 9))
        return f'<g fill="none" stroke="#e5534b" stroke-width="3">{boxes}<path d="M{left + 5 * size} {y + size}h{4 * size}"/></g>'
    eye = top + 4 * size
    extra = {
        "headphones": f'<path d="M{left + 8} {eye}C{left + 8} {top - 22} {mid + 7 * size - 8} {top - 22} {mid + 7 * size - 8} {eye}" fill="none" stroke="#8b949e" stroke-width="5"/>'
                      + "".join(f'<rect x="{x}" y="{eye - 9}" width="14" height="26" rx="5" fill="#ff5c8a"/>' for x in (left - 4, left + 14 * size - 10)),
        "flower": "".join(f'<circle cx="{left + 3 * size + dx}" cy="{top + size + dy}" r="6" fill="#ff8fb1"/>' for dx, dy in ((-6, 0), (6, 0), (0, -6), (0, 6)))
                  + f'<circle cx="{left + 3 * size}" cy="{top + size}" r="4" fill="#ffd700"/>',
        "halo": f'<ellipse cx="{mid}" cy="{top - 8}" rx="28" ry="7" fill="none" stroke="#ffd700" stroke-width="5"/>',
        "scarf": f'<path d="M{mid - 5 * size} {top + 8 * size}h{10 * size}v{size}h{-10 * size}z M{mid + 2 * size} {top + 9 * size}h{size}v{2 * size}h{-size}z" fill="#3fb950"/>',
        "partyhat": f'<path d="M{mid - 20} {top + 8}L{mid} {top - 30}L{mid + 20} {top + 8}z" fill="#a371f7"/><circle cx="{mid}" cy="{top - 30}" r="6" fill="#ffd700"/>',
        "cap": f'<path d="M{mid - 28} {top + 8}q0-30 28-30t28 30h22v6h-78z" fill="#2f81f7"/>',
        "monocle": f'<g fill="none" stroke="#ffd700" stroke-width="3"><circle cx="{left + 10 * size}" cy="{eye + size // 2}" r="{size + 4}"/><path d="M{left + 11 * size} {eye + 2 * size}l8 24"/></g>',
        "wizard": f'<path d="M{mid - 26} {top + 8}L{mid + 6} {top - 34}L{mid + 26} {top + 8}z" fill="#3b4cc0"/>'
                  f'<rect x="{mid - 34}" y="{top + 5}" width="68" height="6" rx="3" fill="#3b4cc0"/>'
                  f'<circle cx="{mid}" cy="{top - 8}" r="4" fill="#ffd700"/>',
        "santa": f'<path d="M{mid - 26} {top + 8}Q{mid - 4} {top - 36} {mid + 34} {top - 8}L{mid + 20} {top + 8}z" fill="#d7263d"/>'
                 f'<rect x="{mid - 30}" y="{top + 4}" width="56" height="9" rx="4" fill="#ffffff"/><circle cx="{mid + 34}" cy="{top - 8}" r="6" fill="#ffffff"/>',
        "shades": "".join(f'<rect x="{left + c * size}" y="{eye - size // 2}" width="{4 * size}" height="{2 * size}" rx="3" fill="#111418" stroke="#8b949e"/>' for c in (2, 8))
                  + f'<path d="M{left + 6 * size} {eye}h{2 * size}" stroke="#111418" stroke-width="4"/>',
        "eyepatch": f'<path d="M{left + size} {top + 2 * size}L{left + 13 * size} {top + 6 * size}" stroke="#111418" stroke-width="3"/>'
                    f'<circle cx="{left + 10 * size}" cy="{eye + size // 2}" r="{size + 3}" fill="#111418"/>',
    }
    return extra.get(wear, "")

def season(now):
    out = ""
    if now.month in (12, 1, 2):
        out += "".join(f'<circle class="snow" style="animation-delay:-{i * .7}s" cx="{12 + i * 23}" cy="8" r="2" fill="#cfe8ff"/>' for i in range(8))
    if now.month == 10:
        out += '<text x="12" y="168" style="font-size:22px">🎃</text>'
    if now.hour >= 22 or now.hour < 6:
        out += '<text x="162" y="24" style="font-size:16px">🌙</text>'
    return out

def next_goal(state, t):
    for key, field, goal in (("streak7", "streak", 7), ("xp1000", "xp", 1000), ("streak30", "streak", 30),
                             ("legend", "level", 10), ("streak100", "streak", 100)):
        if key not in state["achievements"]:
            return f'{t["next"]}: {t["g_" + key]} {min(99, 100 * state[field] // goal)}%'
    return ""

def render(state, cfg, now=None):
    now = now or datetime.now(timezone.utc)
    hide = set(cfg.get("hide", "").split(","))
    bg, fg, line = THEMES[cfg["theme"]]
    t, (accent, speed, move) = TEXT[cfg.get("lang", "en")], MOODS[state["mood"]]
    level = state["level"]
    low, high = 50 * (level - 1) ** 2, 50 * level ** 2
    bar = max(0, min(240, round(240 * (state["xp"] - low) / (high - low))))
    badges = [ICONS[a] for a in state["achievements"] if a in ICONS]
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
    if "achievements" not in hide:
        panel += "".join(f'<text x="{200 + i % 6 * 20}" y="{160 + i // 6 * 15}">{b}</text>' for i, b in enumerate(badges))
    if "progress" not in hide:
        panel += pixel_text(340, 166, next_goal(state, t), 1, fg)
    extras = ("" if "effects" in hide else effects(state["mood"])) + ("" if "season" in hide else season(now))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width * 2}" height="360" viewBox="0 0 {width} 180">
<title>{escape(str(cfg["name"]))}</title>
<style>text{{font:13px monospace;fill:{fg}}}.n{{font-size:20px;font-weight:bold}}
.pet{{animation:move {speed}s ease-in-out infinite}}.fx{{animation:blink 1.6s infinite}}
.lid{{opacity:0;animation:lid 4s step-end infinite}}@keyframes lid{{92%{{opacity:1}}96%{{opacity:0}}}}
.snow{{animation:fall 5s linear infinite}}@keyframes fall{{to{{transform:translateY(160px)}}}}
@keyframes move{{50%{{transform:{move}}}}}@keyframes blink{{50%{{opacity:.25}}}}</style>
<rect x="1" y="1" width="{width - 2}" height="178" rx="12" fill="{bg}" stroke="{line}"/>
<g class="pet" shape-rendering="crispEdges">{sprite(state, cfg)}</g>{extras}
{panel if cfg["stats"] == "on" else ""}
</svg>
'''
