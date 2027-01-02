#!/usr/bin/env python3
"""auto.py — turns our cars (tools/nostre.py; build/<car>/panda.json + tex/, from panda_esporta.py) into car files of the game.

    python3 tools/auto.py [car …] [--scala N]      -> build/auto/<CAR>_{C1,D1,D3,E3,F3}.BFL + build/auto/rapporto-<CAR>_<file>.json

A car file is a pack of items (tools/bfl.py): 0 car data, 1 the 3D model, 3 the inside-view model, 4 mud areas,
5-6 the paint (raw picture memory at 640,0 and 768,0), 7-10 small extra pictures, 11 (the Panda's only) the yellow
skin: the colour tables that differ, to be loaded over item 5's. What is not ours yet
(car data, inside view and its paint) is read from the owner's disc: `donor` in tools/nostre.py (the Mini for the Panda).
Game space: x forward, y up, z to the side, 1 unit = 1/32 m; a triangle is 3 picture positions, a paint number
and 3 corner numbers; a corner is a place and a surface direction.
Rules of the game's car code (GAME/8005E560) the file must respect: paints 0-6 belong to the wheels (the game swaps
them as the tyres get dirty) and wheel triangles may only use those; with a piece 14, the colours of paints 7 and 8
are blanked until the lamps are lit (SETUP/8005B778, GAME/8005DDB8): here they are an empty picture of their own, so
no part of the car vanishes; with a piece 7, paints 9-20 are the glass's
clean/cracked/broken states in three groups of four, and the game copies the first of each group over the other
three: here each group is one picture written four times, so nothing changes; a piece holds at most 341
corners; the four wheels are ONE shape, outer face to the car's left, and the places of the right-hand wheels
turn it half round (as in every car of the game); that shape has its face on both sides, because the race shows a
wheel from either side, and it is made the game's way (wheels()): a SQUARE with the round picture of the wheel, the
corners of the picture being holes, and a tread of a few sides inside it: round at any distance; pieces are drawn by a fixed nudge each (wheels +1, 5 +1, 8 -1, 6 +2, 13 -3, 14 -1), nearer = smaller.
"""
import json, math, os, struct, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(ROOT))
import bfl, nostre
from psxkit.disc import Disc
CUE = os.environ.get("CMR2_CUE", "")             # your disc (build.py says it)
# The five files of a car. C1: alone on screen and in the service area. D1 two players, D3 arcade, E3 rivals, F3 far
# away: one page of pictures instead of two (F3 half a page, elsewhere in picture memory), no inside, glass not
# see-through, and a lighter copy of the model (panda_esporta.py with its third word). F3 is one piece, wheels included.
# merge: how freely corners at the same place share one surface direction (0 = only when alike, 4 = always): fewer
# corners, so the file fits its room (room()). src: which copy of the model (after the car's own folder name).
LIVELLI = {
    "C1": dict(merge=0, src="", pages=2, rows=255, at=(640, 0), shrink=1, inside=True, one=False),
    "D1": dict(merge=0, src="-d", pages=1, rows=255, at=(640, 0), shrink=2, inside=False, one=False),
    "D3": dict(merge=4, src="-d3", pages=1, rows=255, at=(640, 0), shrink=2, inside=False, one=False),
    "E3": dict(merge=4, src="-e", pages=1, rows=255, at=(640, 0), shrink=2, inside=False, one=False),
    "F3": dict(merge=4, src="-f", pages=1, rows=126, at=(832, 256), shrink=4, inside=False, one=True),
}
BEHIND = 3                       # order number of piece 7 in its mesh: behind shell (+1) and glass (+2), not behind the road
UNIT = 32.0                      # game units per metre
PAINT = {"side_rl", "side_rr", "side_f", "front", "rear", "roof"}        # shiny like the game's paintwork
BODY = PAINT | {"glass"}         # pictures that carry the body colour ("glass" is the rear window with its red frame)
MODEL_RED = (165, 38, 62)        # the body red of the model, never touched here
# The second skin: Fiat's plain light yellow of the 1980s. A race's light is cold (grey Panda measured: service area x1.15,
# Finland x0.56 0.83 1.07, Italy x0.56 0.67 0.73: the eight rallies are all short of red), so a race has its own, warmer:
# yellow in all eight (hue 32-67 degrees), where the first one came out green or grey. C1 carries both. The arcade
# tracks (the lighter files) have a warmer light, where that one is mustard: theirs is paler.
YELLOW, YELLOW_RACE, YELLOW_ARCADE = (244, 202, 120), (255, 182, 74), (250, 198, 104)
YELLOW_DEPTH = 0.4               # the red's painted shadows go down to 40%: on a matt light colour that is dirt, so softer
HALF = {"sedili", "comandi", "plancia", "porta_a", "porta_p", "portellone"}  # seen only through the glass: half size

WHOLE = {"rear", "plate", "light_tail", "light_head", "roof", "glass", "trim", "wheel"}       # what one looks at all race long, from behind: never
                                 # cut down where there is a whole page (it was two thirds empty: 25/12/2026)


def source(car, level):
    return json.load(open(os.path.join(ROOT, "build", car["src"] + LIVELLI[level]["src"], "panda.json")))


EXTRA = 4608                                     # the bike's E3 carries its code and paints too (two players race with E3): what comes after the pictures is given back as soon as the car is in (GAME/8007F67C)


