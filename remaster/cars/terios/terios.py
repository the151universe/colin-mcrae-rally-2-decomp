# Daihatsu Terios J100 (1997-2000, prima serie), stile PS1, per Colin McRae Rally 2.0.
# Uso: blender --background --factory-startup --python cars/terios/terios.py   -> tex/*.png, terios.glb
# 1) dipinge le figure (Pillow, al massimo 16 colori l'una)  2) costruisce la macchina  3) controlla griglia e conti  4) esporta.
# Assi: x avanti, y sinistra, z su, metri, origine a terra a meta' passo. Tutte le misure qui sotto sono in UNITA' DEL GIOCO
# (1 u = 1/32 m = 3,125 cm): ogni angolo di carrozzeria e ruote e' un numero intero. Figure: 2 texel per unita' (64 al metro).
import math, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "tex")
U = 1 / 32

# ------------------------------------------------------------------ colori (vedi README)
# il gioco li schiarisce di 1,6 volte sulla pagina delle auto e li scurisce in gara (x 0,6): l'argento sta sotto la foto, il blu alla foto
BLU, BLU_HI, BLU_TOP = (40, 40, 62), (48, 48, 72), (62, 62, 88)
BLU_LO, BLU_DK, SEAM = (33, 33, 50), (25, 25, 38), (10, 10, 16)
ARG, ARG_HI, ARG_LO, ARG_DK = (128, 126, 130), (148, 149, 156), (106, 104, 107), (74, 72, 78)
NERO, NERO_HI = (24, 24, 28), (58, 58, 64)
AMBRA, ROSSO, ROSSO_HI, ROSSO_LO = (226, 124, 32), (200, 26, 34), (240, 70, 60), (138, 12, 24)
BIANCO, CHIARO = (232, 234, 230), (212, 214, 208)

SIZE = dict(side_f=(128, 88), side_rl=(108, 88), side_rr=(108, 88), front=(104, 96), rear=(104, 54), roof=(80, 116), vetri=(128, 128),
            light_head=(24, 16), light_tail=(16, 40), wheel=(88, 64), sotto=(56, 120))
uv_side_f = lambda x, y, z: (2 + (x + 10) * 2, 2 + (54 - z) * 2)
uv_side_r = lambda x, y, z: (2 + (x + 62) * 2, 2 + (54 - z) * 2)
uv_hood = lambda x, y, z: (52 + 2 * y, 2 + (x - 26) * 2)
uv_nose = lambda x, y, z: (52 + 2 * y, 54 + (31 - z) * 2)
uv_rear = lambda x, y, z: (52 - 2 * y, 2 + (37 - z) * 2)
uv_roof = lambda x, y, z: (40 + 2 * y, 2 + (8 - x) * 2)
uv_sotto = lambda x, y, z: (28 + y, 2 + (55 - x))
V_ANT = lambda x, y, z: (48 + 2 * y, 1 + (53 - z) * 3.35)
V_POST = lambda x, y, z: (38 - 2 * y, 57 + (53 - z) * 2.3)
V_PA = lambda x, y, z: (1 + (x + 10) * 2, 99 + (51 - z) * 2)
V_PP = lambda x, y, z: (59 + (x + 37) * 2, 99 + (51 - z) * 2)
V_Q = lambda x, y, z: (90 + (x + 53) * 2, 60 + (51 - z) * 2)
# finestrini (x, z): qui il fianco ha un buco
G_ANT = [(-8.4, 38.4), (15.6, 37.8), (16.2, 40), (12.6, 43.6), (7.5, 47.7), (4, 49.6), (1, 50.3), (-8.4, 50.3)]
G_POST = [(-34.4, 39), (-12.4, 38.4), (-12.4, 50.3), (-27, 50.3), (-30.6, 49.4), (-32.8, 46.5), (-34, 43)]
G_Q = [(-51.2, 40.4), (-45, 40.4), (-42.6, 42.5), (-39.6, 48), (-39.6, 50), (-41, 50.4), (-46.2, 50.4), (-49.6, 45)]


