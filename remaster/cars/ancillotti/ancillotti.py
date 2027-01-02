"""ancillotti.py — the yellow Ancillotti 125 Regolarita', for Colin McRae 2.0. First figure.py (pictures), then
    blender -b --factory-startup --python cars/ancillotti/ancillotti.py -> ancillotti.glb
x forward, y left, z up, origin on the ground at mid wheelbase; every number is in game units (1 u = 1/32 m) and whole. Shaped after photos of a real one; no photo is in it."""
import bpy, math, os, sys
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); U = 1 / 32
FLAT = dict(telaio=(58, 66, 60), cromo=(150, 148, 142), gambale=(104, 104, 106), nero=(30, 30, 33), scarico=(40, 39, 40), dentro=(20, 20, 22), alu=(140, 138, 138))
LIVREA = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "gialla"
if LIVREA == "blu": FLAT["telaio"] = (150, 150, 154)          # the blue bike's frame is light grey
bpy.ops.wm.read_factory_settings(use_empty=True); MAT = {}
lin = lambda v: (v / 255 / 12.92 if v <= 10 else ((v / 255 + .055) / 1.055) ** 2.4)


def mat(n):
    if n in MAT: return MAT[n]
    m = MAT[n] = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .75; b.inputs["Specular IOR Level"].default_value = .25
    if n in FLAT: b.inputs["Base Color"].default_value = (*map(lin, FLAT[n]), 1)
    else:
        i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(os.path.join(HERE, "tex" if LIVREA == "gialla" else "tex-" + LIVREA, n + ".png")); i.interpolation = "Closest"
        t.links.new(i.outputs["Color"], b.inputs["Base Color"]); m["size"] = list(i.image.size)
        if n == "wheel": t.links.new(i.outputs["Alpha"], b.inputs["Alpha"])
    m.use_backface_culling = n != "wheel"; return m


class Mesh:
    def __init__(s, name): s.name, s.f = name, []
    def face(s, p, m, uv=None, out=None):
        """p in order round the edge; out = the way it must look; uv = pixels"""
        p = [tuple(q) for q in p]; keep = [i for i in range(len(p)) if p[i] != p[i - 1]]; p, uv = [p[i] for i in keep], [uv[i] for i in keep] if uv else [(0, 0)] * len(keep)
        if len(p) < 3: return
        n = sum((Vector(p[i]).cross(Vector(p[(i + 1) % len(p)])) for i in range(len(p))), Vector())
        if n.length < 1e-6: return
        if out is not None and n.dot(Vector(out)) < 0: p, uv = p[::-1], uv[::-1]
        s.f.append((p, m, uv))
    def loft(s, rings, m, uv, close=True, caps=(), cap=None, both=False):
        """rings of points, one after the other; m, uv: a value or a function of (ring, side)"""
        k = len(rings[0]); f = lambda v, *a: v(*a) if callable(v) else v
        for i in range(len(rings) - 1):
            mid = sum((Vector(p) for p in rings[i] + rings[i + 1]), Vector()) / (2 * k)
            for j in range(k if close else k - 1):
                q = [rings[i][j], rings[i][(j + 1) % k], rings[i + 1][(j + 1) % k], rings[i + 1][j]]; name = f(m, i, j)
                if name is None: continue
                c = sum(map(Vector, q), Vector()) / 4 - mid
                if not close: c = Vector((0, 0, 1)) if abs(c.z) >= abs(c.y) else c
                s.face(q, name, uv(name, q, i, j) if uv else None, c)
        for e in caps: r = rings[e]; s.face(r, cap or f(m, 0, 0), None, Vector(r[0]) - Vector(rings[1 if e == 0 else -2][0]))
    def tube(s, path, r, m, sides=4, caps=(), uv=None):
        """a pipe through the points; r = 1 (a square one unit wide) or the half width of an eight/four sided one, one for each point"""
        rings = []; path = [Vector(p) for p in path]; r = r if isinstance(r, (list, tuple)) else [r] * len(path)
        for i, p in enumerate(path):
            d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]); a = max(range(3), key=lambda k: abs(d[k])); b, c = [k for k in range(3) if k != a]; ring = []
            R = r[i]
            sh = [(0, 0), (1, 0), (1, 1), (0, 1)] if R == .5 else [(-R, 0), (0, -R), (R, 0), (0, R)] if sides == 4 else [(-R, -R / 2), (0, -R), (R, -R / 2), (R, R / 2), (0, R), (-R, R / 2)]
            for u, v in sh: q = p.copy(); q[b] += u; q[c] += v; ring.append(tuple(round(x) for x in q))
            rings.append(ring)
        s.loft(rings, m, uv, caps=caps)
    def box(s, x, y, z, m, faces=None, uv=None):
        P = lambda i, j, k: (x[i], y[j], z[k])
        for n, q, o in (("f", [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)], (1, 0, 0)), ("b", [(0, 0, 0), (0, 1, 0), (0, 1, 1), (0, 0, 1)], (-1, 0, 0)), ("l", [(0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1)], (0, 1, 0)),
                        ("r", [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)], (0, -1, 0)), ("t", [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)], (0, 0, 1)), ("d", [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)], (0, 0, -1))):
            if faces is None or n in faces: q = [P(*c) for c in q]; s.face(q, m, uv(n, q) if uv else None, o)
    def make(s, loc=(0, 0, 0)):
        key, v, f = {}, [], []
        for p, m, uv in s.f:
            for q in p:
                if q not in key: key[q] = len(v); v.append([c * U for c in q])
            f.append([key[q] for q in p])
        me = bpy.data.meshes.new(s.name); me.from_pydata(v, [], f); lay = me.uv_layers.new(name="UVMap"); names = []
        for poly, (p, m, uv) in zip(me.polygons, s.f):
            mm = mat(m)
            if m not in names: names.append(m); me.materials.append(mm)
            poly.material_index = names.index(m); w, h = mm.get("size", (1, 1)); poly.use_smooth = True
            for li, c in zip(poly.loop_indices, uv): lay.data[li].uv = (min(max(c[0], .3), w - .3) / w, 1 - min(max(c[1], .3), h - .3) / h)
        me.set_sharp_from_angle(angle=math.radians(50)); me.update(); o = bpy.data.objects.new(s.name, me); o.location = [c * U for c in loc]; bpy.context.scene.collection.objects.link(o)
        return sum(len(p) - 2 for p, _, _ in s.f)


