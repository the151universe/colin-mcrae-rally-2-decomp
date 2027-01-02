#!/usr/bin/env python3
"""pista.py — an arcade track redrawn: same road, same walls, same ground, new pictures, people and trees that move.

    python3 tools/pista.py <track 1-8> [0]    -> build/pista/<track>/CHA0<track>.{BFL,BTX,HZB} + report      (what it knows of each: tools/piste.py)
    python3 tools/pista.py <track> <look>     -> build/pista/<track>-<look>: another look of the same track (LOOKS in tools/piste.py), to choose between

With 0: today's own pictures put back through the same tool, into build/pista/<track>-0 (the control: it must look and drive as the original).
What never changes: every triangle of the ground (its corners, their order), the ground map, walls, route, collision shapes.
What changes: which picture a triangle shows and where, on some tracks the light painted on it, the picture memory, the sky's horizon; block 4 (trees, people, signs) is written
again with more kinds of people, the plants of tools/piante.py after the disc's own objects, and at its end what src/alive.c moves; in block 5
guardrails and low walls are cut into short panels.

A stage file (GAME/800CED10): blocks, each with its length in front. 0 the ground, 1 its search grid, 3 invisible walls, 4 small objects with
their collision shapes, 5 big ones (woods, guardrails, walls), 7 route, 22-69 the light by hour. A model (SLUS/8003166C):
header 0x18 (counts: pictures, -, -, pieces, placed objects, map squares, collision shapes; bytes of corners, bytes of triangles), pictures
(page, colour table: 2+2), pieces 0x20 (+0x10 triangles, +0x12 kind: 0x02 always facing the camera, 0x80 shaded, +0x14 first triangle, +0x18
first corner), objects 0x18 (+4 x, y, z, +0x10 piece, +0x14 flags), squares 0x1C, corners 8 (x, y, z in 1/32), triangles 0x10 (3 shades,
picture, 3 picture positions, shade | square, corners 10 bits each), collision shapes 14.
A colour table is 16 colours with, on the row below, the ones the fog uses (SLUS/800311F0 writes them): a table takes two rows.
"""
import os, struct, sys
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bfl, cielo, compila, disco, piante
from piste import TRACKS, LOOKS
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STAGE = "/CMR2/TRACKS/CHALL/CHA%02d"
SKY = "/CMR2/TRACKS/%s.HZB"
MAGIC = 0x41564956                               # "VIVA"
# picture memory: (page, free 32x32 cells). A page is 256x256 dots of 4 bits. The upper halves of the last three pages hold the rivals' cars.
def cells(x0, y0, x1, y1):
    return {(x, y) for x in range(x0 // 32, x1 // 32) for y in range(y0 // 32, y1 // 32)}
PAGES = [(0x18, cells(0, 0, 256, 256)), (0x19, cells(0, 0, 256, 256)), (0x1A, cells(0, 0, 256, 256)), (0x1B, cells(0, 0, 256, 256)),
         (0x1C, cells(0, 0, 256, 256)), (0x1D, cells(128, 128, 256, 256)), (0x1E, cells(0, 128, 256, 256)), (0x1F, cells(0, 128, 256, 256)),
         (0x0D, cells(0, 0, 256, 224))]           # the last row of 0x0D is the game's: its last 32 dots stay empty
CLUTS = [(x, y) for x in (832, 848) for y in range(384, 512, 2)]


class Model:
    def __init__(s, m):
        h = struct.unpack_from("<8H2I", m, 0)
        nT, nN, nM, nS, nP, nA = h[:6]
        assert nN == nM == 0
        o = 0x18
        s.tex = [struct.unpack_from("<2H", m, o + 4 * i) for i in range(nT)]
        o += 4 * nT
        s.spr = [bytearray(m[o + 0x20 * i:o + 0x20 * i + 0x20]) for i in range(nS)]
        o += 0x20 * nS
        s.prim = [bytearray(m[o + 0x18 * i:o + 0x18 * i + 0x18]) for i in range(nP)]
        o += 0x18 * nP
        s.anim = [bytes(m[o + 0x1C * i:o + 0x1C * i + 0x1C]) for i in range(nA)]
        o += 0x1C * nA
        s.verts, s.tris = bytearray(m[o:o + h[8]]), bytearray(m[o + h[8]:o + h[8] + h[9]])
        s.shapes, s.tail = h[6], bytearray(m[o + h[8] + h[9]:])
        s.pE = h[7]

    def bytes(s):
        return (struct.pack("<8H2I", len(s.tex), 0, 0, len(s.spr), len(s.prim), len(s.anim), s.shapes, s.pE, len(s.verts), len(s.tris))
                + b"".join(struct.pack("<2H", *t) for t in s.tex) + b"".join(map(bytes, s.spr)) + b"".join(map(bytes, s.prim))
                + b"".join(s.anim) + bytes(s.verts) + bytes(s.tris) + bytes(s.tail))


def crisp(im, gain):
    """a ground picture with its grain and its lumps made stronger, same middle light: what is finer than 2 dots, and what lies between 2 and 7"""
    pad = np.pad(im[..., :3], ((16, 16), (16, 16), (0, 0)), mode="reflect")
    soft = [np.array(Image.fromarray(pad).filter(ImageFilter.GaussianBlur(r)), float)[16:-16, 16:-16] for r in (1.6, 7)]
    out = im.copy()
    out[..., :3] = np.clip(im[..., :3] + gain * (im[..., :3] - soft[0]) + .6 * gain * (soft[0] - soft[1]), 0, 255).round()
    return out


def page_at(t):
    return (t & 15) * 64, (t >> 4 & 1) * 256


def dots(vram, tpage, clut):
    """a page as today's colours, RGBA"""
    x, y = page_at(tpage)
    w = vram[y:y + 256, x:x + 64]
    ix = np.stack([w >> 4 * k & 15 for k in range(4)], 2).reshape(256, 256)
    p = vram[clut >> 6, (clut & 63) << 4:((clut & 63) << 4) + 16].astype(int)
    rgb = np.stack([p & 31, p >> 5 & 31, p >> 10 & 31, np.where(p == 0, 0, 31)], 1) * 255 // 31
    return rgb.astype(np.uint8)[ix]


def reduce(ims, holes, colours=None):
    """pictures that share one drawing (N of them, each RGBA) -> 16 indices, N palettes of 16 words. Nearest of 16 centres found on the dots
    themselves (no dithering: at this size it reads as dirt). With holes, colour 0 is the hole."""
    n = 15 if holes else 16
    a = np.concatenate([im[..., :3].astype(float) for im in ims], 2)
    h, w, d = a.shape
    solid = ims[0][..., 3] > 127 if holes else np.ones((h, w), bool)
    k = np.tile([.55, .77, .33], len(ims))
    p = a[solid] * k
    if not len(p):
        return np.zeros((h, w), np.uint8), [[0] * 16 for _ in ims]
    c = [p.mean(0)]                                # farthest-first start, then k-means
    dist = ((p - c[0]) ** 2).sum(1)
    rng = np.random.default_rng(1)
    while len(c) < n:
        q = p[rng.choice(len(p), p=dist / dist.sum())] if dist.sum() else p[0]
        c.append(q)
        dist = np.minimum(dist, ((p - q) ** 2).sum(1))
    c = np.array(c)
    for _ in range(40):
        near = ((p[:, None] - c[None]) ** 2).sum(2).argmin(1)
        new = np.array([p[near == j].mean(0) if (near == j).any() else c[j] for j in range(n)])
        if np.abs(new - c).max() < .05:
            break
        c = new
    c = c[np.argsort(c.sum(1))]
    near = ((p[:, None] - c[None]) ** 2).sum(2).argmin(1)
    ix = np.zeros((h, w), np.uint8)
    ix[solid] = near + (1 if holes else 0)
    pals = []
    for i in range(len(ims)):
        v = np.clip(np.rint(c[:, 3 * i:3 * i + 3] / k[:3] * 31 / 255), 0, 31).astype(int)
        w16 = [int(0x8000 | r | g << 5 | b << 10) for r, g, b in v]
        pals.append(([0] if holes else []) + w16)
    return ix, pals


class Memory:
    def __init__(s, vram, low=False):
        s.low = low                                # True: the flat pictures begin in the last row of 0x0D, where nothing taller fits
        s.v, s.free, s.cl = vram, {p: set(c) for p, c in PAGES}, list(CLUTS)
        for p, c in PAGES:                         # nothing of today's pictures stays by mistake
            x, y = page_at(p)
            for a, b in c:
                s.v[y + 32 * b:y + 32 * b + 32, x + 8 * a:x + 8 * a + 8] = 0

    def place(s, w, h, only=None):
        W, H = (w + 31) // 32, (h + 31) // 32
        for x in range(0, 9 - W, W) if s.low and H == 1 and not only else ():
            want = {(x + i, 6) for i in range(W)}
            if want <= s.free[0x0D]:
                s.free[0x0D] -= want
                return 0x0D, 32 * x, 192
        for p, _ in PAGES:
            if only and p not in only:
                continue
            for y in range(0, 9 - H, max(1, min(H, 2))):
                for x in range(0, 9 - W, W if W < 4 else 1):
                    want = {(x + i, y + j) for i in range(W) for j in range(H)}
                    if want <= s.free[p]:
                        s.free[p] -= want
                        return p, 32 * x, 32 * y
        raise SystemExit("no room in picture memory for %dx%d (%d cells left)" % (w, h, sum(map(len, s.free.values()))))

    def draw(s, p, x, y, ix):
        X, Y = page_at(p)
        h, w = ix.shape
        q = ix.reshape(h, w // 4, 4).astype(np.uint16)
        s.v[Y + y:Y + y + h, X + x // 4:X + (x + w) // 4] = q[..., 0] | q[..., 1] << 4 | q[..., 2] << 8 | q[..., 3] << 12

    def table(s, pal):
        x, y = s.cl.pop(0)
        s.v[y, x:x + 16] = pal
        s.v[y + 1, x:x + 16] = [0 if c == 0 else 0xC210 for c in pal]
        return x >> 4 | y << 6


def words(im):
    """indices -> the bytes the console uploads"""
    h, w = im.shape
    q = im.reshape(h, w // 4, 4).astype("<u2")
    return (q[..., 0] | q[..., 1] << 4 | q[..., 2] << 8 | q[..., 3] << 12).astype("<u2").tobytes()


def voices(name):
    out = []
    for l in open(os.path.join(ROOT, "pista", name)):
        if l.strip() and l[0] != "#":
            n, w, h, a, where, what = l.rstrip("\n").split("\t")
            out.append((n, int(w), int(h), a == "1", where.split(), what.startswith("KEEP"), what.startswith("people")))
    return out


def spans(models):
    """(block, picture) -> the rectangle its triangles use"""
    box = {}
    for b, m in models.items():
        for o in range(0, len(m.tris), 16):
            u, v = m.tris[o + 4:o + 10:2], m.tris[o + 5:o + 10:2]
            z = box.setdefault((b, m.tris[o + 3]), [255, 255, 0, 0])
            z[:] = min(z[0], *u), min(z[1], *v), max(z[2], *u), max(z[3], *v)
    return box


def build(track, control=False, look=""):
    T, art, stage = dict(TRACKS[track], **LOOKS["%d-%s" % (track, look)] if look else {}), os.path.join(ROOT, "pista"), STAGE % track
    folders = () if control else T["art"]
    d = disco.Disco(open(disco.TRACKS_OF[0], "rb"))
    blocks = [bytes(b) for b in bfl.blocks(d.read(stage + ".BFL"))]
    btx = [bytearray(b) for b in bfl.blocks(d.read(stage + ".BTX"))]
    vram = np.zeros((512, 1024), np.uint16)
    rect = []
    for b in btx:
        n, x, y, w, h = struct.unpack_from("<I4H", b, 8)
        vram[y:y + h, x:x + w] = np.frombuffer(b, "<u2", w * h, 20).reshape(h, w)
        rect.append((x, y, w, h))
    old = vram.copy()
    models = {b: Model(blocks[b]) for b in (0, 5, 4)}
    before = {b: bytes(models[b].tris) for b in models}
    box = spans(models)
    mem, moves, report, asked, plants = Memory(vram, T.get("tight", False)), {}, [], voices(T["list"]), {}

    def grain(name, im):
        gain = max(((len(k), g) for k, g in T.get("crisp", {}).items() if name.startswith(k)), default=(0, 0))[1]
        return crisp(im, gain) if gain else im

    def picture(name, w, h, src, second=False):
        """ours, or today's enlarged"""
        for folder in folders:
            p = os.path.join(art, folder, name + ("+" if second else "") + ".png")
            if os.path.exists(p):
                im = np.array(Image.open(p).convert("RGBA"))
                if im.shape[:2] != (h, w):
                    raise SystemExit("%s is %dx%d, not %dx%d" % (p, im.shape[1], im.shape[0], w, h))
                im = grain(name, im)
                cold = max(((len(k), g) for k, g in T.get("cold", {}).items() if name.startswith(k)), default=(0, 0))[1]
                if cold:                           # snow in the sun: the darker a dot, the bluer (its light stays)
                    dark = cold * (255 - im[..., :3].mean(2)) / 255
                    im[..., :3] = np.clip(im[..., :3] * np.stack([1 - .62 * dark, 1 - .3 * dark, 1 + .22 * dark], 2), 0, 255).round()
                return im, folder
        z = box[src]
        im = Image.fromarray(dots(old, *models[src[0]].tex[src[1]])).crop((z[0], z[1], z[2] + 1, z[3] + 1))
        return np.array(Image.fromarray(grain(name, np.array(im))).resize((w, h), Image.NEAREST)), "today"      # its grain at its own size, before it grows

    crowd = os.path.join(art, T["crowd"])
    people = sorted(x for x in os.listdir(crowd) if x.endswith("_0.png")) if not control and os.path.isdir(crowd) else []
    crowds = [tuple(map(int, x.split(":"))) for q in asked if q[6] for x in q[4]]          # the pictures of people, in the list's order
    people = people if crowds else []                                                      # none in the list: today's people, standing still
    groups = [x[:-6] for x in people]
    seats = [mem.place(64, 64, (0x0D,)) for _ in groups]                     # first, or the small pictures break up the room
    for name, w, h, holes, where, keep, crowd_too in sorted(asked, key=lambda q: (-q[1] * q[2], -q[2])):
        if crowd_too and people:
            continue
        if where == ["new"]:                       # not on the disc: tools/piante.py puts it in the world
            files = [os.path.join(art, f, name + x + ".png") for x in ("", "+") for f in folders if os.path.exists(os.path.join(art, f, name + x + ".png"))]
            if files:
                ims = [np.array(Image.open(f).convert("RGBA")) for f in files[:2]]
                assert all(im.shape == (h, w, 4) for im in ims), name
                ix, pals = reduce(ims, True)
                p, x, y = mem.place(w, h)
                mem.draw(p, x, y, ix)
                nums = []
                for q in pals:
                    nums.append(len(models[4].tex))
                    models[4].tex.append((p, mem.table(q)))
                plants[name] = nums[0], nums[-1], x, y, w, h
                report.append("%-14s %3dx%-3d page %02X at %3d,%3d  new" % (name, w, h, p, x, y))
            continue
        srcs = [tuple(map(int, x.strip("+~").split(":"))) for x in where]
        two = next((s for s, x in zip(srcs, where) if x[0] == "+"), None)
        if keep:
            z = box[srcs[0]]
            ims, whose = [np.array(Image.fromarray(dots(old, *models[srcs[0][0]].tex[srcs[0][1]])).crop((z[0], z[1], z[0] + w, z[1] + h)))], ["today"]
        else:
            got = [picture(name, w, h, srcs[0])] + ([picture(name, w, h, two, True)] if two else [])
            ims, whose = [g[0] for g in got], [g[1] for g in got]
            if two and whose[0] == "today":        # two different drawings of today: no shared indices, the first one wins
                ims = ims[:1] * 2
        ix, pals = reduce(ims, holes)
        p, x, y = mem.place(w, h)
        mem.draw(p, x, y, ix)
        tables = [mem.table(q) for q in pals]
        for s, tag in zip(srcs, where):
            moves[s] = (box[s], (x, y, w, h), p, tables[1 if tag[0] == "+" else 0], tag[0] == "~", keep)
        report.append("%-14s %3dx%-3d page %02X at %3d,%3d  %s" % (name, w, h, p, x, y, "+".join(whose)))

    lost = set(box) - set(moves) - (set(crowds) if people else set())
    if lost:
        raise SystemExit("pictures nobody drew: %s" % sorted(lost))
    for (b, t), (z, r, page, clut, flip, keep) in moves.items():
        m = models[b]
        m.tex[t] = (page, clut)
        for o in range(0, len(m.tris), 16):
            if m.tris[o + 3] != t:
                continue
            for k in range(3):
                u, v = m.tris[o + 4 + 2 * k], m.tris[o + 5 + 2 * k]
                fu, fv = (u - z[0]) / max(1, z[2] - z[0]), (v - z[1]) / max(1, z[3] - z[1])
                if flip:
                    fu = 1 - fu
                wide, high = (z[2] - z[0], z[3] - z[1]) if keep else (r[2] - 1, r[3] - 1)
                m.tris[o + 4 + 2 * k] = r[0] + round(fu * wide)
                m.tris[o + 5 + 2 * k] = r[1] + round(fv * high)
    land = piante.Land(Model(blocks[0]), Model(blocks[5]), blocks[7], T)
    if not control and T.get("light"):
        report.append(piante.shade(models[0], models[5], Model(blocks[4]), land, T))
        lit = Model(models[0].bytes())             # the plants take the new light
        land = piante.Land(lit, Model(blocks[5]), blocks[7], T)
    if not control:
        r = next((moves[5, k][1] for k, kind in T["rail"].items() if kind == "mid"), (0, 0, 1, 1))
        report.append("panels of rails and low walls: %d" % piante.cut(models[5], (r[0], r[1], r[2] - 1, r[3] - 1), T))
    if people or not control and not crowds:
        alive(models[4], mem, crowd, groups, seats, report, land, plants, T, [t for _, t in crowds], box)
    proof(models, before, blocks, not control and "light" in T)
    for b in models:
        blocks[b] = models[b].bytes()
    blocks[4] += bytes(-len(blocks[4]) % 4)
    if T.get("cielo"):                         # the look's own sky (tools/cielo.py)
        cielo.light(blocks, T["cielo"], report)
    if not T.get("marks", True):               # the route's marks that shorten the view while one drives
        way = np.frombuffer(blocks[7], "<u4").copy()
        report.append("marks of the view taken off the route: %d points" % (way[2::3] & 0xFC != 0).sum())
        way[2::3] &= ~np.uint32(0xFC)
        blocks[7] = way.tobytes()
    out = os.path.join(ROOT, "build/pista", "%d%s" % (track, "-0" if control else "-" + look if look else ""))
    os.makedirs(out, exist_ok=True)
    for b, (x, y, w, h) in zip(btx, rect):
        b[20:20 + 2 * w * h] = vram[y:y + h, x:x + w].astype("<u2").tobytes()
    pack = lambda bl: b"".join(struct.pack("<I", len(b)) + bytes(b) for b in bl)
    sizes = {}
    for ext, data in (("BFL", pack(blocks)), ("BTX", pack(btx)), ("HZB", sky(d, T, [os.path.join(art, f) for f in folders if T.get("horizon", True)], report))):
        open(os.path.join(out, "CHA%02d.%s" % (track, ext)), "wb").write(data)
        sizes[ext] = len(data)
    Image.fromarray(np.stack([(vram & 31) * 8, (vram >> 5 & 31) * 8, (vram >> 10 & 31) * 8], 2).astype(np.uint8)[:, 512:]).save(os.path.join(out, "memoria.png"))
    report.append("free: %d cells of 32x32, %d colour tables; files %s" % (sum(map(len, mem.free.values())), len(mem.cl), sizes))
    open(os.path.join(out, "rapporto.txt"), "w").write("\n".join(report) + "\n")
    print("PISTA %d %s: %s; %d pictures ours, %d today's" % (track, T["name"], report[-1], sum("today" not in r for r in report[:-1]), sum(r.endswith("today") for r in report[:-1])))


def proof(models, before, blocks, light=False):
    """the ground may only have changed picture, picture position and, where the track asks for it, light (three shades a triangle, and the top 5
    bits of +0xA, how dark the car goes there): never corners, their order, surface or squares; every other block must be the disc's own"""
    m, was = models[0], before[0]
    assert len(m.tris) == len(was) and bytes(m.verts) == bytes(Model(blocks[0]).verts)
    for o in range(0, len(was), 16):
        same = m.tris[o + 3] == was[o + 3] and m.tris[o + 12:o + 16] == was[o + 12:o + 16] and m.tris[o + 10] == was[o + 10]
        if light:
            same = same and m.tris[o + 11] & 7 == was[o + 11] & 7
        else:
            same = same and m.tris[o:o + 3] == was[o:o + 3] and m.tris[o + 11] == was[o + 11]
        if not same:
            raise SystemExit("triangle %d of the ground is not the disc's any more" % (o // 16))
    a, b = Model(blocks[4]), models[4]
    if [bytes(p[:0x10]) for p in a.prim] != [bytes(p[:0x10]) for p in b.prim[:len(a.prim)]] or any(b.spr[struct.unpack_from("<I", p, 0x10)[0] // 32][0x1D] for p in b.prim[len(a.prim):]) or a.tail[:14 * a.shapes] != b.tail[:14 * b.shapes]:
        raise SystemExit("an object has moved, or a collision shape has changed")


def alive(m, mem, crowd, groups, seats, report, land, plants, T, crowds, box):
    """the people: as many kinds as there are groups, each with its own place in picture memory and its frames in the file (src/alive.c
    uploads them); the trees' tops: corners of their own, which src/alive.c sways"""
    uploads, frames, kinds = [], b"", {t: [i for i, s in enumerate(m.spr) if m.tris[struct.unpack_from("<I", s, 0x14)[0] + 3] == t] for t in crowds}
    first, old = [kinds[t][0] for t in crowds], len(m.spr)
    for k, g in enumerate(groups):
        ims = []
        while os.path.exists(os.path.join(crowd, "%s_%d.png" % (g, len(ims)))):
            ims.append(np.array(Image.open(os.path.join(crowd, "%s_%d.png" % (g, len(ims)))).convert("RGBA")))
        ims = ims[::T.get("skip", 1)] if k < T.get("moving", 99) else ims[:1]
        ix, pals = reduce([np.concatenate(ims, 0)], True)
        p, x, y = seats[k]
        mem.draw(p, x, y, ix[:64])
        clut = mem.table(pals[0])
        X, Y = page_at(p)
        if len(ims) > 1:
            uploads.append(((X + x // 4, Y + y, 16, 64), len(ims), 3 * T.get("skip", 1), k, len(frames)))
            frames += b"".join(words(ix[64 * i:64 * i + 64]) for i in range(len(ims)))
        was = crowds[k % len(crowds)]
        if k < len(crowds):
            t, mine = was, [m.spr[i] for i in kinds[was]]
        else:
            src = first[k % len(crowds)]
            s, t = bytearray(m.spr[src]), len(m.tex)
            m.tex.append(None)
            s[0x14:0x18] = struct.pack("<I", len(m.tris))
            a, = struct.unpack_from("<I", m.spr[src], 0x14)
            m.tris += m.tris[a:a + 32]
            m.spr.append(s)
            mine = [s]
        m.tex[t] = (p, clut)
        z = box[4, was]
        for s in mine if T.get("broad") else ():      # a group stands where the disc has one person: its place, that many metres wide
            c, a, b = struct.unpack_from("<H", s, 0x10)[0], *struct.unpack_from("<II", s, 0x14)
            at = sorted({b + 8 * (struct.unpack_from("<I", m.tris, a + 16 * n + 12)[0] >> 10 * j & 1023) for n in range(c) for j in range(3)})
            xs = [struct.unpack_from("<h", m.verts, q)[0] for q in at]
            if max(xs) - min(xs) < T["broad"] * 32 - 1:
                for q, x_ in zip(at, xs):
                    struct.pack_into("<h", m.verts, q, round((x_ - (max(xs) + min(xs)) / 2) * T["broad"] * 32 / (max(xs) - min(xs))))
                struct.pack_into("<i", s, 4, max(struct.unpack_from("<i", s, 4)[0], round(max(np.hypot(*struct.unpack_from("<2h", m.verts, q)) for q in at) / 32 * 65536) + 1))
        spot = lambda c, lo, hi, at: at + (63 if 2 * c > lo + hi else 0)
        for a in sorted({struct.unpack_from("<I", s, 0x14)[0] for s in mine}):
            for o in (a, a + 16):
                m.tris[o + 3] = t
                for q in range(4, 10, 2):
                    # a new kind is cut from triangles its elder has already moved to its own place
                    e = z if k < len(crowds) else (seats[k % len(crowds)][1], seats[k % len(crowds)][2], seats[k % len(crowds)][1] + 63, seats[k % len(crowds)][2] + 63)
                    m.tris[o + q], m.tris[o + q + 1] = spot(m.tris[o + q], e[0], e[2], x), spot(m.tris[o + q + 1], e[1], e[3], y)
        report.append("%-14s  64x64  page %02X at %3d,%3d  people, %d frames" % (g, p, x, y, len(ims)))
    n = {i: 0 for i in first}
    for q in m.prim:                              # every second, third… place of a kind gets one of the new kinds
        i = struct.unpack_from("<I", q, 0x10)[0] // 0x20
        if i in n:
            mine = [i] + [old + k - len(crowds) for k in range(len(crowds), len(groups)) if k % len(crowds) == first.index(i)]
            struct.pack_into("<I", q, 0x10, 0x20 * mine[n[i] % len(mine)])
            n[i] += 1
    sway = []
    for i, amp in T["sway"].items():
        s = m.spr[i]
        a, b, = struct.unpack_from("<II", s, 0x14)
        c = struct.unpack_from("<H", s, 0x10)[0]
        used = sorted({struct.unpack_from("<I", m.tris, a + 16 * k + 12)[0] >> 10 * j & 1023 for k in range(c) for j in range(3)})
        new = {}
        if (len(m.verts) - b) // 8 + len(used) > 1024:                     # out of a triangle's reach (10 bits): all its corners are these, it counts from here
            b0, b = b, len(m.verts)
            m.verts += b"".join(bytes(m.verts[b0 + 8 * v:b0 + 8 * v + 8]) for v in range(max(used) + 1))
            struct.pack_into("<I", s, 0x18, b)
        for v in used:
            new[v] = len(m.verts) // 8 - b // 8
            m.verts += m.verts[b + 8 * v:b + 8 * v + 8]
        top = max(struct.unpack_from("<h", m.verts, b + 8 * v + 2)[0] for v in used)
        for v in used:
            x, h = struct.unpack_from("<2h", m.verts, b + 8 * v)
            if h > top * .6:
                sway.append((b + 8 * new[v], x, amp, i))
        for k in range(c):
            w, = struct.unpack_from("<I", m.tris, a + 16 * k + 12)
            struct.pack_into("<I", m.tris, a + 16 * k + 12, sum(new[w >> 10 * j & 1023] << 10 * j for j in range(3)) | w & 0xC0000000)
        if max(new.values()) > 1023:
            raise SystemExit("too many corners in one piece group")
    more, count, lows = piante.grow(m, land, plants, T, first + list(range(old, old + len(groups) - len(crowds))))
    sway += [(at, x, amp, 11) for at, x, amp in more]
    report.append("planted: " + ", ".join("%d %s" % (n, k) for k, n in sorted(count.items())))
    # what src/alive.c reads, right after the collision shapes, on a word: see there
    del m.tail[14 * m.shapes:]
    m.tail += bytes(-len(m.tail) % 4)
    back = len(m.verts) + len(m.tris) + len(m.tail)           # from the data back to the first corner
    # the low plants are the last objects: in each map square one run of its list (SLUS/80030C84 keeps the file's order)
    runs, first = {}, len(m.prim) - lows
    for k, q in enumerate(m.prim):
        x, z = struct.unpack_from("<i", q, 4)[0], struct.unpack_from("<i", q, 12)[0]
        runs.setdefault(((x + (32 << 16)) // (64 << 16) * 64, 512 - (((512 + 32) << 16) - z) // (64 << 16) * 64), []).append(k)
    here = -(back + 0x1C * len(m.anim) + 0x18 * len(m.prim))                       # from the data back to the first object
    view = T.get("vista")                                                          # how far one sees (src/vista.c) and, with it, the low plants
    near = view["low"] // 2 if view else 80                                        # half of NEAR (src/alive.h), from the middle of a square
    runs = [((x - near) << 16, (z - near) << 16, here + 0x18 * max(k for k in ks if k < first) + 0x14, here + 0x18 * min(k for k in ks if k >= first), here + 0x18 * max(ks) + 0x14)
            for (x, z), ks in sorted(runs.items()) if min(ks) < first <= max(ks)]
    if view and view.get("grow"):                                                  # src/vista.c shows them a few at a time: from the middle, and how many triangles
        if T.get("cell") != 64.0:
            raise SystemExit("grow wants one piece of low plants a map square: cell=64.0")
        runs = [(x + (near << 16), z + (near << 16), b, f, biggest(m, (f - here) // 0x18)) for x, z, b, f, _ in runs]
    code = anywhere("vista.c", ["-D%s=%d" % (k.upper(), v) for k, v in view.items()]) if view else anywhere("alive.c")
    at = 24 + 16 * len(uploads) + 12 * len(sway) + 20 * len(runs)
    head = struct.pack("<I2H4I", MAGIC, len(uploads), len(sway), 0, back, len(runs), at)
    at += len(code)
    for r, count, every, phase, off in uploads:
        head += struct.pack("<4h4BI", *r, count, every, 1 + phase % every, (phase * 3) % count, at + off)
    for off, x, amp, i in sway:
        head += struct.pack("<I2h2H", off, x, amp, 28 + i % 5 * 7, i * 1571 & 0xFFF)
    m.tail += head + b"".join(struct.pack("<5i", *q) for q in runs) + code + frames
    report.append("moving: %d groups of people, %d corners of trees, %d bytes" % (len(uploads), len(sway), len(head) + len(frames)))


def biggest(m, k):
    """the plants (two triangles each) of the one piece of low plants of a map square, its last object k: the biggest first, but not strictly. -> its triangles"""
    s = m.spr[struct.unpack_from("<I", m.prim[k], 0x10)[0] // 0x20]
    (n,), (a, b) = struct.unpack_from("<H", s, 0x10), struct.unpack_from("<2I", s, 0x14)
    rng, plants = np.random.default_rng(k), []
    for o in range(a, a + 16 * n, 32):
        c = [struct.unpack_from("<3h", m.verts, b + 8 * (struct.unpack_from("<I", m.tris, o + 12)[0] >> 10 * j & 1023)) for j in range(3)]     # foot, top, other foot
        plants.append((-np.hypot(c[2][0] - c[0][0], c[2][2] - c[0][2]) * (c[1][1] - c[0][1]) * (.5 + rng.random()), bytes(m.tris[o:o + 32])))
    m.tris[a:a + 16 * n] = b"".join(t for _, t in sorted(plants))
    return n


def anywhere(source, flags=()):
    """our C as code that runs wherever it lands: its jumps inside itself become branches, and nothing else in it may name a place of its own"""
    compila.EXTRA += flags
    one, two = (list(struct.unpack("<%dI" % (len(c) // 4), c)) for at in (0x80100000, 0x80155550) for c in [compila.link(source, at, 0x1000)[0]])
    del compila.EXTRA[len(compila.EXTRA) - len(flags):]
    for words, base in ((one, 0x80100000), (two, 0x80155550)):
        for i, w in enumerate(words):
            to = ((w & 0x3FFFFFF) << 2 | 0x80000000) - base
            if w >> 26 == 2 and 0 <= to < 4 * len(words):
                words[i] = 0x10000000 | (to // 4 - i - 1) & 0xFFFF
    if one != two:
        raise SystemExit("src/%s names a place of its own: it would not run where the stage lands" % source)
    return struct.pack("<%dI" % len(one), *one)


def sky(d, T, folders, report):
    """the horizon: today 4 pictures of 64x64 in 256 colours, repeated four times round; ours 8 of 64x64, 16 colours each, twice round"""
    b = [bytearray(x) for x in bfl.blocks(d.read(SKY % T["sky"]))]
    for folder in folders:
        p = os.path.join(folder, "orizzonte.png")
        if os.path.exists(p):
            break
    else:
        return b"".join(struct.pack("<I", len(x)) + bytes(x) for x in b)
    im = np.array(Image.open(p).convert("RGBA"))
    if im.shape != (64, 512, 4):
        raise SystemExit("orizzonte.png is %s" % (im.shape,))
    m = Model(b[1])
    a = im[:, :, 3] > 127
    tables, low = [], []
    for k in range(8):                             # picture k: page 0x0F, column k%4, row k//4
        ix, pals = reduce([im[:, 64 * k:64 * k + 64]], True)
        tables += pals[0]
        low.append((ix, pals[0]))
    m.tex = [(0x0F, 768 + 16 * k >> 4 | 255 << 6) for k in range(8)] + [m.tex[4]]
    tris = []
    for o in range(0, len(m.tris), 16):
        t = m.tris[o:o + 16]
        if t[3] == 4:
            t[3] = 8
            tris.append(t)
            continue
        q = [struct.unpack_from("<3h", m.verts, 8 * (struct.unpack_from("<I", t, 12)[0] >> 10 * j & 1023)) for j in range(3)]
        ang = [np.degrees(np.arctan2(x, z)) % 360 for x, _, z in q]
        if max(ang) - min(ang) > 180:
            ang = [x + 360 if x < 180 else x for x in ang]
        seg = round(min(ang) / 22.5) % 16
        k = seg % 8
        t[3] = k
        for j in range(3):
            right = ang[j] - min(ang) > 11
            t[4 + 2 * j] = 64 * (k % 4) + (63 if right else 0)
            t[5 + 2 * j] = 64 * (k // 4) + (0 if q[j][1] > 0 else 63)
        tris.append(t)
    m.tris = bytearray(b"".join(tris))
    b[1] = bytearray(m.bytes())
    # today's four pictures (7-10, each 32 words x 64 with the shared colours) become four of 32 words = two of ours side by side
    for block, (cx, cy) in zip((7, 8, 9, 10), ((0, 0), (1, 1), (1, 0), (0, 1))):
        two = np.concatenate([low[4 * cy + 2 * cx][0], low[4 * cy + 2 * cx + 1][0]], 1)
        o = 8
        n, x, y, w, h = struct.unpack_from("<I4H", b[block], o)
        assert (x, y, w, h) == (768, 255, 256, 1)
        b[block][o + 12:o + 12 + 256] = struct.pack("<128H", *tables)
        o += n
        n, x, y, w, h = struct.unpack_from("<I4H", b[block], o)
        assert (x, y, w, h) == (960 + 32 * cx, 64 * cy, 32, 64)
        b[block][o + 12:o + 12 + 4096] = words(two)
    report.append("horizon: %s" % p)
    if T.get("cielo"):
        cielo.layers(b, T["cielo"], folders, Model, words, report)
    return b"".join(struct.pack("<I", len(x)) + bytes(x) for x in b)


if __name__ == "__main__":
    build(int(sys.argv[1]), sys.argv[2:] == ["0"], "".join(a for a in sys.argv[2:3] if a != "0"))