# ================================================================== FIGURE
def paint():
    from PIL import Image, ImageDraw
    import numpy as np
    os.makedirs(TEX, exist_ok=True)
    K = 4

    class Cv:
        """Tela in texel, disegnata 4 volte piu' grande; ogni punto prende poi il piu' vicino fra i colori usati (al massimo 16)."""
        def __init__(s, name, bg, f=None):
            s.name, (s.w, s.h), s.f = name, SIZE[name], f or (lambda a, b: (a, b))
            s.im = Image.new("RGB", (s.w * K, s.h * K), bg); s.d = ImageDraw.Draw(s.im); s.used = [bg]; s.late = []; s.holes = []; s.alpha = {}
        def c(s, col):
            if col not in s.used: s.used.append(col)
            return col
        def pt(s, p): x, y = s.f(*p); return (x * K, y * K)
        def poly(s, pts, col): s.d.polygon([s.pt(p) for p in pts], fill=s.c(col))
        def rect(s, a, b, col):
            (x0, y0), (x1, y1) = s.pt(a), s.pt(b)
            s.d.rectangle([min(x0, x1), min(y0, y1), max(x0, x1) - 1, max(y0, y1) - 1], fill=s.c(col))
        def line(s, pts, col, w=1.0): s.d.line([s.pt(p) for p in pts], fill=s.c(col), width=max(1, round(w * K)), joint="curve")
        def disc(s, p, r, col):
            x, y = s.pt(p); s.d.ellipse([x - r * K, y - r * K, x + r * K, y + r * K], fill=s.c(col))
        def hole(s, pts, col): s.poly(pts, col); s.holes.append([s.pt(p) for p in pts])
        def px(s, x, y, col): s.late.append((int(x), int(y), s.c(col)))
        def save(s):
            a = np.array(s.im.resize((s.w, s.h), Image.BOX)).astype(int); pal = np.array(s.used)
            idx = ((a[:, :, None] - pal[None, None]) ** 2).sum(3).argmin(2)
            for x, y, col in s.late:
                if 0 <= x < s.w and 0 <= y < s.h: idx[y, x] = s.used.index(col)
            al = np.array([s.alpha.get(c, 255) for c in s.used])[idx]
            if s.holes:
                m = Image.new("L", (s.w * K, s.h * K), 0); d = ImageDraw.Draw(m)
                for b in s.holes: d.polygon(b, fill=255)
                al[np.array(m.resize((s.w, s.h), Image.BOX)) > 127] = 0
            rgb = pal[idx]; rgb[al == 0] = 0
            out = np.dstack([rgb, al]).astype("uint8"); n = len(np.unique(out.reshape(-1, 4), axis=0))
            assert n <= 16, (s.name, n)
            Image.fromarray(out if al.min() < 255 else out[..., :3]).save(os.path.join(TEX, s.name + ".png"))
            print("TEX %-10s %3dx%-3d colori %d" % (s.name, s.w, s.h, n)); return s.w * s.h

    area = 0
    # ---------------- fianchi, in unita' (x, z)
    def side(name, fuv, cap=False):
        c = Cv(name, BLU, lambda x, z: fuv(x, 0, z))
        c.rect((-70, 60), (60, 50.8), BLU_TOP)                                          # bordo del tetto: prende il cielo
        c.rect((-70, 50.8), (60, 37.6), BLU_HI)
        c.rect((-70, 37.6), (60, 34.5), BLU_TOP); c.rect((-70, 34.5), (60, 31), BLU_HI)  # spalla sotto i vetri
        c.rect((-70, 25), (60, 12), BLU_LO)
        c.line([(-62, 30.3), (-36, 29.8), (-10, 28.6), (22.6, 27.8), (48, 27.2)], SEAM, .9)      # nervatura lunga
        # fascia argento: arco dietro, porte, arco davanti
        up = [(-62, 27), (-57, 27), (-54, 26.4), (-51, 25.6), (-47, 27.6), (-42, 28.6), (-36, 28.4), (-31, 26.4), (-28, 23.8), (-25.5, 22.4), (-23, 22), (-10, 22), (22.6, 21.6), (26, 22.4),
              (29, 25), (33, 27.2), (38, 28), (43, 27.4), (47, 25.4), (50, 24.6), (60, 25.4)]
        c.poly(up + [(60, 0), (-62, 0)], ARG)
        c.line([(x, z - .5) for x, z in up], ARG_HI, 1.6)
        c.line([(x, z + .15) for x, z in up], BLU_DK, .5)
        c.rect((-25, 14.6), (25.6, 11), ARG_LO); c.line([(-26, 14.8), (26, 14.8)], ARG_DK, 1)     # sottoporta
        for z in (19.6, 17.0, 16): c.line([(-23, z), (22, z)], ARG_LO, .8)
        c.poly([(-70, 16), (-54, 16), (-54, 10), (-70, 10)], ARG_LO); c.poly([(51, 15), (60, 15), (60, 10), (50, 10)], ARG_LO)
        # finestrini: guarnizione nera, buco
        c.poly([(-10, 37.4), (19.8, 36.8), (19, 40), (14, 44.4), (8.6, 48.8), (4.5, 50.8), (-10, 51.4)], NERO)
        c.poly([(-36.8, 38.2), (-10, 37.4), (-10, 51.4), (-27, 51.4), (-31.6, 50.4), (-34.4, 47), (-36.4, 42.5)], NERO)
        c.poly([(-52.6, 39.4), (-44.6, 39.4), (-41.4, 42), (-38.4, 48), (-38.6, 50.6), (-40.4, 51.4), (-47, 51.4), (-50.6, 45)], NERO)
        for g in (G_ANT, G_POST, G_Q): c.hole(g, NERO)
        c.line([(-10.4, 51.4), (-10.4, 37)], NERO_HI, .7)
        # porte
        c.line([(-10, 37.4), (-10, 14.8)], SEAM, 1.1)
        c.line([(22.6, 37), (22.8, 30), (22.6, 21.6)], SEAM, 1.0); c.line([(22.6, 21.6), (22.2, 14.8)], ARG_DK, 1.2)
        c.line([(-28, 52), (-33, 51.4), (-36.4, 48), (-38.6, 42), (-39.4, 37), (-38, 32.5), (-35.6, 28.4)], SEAM, 1.0)
        c.line([(-35.6, 28.4), (-33.6, 24)], ARG_DK, .9); c.line([(-53, 24), (-51.4, 25.8)], ARG_DK, .9)
        c.line([(20.6, 21), (21.8, 17.5)], ARG_DK, 1.6); c.line([(-11.6, 21), (-10.4, 17)], ARG_DK, 1.8)
        for x, z in ((-32.6, 34.4), (-4.6, 33.2)):                                       # maniglie nere
            c.rect((x - 2.4, z + 1.3), (x + 2.4, z - 1.2), NERO); c.rect((x - 2, z + .8), (x + 2, z + .3), NERO_HI)
        c.px(*fuv(-4.4, 0, 31), ARG_HI)
        c.rect((25, 27), (27, 26), AMBRA); c.line([(26, 36.8), (36, 34.6), (47, 31)], BLU_TOP, 1.4)
        if cap: c.line([(-46, 33.2), (-41, 33.2), (-41, 28.8), (-46, 28.8), (-46, 33.2)], SEAM, .8)
        return c.save()
    area += side("side_f", uv_side_f) + side("side_rl", uv_side_r) + side("side_rr", uv_side_r, True)

    F = {"T": "###/.#./.#./.#./.#.", "E": "###/#../##./#../###", "1": ".#/##/.#/.#/.#", "5": "###/#../##./..#/##.", "O": "###/#.#/#.#/#.#/###",
         "S": "###/#../###/..#/###", "R": "##./#.#/##./#.#/#.#", "I": "#/#/#/#/#", " ": "./././././"}
    def scrivi(c, x, y, testo, col, rows=5):
        for ch in testo:
            r = F[ch].rstrip("/").split("/")
            for j in range(5):
                for i, b in enumerate(r[j]):
                    if b == "#": c.px(x + i, y + j, col)
            x += len(r[0]) + (1 if ch != " " else 0)
    BLU_T = (34, 74, 176)
    def targa(c, x, y):
        """32 x 8 texel: inventata, mai la sua"""
        for i in range(34):
            for j in range(8): c.px(x + i, y + j, BLU_T if i < 3 or i > 30 else BIANCO)
        scrivi(c, x + 4, y + 1, "TE", NERO); scrivi(c, x + 12, y + 1, "151", NERO); scrivi(c, x + 23, y + 1, "OS", NERO)

    # ---------------- cofano e muso
    c = Cv("front", BLU, lambda y, x: uv_hood(x, y, 0))
    c.rect((-30, 26), (30, 39), BLU_HI); c.rect((-30, 39), (30, 52), BLU_TOP)
    c.rect((-30, 24), (30, 28.6), NERO)                                                   # presa d'aria sotto il vetro
    for s in (1, -1):
        c.poly([(s * 14, 28), (s * 17, 28), (s * 14.5, 50), (s * 11, 50)], BLU); c.line([(s * 20.4, 27), (s * 20, 40), (s * 18.6, 51)], SEAM, .9)
        c.px(*uv_hood(33, s * 7, 0), NERO)
    c.f = lambda y, z: uv_nose(0, y, z)
    c.rect((-30, 32), (30, 25), BLU); c.rect((-30, 32), (30, 30.4), BLU_TOP)
    c.poly([(-10.6, 30.2), (10.6, 30.2), (10, 27.4), (7.6, 26), (-7.6, 26), (-10, 27.4)], ARG_LO)
    c.poly([(-10, 29.8), (10, 29.8), (9.4, 27.6), (7.2, 26.5), (-7.2, 26.5), (-9.4, 27.6)], NERO)
    for z in (29, 28): c.line([(-9.6, z), (9.6, z)], ARG_DK, .55)
    c.disc((0, 28.2), 2.4, ARG_HI); c.disc((0, 28.2), 1.2, NERO)
    c.rect((-30, 25), (30, 10), ARG); c.rect((-30, 25.1), (30, 22), ARG_HI); c.rect((-30, 14), (30, 10), ARG_LO)
    c.line([(-30, 25), (30, 25)], SEAM, .7)
    c.poly([(-10.6, 19.4), (10.6, 19.4), (9.2, 14), (-9.2, 14)], NERO)
    for z in (18, 16.4): c.line([(-10, z), (10, z)], NERO_HI, .7)
    for s in (1, -1):
        c.poly([(s * 12.4, 18), (s * 17, 18), (s * 16.8, 14.6), (s * 13.6, 14.6)], ARG_DK)
        c.rect((s * 12.6, 21.4), (s * 17.4, 19.4), AMBRA)
    targa(c, 35, 54 + int((31 - 18.4) * 2))
    area += c.save()

    # ---------------- coda sotto il lunotto (y, z)
    c = Cv("rear", BLU, lambda y, z: uv_rear(0, y, z))
    c.rect((-30, 38), (30, 34), BLU_HI); c.rect((-30, 26), (30, 20), BLU_LO)
    c.line([(-30, 30), (-18, 30), (18, 30), (30, 30)], BLU_DK, .8)
    c.line([(-19, 36.6), (19, 36.6)], NERO, 1.4)
    for s in (1, -1):
        c.line([(s * 18, 37), (s * 18, 20)], SEAM, 1.1)
        c.poly([(s * 18.2, 20), (s * 18.6, 25), (s * 20, 27), (s * 30, 27), (s * 30, 10), (s * 18.2, 10)], ARG); c.line([(s * 18.8, 26), (s * 20, 26.8), (s * 30, 26.8)], ARG_HI, 1.4)
    c.rect((-30, 20.2), (30, 10), ARG); c.rect((-18, 20.4), (18, 18.8), ARG_HI); c.rect((-30, 14), (30, 10), ARG_LO)
    c.poly([(-11, 18), (11, 18), (9.6, 13), (-9.6, 13)], ARG_DK)
    for s in (1, -1): c.rect((s * 13.6, 18.2), (s * 20, 15.8), ROSSO_LO); c.rect((s * 14, 17.9), (s * 19.6, 16.3), ROSSO)
    c.rect((16.6, 33.6), (12.6, 31.6), NERO); c.rect((16.2, 33.2), (13, 32.6), NERO_HI); c.px(*uv_rear(0, 14.6, 30.4), ARG_HI)
    scrivi(c, uv_rear(0, 16.4, 0)[0], uv_rear(0, 0, 25.6)[1], "TERIOS", ARG)
    c.rect((16.4, 22.4), (11.6, 21.4), ARG_DK)
    targa(c, 35, int(uv_rear(0, 0, 17.6)[1]))
    area += c.save()

    # ---------------- tetto (y, x)
    c = Cv("roof", BLU_HI, lambda y, x: uv_roof(x, y, 0))
    c.rect((-30, 10), (30, -14), BLU_TOP); c.rect((-30, 9), (30, 6.8), BLU)
    for y in (-9, -4.5, 0, 4.5, 9): c.line([(y, -20), (y, -46)], BLU, 1.0); c.line([(y + .6, -20), (y + .6, -46)], BLU_TOP, .7)
    c.line([(-20, -47), (20, -47)], BLU_DK, 1.4)
    for s in (1, -1): c.line([(s * 15.4, 8), (s * 15.4, -48)], BLU_DK, 1.0)
    area += c.save()

    # ---------------- vetri: il velo e i riflessi si vedono attraverso, le cornici nere no
    VEL, VEL_LO, RIF = (56, 72, 80), (38, 50, 58), (150, 170, 176)
    c = Cv("vetri", VEL, None); c.alpha = {VEL: 96, VEL_LO: 112, RIF: 128}
    c.f = lambda y, z: V_ANT(0, y, z)
    c.rect((-24, 41.5), (24, 36), VEL_LO)
    c.line([(5, 50), (12, 41)], RIF, 2.6); c.line([(2.4, 50), (9, 41)], RIF, 1.2)
    c.poly([(-24, 54), (24, 54), (24, 51.6), (-24, 51.6)], NERO); c.poly([(-24, 38.8), (24, 38.8), (24, 36), (-24, 36)], NERO)
    for s in (1, -1): c.poly([(s * 16.2, 54), (s * 24, 54), (s * 24, 36), (s * 20.6, 36)], NERO)
    c.line([(-17, 39.4), (-2, 40)], NERO, .9); c.line([(1, 39.4), (17, 40)], NERO, .9)                     # tergicristalli
    c.f = lambda y, z: V_POST(0, y, z)
    c.rect((-19, 53.8), (19, 35), VEL_LO); c.poly([(-10, 51), (10, 51), (13, 42), (-13, 42)], VEL)
    c.line([(-3, 50), (-8, 41)], RIF, 2.2)
    c.poly([(-19, 54), (19, 54), (19, 51.4), (-19, 51.4)], NERO); c.poly([(-19, 37.6), (19, 37.6), (19, 35), (-19, 35)], NERO)
    for s in (1, -1): c.poly([(s * 11, 54), (s * 20, 54), (s * 20, 35), (s * 16, 35)], NERO)
    c.line([(-2, 38), (-13, 41.4)], NERO, 1.2); c.rect((3, 51.8), (-3, 51), ROSSO_LO)                      # tergilunotto, terzo stop
    for f, x0, x1 in ((V_PA, -10, 19), (V_PP, -37, -11), (V_Q, -53, -38)):
        c.f = lambda x, z, f=f: f(x, 0, z)
        c.rect((x0, 51), (x1, 37), VEL); m = (x0 + x1) / 2; c.line([(m + 2, 50.6), (m - 3.5, 38)], RIF, 1.8)
    area += c.save()

    # ---------------- fari
    c = Cv("light_head", (176, 182, 184))
    c.rect((0, 0), (24, 3), BIANCO)
    c.disc((9, 8), 5, (120, 126, 132)); c.disc((9, 8), 3.6, CHIARO); c.disc((9, 8), 1.4, BIANCO)
    c.rect((17, 3), (24, 14), CHIARO); c.line([(16.6, 2), (16.6, 14)], (120, 126, 132), .9)
    c.rect((0, 13.6), (24, 16), (74, 78, 86)); c.rect((0, 0), (1, 16), (74, 78, 86)); c.rect((0, 0), (24, .8), (74, 78, 86))
    area += c.save()
    c = Cv("light_tail", ROSSO)                                                       # u: 0 = verso il lunotto, 16 = verso il fianco
    c.rect((0, 0), (16, 10), ROSSO_HI); c.rect((3, 3), (12, 8), (255, 112, 74)); c.rect((0, 18), (16, 19), ROSSO_LO); c.rect((3, 10), (5, 28), ROSSO_HI)
    for y in (22, 24.5, 27): c.rect((8, y), (16, y + 1.2), ROSSO_LO)
    c.rect((0, 29.4), (16, 37.6), AMBRA); c.rect((2, 31), (12, 33), (250, 168, 70)); c.rect((0, 29), (16, 30), ROSSO_LO)
    c.rect((0, 37.4), (16, 40), NERO); c.rect((14.6, 0), (16, 40), NERO); c.rect((0, 0), (1, 40), NERO); c.poly([(16, 0), (10, 0), (16, 9)], NERO); c.rect((0, 0), (16, 1), NERO)
    area += c.save()

    # ---------------- ruota: faccia 64x64 (tonda, angoli trasparenti) e battistrada 24x64
    c = Cv("wheel", NERO); m = (32, 32)
    pol = lambda r, a: (32 + r * math.sin(math.radians(a)), 32 - r * math.cos(math.radians(a)))
    GOM, GOM_HI, GOM_DK = (36, 36, 40), (52, 52, 56), (16, 16, 18)
    c.disc(m, 32.4, GOM_DK); c.disc(m, 30.4, GOM); c.disc(m, 26.4, GOM_HI); c.disc(m, 24.8, GOM); c.disc(m, 20.4, GOM_DK)
    for k in range(24): c.line([pol(29.4, 15 * k), pol(32.4, 15 * k)], NERO_HI, 1.0)
    c.disc(m, 18.8, ARG_LO); c.disc(m, 17.8, ARG_HI); c.disc(m, 16.2, GOM_DK)
    for k in range(5):
        a = 72 * k
        c.poly([pol(5, a - 40), pol(9.5, a - 15), pol(16.8, a - 15), pol(16.8, a + 15), pol(9.5, a + 15), pol(5, a + 40)], ARG)
        c.line([pol(9, a - 13), pol(16.4, a - 13)], ARG_HI, 1.0); c.line([pol(9, a + 13), pol(16.4, a + 13)], ARG_DK, 1.0)
    c.disc(m, 7.4, ARG)
    for k in range(5): c.disc(pol(5.4, 36 + 72 * k), 1.15, ARG_DK)
    c.disc(m, 3.0, ARG_HI); c.disc(m, 1.8, ARG_LO)
    c.rect((64, 0), (88, 64), GOM)
    for k in range(0, 64, 8):
        c.poly([(64, k), (70, k + 2), (70, k + 5), (64, k + 3)], GOM_DK); c.poly([(88, k + 4), (82, k + 6), (82, k + 9), (88, k + 7)], GOM_DK)
        c.poly([(71.4, k + 4), (75, k + 2), (75, k + 4), (71.4, k + 6)], GOM_DK); c.poly([(80.6, k), (77, k + 2), (77, k + 4), (80.6, k + 2)], GOM_DK)
    c.rect((70, 0), (71, 64), GOM_DK); c.rect((81, 0), (82, 64), GOM_DK); c.rect((75.4, 0), (76.4, 64), GOM_HI)
    lato = [(0, 0), (64, 0), (64, 64), (0, 64)]
    giro = [(32 + 32 * math.cos(t), 32 + 32 * math.sin(t)) for t in [math.pi * k / 24 for k in range(49)]]
    for q, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        c.holes.append([(p[0] * K, p[1] * K) for p in [(32 + 32 * sx, 32 + 32 * sy)] + giro[12 * q:12 * q + 13]])
    area += c.save()

    # ---------------- sotto (1 texel per unita'; y, x): telaio, albero, ponte, marmitta, serbatoio
    TER, TER_HI, TER_LO, RUG = (52, 50, 50), (78, 74, 72), (32, 31, 32), (96, 74, 60)
    c = Cv("sotto", TER, lambda y, x: uv_sotto(x, y, 0))
    c.rect((-13, 54), (13, 30), TER_LO); c.rect((-10, 50), (10, 34), TER_HI); c.disc((4, 42), 2, TER_LO); c.disc((-4, 42), 2, TER_LO)
    for s in (1, -1): c.rect((s * 11, 30), (s * 13.4, -54), TER_HI); c.line([(s * 24, 25), (s * 24, -25)], TER_HI, 2)
    c.rect((-13, 29), (13, 26), TER_HI); c.rect((-1.2, 26), (1.2, -38), NERO_HI); c.rect((-14, 40.4), (14, 37.6), NERO_HI)
    c.rect((-14, -37), (14, -41), NERO_HI); c.disc((0, -39), 3.6, TER_LO); c.disc((0, -39), 2.4, NERO_HI)
    c.rect((-9.6, -10), (-2.4, -32), NERO)                                               # serbatoio
    c.line([(5, 26), (5, -30), (9.6, -36), (9.6, -46), (16, -54), (16, -60)], RUG, 1.8); c.rect((3, -8), (8, -24), RUG); c.rect((3, 16), (7, 8), RUG)
    c.rect((-10, -46), (6, -58), TER_LO)
    area += c.save()
    print("TEX somma aree %d (Panda 146k)" % area)


