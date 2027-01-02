"""caratteri.py — the race's two small letterings (FONT_GAM.BFL, fonts 0 and 7), redrawn pixel by pixel in the same
shapes: the game's are shrunk pictures whose half-grey edges turn to dirt on the lilac panels.

The big clock (fonts 4 to 6) stays the game's: the unlit strokes behind its numbers are its depth.
font(file) -> the file, same length. A letter is drawn from row 1 (capitals, 7 rows) or row 3 (5 rows); '#' = white.
"""
import os, random, struct
UP, LOW = 1, 3
L = {
 'A': (UP, "..###.. ..###.. .##.##. .##.##. ####### ##...## ##...##"), 'B': (UP, "#####. ##..## ##..## #####. ##..## ##..## #####."),
 'C': (UP, ".####. ##..## ##.... ##.... ##.... ##..## .####."), 'D': (UP, "#####.. ##..##. ##...## ##...## ##...## ##..##. #####.."),
 'E': (UP, "###### ##.... ##.... #####. ##.... ##.... ######"), 'F': (UP, "###### ##.... ##.... #####. ##.... ##.... ##...."),
 'G': (UP, ".#####. ##...## ##..... ##.#### ##...## ##...## .#####."), 'H': (UP, "##..## ##..## ##..## ###### ##..## ##..## ##..##"),
 'I': (UP, "## ## ## ## ## ## ##"), 'J': (UP, "...## ...## ...## ...## ...## ##.## .###."),
 'K': (UP, "##..##. ##.##.. ####... ###.... ####... ##.##.. ##..##."), 'L': (UP, "##... ##... ##... ##... ##... ##... #####"),
 'M': (UP, "##....## ###..### ######## ##.##.## ##....## ##....## ##....##"), 'N': (UP, "##..## ###.## ###.## ###### ##.### ##.### ##..##"),
 'O': (UP, "..####.. .##..##. ##....## ##....## ##....## .##..##. ..####.."), 'P': (UP, "#####. ##..## ##..## #####. ##.... ##.... ##...."),
 'Q': (UP, ".#####. ##...## ##...## ##...## ##.#.## ##..##. .###.##"), 'R': (UP, "#####. ##..## ##..## #####. ##.##. ##..## ##..##"),
 'S': (UP, ".####. ##..## ##.... .####. ....## ##..## .####."), 'T': (UP, "###### ..##.. ..##.. ..##.. ..##.. ..##.. ..##.."),
 'U': (UP, "##..## ##..## ##..## ##..## ##..## ##..## .####."), 'V': (UP, "##...## ##...## ##...## .##.##. .##.##. ..###.. ..###.."),
 'W': (UP, "##..##..## ##..##..## ##..##..## ##.####.## .###..###. .##....##. .##....##."),
 'X': (UP, "##...## .##.##. ..###.. ..###.. ..###.. .##.##. ##...##"), 'Y': (UP, "##..## ##..## ##..## .####. ..##.. ..##.. ..##.."),
 'Z': (UP, "###### ....## ...##. ..##.. .##... ##.... ######"),
 'a': (LOW, "####. ...## ##### ##.## #####"), 'b': (UP, "##.... ##.... #####. ##..## ##..## ##..## #####."),
 'c': (LOW, ".#### ##... ##... ##... .####"), 'd': (UP, "....## ....## .##### ##..## ##..## ##..## .#####"),
 'e': (LOW, ".###. ##.## ##### ##... .####"), 'f': (UP, ".### ##.. #### ##.. ##.. ##.. ##.."),
 'g': (LOW, ".##### ##..## ##..## ##..## .##### ....## .####."), 'h': (UP, "##... ##... ####. ##.## ##.## ##.## ##.##"),
 'i': (UP, "## .. ## ## ## ## ##"), 'j': (UP, ".## ... .## .## .## .## .## .## ##."),
 'k': (UP, "##.... ##.... ##..## ##.##. ####.. ##.##. ##..##"), 'l': (UP, "## ## ## ## ## ## ##"),
 'm': (LOW, "#######. ##.##.## ##.##.## ##.##.## ##.##.##"), 'n': (LOW, "####. ##.## ##.## ##.## ##.##"),
 'o': (LOW, ".###. ##.## ##.## ##.## .###."), 'p': (LOW, "#####. ##..## ##..## ##..## #####. ##.... ##...."),
 'q': (LOW, ".##### ##..## ##..## ##..## .##### ....## ....##"), 'r': (LOW, "##.# ###. ##.. ##.. ##.."),
 's': (LOW, ".#### ##... .###. ...## ####."), 't': (2, "##. ### ##. ##. ##. .##"), 'u': (LOW, "##.## ##.## ##.## ##.## .####"),
 'v': (LOW, "##.## ##.## ##.## .###. ..#.."), 'w': (LOW, "##.##.## ##.##.## ##.##.## .######. .##..##."),
 'x': (LOW, "##.## .###. .###. .###. ##.##"), 'y': (LOW, "##.## ##.## ##.## ##.## .#### ...## ###.."),
 'z': (LOW, "##### ...## .###. ##... #####"),
 '0': (UP, ".####. ##..## ##..## ##..## ##..## ##..## .####."), '1': (UP, ".## ### .## .## .## .## .##"),
 '2': (UP, ".####. ##..## ....## ...##. ..##.. .##... ######"), '3': (UP, "####. ...## ...## .###. ...## ...## ####."),
 '4': (UP, "...## ..### .#### ##.## ##### ...## ...##"), '5': (UP, "##### ##... ####. ...## ...## ##.## .###."),
 '6': (UP, ".###. ##... ##... ####. ##.## ##.## .###."), '7': (UP, "##### ...## ...## ..##. ..##. .##.. .##.."),
 '8': (UP, ".####. ##..## ##..## .####. ##..## ##..## .####."), '9': (UP, ".####. ##..## ##..## .##### ....## ....## .####."),
 "'": (UP, "# #"), '+': (LOW, "..#.. ..#.. ##### ..#.. ..#.."), ',': (6, "## ## .#"), '-': (5, "###"), '.': (6, "## ##"),
 '/': (UP, "..# ..# .#. .#. .#. #.. #.."), ':': (LOW, "## ## .. ## ##"), '?': (UP, ".###. ##.## ...## ..##. ..##. ..... ..##."),
 '\xbf': (LOW, ".##.. ..... .##.. .##.. ##... ##.## .###."), '\xdf': (UP, ".###. ##.## ##.## ####. ##.## ##.## ####."),
}
MARK = {'acute': ["...##", "..##."], 'grave': ["##...", ".##.."], 'two': ["##.##"]}
OVER = {'\xe1': 'a acute', '\xe0': 'a grave', '\xe4': 'a two', '\xe9': 'e acute', '\xe8': 'e grave', '\xed': 'i acute', '\xf3': 'o acute',
        '\xfa': 'u acute', '\xfc': 'u two', '\xc1': 'A acute', '\xc4': 'A two', '\xc9': 'E acute', '\xd3': 'O acute', '\xda': 'U acute', '\xdc': 'U two'}
