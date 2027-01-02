#!/usr/bin/env python3
"""piante.py — what tools/pista.py adds to a redrawn track, all of it only to be looked at: grass, ferns and stones along the road, undergrowth
and a second row of trees before the flat woods, more people behind the people; and guardrails and low walls cut into short panels, so
that a picture covers 4 metres and not 14.

No piece here has a collision shape (+0x1D = 0) and the ground is only read: the cars cannot tell. Nothing is marked "always there"
(bit 24 of an object's +0x14): on a split screen the game leaves it all out by itself (SLUS/80030C84).
How the game draws (SLUS/8002BC80, 80016964): small objects by map square, nearest squares first, each after a test of its ball (+4, metres from
its origin), until half of the frame's drawing memory is used. A piece facing the camera (flag 2) takes its light from the object (+0x17, high
4 bits), any other from its triangles; flag 1 = seen from both sides. So low things go many to a piece, one object every 16 metres.
"""
import struct
import numpy as np



def corners(m, s):
    """a piece's triangles: (offset in m.tris, its three corner numbers)"""
    a, b = struct.unpack_from("<II", s, 0x14)
    for k in range(struct.unpack_from("<H", s, 0x10)[0]):
        w, = struct.unpack_from("<I", m.tris, a + 16 * k + 12)
        yield a + 16 * k, [w >> 10 * j & 1023 for j in range(3)], b


def place(m, s, x, y, z):
    return [(o, [tuple(np.array(struct.unpack_from("<3h", m.verts, b + 8 * v)) / 32 + (x, y, z)) for v in vs]) for o, vs, b in corners(m, s)]


