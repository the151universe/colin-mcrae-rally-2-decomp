#!/usr/bin/env python3
"""tutti.py — /CMR2/GHOSTCAR.BFL: what the race needs to show all the records of a track as ghosts.

Of every real car its lightest model (the F3 file: one piece, wheels included, some 110 triangles) with a picture of its own, half as wide and half as high, already grey: every table of colours of the car becomes
levels of ONE table, the same for all. So eight pictures and the table fit where two did: the two half pages of picture memory that every track leaves empty, (896,256) and (960,256).
And laps a computer drove, if there are any (laps/fantasma-*.csv; none here), packed as those of the card (src/giri.h). Little endian:

    head     "TUTT", bytes of the code, bytes of the whole file, how many laps, where they are; then 20 times where a real car is (0 = none)
    code     src/tutti.c, for 0x807FC080
    a car    bytes of the model, the model with one table entry, the picture (32 x 62 of picture memory, 4 bits a dot)
    laps     Lap after Lap (src/giri.h), `laps` = the track

    python3 tools/tutti.py <disc .bin> <out>      the file without its code, and a sheet of the pictures beside it"""
import glob, os, struct, subprocess, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import bfl, nostre
LAPS = os.path.join(ROOT, "laps", "fantasma-*.csv")
W, H, CARS, HEAD = 128, 62, 20, 20 + 4 * 20
MODEL = 0x1300                                # MODEL in src/tutti.c
MIDDLE = 23                                   # of 31: how light the middle grey of every car becomes, its windows staying dark. Half see-through on the road the dark ones could hardly be seen (the Terios; then all of them with 17, 30/12)


def grey(c):                                  # as the game's own ghost (SLUS/80030DD4)
    r, g, b = (c & 31) * 8, (c >> 5 & 31) * 8, (c >> 10 & 31) * 8
    return (r * 31 + g * 52 + b * 17) / 100 / 8