def room(level):
    """bytes a car file may be: the larger of two of the game's own cars, in whose place in memory it goes"""
    with Disc(CUE) as d:
        return max(-(-len(d.find("/CMR2/CARS/%s%s.BFL" % (n, level))) // 2048) * 2048 for n in ("CARS3/IA2", "CARS2/MA2"))


def srgb(c):
    return [int(round(255 * (12.92 * x if x < 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055))) for x in c[:3]]


def ps(rgb, stp=0):
    r, g, b = [min(31, (v + 4) >> 3) for v in rgb]
    w = r | g << 5 | b << 10
    return (w or 0x0421) | (0x8000 if stp else 0)


def body_share(rgb):
    """A colour as so much of the model's body red plus so much grey -> (share, grey); share 0 = not body paint."""
    r, g, b = rgb
    if r - g < 14 or r < 1.35 * g or b > 0.95 * r:
        return 0.0, 0.0
    a = (r - g) / (MODEL_RED[0] - MODEL_RED[1])
    return a, g - a * MODEL_RED[1]


def yellow(rgb, paint):
    a, grey = body_share(rgb)
    if not a:
        return rgb
    pure = a * MODEL_RED[0] / (a * MODEL_RED[0] + max(0.0, grey))       # an edge mixed with black plastic keeps its place
    k = a ** (1 - (1 - YELLOW_DEPTH) * pure)
    return [int(v * k + max(0.0, grey)) for v in paint]


def part_of(t, car, lv):
    o, m = t["o"], t["m"]
    if o.startswith("luce_") or o in car["absent"]:
        return None              # lamps that light up (flat when off)
    if not lv["inside"] and (o == "interni" or o.startswith("tergi_")):
        return None              # the lighter versions: no inside, no wipers
    if lv["one"]:
        return 14 if m in ("light_head", "light_tail") else 5
    if o.startswith("wheel_"):
        return {"wheel_FL": 1, "wheel_FR": 2, "wheel_RL": 3, "wheel_RR": 4}[o]
    if m == "vetri":
        return 6                 # glass: the game's own glass piece (fixed half brightness, nudged far)
    if o == "interni":
        return 7                 # seen through the glass: the game's piece for what lies on the windows (proven 25/12:
                                 # in piece 6 or in a piece pushed far it does not show)
    if m in ("light_head", "light_tail"):
        return 14
    if m in car.get("under", ()) or m in PAINT or m == "well":
        return 5                 # paintwork and wheel arches: same nudge as the wheels, so distance decides between them
    return 8                     # what sits ON the shell (bumpers, trim, rails, mirrors, plates): nudged nearer; one piece
                                 # cannot hold the whole shell (384 places, the limit is 341)


def atlas(mats, used, tex_dir, lv, two, made={}, liveries=()):
    """Every picture cut down to 16 colours, packed into the level's 256-wide pages; flat colours share one swatch. two: with a second paint"""
    PAGE_W, ROWS, (TX, TY) = 64 * lv["pages"], lv["rows"], lv["at"]
    items = []
    flats = sorted(m for m in used if not mats[m]["image"])
    names = sorted({mats[m]["image"] for m in used if mats[m]["image"]} - {"wheel"})
    for name in ["wheel"] + names:
        im = made.get(name) or Image.open(os.path.join(tex_dir, name + ".png")).convert("RGBA")
        k = 1 if name in WHOLE and lv["shrink"] == 2 else lv["shrink"] * (2 if name in HALF else 1)
        if k > 1:
            im = im.resize((max(1, im.width // k), max(1, im.height // k)), Image.NEAREST)
        a = np.array(im)
        holes = a[..., 3] == 0
        q = im.convert("RGB").quantize(colors=15, method=Image.MEDIANCUT, dither=Image.NONE)
        pal = (q.getpalette() + [0] * 45)[:45]
        idx = np.array(q) + 1
        idx[holes] = 0
        soft = {}
        for i in range(1, 16):
            al = a[..., 3][idx == i]
            soft[i] = len(al) and al.mean() < 250
            if soft[i]:              # the game's glass is always half see-through: a fainter glass keeps its strength by
                k = min(1.0, al.mean() / 127.5)          # being darker (the Panda's is a quarter: half the colour)
                pal[3 * i - 3:3 * i] = [int(round(v * k)) for v in pal[3 * i - 3:3 * i]]
        clut = [0] + [ps(pal[3 * i:3 * i + 3], soft[i + 1] and lv["inside"]) for i in range(15)]
        skins = [[0] + [ps(yellow(pal[3 * i:3 * i + 3], paint), soft[i + 1] and lv["inside"]) for i in range(15)]
                 for paint in ((YELLOW, YELLOW_RACE) if lv["inside"] else (YELLOW_ARCADE,))] if two and name in BODY else []
        for folder, _ in liveries:       # the same points in other colours: what each of the 15 is there
            b = np.array(Image.open(os.path.join(ROOT, folder, name + ".png")).convert("RGB").resize(im.size, Image.NEAREST))
            skins.append([0] + [ps([int(v) for v in np.median(b[idx == i], axis=0)]) if (idx == i).any() else 0 for i in range(1, 16)])
        items.append({"name": name, "idx": idx.astype(np.uint8), "clut": clut, "colours": len(im.getcolors(1 << 20)), "yellow": skins})
    items.insert(1, {"name": "#lamp", "idx": np.zeros((8, 8), np.uint8), "clut": [0] * 16, "colours": 0})
    if flats:
        idx = np.zeros((8, 8 * len(flats)), np.uint8)
        clut = [0] * 16
        for i, m in enumerate(flats):
            idx[:, 8 * i:8 * i + 8] = i + 1
            clut[i + 1] = ps(srgb(mats[m]["color"]))
        items.append({"name": "#flat", "idx": idx, "clut": clut, "flats": flats, "colours": len(flats),
                      "yellow": [[0] + [ps(new.get(m, srgb(mats[m]["color"]))) for m in flats] + [0] * (15 - len(flats)) for _, new in liveries]})
    cols = PAGE_W // 16                                        # colour tables side by side, under the pictures
    step = 2                                                   # rows between two lines of colour tables
    if lv["pages"] == 1:         # little room on the disc: the body's tables sit together, from the start of a row, and the
        step = 2 if lv is LIVELLI["E3"] else 1      # second skin sends only those rows. E3 is the ghost too: the game writes a grey table in the row under each one (SLUS/800311F0), over ours if there is one
        others = [it for it in items[2:] if it["name"] not in BODY]
        items = items[:2] + others[:cols - 2] + [it for it in items if it["name"] in BODY] + others[cols - 2:]
    CLUT_Y0 = ROWS - step * -(-len(items) // cols)
    free = [(p, 0, 0, 256, CLUT_Y0) for p in range(lv["pages"])]   # free rectangles: page, x, y, w, h
    for it in sorted(items, key=lambda i: -i["idx"].shape[0] * i["idx"].shape[1]):
        h, w = it["idx"].shape
        fit = [f for f in free if f[3] >= w and f[4] >= h]
        if not fit:
            raise SystemExit("the paint does not fit in the game's two pages: %s" % it["name"])
        f = min(fit, key=lambda f: min(f[3] - w, f[4] - h))
        free.remove(f)
        p, x, y, fw, fh = f
        it["page"], it["x"], it["y"] = p, x, y
        if fw - w < fh - h:                                    # cut the rest in two, the bigger piece kept whole
            free += [(p, x + w, y, fw - w, h), (p, x, y + h, fw, fh - h)]
        else:
            free += [(p, x + w, y, fw - w, fh), (p, x, y + h, w, fh - h)]
    vram = np.zeros((ROWS, PAGE_W), np.uint16)
    for n, it in enumerate(items):
        h, w = it["idx"].shape
        for yy in range(h):
            for xx in range(w):
                X = it["page"] * 256 + it["x"] + xx
                vram[it["y"] + yy, X >> 2] |= int(it["idx"][yy, xx]) << (4 * (X & 3))
        cx, cy = (n % cols) * 16, CLUT_Y0 + step * (n // cols)
        vram[cy, cx:cx + 16] = it["clut"]
        it["at"] = cx, cy
        it["tex"] = (TX // 64 + (16 if TY >= 256 else 0) + it["page"], ((TY + cy) << 6) | ((TX + cx) >> 4))
    assert items[0]["name"] == "wheel"
    def tim(x, y, w, h):
        return struct.pack("<2I", 0x10, 2) + struct.pack("<I4H", 12 + w * h * 2, TX + x, TY + y, w, h) + vram[y:y + h, x:x + w].astype("<u2").tobytes()
    first = tim(0, 0, PAGE_W, ROWS)
    seconds = []
    if two or liveries:
        skin = [it for it in items if it.get("yellow")]
        x0, x1 = min(it["at"][0] for it in skin), max(it["at"][0] for it in skin) + 16
        y0, y1 = min(it["at"][1] for it in skin), max(it["at"][1] for it in skin) + 1
        for k in range(len(skin[0]["yellow"])):
            for it in skin:
                vram[it["at"][1], it["at"][0]:it["at"][0] + 16] = it["yellow"][k]
            seconds.append(tim(x0, y0, x1 - x0, y1 - y0))
    return items, first, seconds


THIN = 0.045                     # metres: a strip of the shell narrower than this is a dot high, or none, on the screen


SIDES = {"C1": 12, "D1": 8, "D3": 8, "E3": 8, "F3": 6}      # of the tread (the game's own wheels: 8)


def wheels(tris, tex_dir, sides, ready):
    """The model's wheels -> the game's kind. (triangles in the model's own form for the four wheels, the picture: the face of
    the wheel seen straight on, round, holes at the corners, and beside it the tread). The tread never comes out of the round.
    ready: the model's picture is already that one, and stays as it is."""
    old = [t for t in tris if t["o"] == "wheel_FL"]
    P = np.array([[c["p"] for c in t["c"]] for t in old])
    U = np.array([[c["uv"] for c in t["c"]] for t in old])
    lo, hi = P.reshape(-1, 3).min(0), P.reshape(-1, 3).max(0)
    mid, R = (lo + hi) / 2, (hi[0] - lo[0]) / 2
    half = math.ceil(R * UNIT) / UNIT                           # of the square, on the game's grid
    wide = max(1, round((hi[1] - lo[1]) / 2 * UNIT)) / UNIT
    tex = np.array(Image.open(os.path.join(tex_dir, "wheel.png")).convert("RGBA"))
    th, tw = tex.shape[:2]
    if ready:
        return shape(tris, half, wide, R, sides, (th - .5) / tw, ((th + .5) / tw, 1 - .5 / th), (1 - .5 / tw, 1 - 3 / sides)), Image.fromarray(tex)
    look = lambda uv: tex[min(th - 1, max(0, int((1 - uv[1]) * th))), min(tw - 1, max(0, int(uv[0] * tw)))]
    D = int(round(2 * half * 64))                               # 64 dots a metre, as the model is painted
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    out_face = n[:, 1] > .3 * np.linalg.norm(n, axis=1)         # what is seen from the car's left
    tread = np.abs(n[:, 1]) < .3 * np.linalg.norm(n, axis=1)
    a, b = U[tread].reshape(-1, 2).min(0), U[tread].reshape(-1, 2).max(0)
    strip = tex[int((1 - b[1]) * th):max(int((1 - b[1]) * th) + 1, int((1 - a[1]) * th)), int(a[0] * tw):max(int(a[0] * tw) + 1, int(b[0] * tw))]
    if strip.shape[0] > strip.shape[1]:
        strip = strip.transpose(1, 0, 2)                        # the tread runs along the picture's width
    strip = np.array(Image.fromarray(strip).resize((max(2, min(strip.shape[1], 24)), max(2, int(round(2 * wide * 64)))), Image.NEAREST))
    pic = np.zeros((D, D + strip.shape[1], 4), np.uint8)
    pic[:strip.shape[0], D:] = strip
    pic[:strip.shape[0], D:, 3] = 255
    for j in range(D):
        for i in range(D):
            x, z = mid[0] - half + (i + .5) * 2 * half / D, mid[2] + half - (j + .5) * 2 * half / D
            if math.hypot(x - mid[0], z - mid[2]) > R:
                continue
            best = None
            for k in np.nonzero(out_face)[0]:
                (x0, _, z0), (x1, _, z1), (x2, _, z2) = P[k]
                d = (x1 - x0) * (z2 - z0) - (x2 - x0) * (z1 - z0)
                if not d:
                    continue
                w1, w2 = ((x - x0) * (z2 - z0) - (x2 - x0) * (z - z0)) / d, ((x1 - x0) * (z - z0) - (x - x0) * (z1 - z0)) / d
                if w1 >= -1e-6 and w2 >= -1e-6 and w1 + w2 <= 1 + 1e-6:
                    y = P[k][0][1] + w1 * (P[k][1][1] - P[k][0][1]) + w2 * (P[k][2][1] - P[k][0][1])
                    if best is None or y > best[0]:
                        best = (y, U[k][0] + w1 * (U[k][1] - U[k][0]) + w2 * (U[k][2] - U[k][0]))
            if best:
                pic[j, i] = look(best[1])
                pic[j, i, 3] = 255
    H, W = pic.shape[:2]
    return shape(tris, half, wide, R, sides, (D - .5) / W, (D / W + .5 / W, 1 - .5 / H), (1 - .5 / W, 1 - (strip.shape[0] - .5) / H), True), Image.fromarray(pic)


def shape(tris, half, wide, R, sides, part, a, b, along=False):
    """the four wheels as triangles. part: where in the picture's width the face ends (its last dot: one
    more is the tread's first, and it drew a dark line beside the wheel); a, b: two opposite corners of the piece of tread one
    side of the round shows; along: the tread runs along the picture's width (else down it)"""
    face = lambda x, z: [(x + half) / (2 * half) * part, 1 - (half - z) / (2 * half)]
    ring = []
    for k in range(sides):
        g = 2 * math.pi * (k + .5) / sides
        ring.append([math.trunc(R * math.cos(g) * UNIT) / UNIT, math.trunc(R * math.sin(g) * UNIT) / UNIT])
    made = []
    for name in ("wheel_FL", "wheel_FR", "wheel_RL", "wheel_RR"):
        Q = np.array([c["p"] for t in tris if t["o"] == name for c in t["c"]])
        c = (Q.min(0) + Q.max(0)) / 2

        def add(corners, normal=None):                          # corners: (x, y, z from the wheel's middle, picture place)
            p = np.array([q[:3] for q in corners])
            out = normal if normal is not None else p.mean(0) * (1, 0, 1)
            for tri in ((0, 1, 2), (0, 2, 3)):
                m = np.cross(p[tri[1]] - p[tri[0]], p[tri[2]] - p[tri[0]])
                if m @ out < 0:                                 # anticlockwise seen from outside
                    tri, m = tri[::-1], -m
                made.append({"o": name, "m": "wheel", "c": [{"p": list(c + p[v]), "n": list(normal if normal is not None else m / np.linalg.norm(m)),
                                                             "uv": corners[v][3]} for v in tri]})
        for s in (1, -1):                                       # the two faces: seen from the left and from the right
            add([(x * half * s, s * wide, z * half, face(x * half, z * half)) for x, z in ((-1, -1), (-1, 1), (1, 1), (1, -1))], (0, s, 0))
        for k in range(sides):
            (x0, z0), (x1, z1) = ring[k], ring[(k + 1) % sides]
            ab, ba = ([a[0], b[1]], [b[0], a[1]]) if along else ([b[0], a[1]], [a[0], b[1]])
            add([(x0, wide, z0, list(a)), (x0, -wide, z0, ab), (x1, -wide, z1, list(b)), (x1, wide, z1, ba)])
    return made


def plate(tex_dir):
    """The Panda's plate: XX 151 XX, on the picture's own 27 columns; the X is the picture's, the numbers are drawn here in its ink"""
    im = Image.open(os.path.join(tex_dir, "plate.png")).convert("RGBA")
    cut = lambda x, w: im.crop((x, 3, x + w, 8))
    X, clear = cut(10, 3), cut(9, 1)
    ink = min((X.getpixel((x, y)) for x in range(X.width) for y in range(X.height)), key=lambda c: sum(c[:3]))
    for x in range(6, 33):
        im.paste(clear, (x, 3))
    for x in (6, 10, 26, 30):
        im.paste(X, (x, 3))
    for x, rows in ((15, ("01", "11", "01", "01", "01")), (18, ("111", "100", "110", "001", "110")), (22, ("01", "11", "01", "01", "01"))):
        for y, row in enumerate(rows):
            for k, dot in enumerate(row):
                if dot == "1":
                    im.putpixel((x + k, 3 + y), ink)
    return im


def floor(tris, light):
    """The underside, for a shell that has none: dark plates at the
    height of the wheel arches' lower edge, between the arches and round them. light: the lighter files, the middle only."""
    body = np.array([[c["p"] for c in t["c"]] for t in tris if t["o"] == "body"])
    n = np.cross(body[:, 1] - body[:, 0], body[:, 2] - body[:, 0])
    if .5 * np.linalg.norm(n[n[:, 2] < -.8 * np.linalg.norm(n, axis=1)], axis=1).sum() > 2:
        return []                                               # it has one of its own
    W = np.array([c["p"] for t in tris if t["o"] == "body" and t["m"] == "well" for c in t["c"]])
    low = body.reshape(-1, 3)[body.reshape(-1, 3)[:, 2] < W[:, 2].min() + .15]
    z, back, front = W[:, 2].min(), low[:, 0].min() + .06, low[:, 0].max() - .06
    f, r = W[W[:, 0] > 0], W[W[:, 0] < 0]
    inner, side = min(np.abs(f[:, 1]).min(), np.abs(r[:, 1]).min()), np.abs(W[:, 1]).max() - .03
    plates = [(back, front, -inner, inner), (r[:, 0].max(), f[:, 0].min(), inner, side), (r[:, 0].max(), f[:, 0].min(), -side, -inner)]
    if not light:
        for q in (f, r):
            if np.abs(q[:, 1]).min() - inner > .05:
                plates += [(q[:, 0].min(), q[:, 0].max(), s * inner, s * np.abs(q[:, 1]).min()) for s in (1, -1)]
        plates += [(f[:, 0].max(), front, s * inner, s * side) for s in (1, -1)] + [(back, r[:, 0].min(), s * inner, s * side) for s in (1, -1)]
    made = []
    for x0, x1, y0, y1 in plates:
        y0, y1 = min(y0, y1), max(y0, y1)
        if x1 - x0 < .04:
            continue
        q = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]            # seen from below, anticlockwise
        for tri in ((0, 1, 2), (0, 2, 3)):
            made.append({"o": "body", "m": "well", "c": [{"p": [q[v][0], q[v][1], z], "n": [0, 0, -1], "uv": [0, 0]} for v in tri]})
    return made


def calm(tris):
    """The thin strips of the shell (the top of the bumper's step, of the bar over the plate) take the light of the wide face
    they border on. Facing the sky they were much lighter than what is round them, and one dot high: they blinked."""
    shell = [(t, np.array([c["p"] for c in t["c"]])) for t in tris if t["o"] == "body" and t["m"] in PAINT]
    wide, thin = [], []
    for t, p in shell:
        n = np.cross(p[1] - p[0], p[2] - p[0])
        longest = max(np.linalg.norm(p[i] - p[i - 1]) for i in range(3))
        (thin if np.linalg.norm(n) / (longest or 1) < THIN else wide).append((t, p, np.linalg.norm(n)))
    middle = np.array([p.mean(0) for _, p, _ in wide])
    for t, p, _ in thin:
        near = sorted(range(len(wide)), key=lambda i: min(np.linalg.norm(wide[i][1] - c, axis=1).min() for c in p) + .05 * np.linalg.norm(middle[i] - p.mean(0)))[:3]
        best = max(near, key=lambda i: wide[i][2])
        n = np.sum([c["n"] for c in wide[best][0]["c"]], 0)
        for c in t["c"]:
            c["n"] = list(n / np.linalg.norm(n))


def weld(tris):
    """The steps of the shell lower than the grid can hold (the bumper's, the bar over the plate: 3 cm) close: the two corners
    become the outer one, for every triangle of the body that stands there, so the shell stays closed; the step stays painted.
    As shapes they were strips one dot high that fell now over, now under the panel behind."""
    place = lambda c: tuple(c["p"])
    out = lambda p: math.hypot(p[0], p[1])
    goes = {}
    for t in tris:
        if t["o"] == "body" and t["m"] in PAINT:
            for i in range(3):
                a, b = sorted((place(t["c"][i]), place(t["c"][i - 1])), key=out)
                if 0 < math.dist(a, b) < 1.25 / UNIT and out(b) > out(goes.get(a, a)):
                    goes[a] = b
    for t in tris:
        if t["o"] == "body":
            for c in t["c"]:
                while place(c) in goes:
                    c["p"] = list(goes[place(c)])


def sink(tris):
    """The rear window goes one step of the grid inwards. In the model it lies 1.5 cm behind the shell, whose picture has the
    hole one sees it through: rounded to 3 cm it came out in front of the black frame here and there, and the two fought.
    The other windows stay where they are: from the side one would see past their edge."""
    glass = [c for t in tris if t["m"] == "vetri" and sum(c["n"][0] for c in t["c"]) < -1.5 for c in t["c"]]
    way = {}
    for c in glass:
        way[tuple(c["p"])] = way.get(tuple(c["p"]), 0) + np.array(c["n"])
    for c in glass:
        n = way[tuple(c["p"])]
        c["p"] = list(c["p"] - n / (np.linalg.norm(n) or 1) / UNIT)


def triangles(m, tim):
    """a model as the game will read it -> {piece: [(three corners in metres, middle colour lit from above, holes)]}, for
    ordine.py; holes = None, or (the 3 picture positions, 256 x 256 dots of its picture: True where nothing is drawn: the frame of the rear window)"""
    h = bfl.model(m)
    x0, y0, w, rows = struct.unpack_from("<4H", tim, 12)
    dots = np.frombuffer(tim, "<u2", offset=20, count=w * rows).reshape(rows, w)
    out, empty = {}, {}

    def hole(t, page, table):
        if (page, table) not in empty:
            four = dots[:, (page & 15) * 64 - x0:][:256, :64]
            index = np.stack([four >> 4 * j & 15 for j in range(4)], -1).reshape(four.shape[0], -1)
            nothing = dots[(table >> 6) - y0, (table & 63) * 16 - x0:][:16] == 0
            whole = np.zeros((512, 256), bool)
            whole[y0 & 255:(y0 & 255) + len(index), :index.shape[1]] = nothing[index]
            empty[page, table] = whole
        uv = np.array(t[:6]).reshape(3, 2)
        a, b = uv.min(0), uv.max(0) + 1
        return (uv, empty[page, table]) if empty[page, table][a[1]:b[1], a[0]:b[0]].any() else None
    for i in range(h["nNode"]):
        o = h["nodeo"] + 0xBC * i
        p, mesh = m[o + 0x14], struct.unpack_from("<i", m, o + 0x10)[0]
        if mesh < 0:
            continue
        q = h["mesho"] + mesh
        n, (a, b) = struct.unpack_from("<H", m, q + 0x1A)[0], struct.unpack_from("<2i", m, q + 0x1C)
        out[p] = []
        for k in range(n):
            t = struct.unpack_from("<6BHI", m, h["blobA"] + a + 12 * k)
            corner = [struct.unpack_from("<3h3b", m, h["blobB"] + b + 12 * ((t[7] >> 10 * j & 1023) // 3)) for j in range(3)]
            v, up = np.array([c[:3] for c in corner]) / UNIT, sum(c[4] for c in corner) / 381
            if p in (2, 4):
                v = v * (-1, 1, -1)          # the right-hand wheels are the same one, half turned
            if p < 5:
                v = v + np.array(struct.unpack_from("<3i", m, o + 0x6C)) / 65536
            page, table = h["tex"][t[6]]
            colours = []
            for s in ((.6, .2, .2), (.2, .6, .2), (.2, .2, .6), (.34, .33, .33)):
                u, y = int(sum(c * t[2 * j] for j, c in enumerate(s))), int(sum(c * t[2 * j + 1] for j, c in enumerate(s)))
                d = int(dots[y + (256 if page & 16 else 0) - y0, (page & 15) * 64 - x0 + u // 4]) >> 4 * (u & 3) & 15
                c = int(dots[(table >> 6) - y0, (table & 63) * 16 - x0 + d])
                colours.append([(c >> 5 * j & 31) * 8 for j in range(3)])
            out[p].append((v, np.mean(colours, 0) * (.75 + .5 * up), hole(t, page, table)))
    return out


def lamps(data, car):
    """item 0 with the lights where our car has them: section 0 = how many, then 40 bytes each"""
    if not car.get("lamps"):
        return data
    at = struct.unpack_from("<6H", data)
    new = struct.pack("<I", len(car["lamps"]))
    for x, y, z, way, size, kind in car["lamps"]:
        new += struct.pack("<9iI", 0, *[round(v * 65536) for v in (x, y, z, way, 0, 0, .4 if kind == 0xFF0309 else .2, size)], kind)
    return struct.pack("<6H", at[0], *[v + len(new) - (at[1] - at[0]) for v in at[1:]]) + new + data[at[1]:]


def aerials(data, car):
    """item 0 with our own aerials: section 3 = a direction the game keeps for itself, how many, then 32 bytes each (base, way at rest, length, colour: its last byte whole = a cord, src/leash.c)"""
    if car["aerial"] is None:
        return data
    at = list(struct.unpack_from("<6H", data))
    a, b = at[3:5]
    new = data[a:a + 12] + struct.pack("<I", len(car["aerial"]))
    for base, way, long, colour in car["aerial"]:
        way = np.array(way) / np.linalg.norm(way)
        new += struct.pack("<7i4B", *[round(float(v) * 65536) for v in (*base, *way, long)], *colour, 255)
    return struct.pack("<6H", *at[:4], *[v + len(new) - (b - a) for v in at[4:]]) + data[12:a] + new + data[b:]


def build(level="C1", scale=1, plan=None, write=True, car=nostre.PANDA):
    """plan = what ordine.py found (None: the one kept in ordine.json) -> (file, {piece: which triangle of the source each one is})"""
    lv = LIVELLI[level]
    src = source(car, level)
    mats = src["materials"]
    with Disc(CUE) as d:
        donor = bfl.blocks(d.find(car["donor"] % level))
    dm = donor[1]
    dh = bfl.model(dm)
    dnode, dmesh = {}, {}
    for i in range(dh["nNode"]):
        o = dh["nodeo"] + 0xBC * i
        dnode[dm[o + 0x14]] = bytearray(dm[o:o + 0xBC])
        mi = struct.unpack_from("<i", dm, o + 0x10)[0]
        if mi >= 0:
            dmesh[dm[o + 0x14]] = bytearray(dm[dh["mesho"] + mi:dh["mesho"] + mi + 0x4C])
    if plan is None:
        plan = json.load(open(os.path.join(HERE, "ordine.json"))).get(car["key"], {}).get(level, {})
    for i, t in enumerate(src["tris"]):
        t["i"] = i                   # the number ordine.json knows a triangle by
    whole = source(car, "C1")["tris"] if level != "C1" else src["tris"]
    round_, wheel_pic = wheels(whole, os.path.join(ROOT, "build", car["src"], "tex"), SIDES[level], car["ready"])   # never from a reduced wheel
    made = ([] if car is nostre.MOTO else floor(src["tris"], level != "C1")) + round_
    for i, t in enumerate(made):
        t["i"] = len(src["tris"]) + i            # after the model's own
    src["tris"] = [t for t in src["tris"] if not t["o"].startswith("wheel_")] + made
    for cure in car["cures"]:
        {"weld": weld, "sink": sink}[cure](src["tris"])
    if car is not nostre.MOTO:
        calm(src["tris"])
    rank = {t: i for i, t in enumerate(plan.get("order", []))}
    goes = {i: 8 for i in plan.get("over", [])} | {i: 5 for i in plan.get("under", [])}      # piece 5 <-> piece 8
    if any(part_of(t, car, lv) != 13 - goes[t["i"]] for t in src["tris"] if t["i"] in goes):
        raise SystemExit("ordine.json is of another model: python3 tools/ordine.py")
    tris = [(goes.get(t["i"]) or part_of(t, car, lv), t) for t in sorted(src["tris"], key=lambda t: rank.get(t.get("i"), -1))]
    tris = [(p, t) for p, t in tris if p]
    used = set()                 # one layout of pictures for all the files that share a place in picture memory: in an
    for name, other in LIVELLI.items():       # arcade race the rival's E3 pictures are loaded over the player's D3 (GAME/8007F460)
        if (other["at"], other["pages"], other["rows"]) == (lv["at"], lv["pages"], lv["rows"]):
            for t in source(car, name)["tris"]:
                if part_of(t, car, other):
                    used.add(t["m"])
    made_pics = {"wheel": wheel_pic} | ({"plate": plate(os.path.join(ROOT, "build", car["src"], "tex"))} if car is nostre.PANDA else {})
    items, tim, skins = atlas(mats, used, os.path.join(ROOT, "build", car["src"] + lv["src"], "tex"), lv, car["skins"] == 2, made_pics, car.get("liveries", ()) if level != "F3" else ())
    if car.get("liveries"):      # piece 11 is the bike's code (tools/disco.py), 12 its other paints one after the other
        skins = [b"", b"".join(skins)] if skins else []
    slots = [0] * 7 + [1, 1] + [2] * 4 + [3] * 4 + [4] * 4 + list(range(5, len(items)))   # item of each paint number
    by_img = {it["name"]: (slots.index(n), it) for n, it in enumerate(items)}
    flat = next((it for it in items if it["name"] == "#flat"), None)
    centre = {}
    for p, o in enumerate(("wheel_FL", "wheel_FR", "wheel_RL", "wheel_RR"), 1):
        P = np.array([c["p"] for q, t in tris if t["o"] == o for c in t["c"]])
        centre[p] = (P.min(0) + P.max(0)) / 2
    h0 = float(np.mean([centre[p][2] for p in centre])) - car["wheel_y"]
    if not car["cures"]:         # a model made on the game's grid stays on it, whatever the height of its wheels
        h0 = round(h0 * UNIT) / UNIT

    def game(p, part):
        g = np.array([p[0], p[2] - h0, p[1]])
        if part < 5:
            c = centre[part]
            g -= np.array([c[0], c[2] - h0, c[1]])
        return g

    report, coarse = {}, dict.fromkeys(range(15), lv["merge"])   # a piece over the game's 341 corners: nearby directions are merged, step by step
    while True:
        parts = {}
        for part, t in tris:
            if part in (2, 3, 4):
                continue             # one wheel shape for the four (the game's way): each wheel's place turns it the right way round
            P = parts.setdefault(part, {"v": {}, "t": [], "i": []})
            n, it = by_img[mats[t["m"]]["image"]] if mats[t["m"]]["image"] else by_img["#flat"]
            h, w = it["idx"].shape
            ids, uvs = [], []
            for c in t["c"]:
                g = np.round(game(c["p"], part) * UNIT * scale).astype(int)
                nn = np.array([c["n"][0], c["n"][2], c["n"][1]])
                nb = np.clip(np.round(nn / (np.linalg.norm(nn) or 1) * 127), -127, 127).astype(int)
                key = (tuple(g), tuple(nb // (8 << coarse.get(part, 0))) if coarse.get(part, 0) < 4 else 0)
                if key not in P["v"]:
                    P["v"][key] = (len(P["v"]), g, nb)
                ids.append(P["v"][key][0])
                if it is flat:
                    k = it["flats"].index(t["m"])
                    uvs.append((it["x"] + 8 * k + (1, 6, 1)[len(uvs)], it["y"] + (1, 1, 6)[len(uvs)]))
                else:
                    u = it["x"] + min(w - 1, max(0, int(c["uv"][0] * w)))
                    v = it["y"] + min(h - 1, max(0, int((1 - c["uv"][1]) * h)))
                    uvs.append((u, v))
            if len(set(ids)) == 3:
                P["i"].append(t.get("i"))
                P["t"].append((uvs[::-1], n, ids[::-1], t["m"] in PAINT))   # the game's z runs the other way: mirrored place, corners reversed
        heavy = [p for p, P in parts.items() if len(P["v"]) > 341 and coarse.get(p, 0) < 4]
        if not heavy:
            break
        for p in heavy:
            coarse[p] = coarse.get(p, 0) + 1
    order = [0, 1, 2, 3, 4, 5, 6, 7, 8, 14]
    order = [p for p in order if p == 0 or p in parts or (p <= 4 and not lv["one"])]
    blobA, blobB, meshes = b"", b"", {}
    for part in order[1:]:
        if part in (2, 3, 4):
            meshes[part] = meshes[1]
            continue
        P = parts[part]
        if len(P["v"]) > 341:
            raise SystemExit("part %d has %d corners, the game's limit is 341 a piece" % (part, len(P["v"])))
        m = bytearray(dmesh[part])
        vs = sorted(P["v"].values(), key=lambda v: v[0])
        rad = max(float(np.linalg.norm(v[1])) for v in vs) / UNIT / scale
        struct.pack_into("<i", m, 8, int(rad * 65536))
        if scale != 1:
            for k in (0xC, 0x10, 0x14):
                struct.pack_into("<i", m, k, int(0x8000 / scale))
        struct.pack_into("<H", m, 0x1A, len(P["t"]))
        if part == 7:
            struct.pack_into("<h", m, 0x4A, BEHIND)
        if part == 6 and "windows" in plan:
            struct.pack_into("<h", m, 0x4A, plan["windows"])
        struct.pack_into("<2i", m, 0x1C, len(blobA), len(blobB))
        for _, g, nb in vs:
            blobB += struct.pack("<3h3b3B", *[int(x) for x in g], *[int(x) for x in nb], 0x80, 0x80, 0x80)
        for uvs, n, ids, shiny in P["t"]:
            w = ids[0] * 3 | ids[1] * 3 << 10 | ids[2] * 3 << 20 | (0x80000000 if shiny else 0)
            blobA += struct.pack("<6BHI", *[x for uv in uvs for x in uv], n, w)
        meshes[part] = m
        report["part %d" % part] = {"triangles": len(P["t"]), "corners": len(vs), "directions merged": coarse.get(part, 0)}
    nodes = []
    idx = {p: i for i, p in enumerate(order)}
    kids5 = [p for p in order if p > 5]
    for p in order:
        n = bytearray(dnode[p])
        nxt = child = par = -1
        if p == 0:
            child = idx[5]
        elif p <= 5:
            par = idx[0]
            nxt = idx[p - 1] if p - 1 in idx and p > 1 else -1
            if p == 5 and kids5:
                child = idx[kids5[-1]]
        else:
            par = idx[5]
            k = kids5.index(p)
            nxt = idx[kids5[k - 1]] if k else -1
        lk = lambda i: -1 if i < 0 else i * 0xBC
        struct.pack_into("<4i", n, 4, lk(nxt), lk(child), lk(par), -1 if p == 0 else (order.index(p) - 1) * 0x4C)
        if 1 <= p <= 4:
            c = centre[p]
            for o in (0x3C, 0x6C):
                struct.pack_into("<3i", n, o, int(c[0] * 65536), int(car["wheel_y"] * 65536), int(c[1] * 65536))
        nodes.append(bytes(n))
    texs = b"".join(struct.pack("<2H", *items[n]["tex"]) for n in slots)
    mesh_bytes = b"".join(bytes(meshes[p]) for p in order[1:])
    head = struct.pack("<8H2i", len(slots), len(nodes), len(order) - 1, 0, 0, 0, 0, 0, len(blobB), len(blobA))
    model = head + texs + b"".join(nodes) + mesh_bytes + blobB + blobA
    out = list(donor)                          # car data, inside view and its paint stay the donor's (lighter files: none)
    out[0] = lamps(aerials(donor[0], car), car)
    out[1], out[2], out[4], out[5] = model, b"", b"", tim
    out += [b""] * (11 - len(out)) + skins     # item 11 in all five (the game's lighter files stop at 7 items, the four
                                               # small pictures left out): the yellow colour tables, to load over item 5's;
                                               # in C1 item 12 too: the ones for a race
    data = b"".join(struct.pack("<I", len(b)) + b for b in out)
    if scale == 1 and len(data) > room(level) + (EXTRA if car.get("liveries") and level == "E3" else 0):
        raise SystemExit("%s_%s: %d bytes, room for %d" % (car["key"], level, len(data), room(level)))
    sources = {p: P["i"] for p, P in parts.items()}
    sources.update({p: sources[1] for p in (2, 3, 4) if 1 in sources})
    if not write:
        return data, sources
    os.makedirs(os.path.join(ROOT, "build/auto"), exist_ok=True)
    name = "%s_%s%s.BFL" % (car["key"], level, "_x%d" % scale if scale != 1 else "")
    open(os.path.join(ROOT, "build/auto", name), "wb").write(data)
    report["total triangles"] = sum(v["triangles"] for v in report.values())
    report["file bytes"] = len(data)
    if skins and skins[0]:
        report["yellow skin (x, y, w, h)"] = struct.unpack_from("<4H", skins[0], 12)
    report["pictures"] = {it["name"]: {"colours before": it["colours"], "size": list(it["idx"].shape[::-1])} for it in items}
    report["wheel centres (m)"] = {p: [round(float(x), 3) for x in centre[p]] for p in centre}
    json.dump(report, open(os.path.join(ROOT, "build/auto/rapporto-%s_%s.json" % (car["key"], level)), "w"), indent=1)
    print("AUTO %s: %d bytes, %d triangles (%s)" % (name, len(data), report["total triangles"],
          ", ".join("%s %d/%d" % (k[5:], v["triangles"], v["corners"]) for k, v in report.items() if k.startswith("part "))))
    return data, sources


if __name__ == "__main__":
    for _car in [c for c in nostre.CARS if c["src"] in sys.argv[1:]] or nostre.CARS:
        for _lv in LIVELLI:
            build(_lv, int(sys.argv[sys.argv.index("--scala") + 1]) if "--scala" in sys.argv else 1, car=_car)
