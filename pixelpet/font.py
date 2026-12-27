UPPER = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-!/:.·?,"
ROWS = ("0E11111F111111 1E11111E11111E 0E11101010110E 1E11111111111E 1F10101E10101F 1F10101E101010 0E11101711110F "
        "1111111F111111 0E04040404040E 0702020202120C 11121418141211 1010101010101F 111B1515111111 11191513111111 "
        "0E11111111110E 1E11111E101010 0E11111115120D 1E11111E141211 0F10100E01011E 1F040404040404 1111111111110E "
        "11111111110A04 1111111515150A 11110A040A1111 11110A04040404 1F01020408101F 0E11131519110E 040C040404040E "
        "0E11010204081F 1F02040201110E 02060A121F0202 1F101E0101110E 0608101E11110E 1F010204080808 0E11110E11110E "
        "0E11110F01020C 0000001F000000 04040404040004 01010204081010 00040000040000 00000000000004 00000004000000 "
        "0E110102040004 00000000000408").split()
GLYPHS = {c: [int(r[i:i + 2], 16) for i in range(0, 14, 2)] for c, r in zip(UPPER, ROWS)}
LOWER = {"p": [0, 0, 30, 17, 17, 17, 30, 16, 16], "i": [4, 0, 12, 4, 4, 4, 14], "x": [0, 0, 17, 10, 4, 10, 17],
         "e": [0, 0, 14, 17, 31, 16, 14], "l": [12, 4, 4, 4, 4, 4, 14], "t": [8, 8, 28, 8, 8, 9, 6]}

# base letter and the extra pixels (column, row) drawn above or below it
ACCENT = ((2, -1), (3, -2))
POLISH = {"Ć": ("C", ACCENT), "Ń": ("N", ACCENT), "Ó": ("O", ACCENT), "Ś": ("S", ACCENT), "Ź": ("Z", ACCENT),
          "Ż": ("Z", ((2, -2),)), "Ą": ("A", ((3, 7), (4, 8))), "Ę": ("E", ((3, 7), (4, 8))),
          "Ł": ("L", ((2, 2), (1, 3)))}

def pixel_text(x, y, text, size, color, center=False, lower=False):
    if center:
        x -= (len(text) * 6 - 1) * size // 2
    path = []
    for i, char in enumerate(text):
        if char == " ":
            continue
        base, marks = POLISH.get(char.upper(), (char, ()))
        for col, row in marks:
            path.append(f"M{x + (i * 6 + col) * size} {y + (row - 7) * size}h{size}v{size}h-{size}z")
        char = base
        rows = (LOWER.get(char) if lower else None) or GLYPHS.get(char.upper(), GLYPHS["?"])
        for row, bits in enumerate(rows):
            for col in range(5):
                if bits & (16 >> col):
                    path.append(f"M{x + (i * 6 + col) * size} {y + (row - 7) * size}h{size}v{size}h-{size}z")
    return f'<path fill="{color}" shape-rendering="crispEdges" d="{"".join(path)}"/>'

GLYPHS["%"] = (25, 26, 2, 4, 8, 11, 19)