if "--paint" in sys.argv:
    paint(); sys.exit(0)
try:
    import PIL
    paint()
except ImportError:                                                                       # il Python di Blender non ha Pillow
    env = {k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}
    subprocess.run(["python3", os.path.abspath(__file__), "--paint"], check=True, env=env)

# ================================================================== MESH
import bpy
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

bpy.ops.wm.read_factory_settings(use_empty=True)
COL = bpy.data.collections.new("terios"); bpy.context.scene.collection.children.link(COL)


def material(name, col=None):
    """figura (con buchi: MASK; vetri: BLEND) o colore piatto"""
    m = bpy.data.materials.new(name); m.use_nodes = True; m.use_backface_culling = True
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs["Roughness"].default_value = 1.0; b.inputs["Specular IOR Level"].default_value = 0.0
    if col is None:
        t = nt.nodes.new("ShaderNodeTexImage"); t.interpolation = 'Closest'
        t.image = bpy.data.images.load(os.path.join(TEX, name + ".png")); t.image.pack(); nt.links.new(t.outputs[0], b.inputs["Base Color"])
        if name == "vetri": nt.links.new(t.outputs[1], b.inputs["Alpha"]); m.surface_render_method = 'BLENDED'
        elif name in ("side_f", "side_rl", "side_rr", "wheel"):
            r = nt.nodes.new("ShaderNodeMath"); r.operation = 'ROUND'; nt.links.new(t.outputs[1], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs["Alpha"])
    else: b.inputs["Base Color"].default_value = (*[(x / 255 / 12.92 if x / 255 <= .04045 else ((x / 255 + .055) / 1.055) ** 2.4) for x in col], 1)
    return m


