"""figure.py — paints the pictures of the Ancillotti (at most 16 colours each): python3 cars/ancillotti/figure.py [gialla|blu|rossa] -> tex/*.png
A livery is a change of colours only (LIVREE): the points of every picture stay the same."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); K = 4
# tank and board: body, lit, shade | side panel | its oval, its edge | mudguards: body, lit, shade. The blue is that of an old DKW; the red is ours
LIVREE = {"gialla": ((224, 188, 30), (246, 218, 74), (176, 142, 20), (222, 220, 222), (214, 180, 36), (150, 122, 22), (224, 188, 30), (246, 218, 74), (176, 142, 20)),
          "blu": ((44, 120, 190), (92, 166, 226), (28, 84, 142), (44, 120, 190), (214, 180, 36), (28, 84, 142), (222, 220, 222), (242, 242, 240), (170, 170, 176)),
          "rossa": ((190, 30, 30), (232, 74, 62), (134, 18, 22), (222, 220, 222), (190, 30, 30), (120, 18, 20), (190, 30, 30), (232, 74, 62), (134, 18, 22))}
NERO, NERO_HI, NERO_LO = (30, 30, 33), (62, 62, 68), (16, 16, 18)
ALU, ALU_HI, ALU_LO, ALU_DK = (136, 134, 134), (178, 176, 174), (98, 96, 96), (56, 55, 56)
BIANCO, ROSSO, ARANCIO = (232, 232, 230), (196, 32, 34), (222, 92, 36)
F = {"a": "..../..../.##./...#/.###/#..#/.###", "n": "..../..../###./#..#/#..#/#..#/#..#", "c": ".../.../.##/#../#../#../.##", "i": "#/./#/#/#/#/#", "l": "#/#/#/#/#/#/#",
     "o": "..../..../.##./#..#/#..#/#..#/.##.", "t": ".#./.#./###/.#./.#./.#./.##", "1": ".#/##/.#/.#/.#", "2": "##./..#/.#./#../###", "5": "###/#../##./..#/##.",
     "A": ".#./#.#/###/#.#/#.#", "N": "#..#/##.#/#.##/#..#/#..#", "C": ".##/#../#../#../.##", "I": "#/#/#/#/#", "L": "#../#../#../#../###", "O": ".#./#.#/#.#/#.#/.#.", "T": "###/.#./.#./.#./.#."}


class Tela:
    def __init__(s, name, w, h, bg):
        s.name, s.w, s.h = name, w, h; s.im = Image.new("RGB", (w * K, h * K), bg); s.d = ImageDraw.Draw(s.im); s.used = [bg]; s.late = []; s.hole = None
    def c(s, col):
        if col not in s.used: s.used.append(col)
        return col
    def poly(s, p, col): s.d.polygon([(x * K, y * K) for x, y in p], fill=s.c(col))
    def rect(s, x0, y0, x1, y1, col): s.d.rectangle([x0 * K, y0 * K, x1 * K - 1, y1 * K - 1], fill=s.c(col))
    def disc(s, x, y, rx, col, ry=None): ry = ry or rx; s.d.ellipse([(x - rx) * K, (y - ry) * K, (x + rx) * K, (y + ry) * K], fill=s.c(col))
    def line(s, p, col, w=1.): s.d.line([(x * K, y * K) for x, y in p], fill=s.c(col), width=max(1, round(w * K)), joint="curve")
    def text(s, x, y, t, col):
        for ch in t:
            r = F[ch].split("/")
            s.late += [(x + i, y + j, s.c(col)) for j, row in enumerate(r) for i, b in enumerate(row) if b == "#"]; x += len(r[0]) + 1
        return x
    def save(s):
        a = np.array(s.im.resize((s.w, s.h), Image.BOX)).astype(int); pal = np.array(s.used); i = ((a[:, :, None] - pal) ** 2).sum(3).argmin(2)
        for x, y, col in s.late:
            if 0 <= x < s.w and 0 <= y < s.h: i[y, x] = s.used.index(col)
        rgb = pal[i]; al = np.full(i.shape, 255)
        if s.hole is not None: al[s.hole] = 0; rgb[s.hole] = 0
        assert len(s.used) <= 15, (s.name, len(s.used))
        Image.fromarray(np.dstack([rgb, al]).astype("uint8")).save(os.path.join(HERE, DIR, s.name + ".png"))


def paint(livrea):
    global DIR
    DIR = "tex" if livrea == "gialla" else "tex-" + livrea; os.makedirs(os.path.join(HERE, DIR), exist_ok=True)
    B, HI, LO, PAN, OV, EDGE, FB, FH, FL = LIVREE[livrea]
    for side in "lr":                                                # tank: x forward 13..-5 = 90 px, z 34..22 = 48 px; l is seen with the front on the left
        t = Tela("tank_" + side, 90, 48, B); fx = (lambda x: x) if side == "l" else (lambda x: 90 - x)
        t.rect(0, 0, 90, 9, HI); t.rect(0, 38, 90, 48, LO)
        t.poly([(fx(16), 29), (fx(90), 29), (fx(90), 38), (fx(20), 38)], NERO)
        t.rect(min(fx(20), fx(72)), 29, max(fx(20), fx(72)), 38, B); t.poly([(fx(12), 29), (fx(20), 29), (fx(20), 38)], NERO)
        t.line([(fx(12), 38.5), (fx(90), 38.5)], NERO, 1); t.line([(fx(72), 31.5), (fx(90), 31.5)], B, .8)
        t.text(24 if side == "l" else 90 - 70, 30, "ancillotti", NERO)
        x = fx(12); t.disc(x, 17, 6.5, ROSSO); t.disc(x, 17, 3.6, (236, 200, 40)); t.rect(x - 6, 16, x + 6, 18.4, BIANCO); t.disc(x, 17, 1.6, NERO); t.save()
        p = Tela("panel_" + side, 60, 52, PAN); fx = (lambda x: x) if side == "l" else (lambda x: 60 - x)      # x -2..-17 (4 px a unit), z 25..12
        p.rect(0, 0, 60, 3, BIANCO); p.poly([(fx(0), 0), (fx(6), 0), (fx(32), 52), (fx(24), 52)], (176, 174, 178))
        p.disc(fx(34), 27, 17, EDGE, 13); p.disc(fx(34), 26.6, 16.4, OV, 12.4); p.disc(fx(38), 33, 1.6, (120, 118, 122))
        a = 8 if side == "l" else 22; p.text(a, 5, "125", BIANCO if livrea == "blu" else ARANCIO); p.rect(a + 11, 5, a + 31, 10, NERO)
        for k in range(8): p.rect(a + 12.5 + 2.2 * k, 6.5, a + 13.7 + 2.2 * k, 8.6, BIANCO)
        p.save()
    t = Tela("tank_top", 32, 48, HI); t.rect(0, 0, 4, 48, B); t.rect(28, 0, 32, 48, B); t.save()
    t = Tela("fender", 32, 64, FB); t.rect(0, 0, 6, 64, FL); t.rect(26, 0, 32, 64, FL); t.rect(11, 0, 17, 64, FH); t.save()
    m = Tela("mask", 48, 64, B); m.poly([(15, 0), (22, 0), (20, 34), (13, 34)], HI); m.rect(0, 47, 48, 48, LO); m.save()
    f = Tela("light_head", 24, 24, (44, 44, 46)); f.disc(12, 12, 11, ALU_HI); f.disc(12, 12, 9.4, (150, 156, 158)); [f.line([(x, 4), (x, 20)], (118, 124, 128), .6) for x in (7, 10, 13, 16)]; f.disc(9, 8, 2.6, BIANCO); f.save()
    f = Tela("light_tail", 16, 16, (190, 24, 28)); f.rect(0, 0, 16, 5, (232, 60, 52)); f.rect(0, 12, 16, 16, (120, 14, 20)); f.save()
    s = Tela("seat", 64, 32, NERO); s.rect(0, 0, 64, 5, NERO_HI); s.rect(0, 5, 64, 8, (44, 44, 49)); s.rect(0, 27, 64, 32, NERO_LO); s.line([(56, 0), (56, 32)], NERO_LO, 1); s.save()
    s = Tela("seat_tail", 48, 16, NERO); s.rect(0, 0, 48, 2, NERO_HI); s.text(5, 5, "ancillotti", BIANCO); s.save()
    s = Tela("pouch", 48, 14, NERO); s.rect(0, 0, 48, 1, NERO_HI); s.text(4, 4, "ANCILLOTTI", BIANCO); s.save()
    e = Tela("engine", 60, 72, ALU)                                  # left x 8..-6; z 24..8 = 72 px
    e.rect(0, 0, 60, 40, ALU_DK)
    for k in range(9): e.rect(0, 1 + 4.4 * k, 60, 3.2 + 4.4 * k, ALU_HI if k < 3 else ALU)
    e.rect(0, 40, 60, 72, ALU); e.rect(0, 40, 60, 42, ALU_HI); e.rect(0, 67, 60, 72, ALU_LO); e.disc(18, 55, 11.5, ALU_LO); e.disc(18, 54.5, 10.4, ALU_HI); e.rect(12, 53, 24, 56.5, ALU_DK)
    for x in (36, 42, 48): e.line([(x, 50), (x + 3, 61)], ALU_DK, 1.8)
    e.save()
    m = Tela("molla", 12, 32, ALU_DK); [m.line([(0, 2 + 4 * k), (12, .5 + 4 * k)], (112, 110, 112), 1.6) for k in range(9)]; m.save()
    t = Tela("targa", 32, 24, BIANCO); t.rect(0, 0, 32, 1, ALU); t.rect(0, 23, 32, 24, ALU); t.text(12, 4, "AN", NERO); t.text(11, 13, "151", NERO); t.save()      # invented, never his
    # wheel: face 64 x 64 (clear between the spokes and in the corners), tread x 64-87
    w = Tela("wheel", 88, 64, (24, 24, 26)); w.disc(32, 32, 32, (24, 24, 26))
    y, x = np.mgrid[0:64, 0:88]; r, a = np.hypot(x + .5 - 32, y + .5 - 32), np.arctan2(y + .5 - 32, x + .5 - 32)
    for k in range(24): c, d = np.cos(k * np.pi / 12), np.sin(k * np.pi / 12); w.line([(32 + 28.6 * c, 32 + 28.6 * d), (32 + 31.6 * c, 32 + 31.6 * d)], (52, 52, 55), 2)
    w.disc(32, 32, 25.4, (48, 48, 50)); w.disc(32, 32, 24.4, ALU_HI); w.disc(32, 32, 21.6, ALU_LO); w.disc(32, 32, 20.8, ALU_DK)
    for k in range(12):
        b = k * np.pi / 6; w.line([(32 + 5 * np.cos(b + .5), 32 + 5 * np.sin(b + .5)), (32 + 21.4 * np.cos(b), 32 + 21.4 * np.sin(b))], ALU, 1.15)
    spokes = np.array(w.im.resize((88, 64), Image.BOX)).astype(int).sum(2) > 3 * 74
    w.disc(32, 32, 7, ALU_LO); w.disc(32, 32, 5.6, ALU); w.disc(32, 32, 2.2, ALU_DK)
    w.rect(64, 0, 88, 64, (24, 24, 26))
    for k in range(8):
        w.rect(66, 8 * k + 1, 73, 8 * k + 4.6, (56, 56, 59)); w.rect(79, 8 * k + 1, 86, 8 * k + 4.6, (56, 56, 59)); w.rect(72, 8 * k + 5, 80, 8 * k + 8, (46, 46, 49))
    w.hole = ((r > 31.9) & (x < 64)) | ((r < 20.6) & (r > 7) & ~spokes); w.save()


if __name__ == "__main__": paint((sys.argv[1:] or ["gialla"])[0])
