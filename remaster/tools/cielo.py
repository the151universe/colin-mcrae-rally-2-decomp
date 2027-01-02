#!/usr/bin/env python3
"""cielo.py — the sky of a redrawn arcade track: colours of the dome, horizon, clouds, sun's glow. tools/pista.py calls it for the looks that ask.

    python3 tools/cielo.py [inverno|estate|outback|laghi|provenza|savana|brughiera] [folder]      paints orizzonte.png, nubi.png and nubi_basse.png again (ours, from nothing): inverno = pista/2r, estate = pista/3r, outback = pista/4r, laghi = pista/5r, provenza = pista/6r, savana = pista/7r, brughiera = pista/8r

Where it all lives (GAME/8005CC88 draws, 800D3EE4 and 800D4E04 read the light block):
the light block of the hour (BFL 22 + hour; the arcade's Sweden runs at 12:00 = block 26; Greece at 16:00, which the game mixes from 15:00 and 17:00 = 27 and 28; Australia at 10:00 = block 25; Finland at 12:00 = block 26; France at 15:00 = block 27; Kenya at 10:00 = block 25; the United Kingdom at 12:00 = block 26): +1C top of the dome, +20 its foot, +24 the sun's corner and how
strongly, +28 tint of the horizon (128 = the picture's own colours), +34 tint of the sky file's model 4 (the sun's picture), +3C the glow round the sun.
+30, +54, +58 are the general light on ground, trees and cars: never touched here.
The sky file (HZB): model 0 the dome, 83 corners, no picture: a corner's colour is foot + (top - foot) x its height / 80 m. Only the direction of a corner is
seen, so moving a corner along its own line of sight chooses where the blue begins (`blue` below). Model 1 the horizon, model 4 the sun, always drawn, see-through
by adding.
The game's own clouds (model 3) and lightning (model 5) are switched off in dry weather (800D6670), the only one the arcade has: those two models become our two
decks of cloud, and src/neve.c turns and draws them: with the snow ("neve" in tools/piste.py), or alone where the sky says how fast (`turn` below).
"""
import math, os, struct, sys
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SKIES = {
    # Sweden, noon between two snow showers: slate blue overhead, paler and paler down to the hills, a veiled sun, two decks of cloud that travel.
    # blue = (degrees above the ground, share of the top's colour); strips = the turning decks: model of the sky file, picture, degrees above the ground of its
    # first and last row, rows of triangles
    "inverno": dict(block=26, top=(58, 84, 124), foot=(222, 232, 242), sun=(255, 246, 224, 150), disc=(176, 168, 150), strip=(128, 128, 128), glow=(255, 226, 184), below=(206, 220, 238),
                    blue=((0, 0), (3, .06), (8, .28), (14, .52), (25, .8), (39, .93), (60, .98), (90, 1)), eye=32, tall=446,
                    strips=((3, "nubi.png", 46, 8, 5), (5, "nubi_basse.png", 26, 5, 3))),
    # Greece, a summer afternoon by the sea: full blue overhead, a warm haze on the horizon, a strong sun, few white torn clouds, slow.
    # turn = how far the low deck and the high one have gone (src/neve.c, LOW and HIGH): nothing falls here, so the sky brings its own code
    "estate": dict(block=(27, 28), top=(14, 92, 200), foot=(246, 236, 212), sun=(255, 246, 214, 190), disc=(196, 190, 170), strip=(128, 128, 128), glow=(255, 224, 160), below=(166, 162, 128),
                   blue=((0, 0), (2, .06), (6, .30), (11, .55), (20, .78), (34, .92), (60, .98), (90, 1)), eye=32, tall=446,
                   strips=((3, "nubi.png", 50, 10, 5), (5, "nubi_basse.png", 24, 5, 3)), turn=("time * 5 >> 3", "time * 3 >> 3")),
    # Australia, ten in the morning in the outback: the disc's own turquoise, paler over the bush, a strong sun, small white heaps of cloud far apart, slower still
    "outback": dict(block=25, top=(0, 179, 195), foot=(180, 200, 215), sun=(255, 248, 220, 200), disc=(200, 192, 168), strip=(128, 128, 128), glow=(255, 226, 168), below=(134, 118, 74),
                    blue=((0, 0), (3, .02), (8, .10), (14, .22), (25, .41), (39, .62), (60, .87), (90, 1)), eye=32, tall=446,
                    strips=((3, "nubi.png", 50, 10, 5), (5, "nubi_basse.png", 24, 5, 3)), turn=("time >> 1", "time >> 2")),
    # Finland, noon at the end of summer: the disc's own light, cold blue, going white over the lakes; a veiled sun, a touch of pink; a thin high veil and long flat clouds, slow
    "laghi": dict(block=26, top=(18, 162, 248), foot=(196, 224, 247), sun=(255, 226, 214, 165), disc=(150, 110, 108), strip=(128, 128, 128), glow=(255, 110, 106), below=(98, 116, 114),
                  blue=((0, 0), (3, .10), (8, .27), (14, .40), (25, .54), (39, .70), (60, .88), (90, 1)), eye=32, tall=446,
                  strips=((3, "nubi.png", 50, 10, 5), (5, "nubi_basse.png", 24, 5, 3)), turn=("time * 5 >> 3", "time * 3 >> 3")),
    # France, late in a summer afternoon: the disc's own milky blue-green, paler still over the hills; a low pale sun in a wide warm halo; thin combed feathers and slim evening bars of cloud, slow
    "provenza": dict(block=27, top=(0, 116, 176), foot=(148, 174, 184), sun=(255, 250, 212, 178), disc=(84, 80, 66), strip=(128, 128, 128), glow=(215, 100, 30), below=(106, 115, 107),
                     blue=((0, 0), (3, .04), (8, .13), (14, .25), (25, .43), (39, .63), (60, .87), (90, 1)), eye=32, tall=446,
                     strips=((3, "nubi.png", 50, 10, 5), (5, "nubi_basse.png", 24, 5, 3)), turn=("time >> 1", "time * 3 >> 3")),
    # Kenya, ten in the morning on the high plains: the disc's own pale turquoise, whiter over the hills; a veiled cream sun in a wide halo; a thin high veil and small flat morning clouds, slow
    "savana": dict(block=25, top=(0, 179, 195), foot=(180, 200, 215), sun=(255, 252, 198, 235), disc=(213, 208, 188), strip=(128, 128, 128), glow=(255, 250, 222), below=(124, 124, 92),
                   blue=((0, 0), (3, .02), (8, .10), (14, .22), (25, .41), (39, .62), (60, .87), (90, 1)), eye=32, tall=446,
                   strips=((3, "nubi.png", 50, 10, 5), (5, "nubi_basse.png", 24, 5, 3)), turn=("time >> 1", "time * 3 >> 3")),
    # United Kingdom, noon at the end of summer in the northern fells: the disc's own clear full blue, paling over the hills; its pink-white sun and halo; hardly a cloud: a trace of
    # high veil and few small fair-weather ones, slow
    "brughiera": dict(block=26, top=(0, 167, 255), foot=(175, 215, 240), sun=(255, 197, 183, 150), disc=(94, 88, 86), strip=(128, 128, 128), glow=(255, 86, 84), below=(62, 80, 78),
                      blue=((0, 0), (4, .055), (10.5, .147), (12.8, .174), (23.5, .348), (34, .53), (41, .697), (58, .911), (90, 1)), eye=32, tall=446,
                      strips=((3, "nubi.png", 50, 10, 5), (5, "nubi_basse.png", 24, 5, 3)), turn=("time >> 1", "time * 3 >> 3")),
}


def light(blocks, name, report):
    """the hour's light block, in the stage file: the game reads it while loading"""
    S = SKIES[name]
    for n in np.atleast_1d(S["block"]).tolist():
        b = bytearray(blocks[n])
        for at, key in ((0x1C, "top"), (0x20, "foot"), (0x24, "sun"), (0x28, "strip"), (0x34, "disc"), (0x3C, "glow")):
            b[at:at + len(S[key])] = bytes(S[key])
        blocks[n] = bytes(b)
        report.append("sky: light block %d, %s" % (n, name))