MAT = {n: material(n) for n in SIZE}
for n, col in dict(plastic=(32, 32, 37), well=(14, 14, 16), alluminio=(172, 174, 178), scuro=(40, 41, 46), sedile=(74, 76, 86), sedile_hi=(98, 100, 110),
                   cielo=(150, 150, 148), leash=(226, 240, 40), cavigliera=(250, 92, 28)).items(): MAT[n] = material(n, col)
R = lambda p: (p[0], -p[1], p[2])


class Mesh:
    """Triangoli in unita' del gioco. Un gruppo g = una superficie liscia: una sola direzione per posto (meno angoli)."""
    def __init__(s, name): s.name, s.t = name, []
    def tri(s, pts, mat, uv=None, out=None, g=0):
        pts = [tuple(p) for p in pts]; v = [Vector(p) for p in pts]; n = (v[1] - v[0]).cross(v[2] - v[0])
        if n.length < 1e-6: return
        uvs = [uv(*p) for p in pts] if callable(uv) else list(uv or [(0, 0)] * 3)
        if out is not None and n.dot(Vector(out)) < 0: pts.reverse(); uvs.reverse(); n = -n
        w, h = SIZE.get(mat, (1, 1)); s.t.append((pts, mat, [(a / w, 1 - b / h) for a, b in uvs] if uv else uvs, n, g))
    def quad(s, a, b, c, d, mat, uv=None, out=None, g=0, flip=False):
        P, q = (a, b, c, d), uv if callable(uv) or uv is None else list(uv)
        for i in (((0, 1, 3), (1, 2, 3)) if flip else ((0, 1, 2), (0, 2, 3))):
            s.tri([P[k] for k in i], mat, q if q is None or callable(q) else [q[k] for k in i], out, g)
    def both(s, pts, mat, uv=None, out=None, g=0, flip=False):
        """faccia di 3 o 4 punti e la sua gemella a destra"""
        for f, o in ((lambda p: p, out), (R, R(out))):
            p = [f(q) for q in pts]
            if len(p) == 3: s.tri(p, mat, uv, o, g)
            else: s.quad(*p, mat, uv, o, g, flip)
    def box(s, A, B, mat, g, skip=()):
        """due facce opposte di 4 punti e i fianchi; 8 angoli in tutto"""
        c = sum((Vector(p) for p in list(A) + list(B)), Vector()) / 8
        faces = dict(a=A, b=B, **{"l%d" % i: (A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i]) for i in range(4)})
        for n, q in faces.items():
            if n not in skip: s.quad(*q, mat, None, sum((Vector(p) for p in q), Vector()) / 4 - c, g)
    def prisma(s, A, B, mat, g):
        """due facce opposte di 3 punti e i tre fianchi: 6 angoli, 8 triangoli"""
        c = sum((Vector(p) for p in A + B), Vector()) / 6; m = lambda q: sum((Vector(p) for p in q), Vector()) / len(q) - c
        s.tri(A, mat, None, m(A), g); s.tri(B, mat, None, m(B), g)
        for i in range(3): q = (A[i], A[(i + 1) % 3], B[(i + 1) % 3], B[i]); s.quad(*q, mat, None, m(q), g)
    def corners(s):
        nn = {}
        for p, m, uv, n, g in s.t:
            for q in p: nn[(g, q)] = nn.get((g, q), Vector()) + n
        nn = {k: (-1.0, 0.0, 0.0) if type(k[0]) is tuple else tuple(round(x, 3) for x in v.normalized()) for k, v in nn.items()}
        return nn, len({(q, nn[(g, q)], tuple(round(x, 4) for x in w)) for p, m, uv, n, g in s.t for q, w in zip(p, uv)})
    def make(s, loc=(0, 0, 0)):
        nn, s.ncorn = s.corners(); key, v, f = {}, [], []
        for p, m, uv, n, g in s.t:
            for q in p:
                if (g, q) not in key: key[(g, q)] = len(v); v.append([a * U for a in q])
            f.append([key[(g, q)] for q in p])
        me = bpy.data.meshes.new(s.name); me.from_pydata(v, [], f); lay = me.uv_layers.new(name="UVMap"); names = []
        for poly, (p, m, uv, n, g) in zip(me.polygons, s.t):
            if m not in names: names.append(m); me.materials.append(MAT[m])
            poly.material_index = names.index(m); poly.use_smooth = True
            for li, c in zip(poly.loop_indices, uv): lay.data[li].uv = c
        me.normals_split_custom_set([nn[(g, q)] for p, m, uv, n, g in s.t for q in p]); me.update()
        o = bpy.data.objects.new(s.name, me); o.location = [a * U for a in loc]; COL.objects.link(o); s.loc = loc; MESH[s.name] = s
        return o