def car(file):
    """an F3 file -> (its model, its picture as 16 levels)"""
    b = bfl.blocks(file); m, t = b[1], b[5]; h = bfl.model(m)
    X, Y, w, r = struct.unpack_from("<4H", t, 12); pic = np.frombuffer(t[20:20 + 2 * w * r], "<u2").reshape(r, w)
    dots = np.stack([pic >> 4 * i & 15 for i in range(4)], 2).reshape(r, 4 * w)
    tables = [np.array([-1 if not c & 0x7FFF and not c else grey(int(c)) for c in pic[(q >> 6) - Y, (q & 63) * 16 - X:][:16]]) for _, q in h["tex"]]
    big, seen = np.full((128, 256), -1.0), np.zeros((128, 256), bool); blob, tris = m[h["blobA"]:], []
    for i in range(h["nMesh"]):
        o = h["mesho"] + 0x4C * i; at, _, _, n = struct.unpack_from("<2i2H", m, o + 0x1C); n, = struct.unpack_from("<H", m, o + 0x1A)
        tris += [at + 12 * k for k in range(n)]
    if sorted(tris) != list(range(0, len(blob) - len(blob) % 12, 12)):
        raise SystemExit("the triangles of the meshes are not all there are: %d, %d bytes" % (len(tris), len(blob)))
    yy, xx = np.mgrid[0:128, 0:256]
    for wide in (2.5, .6):                    # first with room around, then exactly: two pictures side by side with different tables
        for o in tris:
            uv = np.array(struct.unpack_from("<6B", blob, o), float).reshape(3, 2); q = tables[struct.unpack_from("<H", blob, o + 6)[0]]
            e = np.roll(uv, -1, 0) - uv; turn = np.sign(e[0, 0] * e[1, 1] - e[0, 1] * e[1, 0]) or 1; l = np.hypot(*e.T).clip(1e-6)
            side = np.min([((e[k, 0] * (yy - uv[k, 1]) - e[k, 1] * (xx - uv[k, 0])) * turn / l[k]) for k in range(3)], 0)
            box = (xx >= uv[:, 0].min() - wide) & (xx <= uv[:, 0].max() + wide) & (yy >= uv[:, 1].min() - wide) & (yy <= uv[:, 1].max() + wide)
            on = (side >= -wide) & box & (yy < r); big[on] = q[dots[yy[on], xx[on]]]; seen |= on & (wide < 1)
    top = max(max(struct.unpack_from("<6B", blob, o)[1::2]) for o in tris)
    k = min(.5, H / (top + 1))                # half as high, or a little less: some go down to the last rows
    full = big[seen & (big >= 0)]; mid = np.median(full); lift = MIDDLE - mid; big = np.where(big < 0, -1, np.where(big < mid, big * MIDDLE / mid, MIDDLE + (big - mid) * (31 - MIDDLE) / max(31 - mid, 1)).clip(1, 31))
    down = ((np.arange(4 * H).reshape(H, 4) + .5) / 4 / k).astype(int).clip(0, 127); four = np.stack([big[down[:, i // 2], i % 2::2] for i in range(8)], 2); holes = (four < 0).sum(2)      # eight looks a dot
    level = np.where(holes > 4, 0, (np.where(four < 0, 0, four).sum(2) / (8 - holes).clip(1) / 2).round().clip(1, 15)).astype(np.uint8)
    blob = bytearray(blob)
    for o in tris:
        for i in range(0, 6, 2): blob[o + i] //= 2; blob[o + i + 1] = int(blob[o + i + 1] * k)
        struct.pack_into("<H", blob, o + 6, 0); blob[o + 11] &= 0x7F      # one table; and no reflections (tools/auto.py `shiny`)
    model = struct.pack("<H", 1) + m[2:0x18] + bytes(4) + m[h["nodeo"]:h["blobA"]] + bytes(blob)
    if len(model) > MODEL: raise SystemExit("a ghost's model of %d bytes: src/tutti.c keeps %d" % (len(model), MODEL))
    return model, level, lift


def picture(level):
    return sum(level[:, i::4].astype(np.uint16) << 4 * i for i in range(4)).astype("<u2").tobytes()


PACK = """#include <stdio.h>
#include <stdlib.h>
#include <math.h>
typedef signed char s8; typedef unsigned char u8; typedef short s16; typedef unsigned short u16; typedef int s32; typedef unsigned int u32;
static s16 D_80013140[4096];
#include "%s/src/giri.h"
int main(int c, char **v) { static Step s[20000]; static s32 work[90000]; static u8 out[65536]; Lap *l = (Lap *)out; s32 n = fread(s, sizeof(Step), 20000, stdin), r; Packing p = { 0, 0, EVERY };
    while (!(r = giro_pack(&p, s, n, l, 60000, work))) ; if (r < 0) return 1;
    l->time = atoi(v[1]); l->car = atoi(v[2]); l->laps = atoi(v[3]); l->name = 0x7FFF; l->automatic = 0; l->day = 0; l->sum = giro_sum(l); fwrite(out, 1, r, stdout); return 0; }"""


def claudio(real):
    """-> his laps, packed, sorted by track and time. real: a car's number in the game -> its real car"""
    files = sorted(glob.glob(LAPS)); out = []
    if not files: return b"", []
    with tempfile.TemporaryDirectory() as d:
        open(d + "/p.c", "w").write(PACK % ROOT); subprocess.check_call(["gcc", "-O2", "-w", "-o", d + "/p", d + "/p.c", "-lm"])
        for f in files:
            lines = open(f).read().splitlines(); said = [x.strip() for x in lines[0].split("|")]; track = int(said[1].split()[1]) - 1; n = int(said[2].split()[1]); time = round(float(said[3].split()[1]) * 100)
            r = np.array([[float(x) for x in l.split(",")] for l in lines if l[0] in "-0123456789"]); q = np.zeros(len(r), np.dtype([("at", "<i4", 3), ("turn", "<i2", 3), ("_", "<i2")]))
            q["at"] = np.round(r[:, :3] * 65536); q["turn"] = np.round(np.unwrap(np.radians(r[:, 3:6]), axis=0) / (2 * np.pi) * 4096)
            out.append((track, time, real(n), subprocess.run([d + "/p", str(time), str(real(n)), str(track)], input=q.tobytes(), capture_output=True, check=True).stdout, os.path.basename(f)))
    out.sort()
    return b"".join(x[3] for x in out), [(x[4], x[0], x[1], x[2], len(x[3])) for x in out]


def build(read, base, tags, code=b"", say=print):
    """read(path) -> a file of the disc; base: the base model of the game's 21 cars; tags: their three letters -> the whole file, the pictures"""
    files = {}
    for c in range(20, -1, -1): files[base[c]] = lambda c=c: read("/CMR2/CARS/%s%sF3.BFL" % ("CARS%d/" % (c // 5 + 1) if c < 20 else "", tags[c].upper()))
    for i, c in enumerate(nostre.CARS): files[13 + i] = lambda c=c: open(os.path.join(ROOT, "build/auto/%s_F3.BFL" % c["key"]), "rb").read()
    out = bytearray(HEAD) + code + bytes(-len(code) % 4); at, sheet = [0] * CARS, {}
    for k in sorted(files):
        model, level, lift = car(files[k]()); at[k] = len(out); out += struct.pack("<I", len(model)) + model + picture(level); sheet[k] = level
        say("ghost car %2d: model %d bytes, made %.0f of 31 lighter" % (k, len(model), lift))
    laps, said = claudio(lambda n: base[n] if n < 21 else n - 8)
    where = len(out); out += laps
    for x in said: say("CLAUDIO %s: track %d, %d hundredths, real car %d, %d bytes" % x)
    struct.pack_into("<4s4I20I", out, 0, b"TUTT", len(code), len(out), len(said), where, *at)
    return bytes(out), sheet


def of_disc(d):
    """the two tables of the game's cars, from the program"""
    f = d.read("/SLUS_012.22"); at = lambda a: a - 0x80010000 + 0x800; u = lambda a: struct.unpack_from("<I", f, at(a))[0]
    return [u(0x80049160 + 4 * i) for i in range(21)], [f[at(u(0x800491CC + 4 * i)):][:3].decode() for i in range(21)]


if __name__ == "__main__":
    path, out = sys.argv[1:3]; sys.argv = sys.argv[:1]
    import disco
    from PIL import Image
    d = disco.Disco(open(path, "rb")); whole, sheet = build(d.read, *of_disc(d)); open(out, "wb").write(whole); print(len(whole), "bytes")
    im = np.zeros((4 * H, 4 * W), np.uint8)
    for k, l in sheet.items(): im[k // 4 * H:k // 4 * H + H, k % 4 * W:k % 4 * W + W] = l * 17
    Image.fromarray(im).resize((8 * W, 8 * H), 0).save(out + ".png")
