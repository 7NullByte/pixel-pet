F, B = "#oooooooooooo#", "..##########.."
SPECIES = {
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
    "rabbit": ("#f2d7d9", ["..##......##..", "..#d#....#d#..", "..#d#....#d#..", ".#ooo####ooo#."] + [F] * 4
               + [".#oooooooooo#.", B]),
    "penguin": ("#5b6b8c", [".....####.....", "...##oooo##...", "..#oooooooo#..", ".#wwwwwwwwww#."]
                + ["#owwwwwwwwwwo#"] * 4 + [".#wwwwwwwwww#.", "..##dd##dd##.."]),
    "owl": ("#b08968", [".#..........#.", ".##........##.", ".#o########o#.", "#owwwwoowwwwo#", "#owwwwoowwwwo#",
            "#oooooddooooo#", "#oooooooooooo#", "#oooooooooooo#", ".#oooooooooo#.", "..##.####.##.."]),
    "bear": ("#a9713f", [".###......###.", "#ooo######ooo#", "#odo#oooo#odo#"] + [F] * 5 + [".#oooooooooo#.", B]),
    "pig": ("#ff9eb5", ["..##......##..", ".#dd#....#dd#.", ".#ooo####ooo#."] + [F] * 2 + ["#oooodoodoooo#"] + [F] * 2
            + [".#oooooooooo#.", B]),
    "koala": ("#9aa5ad", ["###........###", "#www#....#www#", "#wwo######oww#"] + [F] * 5 + [".#oooooooooo#.", B]),
    "mouse": ("#c9c9d6", [".###......###.", "#ddd#....#ddd#", "#ddd######ddd#", ".#oooooooooo#."] + [F] * 4
              + [".#oooooooooo#.", B]),
    "lion": ("#f2c14e", ["..dddddddddd..", ".dd########dd.", "dd#oooooooo#dd"] + ["d#oooooooooo#d"] * 5
             + ["dd#oooooooo#dd", ".dd########dd."]),
    "unicorn": ("#f7f0ff", ["......dd......", "..##..dd..##..", ".#oo##dd##oo#."] + [F] * 5 + [".#oooooooooo#.", B]),
    "alien": ("#9be564", ["..d........d..", "...#......#...", "..##########.."] + [F] * 4
              + [".#oooooooooo#.", "..#oooooooo#..", "...########..."]),
    "hamster": ("#e9a96b", ["..............", "..##......##..", ".#oo######oo#."] + [F] * 2 + ["#wwoooooooooow#".replace("ooow#", "oow#")] * 1
                + ["#wwwooooooowww#"[:13] + "#"] * 2 + [".#wwwwwwwwww#.", B]),
    "dragon": ("#57c785", [".#..........#.", ".##........##.", ".#d########d#."] + [F] * 5
               + [".#oooooooooo#.", "..##.####.##.."]),
    "duck": ("#ffd93b", ["......##......", "....##oo##....", "...#oooooo#...", "..#oooooooo#.."]
             + [".#oooooooooo#."] + ["#oooddddddooo#"] + [F] * 2 + [".#oooooooooo#.", B]),
    "cow": ("#f5f5f0", [".ww........ww.", ".#w########w#.", "#dd#oooooo#dd#"] + ["#ddoooooooooo#"] + [F] * 2
            + ["#oowwwwwwwwoo#"] * 2 + [".#wwwwwwwwww#.", B]),
    "monkey": ("#a5673f", ["....######....", "..##oooooo##..", ".#oooooooooo#.", "##owwwoowwwo##", "w#wwwwwwwwww#w",
               "w#wwwwwwwwww#w", "##wwwwwwwwww##", ".#owwwwwwwwo#.", "..#oooooooo#..", "...########..."]),
    "bee": ("#ffd23f", ["..##......##..", "....#....#....", "..##########.."] + [F] * 2 + ["#dddddddddddd#"] + [F] * 2 + [".#dddddddddd#.", "..##########.."]),
    "turtle": ("#5fbf8f", ["..............", "....######....", "..##oooooo##..", ".#oooooooooo#."] + [F] * 4
               + ["#dddddddddddd#", ".##..####..##."]),
    "octopus": ("#e880c0", ["....######....", "..##oooooo##..", ".#oooooooooo#."] + [F] * 5
                + ["#o##o#oo#o##o#", "##..##..##..##"]),
}
EGG = ["..............", ".....####.....", "....#oooo#....", "...#oooooo#...", "..#oo##oooo#..",
       "..#oooo##oo#..", "..#oooooooo#..", "..#oooooooo#..", "...#oooooo#...", "....######...."]

FACES = {
    "excited": ([(3, (4, 9)), (4, (3, 4, 9, 10))], [(6, (5, 6, 7, 8)), (7, (6, 7))]),
    "happy": ([(4, (3, 4, 9, 10))], [(6, (5, 8)), (7, (6, 7))]),
    "ok": ([(4, (4, 9))], [(7, (6, 7))]),
    "bored": ([(4, (3, 4, 9, 10))], [(7, (5, 6, 7, 8))]),
    "sad": ([(4, (4, 9)), (3, (5, 8))], [(6, (6, 7)), (7, (5, 8))]),
    "sleep": ([(4, (3, 4, 9, 10))], [(7, (6, 7))]),
}