MESH = {}
B = Mesh("body"); HX, HY, HZ, RT = 39, 21, 11, 11                                         # mozzi: passo 78 u = 2,4375 m, carreggiata 42 u = 1,3125 m

# ---- punti della meta' sinistra
ARCO = [(13, 1), (10, 9), (4, 13), (-4, 13), (-10, 9), (-13, 1)]
fr = [(HX + a, 25, HZ + b) for a, b in ARCO]; fr[0] = (51, 23, 12)                         # davanti l'arco finisce nello spigolo del paraurti
rr = [(-HX + a, 25, HZ + b) for a, b in ARCO]
BC1, C2, C3 = (52, 24, 22), (50, 22, 25), (47, 20, 31)                                     # spigolo davanti, dal basso
H1, CW, PT = (39, 22, 34), (26, 22, 37), (6, 18, 51)                                       # cofano, piede e cima del montante
E1, E3 = (-10, 18, 52), (-47, 18, 52)                                                      # bordo del tetto
L1, L0, Q1, _, R0 = (-51, 21, 44), (-54, 23, 36), (-57, 24, 27), None, (-57, 23, 12)      # spigolo dietro, dall'alto
S0 = (-10, 24, 12)
outline = fr + [S0] + rr + [R0, Q1, L0, L1, E3, E1, PT, CW, H1, C3, C2, BC1]
taglio = [S0, (-10, 24, 29), (-10, 23, 37), E1]
belt = [L0, taglio[2], CW]
spalla = [Q1, taglio[1], C2]
pts, edges = [], []