ONE = ["...##.."] * 7                        # the clock's 1, in the middle of its place instead of at the right edge


def drawing(c):
    """-> {row: "##.#"}"""
    if c in L:
        top, rows = L[c]
        return {top + i: r for i, r in enumerate(rows.split())}
    base, mark = OVER[c].split()
    d = drawing(base)
    if base.isupper():                       # six rows under a one-row mark
        rows = [d[k] for k in sorted(d)]
        d = {2 + i: r for i, r in enumerate(rows[:2] + rows[3:])}
        w = len(rows[0])
        d[0] = (MARK[mark][0] if mark == 'two' else "..##.").center(w, '.')
    elif base == 'i':
        d = {k: v for k, v in d.items() if k >= LOW}
        d[0], d[1] = ".#", "#."
    else:
        for i, r in enumerate(MARK[mark]):
            d[(1 if mark == 'two' else 0) + i] = r
    return d


def larger(c):
    """The same drawing for the titles (font 1): 10 rows for 7 and a wider inside, the strokes as thick as before."""
    d = drawing(c)
    out, y = {}, 0
    for k, times in ((0, 1), (1, 2), (2, 1), (3, 1), (4, 2), (5, 1), (6, 2), (7, 1), (8, 2), (9, 1)):
        for _ in range(times):
            if k in d:
                r = d[k]
                out[y - 10] = r[:len(r) // 2] + r[len(r) // 2] + r[len(r) // 2:] if len(r) >= 5 and c not in "mwMW" else r
            y += 1
    return out                               # row 0 = the line the letters stand on


def font(data):
    out = bytearray(data)
    at, o = [], 0
    while o + 4 <= len(data):                # each item has its length in front
        at.append(o + 4)
        o += 4 + struct.unpack_from("<I", data, o)[0]

    def letters(item):
        f = at[item]
        for k in range(struct.unpack_from("<I", data, f + 4)[0]):
            r = f + 0x218 + 16 * k
            u, v, w, h, c = struct.unpack_from("<5H", data, r)
            if u != 0xCDCD:                  # a letter the game never filled in
                yield chr(c & 255), u, v, w, h, r

    def picture(item, size):
        """-> a routine that writes a point of it (None: only white stays)"""
        p = at[item] + 8
        n = struct.unpack_from("<I", data, p)[0]
        w, h = struct.unpack_from("<2H", data, p + n + 8)
        if (w, h) != size:
            raise SystemExit("FONT_GAM.BFL: picture %d is not the one we know" % item)
        q = p + n + 12

        def dot(x, y, value):
            i = q + y * w * 2 + x // 2
            if value is None:
                if (out[i] >> 4 if x & 1 else out[i] & 15) == 1:
                    return
                value = 0
            out[i] = out[i] & 0x0F | value << 4 if x & 1 else out[i] & 0xF0 | value
        return dot

    dot = picture(9, (18, 90))
    for y in range(90):
        for x in range(72):
            dot(x, y, 0)
    for c, u, v, w, h, r in letters(0):
        d = drawing(c)
        wide = max(map(len, d.values()))
        if c.isalpha():                      # the same air after every letter (j: its extra column is free in the picture)
            w = wide + 1
            struct.pack_into("<H", out, r + 4, w)
        out[r + 9] = 0                       # no pairs pulled closer: with clean edges they would touch
        if wide > w or max(d) >= h:
            raise SystemExit("letter %r does not fit its place" % c)
        for y, row in d.items():
            for x, p in enumerate(row):
                dot(u + x, v + y, int(p == '#'))
    dot = picture(16, (8, 32))
    for c, u, v, w, h, r in letters(7):
        if c in "0123456789":                # the grey corners go: a clean round corner
            for i in range(w * h):
                dot(u + i % w, v + i // w, None)
        if c == '1':
            for y, row in enumerate(ONE):
                for x, p in enumerate(row):
                    dot(u + x, v + y, int(p == '#'))
    for item, space in ((0, 4), (1, 5)):     # the gap between two words was as thin as between two letters
        struct.pack_into("<I", out, at[item] + 12, space)
    p = at[10] + 8
    n = struct.unpack_from("<I", data, p)[0]
    cw, ch = struct.unpack_from("<2H", data, p + n + 8)
    dot, q = picture(10, (cw, ch)), p + n + 12
    was = lambda x, y: data[q + y * cw * 2 + x // 2] >> 4 * (x & 1) & 15
    full = max(range(1, 16), key=lambda k: struct.unpack_from("<H", data, p + 12 + 2 * k)[0])
    cells = {c: (u, v, w, h, r) for c, u, v, w, h, r in letters(1)}
    u, v, w, h, r = cells['x']
    foot = max(y for y in range(h) for x in range(w) if was(u + x, v + y) and struct.unpack_from("<H", data, p + 12 + 2 * was(u + x, v + y))[0] & 31 > 24)
    kept = []
    for c, (u, v, w, h, r) in cells.items():
        out[r + 9] = 0                       # no pairs pulled closer
        d = larger(c) if c in L or c in OVER else None
        if not d or max(map(len, d.values())) > w or max(d) + foot >= h or min(d) + foot < 0:
            kept.append(c)
            continue
        for y in range(h):
            for x in range(w):
                dot(u + x, v + y, 0)
        for y, row in d.items():
            for x, k in enumerate(row):
                if k == '#':
                    dot(u + x, v + foot + y, full)
        struct.pack_into("<H", out, r + 4, min(w, max(map(len, d.values())) + 2))
    print("titles: %d letters drawn, foot %d, left as they were: %s" % (len(cells) - len(kept), foot, "".join(kept)))
    for item in (10, 11):                    # fonts 1 and 2, the pages' titles: a shorter edge, so a sharper letter
        c = at[item] + 8 + 12
        for k in range(1, 16):
            v = struct.unpack_from("<H", data, c + 2 * k)[0] & 31
            lit = min(1, ((v - 16) / 15 - .3) / .35) if v else 0
            struct.pack_into("<H", out, c + 2 * k, round(16 + 15 * lit) * 0x421 if lit > 0 else 0)
    for item in (9, 17):                     # the big place number (font 8; font 0 has the same colours, uses only white):
        for k in range(2, 16):               # its grey edge fades to the box's lilac, not to dark grey
            full = [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15].index(k) / 13
            mix = [round(c + (30 - c) * full) for c in (17, 16, 20)]
            struct.pack_into("<H", out, at[item] + 8 + 12 + 2 * k, mix[0] | mix[1] << 5 | mix[2] << 10 if k > 3 else 0)
    return bytes(out)


MENU = {0x11E01C: (256, 72), 0x12045C: (256, 136), 0x12489C: (256, 256), 0x12C8DC: (40, 40)}      # its four letterings
PAGE = (11, 13, 17)                          # the menus' one blue, a little lighter: dimmed words darken their edge too


BIG, BIG_AT, BIG_FONT = 0x12489C, 0x800B2FC4, os.environ.get("CMR2_FONT", "/usr/share/fonts/liberation/LiberationSans-Regular.ttf")      # the large lettering of the strips (font 2) and its table; a letter of the same family, 28 rows high as its numbers


def capitals(out, base):
    """The large letters of the menus have no capitals ("Anna" came out "-nna"; the game writes everything small there, and so do we but for the drivers' names). Drawn where the picture is
    empty and over accents no language here has; their 26 records in the places of those accents and, the table finding a letter by its number however far, in font 3's index of the letters
    above 127 (it has numbers only). Not beside the picture: that memory is used again once it is sent. out: FRONTEND.OVR, changed"""
    from PIL import Image, ImageDraw, ImageFont
    n, = struct.unpack_from("<I", out, BIG + 8); q = BIG + 8 + n + 12; table = BIG_AT - base; first = BIG_AT + 0x218;
    nums = BIG_AT + 0x694 + 24 + 256; slots = [nums + (first - nums) % 16 + 16 * k for k in range(15)]
    if any(x != 0xFF for x in out[nums - base:nums - base + 256]) or struct.unpack_from("<4I", out, table) != (3, 70, 36, 6): raise SystemExit("the large lettering of the menus is not the one we know")
    lit = [max(0., ((struct.unpack_from("<H", out, BIG + 20 + 2 * k)[0] >> 5 & 31) - PAGE[1]) / (31 - PAGE[1])) for k in range(16)]; lit[0] = 0
    big = 8; ttf = ImageFont.truetype(BIG_FONT, round(28 / .688 * big)); drawn = {}
    for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        x0, _, x1, _ = ttf.getbbox(c, anchor="ls"); w = -(-(x1 - x0) // big); im = Image.new("L", (w * big, 36 * big)); ImageDraw.Draw(im).text((-x0, 29 * big), c, 255, ttf, anchor="ls"); drawn[c] = w, im.resize((w, 36), Image.BOX)
    bins = [[171, 144, 85], [0, 180, 256], [0, 216, 256]]      # empty; and where the letters of no language of this disc were (it speaks English, French, Spanish)
    index = lambda c: table + 24 + 2 * ord(c)
    for these, plain in (("\xe3\xe4\xe5\xe6", "a"), ("\xec", "i"), ("\xf5\xf6", "o"), ("\xfd", "y"), ("\xfe", "p"), ("\xff", "y"), ("\xf0", "d"), ("\xf2", "o"), ("\xf8", "o")):
        for c in these:
            slots.insert(0, first + 16 * struct.unpack_from("<H", out, index(c))[0]); u, v, w, h = struct.unpack_from("<4H", out, slots[0] - base); near = next((b for b in bins[3:] if b[1] == v and b[0] + b[2] in (u, u - 1)), None)
            for y in range(v, v + h):
                for x in range(u, u + w): out[q + y * 128 + x // 2] &= 0x0F if x & 1 else 0xF0
            if near: near[2] = u + w - near[0]
            else: bins.append([u, v, w])
            out[index(c):index(c) + 2] = out[index(plain):index(plain) + 2]
    for seed in range(5000):                 # an order in which they all go in
        order = sorted(drawn, key=lambda c: -drawn[c][0] + random.Random("%d%s" % (seed, c)).random() * min(seed, 12)); room, where = [list(b) for b in bins], {}
        for c in order:
            w = drawn[c][0]; spot = min((b for b in room if b[2] >= w), key=lambda b: b[2], default=None)
            if not spot: break
            where[c] = spot[:2]; spot[0] += w + 1; spot[2] -= w + 1
        if len(where) == 26: break
    else: raise SystemExit("no room for the capitals")
    for c, (u, v) in where.items():
        w, im = drawn[c]
        for y in range(36):
            for x in range(w):
                i = q + (v + y) * 128 + (u + x) // 2; k = min(range(16), key=lambda k: abs(lit[k] - im.getpixel((x, y)) / 255))
                if out[i] >> 4 * (u + x & 1) & 15: raise SystemExit("a letter of the game's is where %s goes" % c)
                out[i] |= k << 4 * (u + x & 1)
        at = slots.pop(0); struct.pack_into("<H", out, index(c), (at - first) // 16); struct.pack_into("<5H", out, at - base, u, v, w, 36, ord(c))


def menu(data):
    """FRONTEND.OVR, same length: the edges of the letters fade to the page's blue. The game's fade to a warm grey."""
    out = bytearray(data)
    for o, (w, h) in MENU.items():
        n, _, _, cw, ch = struct.unpack_from("<I4H", data, o + 8)
        if data[o:o + 8] != b"\x10\0\0\0\x08\0\0\0" or (cw, ch) != (16, 1) or struct.unpack_from("<2H", data, o + 8 + n + 8) != (w // 4, h):
            raise SystemExit("FRONTEND.OVR +%X is not the lettering we know" % o)
        for k in range(1, 16):
            v, = struct.unpack_from("<H", data, o + 20 + 2 * k)
            if v:
                lit = max(0, min(1, ((v >> 5 & 31) - 17) / 13))
                r, g, b = [round(p + (31 - p) * lit) for p in PAGE]
                struct.pack_into("<H", out, o + 20 + 2 * k, v & 0x8000 | r | g << 5 | b << 10)
    return bytes(out)