def layers(b, name, folders, Model, words, report):
    """the sky file's blocks b, changed in place"""
    S = SKIES[name]
    # the dome: every ring of corners slides along its line of sight to the height that gives it its colour; the sun's corner stays (the light comes from it)
    m = Model(bytes(b[0]))
    v = np.frombuffer(bytes(m.verts), "<i2").reshape(-1, 4).astype(int)
    corner = np.array([struct.unpack_from("<I", m.tris, o + 12)[0] >> 10 * j & 1023 for o in range(0, len(m.tris), 16) for j in range(3)])
    high = v[:, 1].max()
    uses = np.bincount(corner, minlength=len(v)) * (v[:, 1] < high)
    sun, new = int(uses.argmax()), {}
    up = np.degrees(np.arcsin(v[:, 1] / np.linalg.norm(v[:, :3].astype(float), axis=1)))
    for ring in sorted(set(v[:, 1]) - {0, high}):  # a ring = the corners of one height: they must stay of one height (the game counts 20 rings at most)
        on = [i for i in range(len(v)) if v[i, 1] == ring and i != sun]
        if on:
            y = max(1, round(high * float(np.interp(up[on].mean(), *zip(*S["blue"])))))
            new.update({i: [round(v[i, 0] * y / ring), y, round(v[i, 2] * y / ring)] for i in on})
    for i, q in new.items():
        v[i, :3] = q
    assert len(set(v[:, 1])) <= 20
    m.verts = bytearray(v.astype("<i2").tobytes())
    b[0] = bytearray(m.bytes())
    # what lies under the horizon's picture: one colour (block 6, a table of 16 equal ones)
    r, g, bl = (round(x * 31 / 255) for x in S["below"])
    b[6][20:52] = struct.pack("<16H", *[0x8000 | r | g << 5 | bl << 10] * 16)
    # the horizon stands taller: its picture has more rows above the eye (`horizon` below), its upper edge goes up with them
    m = Model(bytes(b[1]))
    v = np.frombuffer(bytes(m.verts), "<i2").reshape(-1, 4).copy()
    v[v[:, 1] == v[:, 1].max(), 1] = S["tall"]
    m.verts = bytearray(v.tobytes())
    b[1] = bytearray(m.bytes())
    # two decks of cloud. Pictures: the high one in page 0E, rows 0-95 (blocks 14 and 13); the low one in page 0F, rows 128-191, that nobody uses (block 12, the
    # lightning's, goes there: it never strikes in dry weather). In page 0E rows 96-111 are the snow's (tools/neve.py) and row 127 holds the two tables of colours:
    # the table at 960,254 stays grey, the flakes wear it
    p = [next(q for q in (os.path.join(f, name) for f in folders) if os.path.exists(q)) for _, name, *_ in S["strips"]]
    (high_, one), (low_, two) = (deck(q) for q in p)
    assert high_.shape == (96, 256) and low_.shape == (64, 256)
    page = np.zeros((128, 256), np.uint8)
    page[:96] = high_
    for k, table in enumerate((one, two)):
        w = np.array(table)
        page[127, 64 * k:64 * k + 64] = np.stack([w >> 4 * j & 15 for j in range(4)], 1).ravel()
    grey = [0] + [0x8000 | x | x << 5 | x << 10 for x in (round(i * 31 / 15) for i in range(1, 16))]
    for block, x0 in ((14, 0), (13, 128)):         # page 0E: left half, right half
        n, x, y, w, h = struct.unpack_from("<I4H", b[block], 8)
        assert (x, y, w, h) == (960, 254, 16, 1)
        b[block][20:52] = struct.pack("<16H", *grey)
        x, y, w, h = struct.unpack_from("<4H", b[block], 8 + n + 4)
        assert (x, y, w, h) == (896 + x0 // 4, 0, 32, 128)
        b[block][8 + n + 12:8 + n + 12 + 8192] = words(page[:, x0:x0 + 128])
    n, = struct.unpack_from("<I", b[12], 8)
    b[12] = b[12][:8 + n] + struct.pack("<I4H", 12 + 8192, 960, 128, 64, 64) + words(low_)
    for (model, _, top, foot, rows), tex, v0, high in zip(S["strips"], ((0x0E, 896 >> 4 | 127 << 6), (0x0F, 912 >> 4 | 127 << 6)), (0, 128), (96, 64)):
        m = Model(bytes(b[model]))                 # 16 slices round, the picture four times; src/neve.c turns and draws them
        v, tris = bytearray(), bytearray()
        for j in range(rows + 1):
            e = math.radians(top + (foot - top) * j / rows)
            for i in range(16):
                a = math.radians(22.5 * i)
                v += struct.pack("<4h", *(round(2560 * q) for q in (math.cos(e) * math.sin(a), math.sin(e), math.cos(e) * math.cos(a))), 0x4141)
        for j in range(rows):
            y0, y1 = v0 + high * j // rows, v0 + high * (j + 1) // rows - 1
            for i in range(16):
                c = [(16 * (j + q) + (i + r) % 16, 64 * (i % 4) + 63 * r, (y0, y1)[q]) for q in (0, 1) for r in (0, 1)]
                for k in ((0, 1, 2), (1, 3, 2)):   # seen from inside: the game drops the ones turned away
                    tris += struct.pack("<4B6BHI", 128, 128, 128, 0, *[z for n in k for z in c[n][1:]], 0, c[k[0]][0] | c[k[1]][0] << 10 | c[k[2]][0] << 20)
        m.tex, m.verts, m.tris = [tex], v, tris
        struct.pack_into("<H", m.spr[0], 0x10, len(tris) // 16)
        b[model] = bytearray(m.bytes())
        b[model] += bytes(-len(b[model]) % 4)
    if S.get("turn"):
        import neve                                # here: it needs tools/pista.py, which needs this file
        b[0] += bytes(-len(b[0]) % 4) + neve.clouds(*S["turn"])
    report.append("clouds: two turning decks, %s" % " and ".join(p))


def deck(path):
    """a picture of clouds -> 16 indices, a table of 16 words. Its alpha is full (drawn solid), middle (half of what is behind shows) or nothing"""
    im = np.array(Image.open(path).convert("RGBA")).astype(int)
    q = np.where(im[..., 3] < 64, 0, (im[..., 0] >> 3 | im[..., 1] >> 3 << 5 | im[..., 2] >> 3 << 10) | np.where(im[..., 3] < 192, 0x8000, 0))
    table = [0] + sorted(set(q.ravel().tolist()) - {0})
    assert len(table) <= 16, (path, len(table))
    return np.searchsorted(table, q).astype(np.uint8), table + [0] * (16 - len(table))


# ---- the pictures ----
def ring(n, step, seed, w=512):
    """smooth noise that closes on itself, one value a column: n waves of random height, `step` apart"""
    r = np.random.default_rng(seed)
    x = np.arange(w) / w * n
    k = r.random(n + 1)
    k[n] = k[0]
    i = x.astype(int)
    f = x - i
    f = f * f * (3 - 2 * f)
    return (k[i] * (1 - f) + k[i + 1] * f) * step


def sheet(ny, nx, seed, h, w):
    """the same in two directions; it closes sideways"""
    r = np.random.default_rng(seed)
    k = r.random((ny + 2, nx))
    y, x = np.arange(h) / h * ny, np.arange(w) / w * nx
    j, i = y.astype(int)[:, None], x.astype(int)[None]
    g, f = y[:, None] - j, x[None] - i
    g, f = g * g * (3 - 2 * g), f * f * (3 - 2 * f)
    a = lambda q, p: k[q, p % nx]
    return (a(j, i) * (1 - f) + a(j, i + 1) * f) * (1 - g) + (a(j + 1, i) * (1 - f) + a(j + 1, i + 1) * f) * g


def horizon():
    """512x64, half the way round, closing on itself. The eye's level is row 32: above it what shows in the race, below it only from the high places.
    15 colours in all, so every piece of 64 dots keeps them exact and no seam shows"""
    W, H = 512, 64
    C = dict(luce=(250, 252, 255), neve=(202, 217, 237), ombra=(112, 142, 192), fondo=(82, 110, 160), roccia=(44, 58, 90),       # the high mountains
             colle=(84, 108, 142), colle2=(62, 84, 118),                                                       # wooded hills
             abete=(34, 48, 66), abete2=(54, 72, 94), brina=(152, 174, 206),                                   # firs by the lake; the range behind
             ghiaccio=(226, 235, 246), solco=(184, 204, 228),                                                  # the lake
             rosso=(178, 50, 40), buio=(108, 36, 38), tetto=(252, 253, 255))
    a = np.zeros((H, W, 3), np.uint8)
    full = np.zeros((H, W), bool)
    r = np.random.default_rng(151)

    def dot(x, y, c):
        if 0 <= y < H:
            a[y, x % W] = C[c]
            full[y, x % W] = True

    # a far range, pale, that fills the gaps
    far = 17 + ring(9, 7, 81) - 3.5 + ring(31, 3.4, 82) + ring(90, 1.4, 83)
    for x in range(W):
        for y in range(max(1, round(far[x])), 32):
            dot(x, y, "neve" if (far[x] - far[x - 2]) * .8 + ((x * 5 + y * 3) % 7) * .1 < .1 and y - far[x] < 6 else "brina")
    # the mountains, painted from the back: each peak has its own outline, a spine that wanders down, and ribs that open like a fan from the top; snow lit from the
    # left, blue shade on the right, bare rock between the ribs where it is steep
    peaks = [(int(x + r.integers(-8, 9)), float(h), float(s)) for x, h, s in ((16, 9, .40), (58, 3, .50), (98, 12, .36), (142, 1.5, .46), (186, 10, .42), (226, 13, .36), (268, 5, .48), (314, 1.5, .44),
                                                                                (352, 11, .38), (396, 4, .50), (438, 12, .36), (478, 7, .44))]
    fold = sheet(24, 90, 7, H, W)
    for n, (px, h, s) in sorted(enumerate(peaks), key=lambda q: q[1][1], reverse=True):
        q = np.random.default_rng(300 + n)
        left, right = ring(40, 3.6, 400 + n), ring(110, 1.7, 500 + n)
        fan = q.uniform(0, 6.28, 4)
        for d in range(-72, 73):
            x = (px + d) % W
            top = h + s * abs(d) ** .96 + (left[x] - 1.8 + right[x] - .8) * min(1, .15 + abs(d) / 9)
            for y in range(max(1, round(top)), 32):
                deep = y - h
                spread = (d - 4 * math.sin(deep * .33 + px) * min(1, deep / 8)) / (deep + 3)        # 0 = on the spine, about 2 = the outline
                rib = .8 * math.sin(spread * 7 + fan[0] + deep * .10) + .6 * math.sin(spread * 17 + fan[1] - deep * .16) + 1.7 * (fold[y, x] - .5)
                rock = rib > .95 and y - top > 1 and deep > 3
                if spread * 1.5 + rib * .4 < .1:
                    dot(x, y, "ombra" if rock else "neve" if rib > .35 else "luce")
                else:
                    dot(x, y, "roccia" if rock else "fondo" if rib > .15 else "ombra")

    # the wooded hills: a toothed line of firs, dark tops, snowy clearings
    line = 23.5 + ring(7, 6, 21) - 3 + ring(19, 2.4, 22)
    open_ = sheet(7, 26, 23, H, W)
    for x in range(W):
        top = round(line[x]) - (1 if x % 3 == 0 else 0) - int(r.random() < .3)
        for y in range(top, 46):
            deep = y - line[x]
            c = "colle" if (x + y // 2) % 3 or deep < 1 else "colle2"
            if open_[y, x] > .66 and deep > 2:
                c = "solco"
            elif deep > 6 and (x * 7 + y * 3) % 5 < 2:
                c = "colle2"
            dot(x, y, c)

    # the frozen lake, with its two shores
    shore = 30.0 + ring(9, 2.0, 31)
    near = 41 + ring(6, 7, 32) + ring(23, 1.5, 33)
    for x in range(W):
        for y in range(round(shore[x]), H):
            dot(x, y, "ghiaccio")
        for y in range(round(shore[x]), H):
            if math.sin(y * 1.9 + 2.2 * math.sin(x / W * 2 * math.pi * 3) + 3 * open_[y, x]) > .78:
                dot(x, y, "solco")

    def fir(x, foot, tall, frost=.3):
        for i in range(tall):
            wide = 0 if i < max(1, tall * .3) else 1 if i < tall * .75 or tall < 6 else 2
            for d in range(-wide, wide + 1):
                dot(x + d, foot - tall + 1 + i, "brina" if d == -wide and wide and r.random() < frost else "abete" if d >= 0 else "abete2")

    # woods on the far shore, in stretches; between them the farms, on the open snow
    woods = ring(11, 1, 41)
    for x in range(0, W):
        if woods[x] > .42 and r.random() < .75:
            fir(x, round(shore[x]) + int(r.integers(0, 2)), int(r.integers(4, 6 + round(5 * (woods[x] - .3)))), .22)

    def house(x, foot, wide, tall):
        for i in range(wide):
            for j in range(tall):
                dot(x + i, foot - j, "buio" if i >= wide - max(1, wide // 4) else "rosso")
            dot(x + i, foot - tall, "tetto")
            if tall > 2 and 0 < i < wide - 1:
                dot(x + i, foot - tall - 1, "tetto")
        if tall > 2:
            dot(x + 1, foot - 1, "tetto")

    clear = [x for x in range(W) if all(woods[(x + k) % W] < .40 for k in range(-7, 8))]
    farms, last = [], -99
    for x in clear:
        if x - last > 60:
            farms.append(x)
            last = x
    for x in farms:
        y = round(shore[x]) + 1
        for q in range(-9, 13):
            dot(x + q, y + 1, "solco")
        house(x - 6, y, 7, 3)
        house(x + 3, y + 1, 4, 2)
        fir(x + 9, y + 1, 6)

    # this side of the lake: woods seen from above, only from the high places
    for y in range(40, H):
        for x in range(0, W, 2):
            if y >= near[x] and r.random() < .30:
                fir(x + int(r.integers(0, 2)), y, int(r.integers(4, 7)), .5)
    out = np.dstack([a, np.where(full, 255, 0).astype(np.uint8)])
    return Image.fromarray(out)


def ramp(shade, alpha, dark, light, solid, veil):
    """shade 0-1 and cover 0-1 -> RGBA with `solid` colours drawn full and `veil` drawn half: 15 in all"""
    dark, light = np.array(dark, float), np.array(light, float)
    out = np.zeros(shade.shape + (4,), np.uint8)
    for n, a, on in ((solid, 255, alpha >= .7), (veil, 128, (alpha >= .22) & (alpha < .7))):
        k = np.rint(np.clip(shade, 0, 1) * (n - 1)) / (n - 1)
        out[on] = np.dstack([dark + (light - dark) * k[..., None], np.full(shade.shape, a)])[on]
    return out


def small(a, k):
    return a.reshape(a.shape[0] // k, k, a.shape[1] // k, k).mean((1, 3))


def high_clouds():
    """256x96, a quarter of the way round, closing on itself: a broken sheet of grey cloud, thinner and flatter towards the hills"""
    W, H = 256, 96
    y = np.arange(H) / H
    far = (y ** 1.7 * .62 + y * .38) * (H - 1)                      # rows crowd together near the hills, as a flat sheet does far away
    def look(ny, nx, seed):
        s = sheet(ny, nx, seed, H, W)
        i = np.minimum(far.astype(int), H - 2)
        f = (far - i)[:, None]
        return s[i] * (1 - f) + s[i + 1] * f
    k = .46 * look(5, 4, 71) + .27 * look(11, 9, 72) + .16 * look(22, 18, 73) + .11 * look(40, 34, 74)
    k = (k - k.mean()) / k.std()
    cover = np.clip((k + .75) * 1.1, 0, 1)
    lit = k - np.roll(np.roll(k, 3, 1), 3, 0)                       # the side towards the light
    shade = .50 - .20 * k + .34 * lit + .62 * (y[:, None] - .42)
    cover *= np.clip(y / .16, 0, 1)[:, None] * np.clip((1 - y) / .22, 0, 1)[:, None]
    return Image.fromarray(ramp(shade, cover, (74, 92, 122), (222, 230, 240), 9, 6))


def low_clouds(clouds=((34, 34, 44, 24), (112, 24, 30, 14), (170, 39, 48, 26), (236, 27, 24, 13), (78, 52, 28, 9), (214, 54, 30, 8)), dark=(80, 98, 132), light=(250, 251, 254), torn=.35, bright=0):
    """256x64, a quarter of the way round, closing on itself: heaped snow clouds, white above, blue-grey flat bellies"""
    W, H, K = 256, 64, 4
    r = np.random.default_rng(90)
    yy, xx = np.mgrid[0:H * K, 0:W * K] / K
    deep = np.full(yy.shape, -1.0)
    lit = np.zeros(yy.shape)
    # each cloud: where its belly is, half its width, how tall
    for cx, base, wide, tall in clouds:
        for _ in range(int(wide * 1.7)):
            q = r.uniform(-1, 1)
            top = tall * (1 - abs(q) ** 1.8)
            rad = r.uniform(.22, .46) * max(top, tall * .35)
            x, y = cx + q * wide, base - rad * .35 - r.random() ** .8 * max(0, top - rad * 1.3)
            dx, dy = (xx - x + W / 2) % W - W / 2, (yy - y) * 1.15
            z2 = rad * rad - dx * dx - dy * dy
            z = np.sqrt(np.maximum(z2, 0)) + rad * .3
            on = (z2 > 0) & (z > deep) & (yy < base + 1.2 * np.sin(xx * .5))
            deep[on] = z[on]
            sun = (-.45 * dx - .75 * dy + .5 * np.sqrt(np.maximum(z2, 0))) / rad       # light from above, from the left
            lit[on] = (.44 + .42 * sun - .52 * np.clip(1 - (base - yy) / tall, 0, 1) ** 2 + .16)[on]
    grain = sheet(20, 46, 91, H, W)
    cover, shade = small((deep > 0).astype(float), K), small(np.where(deep > 0, lit, 0), K)
    shade = shade / np.maximum(cover, .01) + (grain - .5) * .16
    soft = np.pad(cover, 2, mode="wrap")
    soft = sum(soft[2 + j:2 + j + H, 2 + i:2 + i + W] for j in (-1, 0, 1) for i in (-1, 0, 1)) / 9
    shade = np.where(cover > .01, shade, .62)
    cover = np.clip(.55 * cover + .55 * soft + (grain - .5) * torn * ((soft < .95) & (soft > .04)), 0, 1)
    cover[:2] = 0
    return Image.fromarray(ramp(shade + bright, cover, dark, light, 9, 6))


def shore():
    """512x64, half the way round, closing on itself: the Greek coast from the hills. Row 32 is the eye's level, so the sea ends exactly there; above it veiled
    mountains, with gaps where only islands stand on the water; below it the land comes down to the sea: white villages, olive groves, dry fields. 15 colours"""
    W, H = 512, 64
    C = dict(velo=(186, 202, 216), velo2=(160, 182, 206), monte=(124, 156, 182), monte2=(150, 172, 182),       # far range, near range: shade and sunny side
             mare=(150, 194, 218), mare2=(74, 144, 194), mare3=(44, 108, 170), riva=(104, 196, 200),           # the sea far, middle, near; the shallows
             terra=(208, 192, 154), terra2=(184, 170, 132), olivo=(146, 154, 120), olivo2=(110, 126, 100),      # dry fields, groves: seen through the haze
             bianco=(255, 253, 246), ombra=(190, 200, 216), tetto=(196, 104, 72))                              # houses: walls in the sun and in the shade, roofs
    a = np.zeros((H, W, 3), np.uint8)
    full = np.zeros((H, W), bool)
    r = np.random.default_rng(153)
    x_ = np.arange(W)

    def dot(x, y, c):
        if 0 <= y < H:
            a[y, x % W] = C[c]
            full[y, x % W] = True

    # the sea, everywhere: the land then covers it
    for y in range(32, H):
        for x in range(W):
            wave = math.sin(y * 2.3 + 2 * math.sin(x / W * 2 * math.pi * 5) + 1.3 * math.sin(x / W * 2 * math.pi * 17))
            dot(x, y, "mare" if y < 34 or y == 34 and wave > 0 else "mare2" if y < 38 or y < 41 and wave > .1 else "mare3" if wave < .8 else "mare2")
    # mountains: massifs with open sea between them; sunny side on the left
    def range_(peaks, rough, seed, sunny, shade, slope):
        top = np.full(W, 99.)
        for px, h, wide in peaks:
            d = np.abs((x_ - px + W // 2) % W - W // 2)
            top = np.minimum(top, 32.5 - (32 - h) * np.clip(1 - d / wide, 0, 1) ** slope)
        rise = np.clip((32 - top) / 8, 0, 1)
        top = top + (ring(26, rough, seed) + ring(70, rough * .5, seed + 1) - rough * .75) * rise
        fold = .6 * sheet(12, 60, seed + 2, H, W) + .4 * sheet(26, 128, seed + 3, H, W)
        for x in range(W):
            for y in range(max(1, round(top[x])), 32 + (top[x] < 31)):
                lean = (top[(x + 3) % W] - top[(x - 3) % W]) * .30 + 3.4 * (fold[y, (x + (y - round(top[x])) // 2) % W] - .5)
                dot(x, y, sunny if lean < .0 else shade)
    range_(((40, 13, 80), (110, 17, 60), (250, 19, 62), (330, 12, 86), (400, 17, 54)), 3.0, 11, "velo", "velo2", 1.0)
    range_(((66, 20, 44), (300, 19, 52), (352, 22, 48)), 2.6, 21, "monte2", "monte", .9)
    range_(((172, 27, 17), (194, 29, 13), (452, 25, 22), (478, 28.5, 14)), 1.2, 31, "monte2", "monte", .8)      # islands
    # the land: a coast that goes in and out, bays under the gaps
    coast = 42 + ring(5, 7, 41) - 3.5 + ring(17, 4, 42) - 2 + ring(60, 1.2, 43)
    for px, up, wide in ((66, 8, 50), (320, 9, 64)):       # under the near mountains the land reaches them
        d = np.abs((x_ - px + W // 2) % W - W // 2)
        coast -= up * np.clip(1.4 - 1.4 * d / wide, 0, 1)
    field, grove = sheet(12, 34, 44, H, W), sheet(9, 24, 45, H, W)
    for x in range(W):
        c0 = max(33, round(coast[x]))
        for y in range(c0, H):
            dot(x, y, "terra" if field[y, x] > .46 or y == c0 else "terra2")
        if c0 > 35:
            dot(x, c0 - 1, "riva")
            if x % 7 < 4:
                dot(x, c0 - 2, "riva")
    # olive groves: rows of round crowns, wider apart the nearer they are; loose scrub elsewhere
    for y in range(35, H):
        near = (y - 34) / 30
        step = 3 if near < .45 else 4
        for x in range(0, W):
            if y <= coast[x] + 1:
                continue
            if grove[y, x] > .5 and y % (2 if near < .45 else 3) == 0 and (x + (y // 2) % 2 * 2) % step == 0:
                dot(x, y, "olivo2")
                dot(x + 1, y, "olivo2" if near >= .45 and r.random() < .5 else "olivo")
                dot(x, y - 1, "olivo")
                if near >= .45:
                    dot(x + 1, y - 1, "olivo")
            elif grove[y, x] < .3 and r.random() < .22:
                dot(x, y, "olivo" if r.random() < .6 else "olivo2")

    def house(x, y, w, h, roof):
        for i in range(w):
            for j in range(h):
                dot(x + i, y - j, "ombra" if i >= w - max(1, w // 3) else "bianco")
            if roof:
                dot(x + i, y - h, "tetto")

    def village(x, n, wide):
        """houses heaped on the slope by the water, a church with its dome above them"""
        spots = sorted((int(r.integers(1, 9)), int(r.integers(-wide, wide + 1))) for _ in range(n))
        for up, dx in spots:
            y = round(coast[(x + dx) % W]) + up
            if abs(dx) + up < wide + 5:
                house(x + dx, y, int(r.integers(2, 5)), int(r.integers(2, 4)), r.random() < .28)
        y = round(coast[x % W]) + 1
        house(x - 2, y, 5, 4, False)
        for i, j, c in ((-1, 4, "mare3"), (0, 4, "mare3"), (1, 4, "mare3"), (0, 5, "mare3"), (3, 4, "bianco"), (3, 5, "bianco"), (3, 6, "bianco")):
            dot(x + i, y - j, c)

    for x, n, wide in ((22, 14, 11), (128, 26, 18), (214, 16, 12), (286, 12, 10), (384, 28, 19), (470, 14, 11)):
        village(x, n, wide)
    for _ in range(26):                            # lone houses and cypresses in the fields
        x, y = int(r.integers(0, W)), int(r.integers(46, 62))
        if y > coast[x] + 4:
            house(x, y, 3, 2, r.random() < .5)
            for j in range(4):
                dot(x + 4, y - j, "olivo2")
    return Image.fromarray(np.dstack([a, np.where(full, 255, 0).astype(np.uint8)]))


def cirrus():
    """256x96, a quarter of the way round, closing on itself: a few high white feathers, combed by the wind, blue between them"""
    W, H = 256, 96
    y, x = np.mgrid[0:H, 0:W]
    bend = 9 * np.sin(x / W * 2 * np.pi + .6) + 4 * np.sin(x / W * 4 * np.pi + 2)
    q = np.clip(y + bend * .8 + 6 * (sheet(5, 7, 60, H, W) - .5), 0, H - 1).astype(int)
    pick = lambda s, lean: s[q, (x + (lean * y).astype(int)) % W]
    threads = .5 * pick(sheet(34, 6, 61, H, W), 1.1) + .3 * pick(sheet(60, 11, 62, H, W), 1.4) + .2 * pick(sheet(30, 40, 63, H, W), .7)
    where = .35 * pick(sheet(6, 4, 70, H, W), .5) + .65 * pick(sheet(11, 7, 71, H, W), 1.2)
    where = (where - where.mean()) / where.std()
    threads = (threads - threads.mean()) / threads.std()
    cover = np.clip(.42 * (where - .3), 0, .6) + np.clip(where, 0, 1) * .34 * threads
    edge = np.arange(H) / H
    cover *= (np.clip(edge / .14, 0, 1) * np.clip((1 - edge) / .2, 0, 1))[:, None]
    return Image.fromarray(ramp(.55 + .25 * threads + .3 * cover, np.clip(cover, 0, 1), (206, 224, 244), (255, 255, 255), 6, 9))


def puffs():
    """256x64: small fair-weather clouds, far apart, torn by the wind"""
    return low_clouds(((40, 30, 26, 11), (66, 34, 15, 6), (150, 22, 20, 8), (206, 42, 28, 10), (232, 45, 14, 5), (110, 50, 18, 5)), (168, 190, 218), (255, 255, 252), 1.1, .22)


def plain():
    """512x64, half the way round, closing on itself: the bush of the outback, in the sand and olive of the disc's own horizon. Row 32 is the eye's level, where the plain ends in
    dust; above it flat-topped hills, pale and far or a little warmer and nearer, and lines of gum trees; two wind pumps with their water tanks. 15 colours"""
    W, H = 512, 64
    C = dict(velo=(196, 180, 160), velo2=(180, 164, 148),                                                      # the far hills: sunny side and shade
             rosso=(188, 148, 112), rosso2=(170, 130, 100), rosso3=(150, 114, 92), falda=(178, 156, 118),      # the near ones: bands of rock, clefts, the slope at their feet
             polvere=(204, 188, 158), terra=(158, 136, 90), terra2=(136, 118, 74), paglia=(196, 176, 116),     # dust on the horizon, earth, dry grass
             gomma=(126, 124, 74), gomma2=(102, 102, 56), scuro=(80, 82, 44),                                  # gum trees: in the light, in the shade, the nearest
             ferro=(240, 236, 226), buio=(84, 66, 60))                                                         # iron sheet, posts
    a = np.zeros((H, W, 3), np.uint8)
    full = np.zeros((H, W), bool)
    r = np.random.default_rng(154)

    def dot(x, y, c):
        if 0 <= y < H:
            a[y, x % W] = C[c]
            full[y, x % W] = True

    # the plain: long flat streaks of earth and dry grass, finer towards the horizon
    streak, grass = sheet(40, 9, 60, H, W), sheet(26, 22, 61, H, W)
    for y in range(31, H):
        for x in range(W):
            c = "terra" if streak[y, x] > .47 else "terra2"
            if grass[y, x] > .64 and (x + y) % 2:
                c = "paglia"
            dot(x, y, "polvere" if y < 33 or y == 33 and (x + y) % 2 else c)
    cleft, gully = ring(256, 1, 62), sheet(9, 80, 63, H, W)

    def mesa(px, h, half, far):
        """a flat top, a cliff in bands, a slope of fallen rock; its foot is lost in the dust"""
        deep = (32 - h) * .5
        for d in range(-half - 60, half + 61):
            x, out = (px + d) % W, abs(d) - half
            edge = h + round(cleft[x] * 1.3) * (out > -4) + (half > 14 and cleft[(x // 9 * 9) % W] > .72)
            top = edge if out <= 0 else h + deep * min(1, .55 + out * .45) + max(0, out - 1) * .55
            for y in range(max(1, round(top)), 32):
                cliff, right = out <= 0 and y < h + deep, d > half * .45
                if cliff:
                    band = (y - h) % 4 == 2
                    c = "rosso3" if cleft[x] > .8 or right and cleft[x] > .45 else "rosso2" if right or band else "rosso"
                else:
                    c = "rosso2" if gully[y, x] + .22 * (d > 0) > .72 else "falda"
                    if y > 29 and (x + y) % 2:
                        c = "polvere"
                if far:
                    c = "velo2" if c in ("rosso2", "rosso3") else "polvere" if c == "polvere" else "velo"
                dot(x, y, c)

    for px, h, half in ((30, 22, 30), (118, 19, 24), (176, 24, 16), (262, 21, 38), (352, 23, 18), (420, 18, 20), (486, 24, 14)):
        mesa(px, h, half, True)
    for px, h, half in ((74, 19, 22), (212, 21, 13), (236, 25, 7), (318, 17, 30), (452, 22, 16)):
        mesa(px, h, half, False)

    def gum(x, foot, tall, near=False):
        """a bare trunk that forks, a loose flat crown"""
        light, dark = ("gomma2", "scuro") if near else ("gomma", "gomma2")
        wide = max(1, round(tall * .5))
        for j in range(max(1, tall // 2)):
            dot(x, foot - j, "buio" if near else dark)
        crown, lean = max(2, round(tall * .55)), r.uniform(-.8, .8)
        for j in range(crown):
            w = wide * math.sqrt(max(0, 1 - ((j + .3 - crown * .45) / (crown * .62)) ** 2)) + r.uniform(-.7, .7)
            for d in range(-wide - 1, wide + 2):
                if abs(d - lean * (j < crown / 2)) <= w and r.random() < .9:
                    dot(x + d, foot - tall + 1 + j, light if d < 1 and j < 2 or r.random() < .2 else dark)

    # gum trees: a broken line where the plain ends, then rows along dry creeks, wider apart and larger the nearer they are
    line = ring(13, 1, 64)
    for x in range(W):
        if line[x] > .4 and r.random() < .62:
            gum(x, 33, int(r.integers(2, 4 + round(3 * line[x]))))
    for foot, step, tall, seed in ((37, 5, 5, 65), (42, 8, 7, 66), (49, 11, 9, 67), (58, 15, 12, 68)):
        creek, bend = ring(9, 1, seed), ring(5, 6, seed + 10) - 3
        for x in range(0, W, step):
            if creek[x] > .42:
                gum(x + int(r.integers(-2, 3)), round(foot + bend[x]), tall + int(r.integers(-1, 2)), foot > 45)
        for _ in range(60):                        # round bushes between them
            x, y = int(r.integers(0, W)), int(foot + r.integers(-3, 5))
            for d in range(1 + foot // 24):
                dot(x + d, y, "gomma2")
                dot(x + d, y - 1, "gomma")

    def pump(x, foot):
        """a wind pump on its iron legs and the tank beside it"""
        for j in range(9):
            dot(x - (j < 5) - (j < 2), foot - j, "buio")
            dot(x + (j < 5) + (j < 2), foot - j, "buio")
        for i, j in ((-2, 0), (2, 0), (0, -2), (0, 2), (-1, -1), (1, 1), (-1, 1), (1, -1), (-2, -1), (-2, 1), (2, -1), (2, 1), (-1, -2), (1, -2), (-1, 2), (1, 2)):
            dot(x + i, foot - 11 + j, "ferro")
        dot(x, foot - 11, "buio")
        for i in (3, 4, 5):
            dot(x + i, foot - 11, "buio")
        dot(x + 5, foot - 12, "ferro")
        for i in range(7):
            for j in range(4):
                dot(x + 6 + i, foot - j, "buio" if i > 4 or j == 0 else "ferro")

    # scrub everywhere between the rows, thicker the nearer: the disc's country is covered in it
    thick = sheet(30, 14, 70, H, W)
    for y in range(35, H):
        for x in range(W):
            if a[y, x].tolist() in ([158, 136, 90], [136, 118, 74]) and thick[y, x] + r.uniform(-.16, .16) > .60 - .003 * (y - 35):
                dot(x, y, ("gomma", "gomma2")[int(r.random() < .45)])
    pump(150, 35)
    pump(388, 34)
    return Image.fromarray(np.dstack([a, np.where(full, 255, 0).astype(np.uint8)]))


def lakes():
    """512x64, half the way round, closing on itself: Finnish lake country in the blue-grey of the disc's own horizon. Row 32 is the eye's level; above it three lines of long
    wooded hills with air between them, below it a pale lake with islands and headlands, a few red cottages, then the near forest, in the colour the haze gives to woods. 15 colours"""
    W, H = 512, 64
    C = dict(lontano=(136, 163, 178), lontano2=(126, 153, 168), medio=(110, 136, 148), medio2=(99, 125, 137), vicino=(88, 112, 121), vicino2=(76, 99, 108),      # three lines of hills: light, shade
             aria=(152, 177, 190),                                                                             # the mist at their feet
             lago=(172, 196, 211), luce=(204, 221, 231), riflesso=(126, 151, 166),                             # the lake, the sun on it, the hills in it
             abete=(72, 92, 94), bosco=(86, 106, 104), bosco2=(108, 126, 120),                                 # firs on the shores; the near forest, shade and light
             rosso=(150, 78, 70), bianco=(228, 232, 230))                                                      # cottages; their roofs, birch trunks
    a = np.zeros((H, W, 3), np.uint8)
    full = np.zeros((H, W), bool)
    r = np.random.default_rng(155)

    def dot(x, y, c):
        if 0 <= y < H:
            a[y, x % W] = C[c]
            full[y, x % W] = True

    # hills: worn down by the ice, long and round, a fine tooth of treetops; paler and paler to the foot, where the next line begins
    def hills(top, foot, light, dark, seed, tooth):
        patch = .65 * sheet(14, 22, seed, H, W) + .35 * sheet(32, 90, seed + 1, H, W)
        bank = np.clip(ring(12, 1.7, seed + 2) - .5 + ring(40, .3, seed + 3), 0, 1)
        slope = np.roll(top, -5) - np.roll(top, 5)
        for x in range(W):
            t = round(top[x] - tooth * r.random())
            for y in range(max(1, t), foot):
                c = dark if patch[y, x] + .05 * slope[x] > .53 else light
                left = foot - y
                if left < 4:                       # the mist lies in long thin banks, not everywhere
                    c = "aria" if left < 4 * bank[x] else light
                dot(x, y, c)
    hills(16.5 + ring(5, 11, 11) - 4.5 + ring(13, 3, 12) - 1.5, 30, "lontano", "lontano2", 13, .6)
    hills(22 + ring(7, 11, 21) - 4.5 + ring(17, 3, 22) - 1.5, 32, "medio", "medio2", 23, 1.0)
    near = 27 + ring(9, 8, 31) - 4 + ring(23, 2.6, 32) - 1.3
    hills(near, 33, "vicino", "vicino2", 33, 1.6)

    # the lake: bright far away, the hills upside down along the far shore, long streaks of still and ruffled water
    shore = 31.6 + ring(11, 1.8, 41) - .9
    streak = sheet(34, 7, 42, H, W)
    for x in range(W):
        s = round(shore[x])
        for y in range(s, H):
            deep = y - s
            c = "riflesso" if deep < 1 + (32 - near[x]) * .45 and streak[y, x] < .62 else "luce" if streak[y, x] > .60 else "lago"
            dot(x, y, c)

    def fir(x, foot, tall, dark="abete", light="vicino2"):
        for i in range(tall):
            wide = (i + 1) // 2                    # a cone: seen large in the game, thin tips read as a skyline of towers
            for d in range(-wide, wide + 1):
                dot(x + d, foot - tall + 1 + i, light if d < 0 else dark)

    # islands and headlands: a low back of woods without a gap, its reflection under it
    for px, y, half, tall in ((36, 34, 15, 4), (78, 36, 9, 4), (140, 33, 22, 3), (196, 36, 13, 5), (247, 34, 9, 3), (300, 35, 20, 5), (352, 33, 11, 3), (398, 36, 12, 4), (455, 34, 21, 4), (497, 36, 7, 3)):
        for d in range(-half, half + 1):
            k = 1 - abs(d / half) ** 2.4
            for j in range(1 + round(k * tall * .6)):
                dot(px + d, y + 1 + j, "riflesso")
            dot(px + d, y, "bosco2" if d % 3 else "vicino2")
            for j in range(round(k * tall * .8 + r.random() * 1.2)):
                dot(px + d, y - j, "bosco2" if j == 0 or d % 5 == 1 else "abete" if d % 3 else "vicino2")

    # this side: the forest from above, in rows of crowns wider apart the nearer they are; the lake shows between its points
    edge = 41 + ring(7, 7, 51) - 3.5 + ring(29, 2.2, 52) - 1.1
    glade = sheet(16, 30, 53, H, W)
    for x in range(W):
        for y in range(max(38, round(edge[x])), H):
            dot(x, y, "bosco2" if glade[y, x] > .55 else "bosco")
    for y in range(37, H):
        for x in range(W):
            if y >= edge[x] and r.random() < .11:
                fir(x, y, int(r.integers(3, 5 + (y - 36) // 9)), "abete" if glade[y, x] < .5 else "bosco", "bosco2" if glade[y, x] < .5 else "vicino")

    # red cottages by the water, a boathouse, a few birches
    for x, y in ((62, 34), (170, 33), (226, 35), (330, 34), (424, 34)):
        y = round(shore[x]) + 1
        for d in range(-5, 9):
            dot(x + d, y + 1, "bosco2")
        for i in range(4):
            dot(x + i, y, "rosso")
            dot(x + i, y - 1, "rosso")
        for i in range(1, 3):
            dot(x + i, y - 2, "bianco")
        fir(x - 3, y, 5)
        fir(x + 6, y, 4)
    return Image.fromarray(np.dstack([a, np.where(full, 255, 0).astype(np.uint8)]))


def veil():
    """256x96, a quarter of the way round, closing on itself: a thin high sheet, combed flat, that the blue shows through; hardly ever solid"""
    W, H = 256, 96
    y, x = np.mgrid[0:H, 0:W]
    q = np.clip(y + 4 * np.sin(x / W * 2 * np.pi + 1) + 5 * (sheet(5, 5, 160, H, W) - .5), 0, H - 1).astype(int)
    pick = lambda s, lean: s[q, (x + (lean * y).astype(int)) % W]
    fine = .55 * pick(sheet(38, 9, 161, H, W), .5) + .45 * pick(sheet(60, 24, 162, H, W), .8)
    wide = .6 * pick(sheet(6, 3, 163, H, W), .4) + .4 * pick(sheet(13, 7, 164, H, W), .6)
    fine, wide = ((k - k.mean()) / k.std() for k in (fine, wide))
    edge = np.arange(H) / H
    cover = np.clip(.30 * (wide - .1) + .13 * fine, 0, .69) * (np.clip(edge / .16, 0, 1) * np.clip((1 - edge) / .2, 0, 1))[:, None]
    # never solid, and as blue as the sky where it begins: overhead a dot is large, a white edge showed as steps
    return Image.fromarray(ramp((cover - .22) / .47, cover, (112, 192, 246), (236, 246, 254), 5, 10))


def flats():
    """256x64: long flat clouds of a cool noon, in loose rows, blue-grey below"""
    return low_clouds(((30, 24, 34, 8), (62, 29, 20, 6), (118, 40, 30, 7), (160, 21, 22, 7), (208, 33, 32, 9), (238, 50, 20, 4), (84, 54, 22, 4), (170, 53, 16, 4)),
                      (158, 182, 206), (252, 252, 252), .9, .16)


def provence():
    """512x64, half the way round, closing on itself: the hills of inland Provence in the blue-grey of the disc's own horizon. Row 32 is the eye's level; above it three ranges
    with air between them, the farthest with one long bare mountain; below it a broad valley of fields, hedges and oak woods, two villages of stone with tiled roofs on their
    knolls, a bell tower each, farms with their cypresses; the lowest rows in the colour the haze gives to woods. A house is 2 or 3 dots, a tower 4: 1 dot = 0.35 degrees. 15 colours"""
    W, H = 512, 64
    C = dict(lontano=(124, 150, 166), lontano2=(116, 142, 158), medio=(115, 139, 149), medio2=(107, 130, 140), vicino=(106, 124, 126), vicino2=(97, 114, 114),      # three ranges: light, shade
             aria=(116, 132, 138),                                                                             # the mist at their feet
             campo=(140, 142, 116), campo2=(124, 140, 116),                                                    # fields: dry, green
             bosco=(107, 118, 108), bosco2=(95, 106, 96), cipresso=(76, 88, 81),                               # oak woods: light, shade; cypresses
             muro=(190, 178, 154), ombra=(146, 140, 132), tetto=(150, 122, 104))                                # stone in the sun and in the shade, tiles
    a = np.zeros((H, W, 3), np.uint8)
    full = np.zeros((H, W), bool)
    r = np.random.default_rng(156)
    x_ = np.arange(W)

    def dot(x, y, c):
        if 0 <= y < H:
            a[y, x % W] = C[c]
            full[y, x % W] = True

    def rise(px, h, left, right, power=1.0):
        """how many dots a mountain at px adds, long on one side"""
        d = (x_ - px + W // 2) % W - W // 2
        return h * np.clip(1 - np.abs(d) / np.where(d < 0, left, right), 0, 1) ** power

    def hills(top, foot, light, dark, seed, tooth):
        """spurs that run down from the crest, light on the left; the mist lies at the foot in long thin banks"""
        spur = .6 * sheet(7, 34, seed, H, W) + .4 * sheet(16, 84, seed + 1, H, W)
        bank = np.clip(ring(12, 1.7, seed + 2) - .5 + ring(40, .3, seed + 3), 0, 1)
        lean = np.roll(top, -4) - np.roll(top, 4)
        for x in range(W):
            t = round(top[x] - tooth * r.random())
            for y in range(max(1, t), foot):
                c = dark if spur[y, (x - (y - t) // 2) % W] - .045 * lean[x] > .52 else light
                if foot - y < 5 * bank[x]:
                    c = "aria"
                dot(x, y, c)
    hills(13.5 - rise(150, 8.5, 120, 70, 1.25) - rise(395, 6, 80, 120, 1.1) + ring(9, 4, 211) - 2 + ring(27, 1.4, 212) - .7, 31, "lontano", "lontano2", 213, 0)
    hills(19.5 - rise(40, 6, 70, 60) - rise(275, 7, 70, 90) - rise(470, 4, 50, 60) + ring(11, 4, 221) - 2 + ring(31, 1.6, 222) - .8, 33, "medio", "medio2", 223, 0)
    near = 28.5 - rise(205, 5, 44, 60) - rise(345, 4, 50, 40) - rise(500, 5, 50, 44) + ring(13, 3, 231) - 1.5 + ring(37, 1.2, 232) - .6
    hills(near, 35, "vicino", "vicino2", 233, .7)

    # the valley: long fields that get deeper the nearer they are, a hedge between one and the next
    wave, kind = ring(6, 5, 241) - 2.5 + ring(17, 1.6, 242) - .8, np.random.default_rng(243).random((9, 40))
    edges, wood = (34, 35.6, 37.6, 40.2, 43.6, 48, 53.6, 60, 70), .6 * sheet(9, 20, 244, H, W) + .4 * sheet(20, 52, 245, H, W)
    for x in range(W):
        for y in range(33, H):
            z = y - wave[x] * min(1, (y - 32) / 8)
            if y > 33 or near[x] > 33:
                row = int(np.searchsorted(edges, z))
                parts = 32 - 3 * row               # fields in this strip, all the way round
                at = x / W * parts + row * .37 + .02 * (y - 34)
                edge = at % 1 * W / parts < 1 or row and z - edges[row - 1] < 1
                k = kind[row, int(at) % parts]
                c = "bosco2" if edge and y > 35 else "campo" if k < .42 else "campo2" if k < .8 else "bosco"
                if y > 41 and c == "campo2" and k > .62 and (x + y // 2) % 3 == 0:      # vines, in rows
                    c = "bosco"
                dot(x, y, c)

    def oak(x, foot, size, light="bosco", dark="bosco2"):
        """a round crown, wider than tall"""
        for j in range(size):
            w = size * .72 * math.sqrt(max(0, 1 - ((j + .5 - size * .55) / (size * .62)) ** 2))
            for d in range(-round(w), round(w) + 1):
                dot(x + d, foot - size + 1 + j, light if d - .8 * j < -.2 * size and r.random() < .85 else dark)

    # oak woods: in patches, everywhere at the bottom, where only the high places look
    for y in range(35, H + 3):
        for x in range(W):
            if wood[min(y, H - 1), x] + .012 * (y - 44) > .54 and r.random() < (.5 if y < 42 else .20):
                oak(x, y, 2 if y < 41 else 3 if y < 50 else 4)

    def cypress(x, foot, tall):
        for j in range(tall):
            dot(x, foot - j, "cipresso")
            if tall > 3 and 0 < j < tall - 2:
                dot(x + 1, foot - j, "cipresso")

    def house(x, foot, wide, tall):
        for i in range(wide):
            for j in range(tall):
                dot(x + i, foot - j, "ombra" if i >= wide - max(1, wide // 3) else "muro")
            dot(x + i, foot - tall, "tetto")

    def village(px, foot, half, up):
        """a knoll, houses heaped on it from the back to the front, the church above them"""
        top = lambda d: foot - up * max(0, 1 - (d / half) ** 2) ** .8
        for d in range(-half - 3, half + 4):
            for y in range(round(top(d)), foot + 2):
                dot(px + d, y, "vicino" if (d * 3 + y * 5) % 7 < 4 else "vicino2")
        house(px - 1, round(top(0)) + 1, 5, 1)     # the church, its tower beside it
        for j in range(4):
            dot(px - 3, round(top(0)) + 1 - j, "muro")
            dot(px - 2, round(top(0)) + 1 - j, "ombra")
        dot(px - 3, round(top(0)) - 3, "tetto")
        dot(px - 2, round(top(0)) - 3, "tetto")
        for k in range(3):
            for d in range(-half + 3 - k, half - 2 + k, 4):
                if r.random() < .8:
                    q = d + int(r.integers(-1, 2))
                    house(px + q, round(top(q)) + 2 + 2 * k, int(r.integers(2, 4)), 1)
        for d in (-half, half, half + 2):
            oak(px + d, foot + 1, 3)

    village(98, 35, 13, 5)
    village(318, 36, 15, 5)
    for x, y in ((22, 38), (176, 37), (238, 41), (402, 38), (452, 42)):        # farms
        oak(x - 5, y, 3)
        house(x - 2, y, 4, 1 + (y > 40))
        house(x + 2, y + 1, 3, 1)
        for i in range(3):
            cypress(x + 6 + 2 * i, y + 1, 3 + (y > 40) - (i == 1))
    return Image.fromarray(np.dstack([a, np.where(full, 255, 0).astype(np.uint8)]))


def combed():
    """256x96, a quarter of the way round, closing on itself: a few long feathers of ice cloud, warm white, bent by the wind; the sky shows through all of them"""
    W, H = 256, 96
    y, x = np.mgrid[0:H, 0:W]
    q = np.clip(y + 3 * np.sin(x / W * 2 * np.pi + 2.2) + 1.5 * np.sin(x / W * 4 * np.pi), 0, H - 1).astype(int)
    pick = lambda s, lean: s[q, (x + (lean * y).astype(int)) % W]
    fine = .5 * pick(sheet(44, 5, 261, H, W), 1.3) + .5 * pick(sheet(70, 13, 262, H, W), 1.7)
    wide = .55 * pick(sheet(9, 3, 263, H, W), .9) + .45 * pick(sheet(17, 5, 264, H, W), 1.2)
    fine, wide = ((k - k.mean()) / k.std() for k in (fine, wide))
    edge = np.arange(H) / H
    cover = np.clip(.27 * (wide - .35) + .13 * fine * (wide > -.4), 0, .69) * (np.clip(edge / .16, 0, 1) * np.clip((1 - edge) / .2, 0, 1))[:, None]
    # never solid, and as blue as the sky where it begins (as in `veil`)
    return Image.fromarray(ramp((cover - .22) / .47, cover, (150, 186, 196), (244, 240, 226), 5, 10))


def bars():
    """256x64: slim flat clouds of the evening, far apart, cream above, a little lilac below"""
    return low_clouds(((26, 26, 30, 6), (58, 31, 18, 5), (112, 43, 34, 6), (150, 22, 20, 5), (196, 34, 34, 7), (236, 51, 24, 4), (78, 55, 22, 4)),
                      (160, 176, 188), (242, 236, 220), .55, .08)


def savannah():
    """512x64, half the way round, closing on itself: the high plains of Kenya in the blue-grey of the disc's own horizon. Row 32 is the eye's level; above it four ranges in
    the mist, each darker than the one behind: a long flat scarp with an old volcano on it, two lines of worn hills, low knolls; below it the open plain, pale far away and
    straw nearer, with dark lines of thorn along the dry rivers, umbrella acacias standing alone, a red earth track and two rings of round huts. 1 dot = 0.35 degrees. 15 colours"""
    W, H = 512, 64
    C = dict(lontano=(148, 180, 188), lontano2=(140, 172, 180), medio=(132, 164, 172), medio2=(124, 156, 164), vicino=(116, 148, 156), vicino2=(108, 140, 142),      # the ranges: light, shade
             aria=(156, 180, 188),                                                                             # the mist at their feet
             piana=(164, 172, 156), piana2=(148, 156, 132), erba=(140, 140, 108), erba2=(124, 124, 92),         # the plain: far, less far, straw, its hollows
             macchia=(100, 116, 100), macchia2=(84, 100, 84),                                                  # thorn and crowns: in the light, in the shade
             terra=(156, 132, 100), paglia=(180, 164, 124))                                                    # the track; thatch
    a = np.zeros((H, W, 3), np.uint8)
    full = np.zeros((H, W), bool)
    r = np.random.default_rng(157)
    x_ = np.arange(W)

    def dot(x, y, c):
        if 0 <= y < H:
            a[y, x % W] = C[c]
            full[y, x % W] = True

    def rise(px, h, left, right, power=1.0):
        """how many dots a mountain at px adds, long on one side"""
        d = (x_ - px + W // 2) % W - W // 2
        return h * np.clip(1 - np.abs(d) / np.where(d < 0, left, right), 0, 1) ** power

    def hills(top, foot, light, dark, seed, mist, edge):
        """gullies that run down from the crest; the mist lies at the foot in long thin banks. edge: the colour of a dot the crest only half fills, or a flat crest reads as stairs"""
        spur = .6 * sheet(6, 30, seed, H, W) + .4 * sheet(14, 76, seed + 1, H, W)
        bank = np.clip(ring(12, 1.7, seed + 2) - .4 + ring(40, .3, seed + 3), 0, 1)
        lean = np.roll(top, -4) - np.roll(top, 4)
        for x in range(W):
            t = int(np.ceil(top[x] - .12))
            if t - top[x] > .40:
                dot(x, t - 1, edge)
            for y in range(max(1, t), foot):
                c = dark if spur[y, (x - (y - t) // 2) % W] - .045 * lean[x] > .53 else light
                dot(x, y, "aria" if foot - y < mist * bank[x] else c)
    # the scarp is flat above and falls at its ends; the volcano has its mouth open: two points and a dip
    scarp = np.minimum(rise(120, 16, 110, 90), 6.5) + np.minimum(rise(380, 14, 100, 110), 5)
    volcano = np.minimum(rise(262, 13, 62, 70, 1.35), 9.2 + .5 * np.sin(x_ * .9))
    hills(24.6 - .72 * np.maximum(scarp, volcano) + ring(13, 1.6, 311) - .8 + ring(43, .8, 312) - .4, 31, "lontano", "lontano2", 313, 5, "aria")
    hills(26.8 - rise(30, 5, 60, 80) - rise(196, 5, 60, 50) - rise(330, 5.5, 70, 60) - rise(450, 4, 50, 60) + ring(11, 3, 321) - 1.5 + ring(31, 1.2, 322) - .6, 32, "medio", "medio2", 323, 6, "lontano2")
    hills(29.8 - rise(90, 4, 40, 60) - rise(290, 3.5, 40, 40) - rise(410, 4.5, 60, 44) - rise(496, 3, 30, 40) + ring(15, 2.4, 331) - 1.2 + ring(41, 1, 332) - .5, 34, "vicino", "vicino2", 333, 4, "medio")

    # the plain: long flat swells, one tone passing into the next in thin streaks
    swell, streak = ring(5, 3, 341) - 1.5 + ring(13, 1.4, 342) - .7, .6 * sheet(30, 10, 343, H, W) + .4 * sheet(62, 34, 344, H, W)
    first = np.round(32.6 + ring(9, 1.6, 345) - .8).astype(int)
    for x in range(W):
        for y in range(first[x], H):
            z = y + swell[x] * min(1, (y - 32) / 9) + 9 * (streak[y, x] - .5)
            dot(x, y, "piana" if z < 36.5 else "piana2" if z < 41.5 else "erba" if z < 53 or streak[y, x] > .56 else "erba2")

    def acacia(x, foot, tall):
        """a thin trunk, a crown like a table: wide, flat, dark below"""
        wide = max(1, round(tall * .85))
        for j in range(tall):
            dot(x, foot - j, "macchia2")
        for d in range(-wide, wide + 1):
            dot(x + d, foot - tall, "macchia" if d < wide * .4 else "macchia2")
            if tall > 3:
                dot(x + d, foot - tall + 1, "macchia2" if abs(d) < wide else "macchia")
                if abs(d) < wide * .6:
                    dot(x + d, foot - tall - 1, "macchia")

    # thorn along the dry rivers: thin broken lines, thicker the nearer; between them trees alone, far apart
    for n, (foot, thick, tall) in enumerate(((34, 1, 2), (37, 1, 2), (41, 2, 3), (47, 2, 4), (55, 3, 6))):
        bend, on = ring(7, 3 + n, 351 + n) - 1.5 - n / 2, ring(17, 1, 361 + n) * .6 + ring(61, 1, 371 + n) * .4
        lump = ring(128, 1, 391 + n)
        for x in range(W):
            y = round(foot + bend[x])
            if on[x] > .56:
                for j in range(max(1, round(thick * 1.5 * min(1, 5 * (on[x] - .56)) * lump[x]))):
                    dot(x, y - j, "macchia2" if j == 0 or r.random() < .3 else "macchia")
        for x in range(0, W, 13 + 5 * n):
            if r.random() < .6:
                q = x + int(r.integers(-5, 6))
                acacia(q, round(foot + bend[q % W]) + int(r.integers(0, 3 + n)), tall + int(r.integers(0, 2)))

    # the track: it comes over a swell and winds down towards us
    for y in range(36, H):
        px = 214 + 16 * math.sin((y - 36) * .21) + (y - 36) * .8
        for d in range(1 + (y - 34) // 9):
            dot(round(px) + d, y, "terra")
    # huts: a ring of thorn, round thatch within
    for px, foot in ((158, 38), (436, 40)):
        for d in range(-7, 8):
            dot(px + d, foot + 1, "macchia" if d % 3 else "macchia2")
        for d in (-5, -1, 3):
            for i in range(3):
                dot(px + d + i, foot, "terra")
                dot(px + d + i, foot - 1, "paglia")
            dot(px + d + 1, foot - 2, "paglia")
    return Image.fromarray(np.dstack([a, np.where(full, 255, 0).astype(np.uint8)]))


def morning():
    """256x96, a quarter of the way round, closing on itself: a thin veil high up, drawn out by the wind, cream where it is thickest; the sky shows through all of it"""
    W, H = 256, 96
    y, x = np.mgrid[0:H, 0:W]
    q = np.clip(y + 4 * np.sin(x / W * 2 * np.pi + .7) + 1.5 * np.sin(x / W * 6 * np.pi + 2), 0, H - 1).astype(int)
    pick = lambda s, lean: s[q, (x + (lean * y).astype(int)) % W]
    fine = .5 * pick(sheet(40, 7, 381, H, W), -.9) + .5 * pick(sheet(66, 17, 382, H, W), -1.2)
    wide = .55 * pick(sheet(8, 3, 383, H, W), -.6) + .45 * pick(sheet(15, 6, 384, H, W), -.8)
    fine, wide = ((k - k.mean()) / k.std() for k in (fine, wide))
    edge = np.arange(H) / H
    cover = np.clip(.26 * (wide - .4) + .13 * fine * (wide > -.3), 0, .69) * (np.clip(edge / .16, 0, 1) * np.clip((1 - edge) / .2, 0, 1))[:, None]
    # never solid, and as blue as the sky where it begins (as in `veil`)
    return Image.fromarray(ramp((cover - .22) / .47, cover, (156, 204, 212), (246, 246, 228), 5, 10))


def fair():
    """256x64: the first small clouds of a fine morning, flat below, in loose rows far apart, cream above and the sky's own grey-blue below"""
    return low_clouds(((20, 25, 15, 6), (50, 45, 20, 5), (96, 33, 22, 7), (128, 52, 14, 4), (162, 24, 13, 5), (190, 41, 24, 7), (232, 30, 15, 5), (244, 54, 13, 3)),
                      (164, 196, 208), (250, 248, 232), .7, .14)


def fells():
    """512x64, half the way round, closing on itself: the northern fells in the blue-grey of the disc's own horizon. Row 32 is the eye's level; above it three lines of broad round
    hills, each darker than the one behind, their crests drawn soft (two dots of air between hill and sky, or a flat crest reads as stairs); below it a green dale: fields with dry
    stone walls, hedgerow trees, heather on the rises, three farms and a church with a square tower. 1 dot = 0.35 degrees across, 0.48 up. 15 colours"""
    W, H = 512, 64
    C = dict(orlo=(144, 190, 220), orlo2=(122, 166, 198),                                                      # the crest against the sky: mostly air, mostly hill
             lontano=(100, 140, 170), lontano2=(92, 131, 160), medio=(85, 119, 146), medio2=(78, 110, 134), vicino=(76, 104, 122), vicino2=(69, 96, 111),      # the hills: light, shade
             aria=(94, 128, 150),                                                                              # the mist at their feet
             campo=(84, 108, 106), campo2=(76, 99, 98), erica=(84, 100, 108), bosco=(66, 87, 90),               # pasture: two greens; heather; trees and hedges: all still in the blue air
             muro=(107, 123, 124), tetto=(91, 107, 116))                                                        # stone; slate
    a = np.zeros((H, W, 3), np.uint8)
    full = np.zeros((H, W), bool)
    r = np.random.default_rng(158)
    x_ = np.arange(W)

    def dot(x, y, c):
        if 0 <= y < H:
            a[y, x % W] = C[c]
            full[y, x % W] = True

    def fell(px, h, left, right):
        """how many dots a hill at px adds: round above, long at its foot"""
        d = (x_ - px + W // 2) % W - W // 2
        return h * (1 - np.clip(np.abs(d) / np.where(d < 0, left, right), 0, 1) ** 2) ** 2

    def hills(top, foot, light, dark, seed, mist, edge):
        """shallow gills that run down from the crest; edge = the colours of the dots the crest fills in part, the emptiest first"""
        spur = .65 * sheet(5, 22, seed, H, W) + .35 * sheet(12, 58, seed + 1, H, W)
        bank = np.clip(ring(12, 1.7, seed + 2) - .4 + ring(40, .3, seed + 3), 0, 1)
        lean = np.roll(top, -4) - np.roll(top, 4)
        for x in range(W):
            for y in range(max(1, int(top[x]) - 2), foot):
                fill = (y + .5 - top[x]) / 1.8 + .5            # how much of the dot is hill, the crest spread over almost two rows
                if fill < .22:
                    continue
                k = (fill - .22) / .60
                c = dark if spur[y, (x - (y - int(top[x])) // 2) % W] - .05 * lean[x] > .54 else light
                dot(x, y, edge[int(k * len(edge))] if k < 1 else "aria" if foot - y < mist * bank[x] else c)

    far = 28.5 - np.maximum.reduce([fell(70, 13.5, 105, 95), fell(142, 11.5, 80, 100), fell(250, 9.5, 90, 80), fell(338, 14, 100, 90), fell(404, 11, 70, 90), fell(480, 7.5, 70, 80)])
    far = sum(np.roll(far, k) for k in range(-6, 7)) / 13      # where two hills meet, a saddle and not a notch
    hills(far + ring(17, 1.5, 411) - .75 + ring(47, .5, 412) - .25, 31, "lontano", "lontano2", 413, 4, ("orlo", "orlo2"))
    mid = 30.4 - np.maximum.reduce([fell(20, 9, 70, 80), fell(118, 7.5, 60, 80), fell(212, 10.5, 90, 80), fell(300, 7, 60, 70), fell(382, 8.5, 70, 80), fell(458, 9.5, 70, 70)])
    mid = sum(np.roll(mid, k) for k in range(-5, 6)) / 11
    hills(mid + ring(15, 1.4, 421) - .7 + ring(43, .5, 422) - .25, 32, "medio", "medio2", 423, 4, ("lontano2",))
    near = 31.4 - np.maximum.reduce([fell(76, 6, 60, 70), fell(170, 5.5, 60, 60), fell(262, 6.5, 60, 60), fell(352, 5, 60, 50), fell(430, 6, 60, 60), fell(506, 5, 50, 50)])
    hills(near + ring(19, 1.3, 431) - .65 + ring(53, .5, 432) - .25, 35, "vicino", "vicino2", 433, 0, ("medio2",))

    # the dale: strips of fields that get deeper the nearer they are, a wall or a hedge between one and the next; heather where the ground swells
    wave, kind = ring(6, 5, 441) - 2.5 + ring(17, 1.6, 442) - .8, np.random.default_rng(443).random((9, 40))
    edges, moor = (34.5, 36.4, 38.8, 42, 46, 51, 57, 64, 72), .6 * sheet(7, 16, 444, H, W) + .4 * sheet(18, 48, 445, H, W)
    first = np.round(33.8 + ring(11, 1.8, 446) - .9).astype(int)
    for x in range(W):
        for y in range(first[x], H):
            z = y - wave[x] * min(1, (y - 32) / 8)
            row = int(np.searchsorted(edges, z))
            parts = 30 - 3 * row                   # fields in this strip, all the way round
            at = x / W * parts + row * .37 + .02 * (y - 34)
            k = kind[row, int(at) % parts]
            side, foot = at % 1 * W / parts < 1, row and z - edges[row - 1] < 1
            c = "campo" if k < .5 else "campo2"
            if moor[y, x] > .60:
                c = "erica"
            elif y > 35 and (side or foot):
                c = "muro" if (k * 7) % 1 < .45 and (x + y) % 4 else "bosco"
            dot(x, y, c)

    def tree(x, foot, size):
        """a round crown, a little wider than tall"""
        for j in range(size):
            w = size * .66 * math.sqrt(max(0, 1 - ((j + .5 - size * .55) / (size * .62)) ** 2))
            for d in range(-round(w), round(w) + 1):
                dot(x + d, foot - size + 1 + j, "bosco" if d > -w * .5 or r.random() < .4 else "campo2")

    wood = .6 * sheet(8, 18, 451, H, W) + .4 * sheet(20, 50, 452, H, W)
    for y in range(35, H + 3):
        for x in range(W):
            if wood[min(y, H - 1), x] > .60 and r.random() < (.35 if y < 42 else .13):
                tree(x, y, 2 if y < 41 else 3 if y < 50 else 5)

    def house(x, foot, wide, tall):
        for i in range(wide):
            for j in range(tall):
                dot(x + i, foot - j, "muro")
            dot(x + i, foot - tall, "tetto")

    for x, y in ((44, 38), (186, 39), (414, 38)):              # farms: a house, a barn, two trees against the wind
        tree(x - 5, y, 3)
        house(x - 2, y, 5, 2)
        house(x + 4, y + 1, 4, 1)
        tree(x + 10, y + 1, 3)
    for i in range(3):                                         # the church, its tower taller than its roof
        for j in range(5):
            dot(292 + i, 38 - j, "muro" if i < 2 else "tetto")
    house(295, 38, 6, 2)
    tree(304, 39, 4)
    tree(287, 39, 3)
    return Image.fromarray(np.dstack([a, np.where(full, 255, 0).astype(np.uint8)]))


def wisps():
    """256x96, a quarter of the way round, closing on itself: hardly a trace of high cloud; the sky shows through all of it. Its darkest is paler than the blue: near the sun a blue one read as a stain"""
    W, H = 256, 96
    y, x = np.mgrid[0:H, 0:W]
    q = np.clip(y + 5 * np.sin(x / W * 2 * np.pi + 3.9) + 1.5 * np.sin(x / W * 4 * np.pi + 1), 0, H - 1).astype(int)
    pick = lambda s, lean: s[q, (x + (lean * y).astype(int)) % W]
    fine = .5 * pick(sheet(42, 6, 461, H, W), 1.0) + .5 * pick(sheet(68, 15, 462, H, W), 1.4)
    wide = .55 * pick(sheet(8, 3, 463, H, W), .7) + .45 * pick(sheet(16, 5, 464, H, W), 1.0)
    fine, wide = ((k - k.mean()) / k.std() for k in (fine, wide))
    edge = np.arange(H) / H
    cover = np.clip(.24 * (wide - .75) + .12 * fine * (wide > 0), 0, .69) * (np.clip(edge / .16, 0, 1) * np.clip((1 - edge) / .2, 0, 1))[:, None]
    return Image.fromarray(ramp((cover - .22) / .47, cover, (164, 206, 238), (226, 236, 244), 5, 10))


def fleece():
    """256x64: few small clouds of a fine noon, far apart, white above, below the blue-grey of the air under them"""
    return low_clouds(((30, 27, 15, 6), (92, 44, 19, 5), (141, 24, 11, 5), (196, 36, 18, 6), (240, 51, 12, 3)), (152, 194, 224), (246, 248, 250), .7, .12)


HEAPS = dict(dark=(176, 186, 210), light=(255, 254, 248), torn=.7, bright=.16)


def high_heaps():
    """256x96, a quarter of the way round: the heaps overhead, few and larger; nothing in the top rows, nor in the last ones"""
    out = Image.new("RGBA", (256, 96))
    out.paste(low_clouds(((36, 30, 25, 15), (92, 55, 17, 9), (150, 24, 14, 8), (186, 48, 27, 14), (242, 60, 11, 6)), **HEAPS), (0, 27))
    return out


def low_heaps():
    """256x64: the same clouds far away, small, flat below, in loose rows"""
    return low_clouds(((22, 27, 13, 8), (58, 44, 17, 7), (84, 20, 8, 5), (122, 34, 19, 10), (150, 49, 10, 4), (182, 25, 11, 6), (212, 43, 15, 7), (244, 53, 9, 4)), **HEAPS)


PICTURES = {"inverno": ("2r", horizon, high_clouds, low_clouds), "estate": ("3r", shore, cirrus, puffs),
            "outback": ("4r", plain, high_heaps, low_heaps), "laghi": ("5r", lakes, veil, flats),
            "provenza": ("6r", provence, combed, bars),
            "savana": ("7r", savannah, morning, fair),
            "brughiera": ("8r", fells, wisps, fleece)}

if __name__ == "__main__":
    sky = sys.argv.pop(1) if sys.argv[1:2] and sys.argv[1] in SKIES else "inverno"
    folder, *pictures = PICTURES[sky]
    to = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "pista", folder)
    for name, picture in zip(("orizzonte", "nubi", "nubi_basse"), pictures):
        picture().save(os.path.join(to, name + ".png"))
    print("painted:", to)