def chain(c, closed=False):
    for p in c:
        if p not in pts: pts.append(p)
    i = [pts.index(p) for p in c]; edges.extend(zip(i, i[1:]))
    if closed: edges.append((i[-1], i[0]))


chain(outline, True); [chain(c) for c in (taglio, belt, spalla)]
co, _, tris, _, _, _ = delaunay_2d_cdt([Vector((p[0], p[2])) for p in pts], edges, [], 1, 1e-6)
assert len(co) == len(pts), "linee che si incrociano sul fianco"
FIANCO = [[pts[i] for i in t] for t in tris]
for p in FIANCO:
    av = sum(q[0] for q in p) / 3 > -10; uv = uv_side_f if av else uv_side_r
    B.tri(p, "side_f" if av else "side_rl", uv, (0, 1, 0), 0); B.tri([R(q) for q in p], "side_f" if av else "side_rr", uv, (0, -1, 0), 0)

# ---- passaruota: pozzo chiuso
for ring in (fr, rr):
    d = [(ring[k][0], 14, ring[k][2]) for k in (0, 2, 3, 5)]; cx = HX if ring is fr else -HX
    for q in ((ring[0], ring[1], d[0]), (ring[1], ring[2], d[1], d[0]), (ring[2], ring[3], d[2], d[1]), (ring[3], ring[4], d[3], d[2]), (ring[4], ring[5], d[3])):
        B.both(q, "well", None, (cx - sum(p[0] for p in q) / len(q), 0, HZ - sum(p[2] for p in q) / len(q)), 2)
    B.both(d, "well", None, (0, 1, 0), 2)

# ---- muso, cofano, tetto
N3, N2, BN1, BN0, BM1, BM0 = (50, 12, 31), (53, 12, 25), (55, 14, 22), (54, 14, 12), (54, 20, 22), (53, 19, 12)
F = lambda a, b, m, uv, o, g: B.quad(R(a), a, b, R(b), m, uv, o, g)                          # fascia centrale fra i due punti a +-y
F(N3, N2, "front", uv_nose, (1, 0, 0), 3); F(N2, BN1, "front", uv_nose, (1, 0, 1), 3); F(BN1, BN0, "front", uv_nose, (1, 0, 0), 3)
for q in ((N2, BN1, BM1), (N2, BM1, C2), (C2, BM1, BC1), (BN1, BN0, BM0, BM1), (BM1, BM0, fr[0], BC1)): B.both(q, "front", uv_nose, (1, .3, .1), 3)
uv_l = lambda p: {N3: (1, 0), C3: (23.9, 0), C2: (23.9, 15.9), N2: (1, 15.9)}[p]
B.both((N3, C3, C2, N2), "light_head", [uv_l(p) for p in (N3, C3, C2, N2)], (1, .3, .2), 4)
H0, HM = (29, 12, 38), (39, 12, 36); T0, T1 = (8, 12, 53), (-10, 12, 54); K3, K1, K0 = (-49, 13, 53), (-55, 16, 44), (-58, 18, 36)
for (a, b), (c, d) in (((H0, CW), (HM, H1)), ((HM, H1), (N3, C3))): F(a, c, "front", uv_hood, (0, 0, 1), 5); B.both((a, b, d, c), "front", uv_hood, (0, 0, 1), 5)
for (a, b), (c, d) in (((T0, PT), (T1, E1)), ((T1, E1), (K3, E3))): F(a, c, "roof", uv_roof, (0, 0, 1), 6); B.both((a, b, d, c), "roof", uv_roof, (0, 0, 1), 6)

# ---- coda: fanali negli spigoli, portellone, paraurti coi due corni
v_l = lambda z: (53 - z) * 40 / 17
for a, b, c, d in ((K3, E3, L1, K1), (K1, L1, L0, K0)):
    B.both((a, b, c, d), "light_tail", [(0, v_l(a[2])), (15.9, v_l(b[2])), (15.9, min(39.9, v_l(c[2]))), (0, min(39.9, v_l(d[2])))], (-1, .8, 0), 7)
P27, P20, P12, T20, S20 = (-60, 21, 27), (-62, 21, 20), (-60, 20, 12), (-60, 18, 20), (-62, 18, 20)
F(K0, T20, "rear", uv_rear, (-1, 0, 0), 8); F(T20, S20, "rear", uv_rear, (0, 0, 1), 8); F(S20, P12, "rear", uv_rear, (-1, 0, 0), 8)
for q in ((K0, L0, Q1, P27), (K0, P27, T20), (P27, S20, T20), (P27, P20, S20), (S20, P20, P12), (P27, Q1, P20), (P20, Q1, R0, P12)): B.both(q, "rear", uv_rear, (-1, .3, .05), 8)

