"""Sprite'y 14x10: . tło, # obrys, o ciało, d ciemny detal, w biały. Oczy i pyszczek rysuje render.py."""
F, B = "#oooooooooooo#", "..##########.."
SPECIES = {  # nazwa: (kolor, wiersze)
    "cat": ("#f4a259", ["..##......##..", ".#oo#....#oo#.", ".#ooo####ooo#."] + [F] * 5 + [".#oooooooooo#.", B]),
    "dog": ("#c68b59", ["..............", ".###.####.###.", "#ddd#oooo#ddd#"] + ["#dd#oooooo#dd#"] * 2
            + ["#d#oooooooo#d#", ".#oooooooooo#.", ".#oooooooooo#.", "..#oooooooo#..", "...########..."]),
    "fox": ("#ff7b39", [".#..........#.", ".##........##.", ".#o########o#."] + [F] * 3
            + ["#wwooooooooww#", "#wwwooooooowww".replace("owww", "oww#"), ".#wwwwwwwwww#.", B]),
    "panda": ("#eeeeee", [".###......###.", "#ddd######ddd#", "#dd#oooooo#dd#"] + [F] * 5 + [".#oooooooooo#.", B]),
    "frog": ("#6cc24a", ["..###....###..", ".#ooo#..#ooo#.", ".#ooo####ooo#."] + [F] * 5 + [".#oooooooooo#.", B]),
    "blob": ("#79c0ff", ["..............", ".....####.....", "...##oooo##...", "..#oooooooo#..",
             ".#oooooooooo#."] + [F] * 4 + [".############."]),
    "ghost": ("#dcd6f7", [".....####.....", "...##oooo##...", "..#oooooooo#..", ".#oooooooooo#."]
              + [F] * 5 + ["##.##.##.##.##"]),
    "robot": ("#a8b2c1", ["......dd......", "......##......", ".############."] + [".#oooooooooo#."] * 5
              + [".############.", "..##......##.."]),
    "dragon": ("#57c785", [".#..........#.", ".##........##.", ".#d########d#."] + [F] * 5
               + [".#oooooooooo#.", "..##.####.##.."]),
}
EGG = ["..............", ".....####.....", "....#oooo#....", "...#oooooo#...", "..#oo##oooo#..",
       "..#oooo##oo#..", "..#oooooooo#..", "..#oooooooo#..", "...#oooooo#...", "....######...."]

# emocja: (piksele oczu, piksele pyszczka) jako (wiersz, kolumny)
FACES = {
    "excited": ([(3, (4, 9)), (4, (3, 4, 9, 10))], [(6, (5, 6, 7, 8)), (7, (6, 7))]),
    "happy": ([(4, (3, 4, 9, 10))], [(6, (5, 8)), (7, (6, 7))]),
    "ok": ([(4, (4, 9))], [(7, (6, 7))]),
    "bored": ([(4, (3, 4, 9, 10))], [(7, (5, 6, 7, 8))]),
    "sad": ([(4, (4, 9)), (3, (5, 8))], [(6, (6, 7)), (7, (5, 8))]),
    "sleep": ([(4, (3, 4, 9, 10))], [(7, (6, 7))]),
}