B = Mesh("body")
half = lambda x, pts: [(x, y, z) for y, z in pts] + [(x, -y, z) for y, z in pts[::-1]]
# ---- tank: bottom, belly, shoulder, top
T = [half(13, [(1, 25), (2, 27), (2, 30), (1, 32)]), half(10, [(2, 24), (5, 25), (5, 31), (3, 33)]), half(3, [(2, 23), (6, 24), (6, 30), (3, 33)]), half(-4, [(2, 24), (5, 25), (5, 28), (3, 30)])]
def tank_uv(m, q, i, j):
    if m == "tank_top": return [(16 + 3.6 * y, (13 - x) * 2.7) for x, y, z in q]
    return [((13 - x) * 5 if m == "tank_l" else 90 - (13 - x) * 5, (34 - z) * 4) for x, y, z in q]
B.loft(T, lambda i, j: ("tank_l", "tank_l", "tank_l", "tank_top", "tank_r", "tank_r", "tank_r", "dentro")[j], tank_uv, caps=(0, -1), cap="dentro")
B.box((7, 9), (-1, 1), (33, 34), "alu", "fblrt")
B.box((-3, 4), (-3, 3), (30, 33), "pouch", "fblrt", lambda n, q: [(2, 0), (2, 1), (3, 1), (3, 0)] if n in "fbt" else [((4 - x) * 6.8 if n == "l" else (x + 3) * 6.8, (33 - z) * 4.6) for x, y, z in q])
# ---- seat
S = [half(-3, [(4, 25), (4, 28), (2, 30)]), half(-10, [(5, 25), (5, 28), (3, 30)]), half(-18, [(5, 25), (5, 29), (3, 31)]), half(-23, [(5, 26), (5, 30), (3, 32)]), half(-26, [(4, 27), (4, 29), (3, 31)])]
def seat_uv(m, q, i, j): return [((-3 - x) * 2.7, 1 + (0 if j == 2 else (32 - z) * 4)) for x, y, z in q]
B.loft(S, lambda i, j: "dentro" if j == 5 else "seat", seat_uv)
e = S[-1]; B.face(e, "seat_tail", [(24 - 5.4 * y, (31 - z) * 4) for x, y, z in e], (-1, 0, 0))
# ---- mudguards: a gutter through (x, z) with its half width; the inside too
def fender(path, tex="fender"):
    r = [[(x, w, z - 2), (x, w - 1, z), (x, 1 - w, z), (x, -w, z - 2)] for x, z, w in path]; n = len(r) - 1
    B.loft(r, tex, lambda m, q, i, j: [([0, 6, 26, 32][j + a], (i + b) * 63 / n) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], close=False)
    for a, b in zip(r, r[1:]): B.face([a[0], a[3], b[3], b[0]], "dentro", None, (0, 0, -1))