# ---- fondo
D = lambda *q: B.quad(*q, "sotto", uv_sotto, (0, 0, -1), 10)
for a, b in ((54, 26), (26, -26), (-26, -52)): D((a, -14, 12), (a, 14, 12), (b, 14, 12), (b, -14, 12))
B.both(((26, 14, 12), (26, 25, 12), (-26, 25, 12), (-26, 14, 12)), "sotto", uv_sotto, (0, 0, -1), 10)
B.both(((51, 14, 12), (54, 14, 12), BM0, fr[0]), "sotto", uv_sotto, (0, 0, -1), 10)
B.both(((-52, 14, 12), rr[5], R0, P12), "sotto", uv_sotto, (0, 0, -1), 10); D((-52, -14, 12), (-52, 14, 12), P12, R(P12))

# ---- cio' che sporge: barre, traverse, pedane, specchi, paraspruzzi, scarico, ruota di scorta
for s in (1, -1):
    y = lambda a: s * a
    A = [(4, 51), (-1, 55), (-42, 55), (-47, 52)]; a_ = [(x, y(18), z) for x, z in A]; i_ = [a_[0], (-47, y(16), 52)]
    for q, o in ((a_, (0, s, 0)), ((i_[0], a_[1], a_[2], i_[1]), (0, -s, .5)), ((a_[3], a_[2], i_[1]), (-1, 0, .5))):
        B.quad(*q, "plastic", None, o, 20 + s, q[0] is a_[0] and q[3] is i_[1]) if len(q) == 4 else B.tri(q, "plastic", None, o, 20 + s)
    B.prisma([(20, y(24), 12), (20, y(29), 12), (20, y(28), 10)], [(-24, y(24), 12), (-24, y(29), 12), (-24, y(28), 10)], "alluminio", 23 + s)
    B.prisma([(17, y(29), 42), (17, y(22), 42), (20, y(23), 40)], [(17, y(29), 38), (17, y(22), 37), (20, y(23), 37)], "plastic", 26 + s)
    q = [(-55, y(17), 13), (-55, y(24), 13), (-56, y(24), 6), (-56, y(17), 6)]
    for o in (1, -1): B.quad(*q, "plastic", None, (o, 0, 0), ("piatto", s, o))                # due facce, una direzione sola
for x in (-9, -33):
    B.prisma([(x + 1, -18, 55), (x + 1, -18, 57), (x - 2, -18, 56)], [(x + 1, 18, 55), (x + 1, 18, 57), (x - 2, 18, 56)], "plastic", 40 + x)

DODICI = [(0, 11), (6, 9), (9, 6), (11, 0), (9, -6), (6, -9), (0, -11), (-6, -9), (-9, -6), (-11, 0), (-9, 6), (-6, 9)]       # il dodecagono che sta sulla griglia