class Land:
    """the ground from above. Its corners are counted from the square's middle less 64 metres."""
    def __init__(s, ground, big, route, track):
        ROAD = track["road"]
        s.route = np.array([struct.unpack_from("<2i", route, o) for o in range(0, len(route) - 11, 12)]) / 65536        # block 7, a point every 10 m
        T, s.tex, s.light = [], [], []
        for q in ground.anim:
            x, z, piece = struct.unpack_from("<3i", q)
            if piece >= 0:
                for o, p in place(ground, ground.spr[piece // 32], x / 65536 - 64, 0, z / 65536 - 64):
                    T.append(p)
                    s.tex.append(ground.tris[o + 3])
                    s.light.append(sum(ground.tris[o:o + 3]) / 3)
        s.T = np.array(T)
        A, B, C = s.T[:, 0], s.T[:, 1], s.T[:, 2]
        s.d = (B[:, 2] - C[:, 2]) * (A[:, 0] - C[:, 0]) + (C[:, 0] - B[:, 0]) * (A[:, 2] - C[:, 2])
        s.d[np.abs(s.d) < 1e-6] = np.inf
        s.big = [(big.tris[o + 3], np.array(p)) for q in big.prim for x, y, z, piece in [struct.unpack_from("<4i", q, 4)]
                 for o, p in place(big, big.spr[piece // 32], x / 65536, y / 65536, z / 65536)]
        s.stops = np.array([w for t, p in s.big if t in track["stops"] for w in [s.foot(p)] if w is not None])        # rails, walls, tape
        # the edge of the road: a side shared by a triangle of asphalt and one that is not
        side = {}
        for k, t in enumerate(s.T):
            for i in range(3):
                e = tuple(sorted((tuple(t[i].round(3)), tuple(t[(i + 1) % 3].round(3)))))
                side.setdefault(e, []).append(k)
        s.edge = []
        for (a, b), ks in side.items():
            kinds = {s.tex[k] in ROAD for k in ks}
            if len(ks) == 2 and kinds == {True, False}:
                out = s.T[next(k for k in ks if s.tex[k] not in ROAD)].mean(0)
                a, b = np.array(a)[[0, 2]], np.array(b)[[0, 2]]
                n = np.array([-(b - a)[1], (b - a)[0]])
                if np.hypot(*n) > .5:
                    n /= np.hypot(*n)
                    s.edge.append((a, b, n if n @ (out[[0, 2]] - a) > 0 else -n))
        s.edges = np.array([(a + b) / 2 for a, b, _ in s.edge])
        s.way = np.array([(a - b) / np.hypot(*(a - b)) for a, b, _ in s.edge])

    def seen(s, x, z, far):
        """within so many metres of the race"""
        return float(np.hypot(s.route[:, 0] - x, s.route[:, 1] - z).min()) < far

    def grid(s, x, z):
        """on the first 90 metres, where six cars are in the picture at once: half the plants there"""
        return float(np.hypot(s.route[:10, 0] - x, s.route[:10, 1] - z).min()) < 40

    @staticmethod
    def foot(p):
        """the line on the map of an upright triangle"""
        q = p[:, [0, 2]]
        i, j = max(((0, 1), (1, 2), (0, 2)), key=lambda k: np.hypot(*(q[k[0]] - q[k[1]])))
        return (*q[i], *q[j]) if np.hypot(*(q[i] - q[j])) > .3 else None

    def at(s, x, z):
        """height, picture, light of the ground there (the highest, where a wall stands), or None"""
        A, B, C = s.T[:, 0], s.T[:, 1], s.T[:, 2]
        a = ((B[:, 2] - C[:, 2]) * (x - C[:, 0]) + (C[:, 0] - B[:, 0]) * (z - C[:, 2])) / s.d
        b = ((C[:, 2] - A[:, 2]) * (x - C[:, 0]) + (A[:, 0] - C[:, 0]) * (z - C[:, 2])) / s.d
        k = np.nonzero((a >= -1e-6) & (b >= -1e-6) & (1 - a - b >= -1e-6) & np.isfinite(s.d))[0]
        if not len(k):
            return None
        y = a[k] * A[k, 1] + b[k] * B[k, 1] + (1 - a - b)[k] * C[k, 1]
        i = int(y.argmax())
        return float(y[i]), s.tex[k[i]], s.light[k[i]]

    def road(s, x, z):
        """metres from the edge of the road, the edge's nearest middle, the road's direction there"""
        d = np.hypot(s.edges[:, 0] - x, s.edges[:, 1] - z)
        k = int(d.argmin())
        a, b, n = s.edge[k]
        t = np.clip(((x, z) - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
        return float(np.hypot(*(a + t * (b - a) - (x, z)))), a + t * (b - a), s.way[k]

    def behind(s, x, z):
        """is there a rail or a wall between the road and this place"""
        _, r, _ = s.road(x, z)
        p, d = r, np.array((x, z)) - r
        a, e = s.stops[:, :2], s.stops[:, 2:] - s.stops[:, :2]
        k = d[0] * e[:, 1] - d[1] * e[:, 0]
        k = np.where(np.abs(k) < 1e-9, np.inf, k)
        w = a - p
        t, u = (w[:, 0] * e[:, 1] - w[:, 1] * e[:, 0]) / k, (w[:, 0] * d[1] - w[:, 1] * d[0]) / k
        return bool(((t > 0) & (t < 1) & (u > -.02) & (u < 1.02) & np.isfinite(k)).any())


def shade(ground, woods, small, land, T):
    """light and shadow painted on the ground, a corner at a time (all the triangles that meet there get the same, so no seams): the woods and the
    single trees throw a broad, soft shadow away from the sun, the ground is darker at their feet, the snow beside the road is brighter than the
    driven one, the middle of the road a little lighter. The car goes darker with it (top 5 bits of a triangle's +0xA). Not a byte more."""
    Q, sun = T["light"], np.radians(T["light"]["sun"])
    walls = np.array([(*f, p[:, 1].min(), p[:, 1].max()) for t, p in land.big if t in T["woods"] for f in [land.foot(p)] if f is not None])
    trees = []
    for q in small.prim:
        x, y, z, piece = struct.unpack_from("<4i", q, 4)
        if piece // 32 in Q["trees"]:
            top = [p for _, p in place(small, small.spr[piece // 32], x / 65536, y / 65536, z / 65536)]
            top = np.concatenate(top)
            trees.append((x / 65536, z / 65536, y / 65536, top[:, 1].max(), np.ptp(top[:, 0]) / 2))
    trees = np.array(trees)
    rays = [(np.array((np.cos(sun + a), np.sin(sun + a))), np.tan(np.radians(e))) for a in (-.35, -.12, .12, .35) for e in (Q["high"] - 5, Q["high"] + 5)]
    spots = [(0, 0)] + [(3.5 * np.cos(a), 3.5 * np.sin(a)) for a in np.arange(0, 6.2, np.pi / 3)]

    def covered(x, y, z):
        hit = 0
        for dx, dz in spots:
            o = np.array((x + dx, z + dz))
            for d, up in rays:
                e, w = walls[:, 2:4] - walls[:, :2], walls[:, :2] - o
                k = d[0] * e[:, 1] - d[1] * e[:, 0]
                k = np.where(np.abs(k) < 1e-9, np.inf, k)
                t, u = (w[:, 0] * e[:, 1] - w[:, 1] * e[:, 0]) / k, (w[:, 0] * d[1] - w[:, 1] * d[0]) / k
                if ((t > 0) & (u >= 0) & (u <= 1) & (y + t * up < walls[:, 5] - 2) & np.isfinite(k)).any():
                    hit += 1
                    continue
                w = trees[:, :2] - o
                t, side = w @ d, np.abs(w[:, 0] * d[1] - w[:, 1] * d[0])
                left = 1 - (y + t * up - trees[:, 2]) / (trees[:, 3] - trees[:, 2])                    # a fir is a cone
                hit += bool(((t > 0) & (left > 0) & (left <= 1.3) & (side < trees[:, 4] * np.minimum(1, left + .15))).any())
        return hit / len(spots) / len(rays)

    def foot(x, z):
        a, e = walls[:, :2], walls[:, 2:4] - walls[:, :2]
        t = np.clip((((x, z) - a) * e).sum(1) / (e * e).sum(1), 0, 1)
        d = min(np.hypot(*(a + t[:, None] * e - (x, z)).T).min(), np.hypot(trees[:, 0] - x, trees[:, 1] - z).min() + 1.5)
        return max(0., 1 - d / 7)

    at, tris = {}, []
    for q in ground.anim:
        x, z, piece = struct.unpack_from("<3i", q)
        if piece >= 0:
            tris += place(ground, ground.spr[piece // 32], x / 65536 - 64, 0, z / 65536 - 64)
    key = lambda c: tuple(np.round(c, 2))
    road = {}
    for o, p in tris:
        for c in p:
            road.setdefault(key(c), []).append(ground.tris[o + 3] in T["road"])
    for o, p in tris:
        for i, c in enumerate(p):
            k = key(c)
            if k in at:
                continue
            x, y, z = map(float, c)
            was = ground.tris[o + i]
            if not land.seen(x, z, 170):
                at[k] = was, 0.
                continue
            dark = covered(x, y, z)
            v = 255 * (was / 255) ** Q["lift"] * (1 - Q["cast"] * dark) * (1 - Q["foot"] * foot(x, z))
            d = land.road(x, z)[0]
            if all(road[k]):
                v *= Q["road"] * (Q["crown"] if d > 5 else 1)
            elif not any(road[k]):
                v *= 1 + Q["bank"] * max(0., 1 - d / 30)
            at[k] = int(np.clip(round(v), was if was < 12 else 12, 255)), dark
    for o, p in tris:
        got = [at[key(c)] for c in p]
        ground.tris[o:o + 3] = bytes(v for v, _ in got)
        w, = struct.unpack_from("<H", ground.tris, o + 10)
        struct.pack_into("<H", ground.tris, o + 10, w & 0x7FF | round(Q["car"] * sum(d for _, d in got) / 3) << 11)
    # the woods: dark at the foot, lighter at the tops
    for s in woods.spr:
        rows = [(o, vs, b) for o, vs, b in corners(woods, s) if woods.tris[o + 3] in T["woods"]]
        for o, vs, b in rows:
            hs = [struct.unpack_from("<h", woods.verts, b + 8 * v + 2)[0] for v in vs]
            for i, h in enumerate(hs):
                woods.tris[o + i] = min(255, round(woods.tris[o + i] * (Q["tops"] if 2 * h > min(hs) + max(hs) else Q["roots"])))
    v = np.array([d for _, d in at.values()])
    return "light: %d corners, %d%% in shadow, middle light %d" % (len(at), 100 * (v > .3).mean(), np.median([a for a, _ in at.values()]))


def cut(m, middle, T):
    """guardrails and low walls (block 5) into panels, each with the whole picture; a rail's end piece is 2 metres, the rest is the middle one"""
    made, long, RAIL = 0, T["panel"], T["rail"]
    for s in m.spr:
        rows, touched = list(corners(m, s)), False
        if not any(m.tris[o + 3] in long for o, _, _ in rows):
            continue
        b, a = struct.unpack_from("<I", s, 0x18)[0], struct.unpack_from("<I", s, 0x14)[0]
        verts, tris = [], bytearray()
        def corner(v):
            v = tuple(int(round(q)) for q in v)
            if v not in verts:
                verts.append(v)
            return verts.index(v)
        old = lambda v: np.array(struct.unpack_from("<4h", m.verts, b + 8 * v), float)
        k = 0
        while k < len(rows):
            o, v, _ = rows[k]
            t = m.tris[o:o + 16]
            two = rows[k + 1] if k + 1 < len(rows) else None
            if t[3] in long and two and m.tris[two[0] + 3] == t[3] and two[1][1] == v[2] and two[1][2] == v[1] and t[4] == t[6] and t[8] != t[4]:
                # v0 v1 = one end (bottom, top), v2 and the other's v0 = the far end
                t2 = m.tris[two[0]:two[0] + 16]
                e0, e1 = (old(v[0]), old(v[1])), (old(v[2]), old(two[1][0]))
                l0, l1 = (t[0], t[1]), (t[2], t2[0])
                size = np.hypot(*(e1[0] - e0[0])[[0, 2]]) / 32
                kind, stops = RAIL.get(t[3]), None
                if kind in ("sin", "des") and size > 3.2:
                    cap = 2 / size
                    low_first = t[4] < t[8]                                  # is the picture's left at v0?
                    at_start = low_first == (kind == "sin")
                    n = max(1, round((size - 2) / long[t[3]]))
                    inner = np.linspace(cap, 1, n + 1) if at_start else np.linspace(0, 1 - cap, n + 1)
                    stops = [0, *inner] if at_start else [*inner, 1]
                    which = [t[3]] + [16] * n if at_start else [16] * n + [t[3]]
                else:
                    n = max(1, round(size / long[t[3]]))
                    stops, which = np.linspace(0, 1, n + 1), [t[3]] * n
                for i, pic in enumerate(which):
                    f, g = stops[i], stops[i + 1]
                    c = [corner(e0[h] + (e1[h] - e0[h]) * q) for q in (f, g) for h in (0, 1)]
                    l = [int(l0[h] + (l1[h] - l0[h]) * q) for q in (f, g) for h in (0, 1)]
                    uv = [bytes(t[4:6]), bytes(t[6:8]), bytes(t[8:10]), bytes(t2[4:6])]
                    if pic != t[3]:
                        uv = [bytes((middle[0] + (middle[2] if x[0] == max(t[4], t[8]) else 0), middle[1] + (middle[3] if x[1] == max(t[5], t[7]) else 0))) for x in uv]
                    tris += bytes((l[0], l[1], l[2], pic)) + uv[0] + uv[1] + uv[2] + t[10:12] + struct.pack("<I", c[0] | c[1] << 10 | c[2] << 20)
                    tris += bytes((l[3], l[2], l[1], pic)) + uv[3] + uv[2] + uv[1] + t[10:12] + struct.pack("<I", c[3] | c[2] << 10 | c[1] << 20)
                    made += 1
                touched = True
                k += 2
                continue
            c = [corner(old(q)) for q in v]
            tris += t[:12] + struct.pack("<I", c[0] | c[1] << 10 | c[2] << 20 | struct.unpack_from("<I", t, 12)[0] & 0xC0000000)
            k += 1
        if touched:
            if len(verts) > 1023:
                raise SystemExit("too many corners in one piece")
            struct.pack_into("<H", s, 0x10, len(tris) // 16)
            struct.pack_into("<II", s, 0x14, len(m.tris), len(m.verts))
            m.tris += tris
            m.verts += b"".join(struct.pack("<4h", *v) for v in verts)
    tidy(m)
    return made


def tidy(m):
    """drops the triangles and corners no piece uses any more"""
    tris, verts, seen = bytearray(), bytearray(), {}
    for s in m.spr:
        a, b = struct.unpack_from("<II", s, 0x14)
        n, = struct.unpack_from("<H", s, 0x10)
        top = max(v for _, vs, _ in corners(m, s) for v in vs) + 1
        low = min(v for _, vs, _ in corners(m, s) for v in vs)
        t, data = bytearray(m.tris[a:a + 16 * n]), bytes(m.verts[b + 8 * low:b + 8 * top])
        for k in range(n):
            w, = struct.unpack_from("<I", t, 16 * k + 12)
            struct.pack_into("<I", t, 16 * k + 12, w & 0xC0000000 | sum((w >> 10 * j & 1023) - low << 10 * j for j in range(3)))
        at = seen.setdefault(data, len(verts))
        if at == len(verts):
            verts += data
        struct.pack_into("<II", s, 0x14, len(tris), at)
        tris += t
    m.tris, m.verts = tris, verts


def bank(m, land, pic, T, keep):
    """a low bank of ploughed snow on the seam between two pictures of the roadside: one leaning panel a side of the ground's own triangles, so it
    lies on the ground exactly; neighbours share their corners. Pieces of at most a map square, drawn as far as the road is."""
    Q, side = T["bank"], {}
    for k, t in enumerate(land.T):
        if land.tex[k] in Q["seam"]:
            for i in range(3):
                side.setdefault(tuple(sorted((tuple(t[i].round(3)), tuple(t[(i + 1) % 3].round(3))))), []).append(k)
    runs, out, metres = [], {}, 0
    for (a, b), ks in side.items():
        if len(ks) == 2 and {land.tex[k] for k in ks} == set(Q["seam"]):
            far = land.T[next(k for k in ks if land.tex[k] == Q["seam"][1])].mean(0)
            d = np.array(b) - a
            n = np.array((-d[2], d[0])) / max(.01, np.hypot(d[0], d[2]))
            n = n if n @ (far - a)[[0, 2]] > 0 else -n
            x, z = (a[0] + b[0]) / 2, (a[2] + b[2]) / 2
            if np.hypot(d[0], d[2]) < 2 or not land.seen(x, z, 60) or len(keep) and np.hypot(*(keep - (x, z)).T).min() < 5 or land.behind(x, z):
                continue
            runs.append((a, b, n))
            for c in (a, b):
                out[c] = out.get(c, 0) + n
            metres += np.hypot(d[0], d[2])
    cells = {}
    for a, b, n in runs:
        cells.setdefault((int((a[0] + b[0]) / 2 + 32) // 64, int((a[2] + b[2]) / 2 + 32) // 64), []).append((a, b, n))
    for (cx, cz), things in sorted(cells.items()):
        x0, z0, y0 = cx * 64, cz * 64, round(min(min(a[1], b[1]) for a, b, _ in things))
        verts, tris, far = [], bytearray(), 0

        def corner(c, up):
            n = out[c] / max(.01, np.hypot(*out[c]))
            tall = Q["high"] * (.8 + .35 * np.sin(c[0] * .9 + c[2] * .7))
            p = np.array(c) + (n[0] * Q["lean"] * up, tall if up else -.08, n[1] * Q["lean"] * up) - (x0, y0, z0)
            v = tuple(round(q * 32) for q in p)
            if v not in verts:
                verts.append(v)
            return verts.index(v), float(np.sqrt(p @ p))

        for a, b, n in things:
            got = [corner(c, up) for c in (a, b) for up in (0, 1)]
            far = max(far, *(r for _, r in got))
            c = [i for i, _ in got]
            l = [int(min(255, 14 + 1.2 * (land.at(q[0] + n[0] * .3, q[2] + n[1] * .3) or (0, 0, 128))[2])) for q in (a, b)]
            num, _, u, v, w, tall = pic
            tris += bytes((l[0], l[0], l[1], num, u, v + tall - 1, u, v, u + w - 1, v + tall - 1, 0, 0)) + struct.pack("<I", c[0] | c[1] << 10 | c[2] << 20)
            tris += bytes((l[1], l[1], l[0], num, u + w - 1, v, u + w - 1, v + tall - 1, u, v, 0, 0)) + struct.pack("<I", c[3] | c[2] << 10 | c[1] << 20)
        m.prim.append(bytearray(struct.pack("<I3i2I", 0, x0 * 65536, y0 * 65536, z0 * 65536, 32 * len(m.spr), 0)))
        m.spr.append(bytearray(struct.pack("<iI2IHBB2I4B", -1, int(far * 65536) + 1, 0, 0, len(tris) // 16, 0x95, 0, len(m.tris), len(m.verts), 0x50, 0, 0, 0xC0)))
        m.tris += tris
        m.verts += b"".join(struct.pack("<4h", *v, 528) for v in verts)
    return round(metres)


def views(land):
    """every five metres of the race: the camera's place on the map, five metres behind the car, and the way it looks"""
    r = land.route
    way = r[2:] - r[:-2]
    way = np.repeat(way / np.hypot(*way.T)[:, None], 2, 0)
    return np.stack([r[1:-1], (r[1:-1] + r[2:]) / 2], 1).reshape(-1, 2) - 5 * way, way


def cutter(land, T):
    """-> how many of the views along the race show a tree at x, z, so wide to each side, CUT along the upright side of a painted wood. The game sorts by the middle of a
    triangle and a wood's slabs are 10 m long: with one slab's middle nearer than the tree and the next one's farther, the first hides half of it and the second does not"""
    slabs = [p for t, p in land.big if t in T["woods"] and np.ptp(p[:, 1]) > 4]
    middle, sides, J = np.array([p.mean(0)[[0, 2]] for p in slabs]).reshape(-1, 2), {}, []
    for k, p in enumerate(slabs):
        for i in range(3):
            a, b = p[i - 1], p[i]
            if np.hypot(*(a - b)[[0, 2]]) < .4 and abs(a[1] - b[1]) > 4:
                sides.setdefault((round(a[0]), round(a[2])), []).append((k, a[[0, 2]]))
    for v in sides.values():
        ks = sorted({k for k, _ in v})
        J += [(*v[0][1], *middle[i], *middle[j]) for i in ks for j in ks if i < j and np.hypot(*(middle[i] - middle[j])) > 1]
    J, (eyes, way) = np.array(J).reshape(-1, 6), views(land)
    def cut(x, z, half):
        n = 0
        q = np.array((x, z)) - eyes
        deep, aside = (q * way).sum(1), q[:, 1] * way[:, 0] - q[:, 0] * way[:, 1]
        for i in np.flatnonzero((deep > 4) & (deep < 70) & (np.abs(aside) < .75 * deep)):
            d, e, D = way[i], eyes[i], deep[i]
            at, one, two = (J[:, :2] - e), (J[:, 2:4] - e) @ d, (J[:, 4:] - e) @ d
            far = at @ d
            x_ = (at[:, 1] * d[0] - at[:, 0] * d[1]) / np.where(far > 1, far, 1)
            n += bool(((far > 1) & (np.abs(x_) < .75) & (np.abs(x_ - aside[i] / D) < .75 * half / D) & (np.minimum(one, two) < D - .1) & (np.maximum(one, two) > D + .1)).any())
        return n
    return cut


def grow(m, land, pics, T, people, seed=151):
    """into block 4. pics: name -> (picture number, picture number dry, x, y, w, h). T: the track (tools/piste.py).
    people: the pieces that are people. Gives back the corners that sway (offset in m.verts, x, how far), what was planted, how many
    of the last objects are low plants."""
    CELL, SIZES = T.get("cell", 16.0), T.get("sizes", (.6, .7, .8, .9, 1.0))
    ROAD, DRY, GRASS, HALF, trees = T["road"], T["dry"], T["grass"], T["half"], T["woods"]
    rng, sway, count = np.random.default_rng(seed), [], {}
    objects = [(struct.unpack_from("<I", q, 0x10)[0] // 32, *(c / 65536 for c in struct.unpack_from("<3i", q, 4))) for q in m.prim]
    old = np.array([(x, z) for _, x, _, z in objects])
    keep = np.array([(x, z) for i, x, _, z in objects if i not in T["free"]])               # people, stands, signs: nothing in front of them
    near = lambda x, z, a: float(np.hypot(a[:, 0] - x, a[:, 1] - z).min())
    low = {}                                       # cell -> flat things: (x, y, z, along x, along z, width, height, picture, dry, mirrored, light)

    def hidden(x, z, top):
        """below the road, behind its rail: nobody driving sees it"""
        _, e, _ = land.road(x, z)
        g = land.at(*e)
        return g is not None and top < g[0] + .75 and land.behind(x, z)

    def flat(name, x, z, w, h, turn, sink=.06):
        g = land.at(x, z)
        if not g or g[1] not in GRASS or name not in pics or not land.seen(x, z, 50) or land.grid(x, z) and rng.random() < HALF:
            return False
        if T.get("thin") and rng.random() < T["thin"] or hidden(x, z, g[0] + h):
            return False
        a = np.array((np.cos(turn), np.sin(turn))) * w / 2
        ends = [land.at(x - a[0], z - a[1]), land.at(x + a[0], z + a[1])]
        if None in ends or max(abs(e[0] - g[0]) for e in ends) > w * .22 or any(e[1] in ROAD for e in ends):
            return False
        low.setdefault((int((x + 32) // CELL), int((z + 32) // CELL)), []).append(
            (x, z, a, ends[0][0] - sink, ends[1][0] - sink, h, name, g[1] in DRY, rng.random() < .5, min(255, g[2] * 1.2 + 48)))
        count[name] = count.get(name, 0) + 1
        return True

    small = []                                     # the objects src/alive.c leaves out far from the camera, last in the file

    def shrub(name, x, z, w, h):
        """one that stands alone, its face more or less to the road"""
        _, r, _ = land.road(x, z)
        away, side = np.arctan2(z - r[1], x - r[0]), rng.choice((-1, 1))
        return any(flat(name, x, z, w, h, away + side * a, .12) for a in (.7 + rng.random() * .5, 1.25, np.pi / 2))      # on a slope, along it: a slanted shrub looks wrong

    # 1. along the road: thick and thin stretches, most right at the edge
    for a, b, n in land.edge:
        size = np.hypot(*(b - a))
        turn = np.arctan2(n[1], n[0])
        for t in np.arange(rng.random() * 1.9, size, 1.9):
            p = a + (b - a) * t / size
            thick = .5 + .5 * np.sin(p[0] * .11 + 1.7) * np.cos(p[1] * .13)
            for r in (0, 1):
                if rng.random() < (.35 + .5 * thick if r == 0 else .3 * thick):
                    d = .55 + rng.random() * .7 if r == 0 else 1.6 + rng.random() * 2.6
                    x, z = p + n * d
                    if land.road(x, z)[0] < .4:
                        continue
                    k = rng.random()
                    name, w, h = (("ciuffo_a", 1.9, 1.15) if k < .5 else ("ciuffo_b", 1.7, .85) if k < .8 else ("felce", 2.2, 1.0) if k < .9 else ("sassi", 1.5, .6))
                    f = .75 + rng.random() * .5
                    flat(name, x, z, w * f, h * f, turn + rng.normal() * .5)
    # 2. behind rails and walls: what pokes out over them
    done = np.zeros((0, 2))
    for x0, z0, x1, z1 in land.stops:
        size = np.hypot(x1 - x0, z1 - z0)
        for t in np.arange(rng.random() * 2, size, 3.0):
            p = np.array((x0 + (x1 - x0) * t / size, z0 + (z1 - z0) * t / size))
            _, r, _ = land.road(*p)
            n = (p - r) / max(.1, np.hypot(*(p - r)))
            x, z = p + n * (.7 + rng.random() * 1.6)
            if len(done) and near(x, z, done) < 1.8 or near(x, z, keep) < 6 or rng.random() < .3 or not land.behind(x, z):
                continue
            done = np.vstack([done, (x, z)])
            k, f = rng.random(), .8 + rng.random() * .6
            shrub(*(("cespi", x, z, 3.2 * f, 1.9 * f) if k < .45 else ("cespi", x, z, 3.8 * f, 2.4 * f) if k < .65 else ("felce", x, z, 2.6 * f, 1.4 * f) if k < .8 else ("ciuffo_a", x, z, 2.2 * f, 1.5 * f)))
    # 3. the woods: undergrowth at the foot, and trees that stand out from the flat wall
    new, walls = np.zeros((0, 2)), {}
    for t, p in land.big:
        if t in trees and land.foot(p) is not None:
            f = land.foot(p)
            walls.setdefault(tuple(sorted(((round(f[0]), round(f[1])), (round(f[2]), round(f[3]))))), (t, f))
    kinds = {}

    def tree(piece, size, mirrored):
        """a copy of a tree of today, another size, perhaps mirrored"""
        key = piece, round(size, 1), mirrored
        if key not in kinds:
            s = bytearray(m.spr[piece])
            a, b = struct.unpack_from("<II", s, 0x14)
            vs = sorted({v for _, c, _ in corners(m, s) for v in c})
            at, far = len(m.verts), 0
            for v in vs:
                x, y, z, w = struct.unpack_from("<4h", m.verts, b + 8 * v)
                x, y = round(x * key[1]), round(y * key[1])
                far = max(far, np.hypot(x, y) / 32)
                if y > 32:
                    sway.append((len(m.verts), x, 5))
                m.verts += struct.pack("<4h", x, y, z, w)
            tri = bytearray(m.tris[a:a + 16 * struct.unpack_from("<H", s, 0x10)[0]])
            for k in range(len(tri) // 16):       # two a rectangle: some trees are two, trunk and crown
                us = [m.tris[a + k // 2 * 32 + o] for o in (4, 6, 8, 20, 22, 24)]
                w, = struct.unpack_from("<I", tri, 16 * k + 12)
                struct.pack_into("<I", tri, 16 * k + 12, sum(vs.index(w >> 10 * j & 1023) << 10 * j for j in range(3)))
                if mirrored:
                    for o in (4, 6, 8):
                        tri[16 * k + o] = min(us) + max(us) - tri[16 * k + o]
            struct.pack_into("<I", s, 4, int(far * 65536) + 1)
            struct.pack_into("<2I", s, 8, 0, 0)
            struct.pack_into("<II", s, 0x14, len(m.tris), at)
            s[0x1D] = 0
            m.tris += tri
            m.spr.append(s)
            kinds[key] = len(m.spr) - 1
        return kinds[key]

    def stand(piece, x, z, lift=0.0, light=0):
        g = land.at(x, z)
        if not g:
            return False
        m.prim.append(bytearray(struct.pack("<I3i2I", 0, round(x * 65536), round((g[0] - lift) * 65536), round(z * 65536), 32 * piece, max(light, min(15, int(g[2] / 7.5))) << 28)))
        return True

    for t, f in walls.values():
        a, b = np.array(f[:2]), np.array(f[2:])
        size = np.hypot(*(b - a))
        mid = (a + b) / 2
        d, r, _ = land.road(*mid)
        n = np.array([-(b - a)[1], (b - a)[0]]) / size
        n = n if n @ (r - mid) > 0 else -n         # towards the road
        for q in np.arange(1.2 + rng.random(), size, 4.4):
            x, z = a + (b - a) * q / size + n * (.7 + rng.random() * 1.3)
            if land.road(x, z)[0] > 2.5 and near(x, z, keep) > 2.5 and rng.random() < .8:
                flat("siepe", x, z, 4.8, 2.1 + rng.random() * 1.3, np.arctan2((b - a)[1], (b - a)[0]) + rng.normal() * .15, .15)
        for q in np.arange(rng.random() * 4, size, 4.0):
            x, z = a + (b - a) * q / size + n * (1.5 + rng.random() * 7.5)
            if not land.seen(x, z, 70) or land.road(x, z)[0] < 6 or near(x, z, old) < 2.4 or near(x, z, keep) < 7 or len(new) and near(x, z, new) < 2.7 or land.at(x, z) is None:
                continue
            if hidden(x, z, land.at(x, z)[0] + 8) or land.grid(x, z) and rng.random() < HALF or T.get("fewer") and rng.random() < T["fewer"]:
                continue
            piece = tree(trees[t][int(rng.integers(len(trees[t])))], SIZES[int(rng.integers(len(SIZES)))], bool(rng.random() < .5))
            if stand(piece, x, z, .1):
                new = np.vstack([new, (x, z)])
                count["trees"] = count.get("trees", 0) + 1
    # the open slopes: shrubs, stones and high grass here and there, thicker in places
    lo, hi = land.route.min(0) - 40, land.route.max(0) + 40
    for x in np.arange(lo[0], hi[0], 7.0):
        for z in np.arange(lo[1], hi[1], 7.0):
            px, pz = x + rng.random() * 7, z + rng.random() * 7
            if rng.random() > .5 + .35 * np.sin(px * .07) * np.cos(pz * .06 + 1) or not land.seen(px, pz, 45) or land.road(px, pz)[0] < 4.5 or near(px, pz, keep) < 4:
                continue
            k, f = rng.random(), .8 + rng.random() * .7
            g = land.at(px, pz)
            if g and g[1] in GRASS and max(abs((land.at(px + i, pz + j) or g)[0] - g[0]) for i, j in ((2, 0), (0, 2), (-2, 0), (0, -2))) > .9:
                if rng.random() < .55 and not hidden(px, pz, g[0] + 2) and stand(tree(T["bush"][0], T["bush"][1][int(rng.integers(4))], bool(rng.random() < .5)), px, pz, .3, T["bush"][2]):
                    count["round bushes"] = count.get("round bushes", 0) + 1
                continue
            if T.get("lone") and g and g[1] in GRASS and land.road(px, pz)[0] > 7 and rng.random() < T["lone"][0]:      # a young fir alone on the open snow
                if (not len(new) or near(px, pz, new) > 3) and near(px, pz, old) > 3 and not hidden(px, pz, g[0] + 4):
                    which = trees[min(trees)]
                    if stand(tree(which[int(rng.integers(len(which)))], T["lone"][1][int(rng.integers(len(T["lone"][1])))], bool(rng.random() < .5)), px, pz, .1):
                        new = np.vstack([new, (px, pz)])
                        count["lone firs"] = count.get("lone firs", 0) + 1
                        continue
            shrub(*(("cespi", px, pz, 3.4 * f, 2.0 * f) if k < .4 else ("ciuffo_a", px, pz, 2.6 * f, 1.4 * f) if k < .65 else ("sassi", px, pz, 2.4 * f, 1.0 * f) if k < .82 else ("cespi", px, pz, 4.2 * f, 2.6 * f)))
    # 4. more people, a step behind the ones of today
    for i, x, y, z in objects:
        if i in people and rng.random() < .75:
            _, r, way = land.road(x, z)
            n = (np.array((x, z)) - r) / max(.1, np.hypot(x - r[0], z - r[1]))
            px, pz = np.array((x, z)) + n * (1.1 + rng.random() * .5) + way * (.9 if rng.random() < .5 else -.9)
            g = land.at(px, pz)
            if g and abs(g[0] - y) < 1.5:
                stand(people[int(rng.integers(len(people)))], px, pz)
                count["people"] = count.get("people", 0) + 1
    # 5. snow poles: a thin stake every so many metres on each side, a step outside the road, its face to who drives (dice of their own)
    if T.get("poles") and "palo" in pics:
        gap, out, dice, put = *T["poles"], np.random.default_rng(seed + 5), np.zeros((0, 2))
        for a, b, n in land.edge:
            size = np.hypot(*(b - a))
            for t in np.arange(dice.random() * gap, size, gap):
                x, z = a + (b - a) * t / size + n * out
                g = land.at(x, z)
                if not g or g[1] in ROAD or not land.seen(x, z, 40) or len(put) and near(x, z, put) < gap * .7 or len(keep) and near(x, z, keep) < 3 or land.behind(x, z):
                    continue
                put = np.vstack([put, (x, z)])
                low.setdefault((int((x + 32) // CELL), int((z + 32) // CELL)), []).append(
                    (x, z, n * .45, g[0] - .05, g[0] - .05, 1.8, "palo", False, False, min(255, g[2] * 1.2 + 48)))
                count["snow poles"] = count.get("snow poles", 0) + 1
    # 6. around the people: bunting over their heads, a fire in a drum beside them, a snowmobile parked behind (dice of their own)
    if T.get("fair"):
        dice, k = np.random.default_rng(seed + 6), 0
        for i, x, y, z in objects:
            if i not in people:
                continue
            k += 1
            _, r, way = land.road(x, z)
            n = (np.array((x, z)) - r) / max(.1, np.hypot(x - r[0], z - r[1]))
            for name, every, at, half, up, high in (("bandierine", 3, n * .6, way * 3.0, 1.5, 1.5), ("falo", 7, way * 2.2 + n * .4, n * .45, -.05, 1.8), ("motoslitta", 11, n * 3.2 + way * 1.5, way * 1.4, -.05, 1.7)):
                px, pz = np.array((x, z)) + at
                g = land.at(px, pz)
                if name in pics and k % every == every // 2 and g and g[1] not in ROAD and abs(g[0] - y) < 1.5 and land.road(px, pz)[0] > 1.5:
                    low.setdefault((int((px + 32) // CELL), int((pz + 32) // CELL)), []).append(
                        (px, pz, half, g[0] + up, g[0] + up, high, name, False, bool(dice.random() < .5) and name != "bandierine", 128))
                    count[name] = count.get(name, 0) + 1
    # 7. T["village"]: white houses, a chapel and dry-stone walls beyond the verge, where who drives sees them coming (dice of their own). One goes through them as through
    # the plants, so none stands nearer than a car leaves the road by. A house: its front to who comes, and two sides cut from its own picture
    if T.get("village") and "casa_bianca" in pics:
        dice, V, put, runs = np.random.default_rng(seed + 7), T["village"], np.zeros((0, 2)), np.zeros((0, 2))
        for name, (whole, x, y, w, h) in V["cuts"].items():
            p = pics[whole]
            pics[name] = p[0], p[1], p[2] + x, p[3] + y, w, h
        woods = np.array([f for _, f in walls.values()])
        def crossed(p, q):
            """a wood between the two places"""
            d, a, e = q - p, woods[:, :2], woods[:, 2:] - woods[:, :2]
            k = d[0] * e[:, 1] - d[1] * e[:, 0]
            k = np.where(np.abs(k) < 1e-9, np.inf, k)
            w = a - p
            t, u = (w[:, 0] * e[:, 1] - w[:, 1] * e[:, 0]) / k, (w[:, 0] * d[1] - w[:, 1] * d[0]) / k
            return bool(((t > 0) & (t < 1) & (u > 0) & (u < 1) & np.isfinite(k)).any())
        def seen(p, top, i):
            """from how many of the places 30 to 130 metres before the point i of the race its upper half shows"""
            n = 0
            for back in range(3, 14, 2):
                e = land.route[(i - back) % len(land.route)]
                g = land.at(*e)
                if g and not crossed(e, p):
                    between = [land.at(*(e + (p - e) * t)) for t in np.linspace(.1, .92, 14)]
                    n += all(b is not None and b[0] < g[0] + 1.6 + (top - g[0] - 1.6) * t for b, t in zip(between, np.linspace(.1, .92, 14)))
            return n
        def level(p, r):
            """the ground around p, if it is all there, all beside the road and nearly flat"""
            g = [land.at(*(p + r * np.array((np.cos(t), np.sin(t))))) for t in np.arange(0, 6.28, .785)] + [land.at(*p)]
            return None if None in g or any(q[1] in ROAD for q in g) or max(q[0] for q in g) - min(q[0] for q in g) > V["steep"] else (min(q[0] for q in g), max(q[0] for q in g))
        def add(name, p, a, y0, y1, high, light, back=False):
            low.setdefault((int((p[0] + 32) // CELL), int((p[1] + 32) // CELL)), []).append((*p, a, y0, y1, high, name, False, back, light))
            count[name] = count.get(name, 0) + 1
        spots = []
        for i in range(12, len(land.route)):
            way = land.route[(i + 1) % len(land.route)] - land.route[i - 1]
            way = way / max(.1, np.hypot(*way))
            for side in (-1, 1):
                for out in V["out"]:
                    p = land.route[i] + side * out * np.array((-way[1], way[0]))
                    if land.road(*p)[0] < V["off"] or near(*p, old) < 5 or near(*p, keep) < 8 or len(new) and near(*p, new) < 4.5:
                        continue
                    g = level(p, 3.5)
                    if g:
                        n = seen(p, g[1] + 4, i)
                        if n >= 3:
                            spots.append((n + dice.random(), i, p, g))
        count["places for a house"] = len(spots)
        for n, i, p, g in sorted(spots, key=lambda q: -q[0]):
            if len(put) >= len(V["order"]) or len(put) and near(*p, put) < V["apart"]:
                continue
            name = V["order"][len(put)]
            wide, high, deep, tall, side = V["size"][name]
            f = land.route[(i - 5) % len(land.route)] - p                     # its front looks at who comes, 50 metres before
            f = f / np.hypot(*f)
            a, y = np.array((-f[1], f[0])) * wide / 2, g[0] - .15
            for c in low:                                                   # no plant inside the house
                low[c] = [q for q in low[c] if np.hypot(q[0] - p[0], q[1] - p[1]) > wide * .75]
            add(name, p, a, y, y, high, 132)
            for e, light, k in ((-1, 104, tall[0]), (1, 120, tall[1])):       # the two sides, from the ends of the front back
                add(side, p + a * e * V["edge"][name][(e + 1) // 2] - f * deep / 2, f * deep / 2, y, y, k, light)
            put = np.vstack([put, p])
        # walls: runs of panels along the road, on grass, the first ones beside the houses
        for i in sorted(range(12, len(land.route)), key=lambda i: (near(*land.route[i], put) if len(put) else 0) // 30 + dice.random()):
            if len(runs) >= V["walls"] or len(runs) and near(*land.route[i], runs) < V["gap"]:
                continue
            way = land.route[(i + 1) % len(land.route)] - land.route[i - 1]
            way = way / max(.1, np.hypot(*way))
            for side, out in [(e, o) for o in (V["off"] + 3, V["off"] + 6, V["off"] + 10) for e in dice.permutation((-1, 1))]:
                p, d, panels = land.route[i] + side * out * np.array((-way[1], way[0])), way * 1.5, []
                for k in range(int(dice.integers(5, 9))):
                    q = p + way * 3 * k
                    e = land.at(*(q - d)), land.at(*q), land.at(*(q + d))
                    if None in e or any(x[1] not in GRASS for x in e) or land.road(*q)[0] < V["off"] - 2 or abs(e[0][0] - e[2][0]) > 1.6 or near(*q, old) < 2 or near(*q, keep) < 4 \
                            or len(new) and near(*q, new) < 1.8 or len(put) and near(*q, put) < 6 or hidden(*q, e[1][0] + 1.2):
                        break
                    panels.append((q, e))
                if len(panels) >= 4 and seen(panels[1][0], panels[1][1][1][0] + 1.1, i) >= 1:
                    for q, e in panels:
                        for c in low:
                            low[c] = [z for z in low[c] if np.hypot(z[0] - q[0], z[1] - q[1]) > 1.3 or z[6] in V["order"] or z[6] in V["cuts"] or z[6] == "muretto"]
                        add("muretto", q, d, e[0][0] - .12, e[2][0] - .12, 1.2, min(150, e[1][2] * 1.2 + 48))
                    runs = np.vstack([runs, land.route[i]])
                    break
        low = {c: q for c, q in low.items() if q}
        count["runs of dry-stone wall"] = len(runs)
        for q in put:
            i = int(np.hypot(*(land.route - q).T).argmin())
            print("house at", q.round(1), "point", i, "of", len(land.route))
        print("walls at points", [int(np.hypot(*(land.route - q).T).argmin()) for q in runs])
    if T.get("bank"):
        count["metres of snow bank"] = bank(m, land, pics["banco"], T, keep)
    # nothing low between the road and the pictures of T["clear"] (the sponsors' banners, block 5), nor within two metres of them
    banners = [p[i, ::2] + (p[i - 1, ::2] - p[i, ::2]) * k / 10 for t, p in land.big if t in T.get("clear", ()) for i in range(3) for k in range(10)]       # a point a metre
    if banners:
        points = np.vstack(banners)
        away = np.array([land.road(*q)[0] for q in points])
        for c in low:
            before = len(low[c])
            low[c] = [q for q in low[c] if not (lambda d: d.min() < 2 or ((d < 12) & (away > land.road(q[0], q[1])[0])).any())(np.hypot(points[:, 0] - q[0], points[:, 1] - q[1]))]
            count["before the banners, left out"] = count.get("before the banners, left out", 0) + before - len(low[c])
    # T["sight"], metres: nor may it hide a dot of those pictures from a car that comes, from so far on: the twelve metres above do not see a hedge near the car
    if banners and T.get("sight"):
        dots = np.vstack([p[i] + (p[i - 1] - p[i]) * k / 10 for t, p in land.big if t in T["clear"] for i in range(3) for k in range(10)])
        eyes, way = views(land)
        lines = []
        for e, d in zip(eyes, way):
            g = land.at(*(e + 5 * d))
            q = dots[:, ::2] - e
            deep, aside = q @ d, np.abs(q[:, 1] * d[0] - q[:, 0] * d[1])
            if g:
                lines += [(*e, g[0] + 2.5, *dots[k]) for k in np.flatnonzero((deep > 6) & (deep < T["sight"]) & (aside < .7 * deep))]
        lines = np.array(lines).reshape(-1, 6)
        e, y0, run = lines[:, :2], lines[:, 2], lines[:, [3, 5]] - lines[:, :2]
        far = np.hypot(*run.T)
        run = run / far[:, None]
        def hides(q):
            p = np.array(q[:2]) - e
            t, off = (p * run).sum(1), np.abs(p[:, 1] * run[:, 0] - p[:, 0] * run[:, 1])
            y = y0 + (lines[:, 4] - y0) * t / far
            return bool(((t > 3) & (t < far - .5) & (off < np.abs(q[2][1] * run[:, 0] - q[2][0] * run[:, 1])) & (y < max(q[3], q[4]) + q[5] * .9)).any())
        for c in low:
            before = len(low[c])
            low[c] = [q for q in low[c] if not hides(q)]
            count["on the way to the banners, left out"] = count.get("on the way to the banners, left out", 0) + before - len(low[c])
    # T["walls"], pictures of solid walls: no low plant stuck through a rail or a wall (it turns along it, or goes), and none in the nine metres behind a
    # solid one: the game sorts by the middle of a triangle, a wall's are 10 m long, and the plant behind came out over the stones, cut along their corners
    if T.get("walls"):
        solid = np.array([f for t, p in land.big if t in T["walls"] for f in [land.foot(p)] if f is not None])
        def through(p, d, stops=land.stops):
            """the walls a plant with its middle in p, its half d, goes through"""
            a, e = stops[:, :2], stops[:, 2:] - stops[:, :2]
            with np.errstate(divide="ignore", invalid="ignore"):
                k, w = 2 * (d[0] * e[:, 1] - d[1] * e[:, 0]), a - (p - d)
                t, u = (w[:, 0] * e[:, 1] - w[:, 1] * e[:, 0]) / k, 2 * (w[:, 0] * d[1] - w[:, 1] * d[0]) / k
            return np.flatnonzero((t > -.03) & (t < 1.03) & (u > -.02) & (u < 1.02))
        for c in low:
            stay = []
            for q in low[c]:
                p, half = np.array(q[:2]), np.hypot(*q[2])
                r = land.road(*p)[1]
                b = p + (r - p) * min(1, 9 / max(.1, np.hypot(*(r - p))))           # nine metres towards the road, or as far as the road
                if len(through((p + b) / 2, (b - p) / 2, solid)):
                    count["close behind a wall, left out"] = count.get("close behind a wall, left out", 0) + 1
                    continue
                cut = through(p, q[2])
                if len(cut) and q[6] != "palo":
                    e = land.stops[cut[0], 2:] - land.stops[cut[0], :2]
                    d = e / np.hypot(*e) * half
                    d = d if d @ q[2] > 0 else -d
                    ends = [land.at(*(p - d)), land.at(*(p + d))]
                    if len(through(p, d)) or None in ends or abs(ends[0][0] - ends[1][0]) > half * .9 or any(g[1] in ROAD for g in ends):
                        count["through a wall, left out"] = count.get("through a wall, left out", 0) + 1
                        continue
                    q = (*q[:2], d, ends[0][0] - .12, ends[1][0] - .12, *q[5:])
                    count["through a wall, turned"] = count.get("through a wall, turned", 0) + 1
                stay.append(q)
            low[c] = stay
    # T["whole"]: none of our trees cut upright by the slabs of a wood (cutter): it steps to the nearest place where it shows whole, at most so many metres away (True: six), or goes. 0: it always
    # goes (United Kingdom: the trees moved brought a picture from 518 to 527 lines)
    if T.get("whole") is not None:
        cut, stay, reach = cutter(land, T), m.prim[:len(objects)], 6 if T["whole"] is True else T["whole"]
        spots = lambda ps: np.array([[c / 65536 for c in struct.unpack_from("<i4xi", q, 4)] for q in ps]).reshape(-1, 2)
        for i, q in enumerate(m.prim[len(objects):], len(objects)):
            piece = struct.unpack_from("<I", q, 0x10)[0] // 32
            c = np.array([p for _, t in place(m, m.spr[piece], 0, 0, 0) for p in t])
            (x, z), half = spots([q])[0], np.ptp(c[:, 0]) / 2
            if piece in people or np.ptp(c[:, 1]) < 4 or not cut(x, z, half):
                stay.append(q)
                continue
            rest = np.vstack([spots(stay), spots(m.prim[i + 1:])])
            for step, turn in [(s_, t_) for s_ in (1.5, 3, 4.5, 6) if s_ <= reach for t_ in np.arange(0, 6.28, .785)]:
                u, v = x + step * np.cos(turn), z + step * np.sin(turn)
                g = land.at(u, v)
                if g and g[1] not in ROAD and land.road(u, v)[0] >= 6 and near(u, v, keep) >= 7 and near(u, v, rest) >= 2.4 and not cut(u, v, half):
                    struct.pack_into("<3i", q, 4, round(u * 65536), round((g[0] - .1) * 65536), round(v * 65536))
                    stay.append(q)
                    count["trees cut by a wood, moved"] = count.get("trees cut by a wood, moved", 0) + 1
                    break
            else:
                count["trees cut by a wood, left out"] = count.get("trees cut by a wood, left out", 0) + 1
        m.prim[:] = stay
    if T.get("near"):                              # the middle of a wide place is far from every edge of the road: a bush stood in the way of the cars (Greece, 37 s of the lap)
        e, f = land.route, np.roll(land.route, -1, 0) - land.route
        def inway(x, z):
            t = np.clip((((x, z) - e) * f).sum(1) / np.maximum((f * f).sum(1), 1e-9), 0, 1)
            return land.road(x, z)[0] > 3 and float(np.hypot(*(e + f * t[:, None] - (x, z)).T).min()) < 7
        ours = [q for q in m.prim[len(objects):] if not any(c % (32 << 16) for c in struct.unpack_from("<i4xi", q, 4)) or not inway(*(c / 65536 for c in struct.unpack_from("<i4xi", q, 4)))]      # on a corner of the map's squares: a piece of the snow bank, not a tree
        gone = len(m.prim) - len(objects) - len(ours)
        m.prim[len(objects):] = ours
        for c, things in low.items():
            low[c] = [q for q in things if not inway(q[0], q[1])]
            gone += len(things) - len(low[c])
        low = {c: things for c, things in low.items() if things}
        if gone:
            count["in the way of the cars, left out"] = gone
    # no place may be too thick: what is near the camera at once is what stands in a map square and in the eight around it
    square = lambda x, z: (int((x + 32) // 64), int((z + 32) // 64))
    load = {}
    for q in [q for things in low.values() for q in things]:
        load.setdefault(square(q[0], q[1]), []).append(q)
    trees_in = {}
    for q in m.prim:
        k = square(*(c / 65536 for c in struct.unpack_from("<i4xi", q, 4)))
        trees_in[k] = trees_in.get(k, 0) + 1
    around = lambda k: sum(len(load.get((k[0] + i, k[1] + j), ())) + 2 * trees_in.get((k[0] + i, k[1] + j), 0) for i in (-1, 0, 1) for j in (-1, 0, 1))
    count["at once, before thinning"] = max(map(around, load), default=0)          # none: the look has no pictures of plants yet
    count["of which trees and people"] = max((around(k) - sum(len(load.get((k[0] + i, k[1] + j), ())) for i in (-1, 0, 1) for j in (-1, 0, 1)) for k in load), default=0)
    while load and max(map(around, load)) > T["most"]:
        k = max(load, key=around)
        if not any(load.get((k[0] + i, k[1] + j)) for i in (-1, 0, 1) for j in (-1, 0, 1)):
            raise SystemExit("too many trees around map square %s: %d" % (k, around(k)))
        k = max(((k[0] + i, k[1] + j) for i in (-1, 0, 1) for j in (-1, 0, 1)), key=lambda c: len(load.get(c, ())))
        if T.get("near"):                          # of six at random the one farthest from the road goes: what one sees from close by stays
            some = [int(i) for i in rng.integers(len(load[k]), size=6)]
            del load[k][max(some, key=lambda i: land.road(*load[k][i][:2])[0])]
            continue
        del load[k][int(rng.integers(len(load[k])))]
    if T.get("near"):                              # a piece holds 255 plants (its corners have 10 bits): the farthest from the road go
        for k, things in load.items():
            if len(things) > 255:
                count["over 255 in a square, left out"] = count.get("over 255 in a square, left out", 0) + len(things) - 255
                load[k] = sorted(things, key=lambda q: land.road(q[0], q[1])[0])[:255]
    stay = {id(q) for things in load.values() for q in things}
    low = {c: kept for c, things in low.items() for kept in [[q for q in things if id(q) in stay]] if kept}
    # the low things, one piece a cell
    for (cx, cz), things in sorted(low.items()):
        x0, z0 = (cx + .5) * CELL - 32, (cz + .5) * CELL - 32
        y0 = round(min(q[3] for q in things))
        verts, tris, far = bytearray(), bytearray(), 0
        for k, (x, z, a, yl, yr, h, name, dry, back, light) in enumerate(things):
            pic, straw, u, v, w, tall = pics[name]
            left, right, c = u + (w - 1 if back else 0), u + (0 if back else w - 1), 4 * k
            for e, y in ((-1, yl), (1, yr)):
                for up in (0, h):
                    p = (x + e * a[0] - x0, y + up - y0, z + e * a[1] - z0)
                    far = max(far, np.sqrt(sum(q * q for q in p)))
                    verts += struct.pack("<4h", *(round(q * 32) for q in p), 528)
            l = bytes((int(light),) * 3 + (straw if dry else pic,))
            bot = v + tall - 1
            tris += l + bytes((left, bot, left, v, right, bot, 0, 0)) + struct.pack("<I", c | c + 1 << 10 | c + 2 << 20)
            tris += l + bytes((right, v, right, bot, left, v, 0, 0)) + struct.pack("<I", c + 3 | c + 2 << 10 | c + 1 << 20)
        if len(verts) > 1023 * 8:
            raise SystemExit("too many plants in one cell")
        small.append(bytearray(struct.pack("<I3i2I", 0, round(x0 * 65536), y0 * 65536, round(z0 * 65536), 32 * len(m.spr), 0)))
        m.spr.append(bytearray(struct.pack("<iI2IHBB2I4B", -1, int(far * 65536) + 1, 0, 0, len(tris) // 16, 0x15, 0, len(m.tris), len(m.verts), 0x50, 0, 0, 0xC0)))
        m.tris += tris
        m.verts += verts
    m.prim += small
    count["pieces of low plants"], count["low plants left"] = len(low), len(stay)
    return sway, count, len(small)