fender([(38, 20, 4), (34, 25, 4), (28, 28, 4), (20, 28, 3), (14, 26, 3), (11, 21, 3), (10, 17, 2)])
fender([(-20, 26, 4), (-27, 28, 4), (-32, 27, 4), (-36, 24, 4), (-39, 20, 3)])
B.box((-36, -32), (-2, 2), (25, 28), "light_tail", "fblrt", lambda n, q: [(0, 0), (16, 0), (16, 16), (0, 16)] if n == "t" else [(8 + 2 * (x + y), (28 - z) * 5.3) for x, y, z in q])
B.face([(-38, 3, 24), (-38, -3, 24), (-40, -3, 19), (-40, 3, 19)], "targa", [(0, 0), (32, 0), (32, 24), (0, 24)], (-1, 0, 0)); B.face([(-38, 3, 24), (-38, -3, 24), (-40, -3, 19), (-40, 3, 19)], "dentro", None, (1, 0, 0))
# ---- number board and lamp: rows from the top (z, x, half width)
M = [(42, 13, 3), (40, 14, 5), (37, 15, 6), (34, 16, 6), (32, 17, 4), (27, 17, 3)]
for (z, x, w), (z1, x1, w1) in zip(M, M[1:]):
    for e in (1, -1):                                             # bent back at the edges, as his is
        q = [(x, 0, z), (x - w // 3, e * w, z), (x1 - w1 // 3, e * w1, z1), (x1, 0, z1)]
        B.face(q, "mask", [(24 - 3.8 * y, (42 - c) * 4.2) for a, y, c in q], (1, 0, 0)); B.face(q, "dentro", None, (-1, 0, 0))
for s in (1, -1): B.face([(17, 3 * s, 31), (16, 3 * s, 27), (13, 4 * s, 27), (13, 4 * s, 31)], "fender", [(8, 4), (8, 20), (20, 20), (20, 4)], (0, s, 0))
L = [(19, 2, 31), (19, -2, 31), (19, -2, 28), (19, 2, 28)]; B.face(L, "light_head", [(0, 0), (24, 0), (24, 24), (0, 24)], (1, 0, 0)); B.loft([L, [(16, a, b) for _, a, b in L]], "tank_top", lambda m, q, i, j: [(9, 4), (9, 20), (20, 20), (20, 4)])
# ---- fork, yokes, bars
for s in (1, -1):
    y = 4 if s > 0 else -4
    B.tube([(22, y, 11), (17, y, 23)], 1, "gambale", caps=(0, )); B.tube([(17, y - (s < 0), 22), (12, y - (s < 0), 35)], .5, "cromo")
    g = lambda *p: [(x, s * a - (s < 0), z) for x, a, z in p]
    B.tube(g((11, 2, 35), (11, 6, 39), (9, 9, 40)), .5, "cromo"); B.tube(g((9, 9, 40), (6, 14, 39)), 1, "nero", caps=(-1, ))
B.box((11, 14), (-5, 5), (34, 35), "alu", "fbtdlr"); B.box((13, 16), (-5, 5), (26, 27), "alu", "fbtdlr"); B.tube([(11, -6, 39), (11, 6, 39)], .5, "cromo")
B.tube([(9, 10, 41), (10, 12, 42)], .5, "nero"); o = [(9, 11, 42), (9, 14, 42), (9, 15, 44), (9, 14, 46), (9, 11, 46), (9, 10, 44)]; B.face(o, "alu", None, (-1, 0, 0)); B.face(o, "nero", None, (1, 0, 0))
# ---- engine
def eng(n, q): return [((8 - x) * 4.2 if n in "lr" else 20 + 3 * y, (24 - z) * 4.5) for x, y, z in q]
B.box((-6, 8), (-4, 4), (8, 15), "engine", "fblrt", eng); B.box((0, 8), (-3, 3), (15, 23), "engine", "fblr", eng); B.box((-6, 0), (-2, 2), (16, 20), "nero", "blr")
# ---- frame
for s in (1, -1):
    g = lambda *p: [(x, s * a - (s < 0), z) for x, a, z in p]
    B.tube(g((11, 2, 29), (9, 3, 12), (6, 3, 7), (-6, 3, 7), (-8, 3, 12), (-6, 3, 24)), .5, "telaio"); B.tube(g((-8, 4, 14), (-20, 4, 25)), .5, "telaio")
    B.tube(g((-7, 3, 11), (-23, 3, 11)), .5, "telaio", caps=(-1, )); B.tube([(-14, 5 * s, 24), (-20, 5 * s, 12)], 1, "molla", caps=(-1, ), uv=lambda m, q, i, j: [(0, 0), (12, 0), (12, 32), (0, 32)])
    B.box((-4, -2), sorted((4 * s, 8 * s)), (9, 10), "nero", "fbtdlr")
# ---- white side panels
P = [(-1, 25), (-18, 25), (-15, 22), (-17, 18), (-15, 14), (-10, 11), (-7, 12)]
for s in (1, -1):
    y = 5 if s > 0 else -6; c = (-10, y + s, 19); q = [(x, y, z) for x, z in P]; uv = lambda p: ((-2 - p[0]) * 4 if s > 0 else 60 - (-2 - p[0]) * 4, (25 - p[2]) * 4)
    for a, b in zip(q, q[1:] + q[:1]): B.face([a, b, c], "panel_" + "rl"[s > 0], [uv(a), uv(b), uv(c)], (0, s, 0))
    B.face(q, "dentro", None, (0, -s, 0))
# ---- exhaust, high on the right
B.tube([(8, -2, 20), (11, -3, 16), (12, -5, 18), (11, -5, 22), (6, -5, 23), (-6, -4, 22), (-13, -5, 22)], [1, 1, 2, 2, 2, 1, 1], "scarico"); B.tube([(-13, -7, 23), (-17, -7, 22), (-29, -7, 18), (-32, -7, 17)], [1, 2, 2, 1], "scarico", 6, caps=(0, -1))
n = B.make()
# ---- wheels: 21 and 18 inch rims, tyres of nearly one size
D = [(0, 11), (6, 9), (9, 6), (11, 0), (9, -6), (6, -9), (0, -11), (-6, -9), (-9, -6), (-11, 0), (-9, 6), (-6, 9)]
for name, x in (("wheel_FL", 22), ("wheel_FR", 22), ("wheel_RL", -22), ("wheel_RR", -22)):      # the game wants four: two and two in the same place
    W = Mesh(name)
    for k in range(12): p, q = D[k], D[(k + 1) % 12]; v = (0, 21.3) if k % 2 == 0 else (21.3, 0); W.face([(p[0], -2, p[1]), (q[0], -2, q[1]), (q[0], 2, q[1]), (p[0], 2, p[1])], "wheel", [(64.5, v[0]), (64.5, v[1]), (87.5, v[1]), (87.5, v[0])], (p[0] + q[0], 0, p[1] + q[1]))
    for s in (1, -1): W.face([(a * 1.0, s, h) for a, h in ((-11, 11), (11, 11), (11, -11), (-11, -11))], "wheel", [(0.3, 0.3), (63.7, .3), (63.7, 63.7), (.3, 63.7)], (0, s, 0))
    n2 = W.make((x, 0, 11))
print("ANCILLOTTI body %d, one wheel %d, total %d triangles" % (n, n2, n + 2 * n2))
bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, "ancillotti.glb" if LIVREA == "gialla" else "ancillotti-%s.glb" % LIVREA), export_format="GLB", export_yup=True, export_animations=False)