def ruota(M, posto, g):
    """posto(a, h, w) = angolo della ruota: a, h nel piano della ruota (a = verso destra per chi guarda la faccia), w da -3 a +3 (fuori)"""
    c = Vector(posto(0, 0, 0)); fuori = Vector(posto(0, 0, 1)) - c; face = lambda a, h: (32 + a * 32 / 11.15, 32 - h * 32 / 11.15)
    for k in range(12):
        p, q = DODICI[k], DODICI[(k + 1) % 12]; v0, v1 = (0, 24) if k % 2 == 0 else (24, 0)
        M.quad(posto(*p, -3), posto(*q, -3), posto(*q, 3), posto(*p, 3), "wheel", [(64.5, v0), (64.5, v1), (87.5, v1), (87.5, v0)],
               Vector(posto((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 0)) - c, g)
    giro = lambda i: (posto(*DODICI[i % 12], 3), face(*DODICI[i % 12]))
    facce = [(i, i + 1, i + 2) for i in range(0, 12, 2)] + [(0, 2, 4), (4, 6, 8), (8, 10, 0), (0, 4, 8)]                      # 10 triangoli larghi, niente spicchi sottili
    for t in facce: q = [giro(i) for i in t]; M.tri([a for a, _ in q], "wheel", [b for _, b in q], fuori, g + 1)


SPARE = (-65, -1, 32); sc_ = lambda a, h, w: (SPARE[0] - w, SPARE[1] - a, SPARE[2] + h); ruota(B, sc_, 50)        # si guarda da dietro: la destra di chi guarda e' -y
dietro = [sc_(*DODICI[k], -3) for k in (1, 4, 7, 10)]                                       # il dietro della scorta: di fianco non deve sembrare vuota
for k in (1, 2): B.tri((dietro[0], dietro[k], dietro[k + 1]), "well", None, (1, 0, 0), 52)
body = B.make()

for nm, x, s in (("wheel_FL", HX, 1), ("wheel_FR", HX, -1), ("wheel_RL", -HX, 1), ("wheel_RR", -HX, -1)):
    W = Mesh(nm); ruota(W, lambda a, h, w, s=s: (-s * a, s * w, h), 0); W.make((x, s * HY, HZ))


# ================================================================== VETRI
def y_fianco(x, z):
    """mezza larghezza vera del fianco in (x, z)"""
    best = None
    for a, b, c in FIANCO:
        d = (b[0] - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (b[2] - a[2])
        if abs(d) < 1e-9: continue
        u = ((x - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (z - a[2])) / d; v = ((b[0] - a[0]) * (z - a[2]) - (x - a[0]) * (b[2] - a[2])) / d
        o = max(-u, -v, u + v - 1)
        if best is None or o < best[0]: best = (o, a[1] + u * (b[1] - a[1]) + v * (c[1] - a[1]))
    return best[1]


# parabrezza e lunotto SONO la carrozzeria in quel punto (cornice nera dipinta): niente doppio strato
M = Mesh("parabrezza"); M.quad(R(H0), H0, T0, R(T0), "vetri", V_ANT, (1, 0, 1)); M.both((H0, CW, PT, T0), "vetri", V_ANT, (1, 0, 1)); M.make()
M = Mesh("lunotto"); [M.quad(R(a), a, b, R(b), "vetri", V_POST, (-1, 0, 0)) for a, b in ((K3, K1), (K1, K0))]; M.make()
for l, s in (("s", 1), ("d", -1)):                                                        # i laterali: una lastra 1 u dentro il buco
    for nome, uv, q in (("finestrino_ant_", V_PA, [(-9, 38), (17, 37), (17, 40), (5, 51), (-9, 51)]), ("finestrino_post_", V_PP, [(-35, 38), (-12, 38), (-12, 51), (-29, 51), (-35, 44)]),
                        ("vetrino_", V_Q, [(-52, 40), (-44, 40), (-39, 48), (-39, 51), (-47, 51)])):
        M = Mesh(nome + l); p = [(x, s * (y_fianco(x, z) - 1), z) for x, z in q]
        for i in range(1, len(p) - 1): M.tri((p[0], p[i], p[i + 1]), "vetri", uv, (0, s, 0))
        M.make()

# ================================================================== INTERNI: quel che si vede dai vetri
I = Mesh("interni"); Y = 20
I.quad((25, -Y, 15), (25, Y, 15), (-56, Y, 15), (-56, -Y, 15), "scuro", None, (0, 0, 1), 0)
for q, m, o in ((((25, Y, 15), (25, 21, 36), (-52, 21, 36), (-56, Y, 15)), "scuro", (0, -1, 0)), ):
    I.both(q, m, None, o, 1)
I.quad((25, -Y, 15), (25, Y, 15), (25, Y, 36), (25, -Y, 36), "scuro", None, (-1, 0, 0), 2); I.quad((-56, -17, 15), (-56, 17, 15), (-56, 17, 35), (-56, -17, 35), "scuro", None, (1, 0, 0), 3)
I.quad((5, -15, 51), (5, 15, 51), (-46, 15, 51), (-46, -15, 51), "cielo", None, (0, 0, -1), 4)
I.box([(15, -20, 28), (15, 20, 28), (15, 20, 37), (15, -20, 37)], [(25, -20, 28), (25, 20, 28), (25, 20, 36), (25, -20, 36)], "scuro", 5, ("b", "l0", "l1", "l3"))
righe = lambda x0, z0, x1, z1, x2, z2, x3, z3, y, w, w2: ([(x0, y - w, z0), (x0, y + w, z0), (x1, y + w2, z1), (x1, y - w2, z1)], [(x3, y - w, z3), (x3, y + w, z3), (x2, y + w2, z2), (x2, y - w2, z2)])
for i, y in enumerate((9, -9)):
    I.box(*righe(5, 18, 5, 23, -9, 22, -9, 18, y, 7, 7), "sedile", 10 + 3 * i, ("b", "l0")); I.box(*righe(-7, 22, -12, 39, -15, 39, -11, 21, y, 7, 5.5), "sedile", 11 + 3 * i, ("l0",))
    I.box(*righe(-12, 40.5, -13, 46, -16, 46, -15.5, 40.5, y, 4, 3.4), "sedile_hi", 12 + 3 * i, ("l0",))
I.box(*righe(-20, 18, -20, 24, -34, 23, -34, 18, 0, 17, 17), "sedile", 20, ("b", "l0")); I.box(*righe(-32, 23, -37, 39, -40, 39, -36, 22, 0, 17, 16), "sedile", 21, ("l0",))
esa = [(12 + a * .35, 9 + 5.4 * math.cos(t), 36.5 + a) for t in [math.pi / 3 * k for k in range(6)] for a in (5.4 * math.sin(t),)]         # volante (a sinistra)
for t in ((0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5)): I.tri([esa[k] for k in t], "plastic", None, (-1, 0, .3), 30)
I.make()

# ================================================================== LEASH da surf: legato alla gomma di scorta, spirale e cavigliera (origine = il nodo)
L = Mesh("leash"); NODO = (-69, 3, 28)
spira = [(0, 0, 0)] + [(-1.2 - 1.6 * (k // 2 % 2), 2 * (-1) ** k, -.6 - 1.5 * k) for k in range(8)] + [(-2, 0, -12.4)]        # il cordone a molla: da dietro e di fianco fa zig zag
for a, b in zip(spira, spira[1:]):
    q = (a, b, (b[0], b[1], b[2] - 1.2), (a[0], a[1], a[2] - 1.2)); d = Vector(b) - Vector(a); o = Vector((-abs(d.y), d.x * (1 if d.y > 0 else -1), 0))
    for k in (1, -1): L.quad(*[(p[0] - .25 * k, p[1], p[2]) for p in q], "leash", None, o * k, 2 + k)          # due facce a 1,5 cm, mai sullo stesso piano
z = spira[-1][2] - .8
an = [(-2 + 2.2 * math.cos(math.pi / 2 * k + .78), 2.2 * math.sin(math.pi / 2 * k + .78)) for k in range(4)]
L.box([(*p, z) for p in an], [(*p, z - 2.6) for p in an], "cavigliera", 5); L.make(NODO)

# ================================================================== CONTI E CONTROLLI
ntri = {n: len(m.t) for n, m in MESH.items()}
for n, m in MESH.items(): print("PEZZO %-20s triangoli %3d  angoli %3d" % (n, ntri[n], m.ncorn))
ruote = sum(v for n, v in ntri.items() if n.startswith("wheel_")); tot = sum(v for n, v in ntri.items() if n != "leash")
vetri_n = tot - ruote - ntri["body"] - ntri["interni"]
print("TERIOS carrozzeria=%d ruote=%d vetri=%d interni=%d totale=%d leash=%d" % (ntri["body"], ruote, vetri_n, ntri["interni"], tot, ntri["leash"]))
fuori = [(o.name, tuple(v.co)) for o in COL.objects if o.name == "body" or o.name.startswith("wheel_") for v in o.data.vertices
         for w in (o.matrix_basis @ v.co,) if any(abs(c * 32 - round(c * 32)) > 1e-4 for c in w)]
print("GRIGLIA 1/32 m: angoli di carrozzeria e ruote fuori griglia = %d" % len(fuori))
assert not fuori, fuori[:5]
assert ntri["body"] <= 560 and tot <= 1000 and ntri["interni"] <= 120, "troppi triangoli"
assert max(m.ncorn for m in MESH.values()) <= 300, "troppi angoli"
P = [o.matrix_basis @ v.co for o in COL.objects if o.name in ("body",) or o.name.startswith("wheel_") for v in o.data.vertices]
print("MISURE lunghezza %.3f larghezza %.3f altezza %.3f m" % tuple(max(p[i] for p in P) - min(p[i] for p in P) for i in range(3)))
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, "terios.glb"), export_format='GLB', export_image_format='AUTO', export_yup=True, export_animations=False)
print("MARK_DONE terios")
