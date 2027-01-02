#!/usr/bin/env python3
"""disco.py — this Colin McRae as a DISC: the owner's own disc with some files replaced by ours.

    python3 tools/disco.py [--prova]      -> build/disco/<name>.cue (+ its two tracks)
    python3 tools/disco.py --piste=1,2     -> the same with these arcade tracks redrawn (tools/pista.py, build/pista/<track>; 2-0 = its control), as "<name> (piste 1 2)"
    python3 tools/disco.py --mb8           -> the game on 8 MB of main memory (src/resident.c memory()), as "<name> (mb8)"; --console: as console.json says; on a core without the option it plays as ever. Goes with --piste
    python3 tools/disco.py --mb8 --record  -> the records by car, track and driver too (src/primati.c), as "<name> (mb8) (record)"; only with --mb8
    python3 tools/disco.py --mb8 --sessanta -> the race at 60 pictures a second (src/sessanta.c), its steps still 30, as "<name> (mb8) (sessanta)"; the emulated processor must run at 400 (SwanStation) or 200 (ReARMed). Goes with --record
    python3 tools/disco.py --mescola=8     -> a wheel takes the grip of a new ground over 8 metres, not in one step (src/mescola.c), as "<name> (mescola 8)". Goes with the others; off by default

Our cars are files the disc did not have (OURS), next to the game's own: none is replaced. --prova also puts the Panda in the
Ford Focus's place, the car the hands-free test picks. A file that takes the place of another must fit its sectors (the disc's
layout never moves); its length is corrected in the disc's directory. New ones go where the maker's film was (FILM). Every sector written gets
its checksums made again; the same maths must first reproduce the ORIGINAL sector, or nothing is written.
The disc holds the original game: never share it.
"""
import json, os, re, shutil, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import auto, bfl, tutti, caratteri, compila, contagiri, nostre, pagina, sfondo
from piste import LOOKS, TRACKS
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CUE = os.environ.get("CMR2_CUE", "")             # your disc: build.py says it


def track_files():
    """-> (the text of the .cue, its track files, in order)"""
    if not CUE:
        raise SystemExit("say which disc in the variable CMR2_CUE, or use build.py")
    text = open(CUE, encoding="utf-8", errors="replace").read()
    names = re.findall(r'^\s*FILE\s+"(.+)"\s+\w+', text, re.M)
    if not names:
        raise SystemExit("%s names no track file" % CUE)
    return text, [os.path.join(os.path.dirname(os.path.abspath(CUE)), x) for x in names]


CUE_TEXT, TRACKS_OF = track_files()
NAME = "Colin McRae Rally 2.0 - our version"
OUT = os.path.join(ROOT, "build/disco")
RAW, HEAD, DATA = 2352, 24, 2048
FILES = ("C1", "D1", "D3", "E3", "F3")       # a car's five files: alone, two players, arcade, rivals, far away
OURS = {c["disc"] % f: "build/auto/%s_%s.BFL" % (c["key"], f) for c in nostre.CARS for f in FILES}      # our cars: new files (tools/nostre.py)
PROVA = {"/CMR2/CARS/CARS1/FOCC1.BFL": "build/auto/PANDA_C1.BFL"}     # the Focus's lighter files have less room: only C1
TEXT_BLOBS = "/CMR2/FRONTEND.OVR"                                                  # the menus' words, inside the program
OVR_LOAD, MENU_LINES = 0x8005AD9C, 407     # where the game loads a program file; lines of menu text a language (FRONTEND/800666E4)

MENU_END = 0x80188008            # the first address after the menu program's file
MENU_FREE = 0x80176CB8           # what its start routine (8008CF40) gives back: free from there on, once the pictures are in
MENU_BUILD = 0x8008CB50          # in FRONTEND/8008C998: the call to 800897E0
ALWAYS, NAMES_AT = 0x801FD700, 0x801FF400     # src/always.c, as low as it needs: every byte of it is taken from the race's working memory; the drivers' names; then the table of records (0x801FF500)
DRAWN, DRAWN_END, DRAWING = 0x800BAF3C, 0x801591DC, 22064     # the drawings and the badges of the cars, as they were: now the packed cars (tools/pagina.py); the size of a drawing
FRONTS, REARS, BADGES = 0x80159260, 0x8015922C, 0x80159294     # the game's tables of their addresses: replaced below by three empty pictures
FIGURES, FIGURES_END = 0x8008C88C, 0x8008CE50      # in GAME/8008C50C: the figures of the 13 base models, one by one, and the levelling of the rivals
LISTING, LISTING_END = 0x80033620, 0x80033C78      # in SLUS: the three routines that wrote the list of the disc's files: index() marks it as done, nobody calls them (src/mescola.c)
# the end of LISTING, piece by piece: src/mescola.c (1,408 bytes), then the two gates. records() checks that they do not touch
GATE60 = LISTING_END - 0x88      # src/cancello60.c (--sessanta), 132 bytes
GATE_PRIM = GATE60 - 0x50        # src/cancello_primati.c (--record)
HIGH_END = 0x801B7000            # what is after the menus' file only with 8 MB ends here; src/sessanta.c's stack is above (zones())
GRIP = 0x800CA400                # in GAME: the grip of a car's wheels from the ground under them
AERIALS, AERIALS_END = 0x80073130, 0x80074060      # in GAME: the five routines of the cars' aerials, one after the other (src/leash.c)
ARCADE = 0x800E57B4              # from here on the race program is the arcade's: a rally wipes it and puts its data there (GAME/8006EBA0, read in memory 28/12)
FILM, FILM_END = 1812, 4580      # /CMR2/CODIES.STR, the maker's film: only the power-on played it, and it does not any more (records)
SKY_WORDS = {1: 0x8005ADA4, 2: 0x8005ADB8, 3: 0x8005ADC8, 4: 0x8005ADB4, 5: 0x8005ADD0, 6: 0x8005ADC0, 7: 0x8005ADAC, 8: 0x8005ADA0}     # in GAME: the name of each arcade track's sky file
CONSOLE = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "console.json")))      # the emulated console's knobs, one place for all
ALL_AT, ALL_END = 0x807FC080, 0x807FD000         # src/tutti.c, brought by /CMR2/GHOSTCAR.BFL: after the tables of src/sessanta.c, before NEW_FILE (src/scaffale.h)
MOTO_ENTRY = 0                                   # src/moto.c moto_after(), once it is compiled
MOTO_AT, MOTO_SIZE = 0x807E0000, 0xA80           # src/moto.c, a piece of the bike's car files, then what it remembers of each bike: between the tables of src/sessanta.c and src/tutti.c
SHELF = 0x80520000               # --mb8 --record: working memory ends here, above are the files read ahead (src/scaffale.h)
CARD = ALWAYS - 0xA00            # what is read from the card: working memory ends here (src/resident.c)
SPARE = 193068                   # first of the 150 empty sectors at the end of the data track
LONGEST = 74 * 60 * 75           # sectors of a disc of 74 minutes

F = [(i << 1) ^ (0x11D if i & 0x80 else 0) for i in range(256)]
B = [0] * 256
for _i in range(256):
    B[_i ^ F[_i]] = _i
EDC = []
for _i in range(256):
    _e = _i
    for _ in range(8):
        _e = (_e >> 1) ^ (0xD8018001 if _e & 1 else 0)
    EDC.append(_e)


def edc(data):
    e = 0
    for b in data:
        e = (e >> 8) ^ EDC[(e ^ b) & 0xFF]
    return e


def ecc_block(src, major_count, minor_count, major_mult, minor_inc):
    size = major_count * minor_count
    out = bytearray(major_count * 2)
    for major in range(major_count):
        index = (major >> 1) * major_mult + (major & 1)
        a = b = 0
        for _ in range(minor_count):
            t = src[index]
            index += minor_inc
            if index >= size:
                index -= size
            a ^= t
            b ^= t
            a = F[a]
        a = B[F[a] ^ b]
        out[major] = a
        out[major + major_count] = a ^ b
    return out


def seal(sector):
    s = bytearray(sector)
    struct.pack_into("<I", s, 0x818, edc(s[16:0x818]))
    z = bytearray(s[12:])
    z[0:4] = b"\0\0\0\0"
    z[0x810:0x810 + 172] = ecc_block(z, 86, 24, 2, 86)
    z[0x8BC:0x8BC + 104] = ecc_block(z, 52, 43, 86, 88)
    s[0x81C:0x930] = z[0x810:0x924]
    return bytes(s)


class Disco:
    def __init__(self, f):
        self.f, self.written, self.free = f, 0, [[FILM, FILM_END]]

    def data(self, lba):
        self.f.seek(lba * RAW + HEAD)
        return self.f.read(DATA)

    def put(self, lba, new):
        self.f.seek(lba * RAW)
        old = self.f.read(RAW)
        if old[15] != 2 or not old[18] & 0x08 or old[18] & 0x20:
            raise SystemExit("sector %d is not a plain data sector" % lba)
        if seal(old) != old:
            raise SystemExit("checksum maths wrong on the ORIGINAL sector %d: nothing more written" % lba)
        if new != old[HEAD:HEAD + DATA]:
            self.f.seek(lba * RAW)
            self.f.write(seal(old[:HEAD] + new + old[HEAD + DATA:]))
            self.written += 1

    def find(self, path):
        """-> (sector of the file, its length, sector and offset of its directory record)"""
        pvd = self.data(16)
        lba, size = struct.unpack_from("<I", pvd, 158)[0], struct.unpack_from("<I", pvd, 166)[0]
        parts = [p for p in path.upper().split("/") if p]
        for depth, want in enumerate(parts):
            last = depth == len(parts) - 1
            hit = None
            for i in range((size + DATA - 1) // DATA):
                d, o = self.data(lba + i), 0
                while o < DATA and d[o]:
                    name = d[o + 33:o + 33 + d[o + 32]].decode("latin1").split(";")[0]
                    if name == want:
                        hit = (struct.unpack_from("<I", d, o + 2)[0], struct.unpack_from("<I", d, o + 10)[0], lba + i, o)
                    o += d[o]
            if not hit:
                raise SystemExit("no %s on the disc" % path)
            lba, size = hit[0], hit[1]
        return hit

    def replace(self, path, new, more=0):
        """more = free sectors right after the file (move() makes them)"""
        lba, size, dlba, do = self.find(path)
        room = (size + DATA - 1) // DATA + more
        if len(new) > room * DATA:
            raise SystemExit("%s: ours is %d bytes, the disc has room for %d" % (path, len(new), room * DATA))
        for i in range(room):
            self.put(lba + i, new[i * DATA:(i + 1) * DATA].ljust(DATA, b"\0"))
        if len(new) != size:
            d = bytearray(self.data(dlba))
            d[do + 10:do + 18] = struct.pack("<I", len(new)) + struct.pack(">I", len(new))
            self.put(dlba, bytes(d))

    def move(self, path, to):
        """The file goes to the empty sectors at the end of the track (from `to`); its old place stays free after the
        file that comes before it, which may then grow (replace with room=)."""
        lba, size, dlba, do = self.find(path)
        n = (size + DATA - 1) // DATA
        for i in range(n):
            self.f.seek((to + i) * RAW)
            old = self.f.read(RAW)
            if len(old) != RAW or old[15] != 2 or any(old[16:]):
                raise SystemExit("sector %d is not an empty one" % (to + i))
            self.f.seek((lba + i) * RAW)
            now = self.f.read(RAW)
            self.f.seek((to + i) * RAW)
            self.f.write(seal(old[:16] + now[16:HEAD] + now[HEAD:]))
            self.written += 1
        d = bytearray(self.data(dlba))
        d[do + 2:do + 10] = struct.pack("<I", to) + struct.pack(">I", to)
        self.put(dlba, bytes(d))
        return n

    def begin(self, path, lba):
        """the file starts at another sector (its content is written after, by replace)"""
        dlba, do = self.find(path)[2:]
        b = bytearray(self.data(dlba))
        b[do + 2:do + 10] = struct.pack("<I", lba) + struct.pack(">I", lba)
        self.put(dlba, bytes(b))

    def lay(self, path, new, lba):
        """The file, longer than its old place, goes to sectors of a film nobody plays any more (FILM): whatever they were, they
        become plain data ones. A name the disc does not have is added to its folder, in its place by alphabet, on the model of one as long."""
        n = (len(new) + DATA - 1) // DATA
        for i in range(n):
            self.f.seek((lba + i) * RAW)
            old = self.f.read(RAW)
            sub = bytes([0, 0, 0x89 if i == n - 1 else 8, 0])
            self.f.seek((lba + i) * RAW)
            self.f.write(seal(old[:16] + sub + sub + new[i * DATA:(i + 1) * DATA].ljust(DATA, b"\0") + bytes(RAW - HEAD - DATA)))
            self.written += 1
        folder, name = path.rsplit("/", 1)
        place = struct.pack("<I", lba) + struct.pack(">I", lba) + struct.pack("<I", len(new)) + struct.pack(">I", len(new))
        dlba, size = self.find(folder)[:2]
        want = name.encode() + b";1"
        for s in range((size + DATA - 1) // DATA):
            d, o, like, at, end = bytearray(self.data(dlba + s)), 0, None, None, 0
            while o < DATA and d[o]:
                got = bytes(d[o + 33:o + 33 + d[o + 32]])
                if got == want:
                    d[o + 2:o + 18] = place
                    return self.put(dlba + s, bytes(d))
                if d[o + 32] == len(want):
                    like = o
                if at is None and got > want and d[o + 32] > 1:
                    at = o
                o += d[o]
            end = o
        if like is None or size > DATA or end + d[like] > DATA:
            raise SystemExit("no room in the folder for %s" % path)
        rec = bytearray(d[like:like + d[like]])
        rec[2:18], rec[33:33 + len(want)] = place, want
        at = end if at is None else at
        self.put(dlba, bytes(d[:at] + rec + d[at:end]).ljust(DATA, b"\0"))

    def place(self, path, new):
        """lay(), in the smallest hole of the free sectors that holds it"""
        n = (len(new) + DATA - 1) // DATA
        hole = min((h for h in self.free if h[1] - h[0] >= n), key=lambda h: h[1] - h[0], default=None)
        if not hole:
            hole = self.longer(n)
        self.lay(path, new, hole[0])
        hole[0] += n

    def longer(self, n):
        """n empty sectors more at the end of the data track: the maker's disc stops at 46 minutes of 74. What follows it (track 2) is three minutes of silence nobody plays
        (the music is /CMR2/MUSIC.XA), and has its own file: the .cue stays as it is."""
        at = self.f.seek(0, 2) // RAW
        if at + n + 150 + 14400 > LONGEST:
            raise SystemExit("the disc would be longer than 74 minutes: %d sectors" % (at + n))
        bcd = lambda v: v // 10 * 16 + v % 10
        for lba in range(at, at + n):
            m = lba + 150
            head = b"\0" + b"\xff" * 10 + b"\0" + bytes((bcd(m // 4500), bcd(m // 75 % 60), bcd(m % 75), 2)) + bytes([0, 0, 8, 0] * 2)
            self.f.write(seal(head + bytes(RAW - len(head))))
        pvd = bytearray(self.data(16))             # how long the volume says it is
        old = struct.unpack_from("<I", pvd, 80)[0]
        pvd[80:88] = struct.pack("<I", old + n) + struct.pack(">I", old + n)
        self.put(16, bytes(pvd))
        self.free.append([at, at + n])
        self.grown = getattr(self, "grown", 0) + n
        return self.free[-1]

    def read(self, path):
        lba, size = self.find(path)[:2]
        return b"".join(self.data(lba + i) for i in range((size + DATA - 1) // DATA))[:size]


def stopwatch(d, haze=True):
    """What src/vista.c needs of the game's program. How long a picture took: the game times itself (SLUS/80025404) but after the wait, and nobody reads it: now at the
    last triangle, before. And the lone trees in the haze: they have one grey each, which the game forgets there (it never had one so near): they shone white
    (haze=False: only the clock, for src/sessanta.c)"""
    f, base = bytearray(d.read("/SLUS_012.22")), 0x80010000 - 0x800
    next_, = struct.unpack_from("<I", f, 0x80024C8C - base)                       # who is called once a picture (records(): src/resident.c picture(), not always in one place)
    if next_ == 0x0C000000 | 0x25414 >> 2:       # done already
        return
    if next_ >> 26 != 3:
        raise SystemExit("SLUS 80024C8C is not a call (stopwatch)")
    for a, was, now in ((0x80025404, (0x27BDFFE8, 0x3C04F200), (0x3C028005, 0x8C420824, 0x03E00008, 0,          # whoever asks: the number as it is
                         0x3C021F80, 0x94421110, 0x3C038005, 0x94640820, 0, 0x00441023, 0x3042FFFF, next_ ^ 0x04000000, 0xAC620824)),
                        (0x80024C8C, (next_,), (0x0C000000 | 0x25414 >> 2,)),                 # lines since the last change of picture; then what was called here
                        (0x80016BF8, (0x8D110000, 0, 0x00119200, 0x00129202), (0x8D110000, 0x14E00002, 0x00E09021, 0x022E9024))):    # the piece's grey if it has one, or the triangle's, as nearer than the haze (80016D3C)
        if a == 0x80016BF8 and not haze:
            continue
        if f[a - base:a - base + 4 * len(was)] != struct.pack("<%dI" % len(was), *was):
            raise SystemExit("SLUS %08X is not what we expect (stopwatch)" % a)
        f[a - base:a - base + 4 * len(now)] = struct.pack("<%dI" % len(now), *now)
    d.replace("/SLUS_012.22", bytes(f))


def fresh(stage, look):
    """A track's file carries the code of what moves and of how far one sees (src/alive.c, src/vista.c), as it was the day the track was drawn: here today's goes in its place. Discs were once made with tracks drawn
    on 29/12, the long view for two was written on 31/12, and no whole disc ever had it"""
    import bfl, pista
    b = bfl.blocks(stage); view = LOOKS.get(look, {}).get("vista")
    flags = ["-D%s=%d" % (k.upper(), v) for k, v in view.items()] if view else []
    new = pista.anywhere("vista.c" if view else "alive.c", flags)
    k = [i for i, x in enumerate(b) if x.find(struct.pack("<I", pista.MAGIC)) >= 0]
    if len(k) != 1:
        raise SystemExit("%s: its code is not where it should be" % look)
    x = bytearray(b[k[0]]); at = x.find(struct.pack("<I", pista.MAGIC)); crowds, code = struct.unpack_from("<H", x, at + 4)[0], struct.unpack_from("<I", x, at + 20)[0]
    firsts = [at + 24 + 16 * i + 12 for i in range(crowds)]
    end = min([struct.unpack_from("<I", x, p)[0] for p in firsts], default=len(x) - at)
    if struct.unpack_from("<I", x, at + code)[0] >> 16 != 0x27BD or not 400 < end - code < 4096:
        raise SystemExit("%s: that is not its code" % look)
    for p in firsts:                              # the crowds' pictures come after the code
        struct.pack_into("<I", x, p, struct.unpack_from("<I", x, p)[0] + len(new) - (end - code))
    x[at + code:at + end] = new; b[k[0]] = bytes(x); b[4] = for_two(b[4], float(os.environ.get("TWO_PART") or TWO_PART.get(look, TWO_ELSE)))
    return b"".join(struct.pack("<I", len(y)) + y for y in b)


# of the triangles of a track that two players never saw, how much they see now: as much as 60 pictures a second hold. TWO_PART=<n> in the environment tries one for all
TWO_PART = {"1": .5, "2-remaster": .3, "5-remaster": .15, "6-remaster": .05, "8-remaster": .1}
TWO_ELSE = .25


def for_two(m, part):
    """A model of placed objects (tools/pista.py): on a split screen the game keeps only the objects marked as always there (SLUS/80030C84), and nothing we planted or built was: 75-95% of a track's triangles, its houses and
    woods with them. With all of them two pictures do not fit in a step: here the biggest for what they cost are marked, `part` of what was missing. One player sees everything, as ever"""
    import numpy as np, pista
    o, new = pista.Model(m), bytearray(m)
    at = m.find(b"".join(o.prim[:8]))
    if at < 0 or m[at:at + 0x18 * len(o.prim)] != b"".join(o.prim):
        raise SystemExit("for_two: the objects are not where they should be")
    rows, lost = [], 0
    for k, q in enumerate(o.prim):
        s = o.spr[struct.unpack_from("<I", q, 0x10)[0] // 0x20]; n, = struct.unpack_from("<H", s, 0x10); a, b = struct.unpack_from("<2I", s, 0x14)
        if q[0x17] & 1 or not n:
            continue
        c = np.array([struct.unpack_from("<3h", o.verts, b + 8 * (struct.unpack_from("<I", o.tris, t + 12)[0] >> 10 * j & 1023)) for t in range(a, a + 16 * n, 16) for j in range(3)], float)
        size = np.ptp(c, 0); lost += n
        rows.append((size[1] * max(size[0], size[2]) / n, n, k))      # how much picture a triangle gives
    left = part * lost
    for worth, n, k in sorted(rows, reverse=True):
        if n <= left:
            left -= n; new[at + 0x18 * k + 0x17] |= 1
    return bytes(new)


def tracks(d, looks, half=None):
    """The redrawn arcade tracks: the pictures weigh what they weighed and stay in their place; ground and sky go, the longest first, where
    the maker's film was and where the grounds of before were."""
    new = []
    for look in looks:
        stage = "/CMR2/TRACKS/CHALL/CHA0%s." % look[0]
        if LOOKS.get(look, {}).get("vista"):      # the ninth too
            stopwatch(d)
        if look[0] == "9":                        # a ninth track: two files the disc does not have (lay() adds their names to the folder); built as the first one
            new += [(stage + e, open(os.path.join(ROOT, "build/pista", "1" + look[1:], "CHA01." + e), "rb").read()) for e in ("BFL", "BTX")]
            new[-2] = (new[-2][0], fresh(new[-2][1], look))
            new.append(("/CMR2/TRACKS/%s.HZB" % PLACES[look]["sky"], open(os.path.join(ROOT, "build/pista", "1" + look[1:], "CHA01.HZB"), "rb").read()))
            continue
        mine = {e: open(os.path.join(ROOT, "build/pista", look, "CHA0%s.%s" % (look[0], e)), "rb").read() for e in ("BFL", "BTX", "HZB")}
        mine["BFL"] = fresh(mine["BFL"], look)
        if LOOKS.get(look, {}).get("neve"):
            import neve                           # here: it needs tools/pista.py, which needs this file
            mine["HZB"] = neve.snow(mine["HZB"], half)
        d.replace(stage + "BTX", mine["BTX"])
        at, size = d.find(stage + "BFL")[:2]
        d.free.append([at, at + (size + DATA - 1) // DATA])
        new += [(stage + "BFL", mine["BFL"]), ("/CMR2/TRACKS/%sZ.HZB" % TRACKS[int(look[0])]["sky"][:-1], mine["HZB"])]
    for path, data in sorted(new, key=lambda q: -len(q[1])):
        d.place(path, data)


INDEX, INDEX_END, INDEXED = 0x8001A0C0, 0x8001AE6C, 0x80049148     # in SLUS: the game's list of the disc's files, and its "folder read" marks


def index(d):
    """The list of the disc's files, ready: at every power-on the game walked the disc's folders to write it, one trip
    of the head a folder (2.8 s). Same words as its own routines (SLUS/80033A64, 80033824, 80033620): a file is its size
    and its sector, each with one byte made from its whole name."""
    base = 0x80010000 - 0x800
    f = bytearray(d.read("/SLUS_012.22"))
    key = f[0x80049150 - base:0x80049158 - base]
    rows, seen = [], set()

    def folder(path, lba, size):
        for i in range((size + DATA - 1) // DATA):
            sec, o = d.data(lba + i), 0
            while o < DATA and sec[o]:
                name = sec[o + 33:o + 33 + sec[o + 32]]
                at, n = struct.unpack_from("<I", sec, o + 2)[0], struct.unpack_from("<I", sec, o + 10)[0]
                if len(name) > 1 and sec[o + 25] & 2:
                    folder(path + b"\\" + name, at, n)
                elif len(name) > 1 and path:
                    full = path + b"\\" + name + b"\0"
                    x, total = ~(len(full) - 1) & 0xFF, len(full) - 1
                    for k in range(len(full) - 1):
                        a = full[k] * key[k % 8]
                        x ^= a + full[k + 1] + key[(k + 1) % 8] & 0xFF
                        total += a
                    code = x, total & 0xFF
                    if code in seen:
                        raise SystemExit("two files of the disc have the same code: %s" % full.decode())
                    seen.add(code)
                    rows.append(struct.pack("<2I", n & 0xFFFFFF | code[0] << 24, at & 0xFFFFFF | code[1] << 24))
                o += sec[o]

    pvd = d.data(16)
    folder(b"", struct.unpack_from("<I", pvd, 158)[0], struct.unpack_from("<I", pvd, 166)[0])
    table = struct.pack("<H2BI", len(rows), 6, 6, 0x12345678) + b"".join(rows)
    if len(table) > INDEX_END - INDEX or any(f[INDEX - base:INDEX_END - base]) or f[INDEXED - base:INDEXED + 5 - base] != bytes(5):
        raise SystemExit("the list of the disc's files does not fit where the game keeps it")
    f[INDEX - base:INDEX - base + len(table)] = table
    f[INDEXED - base:INDEXED + 5 - base] = b"\1" * 5
    d.replace("/SLUS_012.22", bytes(f))
    return table


def lines_end(f, start, lines):
    """Where the game stops reading a run of text: the end of its last line. The game's own rule (SLUS/80033E84): a
    line ends at the first byte below 0x20, and every such byte in a row is skipped."""
    p = start
    for _ in range(lines):
        while f[p] >= 0x20:
            p += 1
        end = p
        while f[p] < 0x20:
            p += 1
    return end


# A track that is ANOTHER place (--piste=1-<look>) must say so where the player reads it: its name in the arcade's list and on the loading
# screen (one line of each language's run), and the place in the box beside the map (a name of 7 letters at most, in a table of the menu program).
ITALY = (b"italy", b"italie", b"italia")
# was: the lines of the menus that become `name`; place: the word of the map's box, and the new one. A NINTH track (--piste=...,9-<look>, built in build/pista/1-<look>)
# has instead what the menu says of it, its own sky file, its drawing memory (area8: on 8 MB):
#     "9-<look>": dict(place="<name>", km=(3, 5), surfaces=((1, 30), (0, 70)), sky="<FILE>", area=150000, area8=400000)
PLACES = {}
MAPS = 0x800BADB0                # in the menu program: the small maps, [9 rows][11]; row 8 = the arcade tracks, of which 8 are used


def one_line(f, old, new):
    """One line of a language's run becomes another, in place: the lines after it move, zero bytes (skipped by the game) fill what a shorter one
    leaves at the run's end, and a longer one may only take zero bytes left there before."""
    a = f.find(b"\r\n" + old + b"\r\n")
    if a < 0 or f.find(b"\r\n" + old + b"\r\n", a + 1) >= 0:
        raise SystemExit("line %r: not found exactly once" % old)
    start = a
    while f[start - 1] >= 0x20 or f[start - 1] in (10, 13):
        start -= 1
    if struct.pack("<I", OVR_LOAD + start) not in f:
        raise SystemExit("line %r: its run of lines does not start where the program's table says" % old)
    end = lines_end(f, start, MENU_LINES)
    grow = max(0, len(new) - len(old))
    if any(f[end:end + grow]):
        raise SystemExit("line %r: no room left at the end of its run" % old)
    f[a:end + grow] = bytes(f[a:end]).replace(old, new, 1).ljust(end + grow - a, b"\0")
    if lines_end(f, start, MENU_LINES) > end + grow:
        raise SystemExit("line %r: the lines no longer end inside their own room" % old)


NINTH_LINE = 0x47                # "Temp Colour 1": a line of the menus the game never shows; src/pages.c lists it as the ninth track


RECORDS_LINE = 0x48              # "Temp Colour 2", never shown either: with --record the main menu's first line reads it (src/pagine.c)


TOURNAMENT_LINE = 0x49           # "Temp Colour 3", the same: Arcade's second line and the heading of its pages (src/caccia.c)


def unused_line(f, name, line=NINTH_LINE):
    """Line `line` of each language's run becomes `name`."""
    for anchor in ITALY:
        a = f.find(b"\r\n" + anchor + b"\r\n")
        start = a
        while f[start - 1] >= 0x20 or f[start - 1] in (10, 13):
            start -= 1
        p = start
        for _ in range(line):
            while f[p] >= 0x20:
                p += 1
            while f[p] < 0x20:
                p += 1
        q = p
        while f[q] >= 0x20:
            q += 1
        end = lines_end(f, start, MENU_LINES)
        grow = max(0, len(name) - (q - p))
        if a < 0 or struct.pack("<I", OVR_LOAD + start) not in f or any(f[end:end + grow]):
            raise SystemExit("the unused line: not found, or no room for %r (%r)" % (name, anchor))
        f[p:end + grow] = (name + bytes(f[q:end])).ljust(end + grow - p, b"\0")


def ninth_name(d, name):
    """The ninth track's name in the two lists of tracks of the menu program."""
    f = bytearray(d.read(TEXT_BLOBS))
    unused_line(f, name)
    d.replace(TEXT_BLOBS, bytes(f))


def records_name(d):
    """The word of the main menu that opens our pages of records, in place of "drivers"."""
    f = bytearray(d.read(TEXT_BLOBS))
    unused_line(f, b"records", RECORDS_LINE)
    unused_line(f, b"Tournament", TOURNAMENT_LINE)
    d.replace(TEXT_BLOBS, bytes(f))


def rename_track(d, look):
    """The list of tracks reads the menu program's lines; the loading screen reads BOOT.OVR's copy of them. A line nobody sees is made
    shorter first, for room."""
    w = PLACES[look]
    for path in (TEXT_BLOBS, "/CMR2/BOOT.OVR"):
        f = bytearray(d.read(path))
        size = len(f)
        unused_line(f, b"-")
        for old in w["was"]:
            one_line(f, old, w["name"])
        if path == TEXT_BLOBS:
            was, now = (x.ljust(8, b"\0") for x in w["place"])
            if f.count(was) != 1 or len(now) != 8:
                raise SystemExit("the track's place %r: not found exactly once" % w["place"][0])
            f[f.find(was):f.find(was) + 8] = now
        assert len(f) == size
        d.replace(path, bytes(f))


def page_of_cars(d, pages_size):
    """What goes in the room of the drawings: three headers of pictures (the game loads one of each kind when the menus open and
    keeps where it stands: what it loads is not looked at), the unpacking program, the table, the packed cars.
    -> (the room's bytes, the bytes that go on after the pages, addresses for src/cars.c, the three headers' places)"""
    f = d.read(TEXT_BLOBS)
    at = lambda table, i: struct.unpack_from("<I", f, table - OVR_LOAD + 4 * i)[0] - OVR_LOAD
    two = [(f[at(FRONTS, i):at(FRONTS, i) + DRAWING], f[at(REARS, i):at(REARS, i) + DRAWING]) for i in range(13)]
    two += [tuple(open(os.path.join(ROOT, "build", c["src"], n + ".tim"), "rb").read() for n in ("front", "rear")) for c in nostre.CARS]
    heads = [f[at(t, 0):at(t, 0) + 64] for t in (FRONTS, REARS, BADGES)]
    code, cat = compila.link("unpack.c", DRAWN + 192, 0x4000, fast=True)
    table_at = DRAWN + 192 + len(code)
    size = 16 * pagina.SLOTS + 8 * len(two)
    room, more, table = pagina.lay(d, two, table_at + size, DRAWN_END)
    whole = b"".join(heads) + code + table(MENU_FREE + pages_size) + room
    known = {k: cat[k] for k in ("work_start", "work_stop", "work_rest", "work_on", "inflate")}
    known.update(packed_cars=table_at, packed_drawings=table_at + 16 * pagina.SLOTS)
    return whole.ljust(DRAWN_END - DRAWN, b"\0"), more, known, [DRAWN + 64 * i for i in range(3)]


def calls(d, path, to, where, many):
    """the places of a program, inside `where`, that call the routine `to`"""
    f = d.read(path)
    found = [a for a in range(*where, 4) if f[a - OVR_LOAD:a - OVR_LOAD + 4] == compila.jal(to)]
    if len(found) != many:
        raise SystemExit("%s: %08X is called from %d places, expected %d" % (path, to, len(found), many))
    return found


def small_map(file):
    """A track's road as the menus draw it: 36 x 36 dots, 2 bits each (1 road, 3 and 2 the start), north up, from the route of its file (block 7)."""
    import bfl
    b = bfl.blocks(open(file, "rb").read())[7]
    p = [struct.unpack_from("<2i", b, o) for o in range(0, len(b) - 11, 12)]
    x0, x1, z0, z1 = min(q[0] for q in p), max(q[0] for q in p), min(q[1] for q in p), max(q[1] for q in p)
    k = 31 / max(x1 - x0, z1 - z0)
    dot = lambda q: (int(2.5 + (36 - 5 - (x1 - x0) * k) / 2 + (q[0] - x0) * k), int(2.5 + (36 - 5 - (z1 - z0) * k) / 2 + (z1 - q[1]) * k))
    m = bytearray(324)
    def put(c, r, v):
        m[r * 9 + c // 4] = m[r * 9 + c // 4] & ~(3 << c % 4 * 2) | v << c % 4 * 2
    for i, a in enumerate(p):
        c = p[(i + 1) % len(p)]
        for s in range(33):
            put(*dot((a[0] + (c[0] - a[0]) * s / 32, a[1] + (c[1] - a[1]) * s / 32)), 1)
    first = dot(p[0])
    put(*first, 3)
    put(*next(dot(q) for q in p[1:] if dot(q) != first), 2)
    return bytes(m)


def zones(high, low):
    """The memory our additions take on a disc of 8 MB, [(first, end, whose)]: printed, and the building stops if two of them touch. Stacks and tables have no bytes on the disc: their places
    are read in the sources"""
    number = lambda name, what: int(re.search(r"#define %s (\w+)" % what, open(os.path.join(compila.ROOT, "src", name)).read()).group(1), 0)
    if "-DSIXTY" in compila.EXTRA:
        stack, at = number("sessanta.c", "STACK"), number("sessanta.c", "TABLES")
        high = high + [] if "-DRECORD" in compila.EXTRA else high + [(HIGH_END, stack + 32, "sessanta.c, stack")] + [(at, at + 2 * 52 * number("sessanta.c", "MANY") + 2 * 8 * 240, "sessanta.c, tables")]      # 52 = sizeof(Kept); then the shadows' corners of 8 cars, twice
    if "-DRECORD" in compila.EXTRA:
        high = high + [(number("primati.h", "PRIM_AT"), number("primati.h", "PRIM_STACK"), "primati.c, data and stack")]
    for what, all_, first, end in (("above the menus", high, MENU_END, CARD), ("SLUS, LISTING", low, LISTING, LISTING_END)):
        for a, b, who in sorted(all_):
            print("zone %s: %08X-%08X %s" % (what, a, b, who))
            if a < first:
                raise SystemExit("%s begins at %08X, before %08X" % (who, a, first))
            first, last = b, who
        if first > end:
            raise SystemExit("%s goes on to %08X, past %08X" % (last, first, end))


def records(d, tracks=False, ninth=None):
    """The records car by car (src/): our code goes into the programs, and these few places call it."""
    OURS = ("records_sum", "names_sum", "today", "driver_file", "always_on")      # of resident.c, for the others
    unknown = {k: 0 for k in ("always_at", "always_size", "hook_text", "hook_width", "hook_print", "real_copy", "flush", "saver", "more_size")}
    code, at = compila.link("resident.c", 0x80010998, 0x7A4, {"pages_from": MENU_END, "pages_size": 0, **unknown})
    ours = {k: at[k] for k in OURS}
    who, wat = compila.link("who.c", 0x80017C54, 0x64)      # not the last two words: at 80017CB8 the app asks for 30 pictures (src/sessanta.c), at 80017CBC it reads RETRO or NEW (src/modo.c)
    ours["driver"] = wat["driver"]
    door_in = compila.link("moto_porta.c", LISTING, GATE_PRIM - LISTING, {"moto_after": 0, "skin_of": 0, "bike_of": 0})[1]["paint_of"]
    ours["paint_of"] = door_in
    always, aat = compila.link("always.c", ALWAYS, NAMES_AT - ALWAYS, ours)
    ours.update({k: aat[k] for k in ("rec_sync", "rec_new", "offer", "placed", "first_of", "car_of", "column_of", "rec_car", "rec_best", "name_find", "name_set", "key_same", "flush", "named", "skin_of", "bike_of", "skin_set", "reading", "books_old", "reading_file", "reading_to")})
    sfondo.make()
    compila.EXTRA.append("-I" + os.path.join(ROOT, "build"))
    known = {k: 0 for k in ("work_start", "work_stop", "work_rest", "work_on", "inflate", "packed_cars", "packed_drawings")}
    if "-DRECORD" in compila.EXTRA:               # CLAUDIO's times on the pages of the records (src/pagine.c): the laps that go on this disc
        base = tutti.of_disc(d)[0]
        compila.EXTRA.append("-DHIS_TIMES=" + ",".join("{%d,%d,%d}" % (t, k, time) for _, t, time, k, _ in tutti.claudio(lambda n: base[n] if n < 21 else n - 8)[1]))
    record = "-DRECORD" in compila.EXTRA          # src/pagine.c is in pages.c then, and asks src/primati.c, which has no place yet
    pages_room = 0x14000 if record else 0x8000
    asked = {k: 0 for k in ("prim_car", "prim_block_laps", "prim_ask_end", "hunt_pick", "ghost_kept", "ghost_his", "ghost_pick", "ghost_picked", "prim_lend", "prim_personal")} if record else {}
    pages, pat = compila.link("pages.c", MENU_FREE, pages_room, {**ours, **known, **asked})
    pages_size = len(pages) + 3 & ~3
    cars, more_cars, known, empty = page_of_cars(d, pages_size)
    pages, pat = compila.link("pages.c", MENU_FREE, pages_room, {**ours, **known, **asked})
    if len(pages) + 3 & ~3 != pages_size:
        raise SystemExit("the pages changed length between the two passes")
    pages, more_cars = pages.ljust(pages_size, b"\0"), more_cars.ljust(len(more_cars) + 3 & ~3, b"\0")
    code, at = compila.link("resident.c", 0x80010998, 0x7A4, {"pages_from": MENU_END, "pages_size": len(pages), "more_size": len(more_cars), "always_at": ALWAYS,
                            "always_size": len(always), "saver": aat["saver"], **{k: aat[k] for k in unknown if k in aat}})
    if any(at[k] != ours[k] for k in OURS):
        raise SystemExit("the resident code moved between the two passes")
    shared, sat = compila.link("shared.c", 0x800CB964, 0x1C0)
    ours.update({k: sat[k] for k in ("edge", "boxed")})
    near, nat = compila.link("near.c", 0x800F70C4, 0x9E8)      # the ninth track's near triangles: first, src/pages.c knows the address
    corner, cat = compila.link("corner.c", 0x800F70C4 + len(near), 0x9E8 - len(near), ours)      # arcade only: a rally writes over it (ARCADE)
    corner = near + corner
    lap, lat = compila.link("lap.c", 0x800F70C4 + len(corner), 0x9E8 - len(corner), ours)
    corner += lap
    panel, gat = compila.link("panel.c", 0x800B6404, 0x838, ours)
    names, eat = compila.link("names.c", 0x8001BFD8, 0x50)
    if any(x.startswith("-DMESCOLA=") for x in compila.EXTRA):
        raise SystemExit("--mescola: its place is src/moto_porta.c's now")
    door, mot = compila.link("moto_porta.c", LISTING, GATE_PRIM - LISTING, {"moto_after": MOTO_ENTRY, "skin_of": aat["skin_of"], "bike_of": aat["bike_of"]})
    if mot["paint_of"] != door_in:
        raise SystemExit("src/moto_porta.c is not where src/always.c thinks")
    ours.update({k: mot[k] for k in ("own", "moto_drawn", "moto_size", "engine_file")})
    panda, dat = compila.link("panda.c", FIGURES + 0x20, FIGURES_END - FIGURES - 0x20, ours)
    service, vat = compila.link("panda_service.c", 0x80061190, 0x11C, ours)
    blend, bat = compila.link("mescola.c", LISTING, LISTING_END - LISTING) if any(x.startswith("-DMESCOLA=") for x in compila.EXTRA) else (None, None)
    if blend:                                     # our tyres go through it
        if panda.count(compila.jal(GRIP)) != 2:
            raise SystemExit("src/panda.c calls the game's grip %d times, expected 2" % panda.count(compila.jal(GRIP)))
        panda = panda.replace(compila.jal(GRIP), compila.jal(bat["rolling_grip"]))
    prim = pgate = None
    if record:                                    # after all that the menus move, where it lands with their file: it stays there
        at_prim = MENU_END + len(pages) + len(more_cars) + len(always) + 3 & ~3
        flushes = [i for i in range((at["card_free"] - 0x80010998) & ~3, len(code) - 3, 4) if code[i:i + 4] == compila.jal(aat["flush"])]
        if len(flushes) != 1:
            raise SystemExit("src/resident.c card_free() calls flush %d times, expected 1" % len(flushes))
        all_, alt = compila.link("tutti.c", ALL_AT, ALL_END - ALL_AT)
        ours.update({k: v for k, v in alt.items() if k.startswith("all_")})
        compila.EXTRA.append("-DALL_KEEP=%d" % struct.unpack_from("<I", all_, alt["all_keep"] - ALL_AT)[0])
        ghosts, _ = tutti.build(d.read, *tutti.of_disc(d), code=all_); d.place("/CMR2/GHOSTCAR.BFL", ghosts)
        print("all the records as ghosts: %d bytes of code of %d, a file of %d" % (len(all_), ALL_END - ALL_AT, len(ghosts)))
        given = {**ours, "saver": aat["saver"], "rec_lap": lat["rec_lap"], "roomy": aat["roomy"], "flush_call": 0x80010998 + flushes[0], "lap_gate": GATE_PRIM + 0x28}
        box, bxt = compila.link("riquadro.c", at_prim, HIGH_END - at_prim, {**ours, "panel": gat["panel"]})      # the race's box; src/primati.c puts it in the place of panel.c's
        box = box.ljust(len(box) + 3 & ~3, b"\0")
        mode, mod = compila.link("modo.c", at_prim + len(box), HIGH_END - at_prim - len(box), ours)      # retro or new graphics, chosen in the pause
        box += mode.ljust(len(mode) + 3 & ~3, b"\0")
        at_first = at_prim + len(box)
        prim, pri = compila.link("primati.c", at_first, HIGH_END - at_first, {**given, "panel": gat["panel"], "riquadro": bxt["riquadro"], "message": bxt["message"], "mode_tick": mod["mode_tick"]})
        prim, pri = box + prim, {**pri, "riquadro": bxt["riquadro"], "message": bxt["message"], "panel": gat["panel"]}
        size, was = len(pages), pat
        pages, pat = compila.link("pages.c", MENU_FREE, pages_room, {**ours, **known, **{k: pri[k] for k in asked}})
        pages = pages.ljust(size, b"\0")
        if len(pages) != size or pat != was:
            raise SystemExit("the pages moved when they learned where src/primati.c is")
        pri.update({k: pat[k] for k in ("pilot_rows", "car_rows", "room", "chosen", "folk", "folk_at")})      # what the pages of records show, and their menus
        pgate, pga = compila.link("cancello_primati.c", GATE_PRIM, 0x50, {**given, **pri})
        if pga["gate_lap"] != GATE_PRIM + 0x28:
            raise SystemExit("src/cancello_primati.c: the gate of the laps is not where src/primati.c looks for it")
        prim = bytes(at_prim - MENU_END - len(pages) - len(more_cars) - len(always)) + prim
        if blend and len(blend) > GATE_PRIM - LISTING:
            raise SystemExit("src/mescola.c leaves no room for src/cancello_primati.c")
        code, at = compila.link("resident.c", 0x80010998, 0x7A4, {"pages_from": MENU_END, "pages_size": len(pages), "more_size": len(more_cars), "always_at": ALWAYS,
                                "always_size": len(always), **{k: aat[k] for k in unknown if k in aat}, "saver": pga["gate_saver"]})
        if any(at[k] != ours[k] for k in OURS):
            raise SystemExit("the resident code moved with the gate of the records")
        print("records by driver: %d bytes at %08X (the race's box and the graphics' line %d), gate %d of %d" % (len(prim), at_prim, len(box), len(pgate), 0x50))
    sixty = gate = None
    if "-DSIXTY" in compila.EXTRA:                # after the records by driver, if they are there, or in their place
        at60, room = MENU_END + len(pages) + len(more_cars) + len(always) + len(prim or b"") + 3 & ~3, LISTING_END - GATE60
        gate, gat60 = compila.link("cancello60.c", GATE60, room, {"sixty": 0})
        sixty, six = compila.link("sessanta.c", at60, HIGH_END - at60, {k: gat60[k] for k in ("sixty_half", "sixty_marks")})
        gate, gat60 = compila.link("cancello60.c", GATE60, room, {"sixty": six["sixty"]})
        sixty = bytes(at60 - MENU_END - len(pages) - len(more_cars) - len(always) - len(prim or b"")) + sixty
        if blend and len(blend) > GATE60 - LISTING:
            raise SystemExit("src/mescola.c leaves no room for src/cancello60.c")
        print("60 pictures: %d bytes at %08X, gate %d of %d" % (len(sixty), at60, len(gate), room))
    if prim or sixty:
        code_end = MENU_END + len(pages) + len(more_cars) + len(always)
        zones([(MENU_END, code_end, "pages, cars, always.c")] + ([(at_prim, at_first, "riquadro.c, modo.c"), (at_first, code_end + len(prim), "primati.c")] if prim else [])
              + ([(at60, code_end + len(prim or b"") + len(sixty), "sessanta.c")] if sixty else []),
              [(LISTING, LISTING + len(door), "moto_porta.c")] + ([(GATE_PRIM, GATE_PRIM + len(pgate), "cancello_primati.c")] if prim else [])
              + ([(GATE60, GATE60 + len(gate), "cancello60.c")] if sixty else []))
    leash, lea = compila.link("leash.c", AERIALS, AERIALS_END - AERIALS)
    if any(ARCADE <= v < 0x80180000 for v in (*ours.values(), *gat.values())):
        raise SystemExit("a routine every race needs is in the arcade's memory")
    call = compila.jal
    slus, menu, race, boot = ("/SLUS_012.22", 0x80010000 - 0x800), ("/CMR2/FRONTEND.OVR", OVR_LOAD), ("/CMR2/GAME.OVR", OVR_LOAD), ("/CMR2/BOOT.OVR", OVR_LOAD)
    word = lambda v: struct.pack("<I", v)
    words = lambda *v: struct.pack("<%dI" % len(v), *v)
    setup = ("/CMR2/SETUP.OVR", OVR_LOAD)
    asks_first = 0x02802021                      # move $4,$20: the base model
    asks = words(asks_first, struct.unpack("<I", call(dat["figures"]))[0], 0, 0x0040A821, 0x00609821, 2 << 26 | (FIGURES_END & 0xFFFFFFF) >> 2, 0)
    go = lambda a: struct.pack("<II", 2 << 26 | (a & 0xFFFFFFF) >> 2, 0)
    todo = {
        slus: [(0x80010998, None, code.ljust(0x7A4, b"\0"), "a drawing routine nobody calls: our resident code"),
               (0x80017C54, bytes(0x6C), who.ljust(0x6C, b"\0"), "27 empty instructions nobody reaches: whose car is being loaded"),
               (0x8001B298, call(0x80027408) + word(0x34A5FF00), call(at["memory"]) + word(0x34A5F500), "working memory ends earlier (CARD): room to read the card, our code, the names, the table; F500 is this disc's mark for the app"),
               (0x80024C8C, call(0x8001BB18), call(at["picture"]), "once a picture: saving in the background"),
               (0x8003EC98, call(0x80043138), call(at["card_free"]), "the game looks at the card: our writing ends first"),
               (0x8003F550, call(0x80043138), call(at["card_free"]), "the same, the other way it looks"),
               (0x8003EF5C, word(0x24062000), word(0x24060200), "a new file: only its header, not 8 KB of leftovers"),
               (0x8003F30C, call(0x800429FC), call(at["rec_read"]), "reading a file's data"),
               (0x8001B818, call(0x80073E78), call(lea["draws"]), "the cars' aerials are drawn"),
               (0x8003E108, word(0x24040014), word(0x24040024), "a line asks for the room of a ribbon"),
               (0x8003E1F8, word(0x00063042) + call(0x80010288) + word(0x30C6007F), word(0) + call(lea["ribbon"]) + word(0), "a line goes into the drawing order: a cord as a ribbon"),
               (0x8001BFD8, None, names.ljust(0x50, b"\0"), "a car's name"),
               (0x8001CE20, bytes.fromhex("010002240580033c"), words(0x24020001, 0x03E00008), "the eight cheats are open to everybody; a lap with one on is no record, as ever"),
               (0x8001CE28, None, word(0), "the same"),
               (0x8001C028, None, go(aat["file_of"]), "a car's files: a table of 21"),
               (0x8001C074, None, go(aat["base_of"]), "a car's base model: a table of 21"),
               (0x8003405C, words(0x3C028005, 0x03E00008, 0x24428958), go(aat["our_name"]), "a number of text beyond the last: our cars' names"),
               *((a, call(0x8001EA1C), call(aat["rec_car"]), "a record: which car, never which paint") for a in
                 (0x80021DD8, 0x80021F60, 0x800220C8, 0x80022234, 0x800223A0, 0x80022504, 0x8002270C, 0x800228F4, 0x80022B64, 0x80022D04)),
               (0x800490C8, word(0x8008CF40), word(at["menu_start"]), "start of the menu program")],
        boot: [(0x8005C578, call(0x8001C5A8), call(at["rec_defaults"]), "starting records"),
               *((a, call(0x8005BD18), word(0), "no films at power-on: straight to the menus (the intro still plays when the main menu is left alone)")
                 for a in (0x8005B6A0, 0x8005B6E0)),
               *((a, None, word(0), "nor the black after each: the first page stays until the menus are read")
                 for a in (0x8005B6B0, 0x8005B6B8, 0x8005B6F0, 0x8005B6F8))],
        race: [(0x800D6B74, bytes.fromhex("484878"), bytes.fromhex("1c1c40"), "pause pages: a deeper indigo over the race, so the words stand out"),
               (0x800D6B60, bytes.fromhex("a8b0e0"), bytes.fromhex("a0acf0"), "pause pages: the other lines: a clear lilac, never taken for the chosen white one"),
               (0x800B6404, None, panel.ljust(0x838, b"\0"), "the box of times"),
               (0x800CB964, None, shared.ljust(0x1C0, b"\0"), "a leftover nobody calls: what our pieces share"),
               (0x800F70C4, None, corner.ljust(0x9E8, b"\0"), "the arcade box of lap, clock and place"),
               (0x800B4DD4, call(0x800F70C4), call(cat["corner"]), "who draws it"),
               (0x800B4CD0, call(0x800B6404), call(gat["panel"]), "who draws it"),
               (0x800E8920, call(0x80022A00), call(pga["gate_lap"] if prim else lat["rec_lap"]), "a lap is done"),
               (FIGURES - 4, word(0xAFA00024), word(0xAFA00024), "a car's figures: just before, the game empties three words (the first and the last kept below)"),
               (FIGURES, words(0x1040014D, 0xAFA00028), words(0xAFA00028, asks_first), "the third word, then"),
               (FIGURES + 8, None, asks[4:] + panda.ljust(FIGURES_END - FIGURES - 0x20, b"\0"), "the figures by model from our table (src/panda.c): the weight comes back in $21, four-wheel drive in $19"),
               (0x8008BF24, call(0x800CA400), call(dat["tyres"]), "the tyres' grip, at every step of the full physics"),
               (AERIALS, None, leash.ljust(AERIALS_END - AERIALS, b"\0"), "the aerials, and the Terios's leash"),
               (0x800730F8, call(0x80073538), call(lea["sways"]), "every step they sway"),
               (0x800C040C, call(0x800264A0), call(mot["engine_file"]), "the name of the engine's sound file: the two-wheeler has its own"),
               *((a, call(0x800A183C), call(mot["moto_drawn"]), "the cars are put in the scene: the two-wheeler leans") for a in (0x800A2444, 0x800A2544)),
               (0x8007D14C, None, go(mot["from_behind"]), "what a view from behind follows: the two-wheeler's stays level (src/moto_porta.c)"),
               (0x8007D66C, None, go(mot["on_board"]), "and a view on board"),
               (0x80076B40, call(0x80016640), call(dat["rough"]), "rough ground slows a car: not the Terios"),
               (0x8007F9E8, call(0x8001EA1C), call(wat["loads"]), "loading a car: whose is it"),
               (0x8007F650, call(0x80047508) + word(0), call(aat["painted"]) + word(0x02602021), "its paint is in: the second one over it")],
        setup: [(0x80061190, None, service.ljust(0x11C, b"\0"), "a leftover nobody calls: the second paint in the service area"),
                (0x80062BBC, call(0x80047508) + word(0), call(vat["service_read"]) + word(0x02802021), "a car has been read"),
                (0x800628A4, call(0x8005C44C), call(vat["service_show"]), "another player's car is shown")],
        menu: [*((a, call(0x80036548), call(pat["cars_art"]), "the pictures of the page of the cars") for a in
                 (0x8006E8BC, 0x8006E8F0, 0x8006E924, 0x8006F3D0, 0x8006F404, 0x8006F438)),
               *((a, None, words(0x3C020000 | (h + 0x8000 >> 16), 0x8C420000 | h & 0xFFFF, 0x03E00008, 0), "a car's picture: only which one it is; src/cars.c puts it in picture memory")
                 for a, h in ((0x8008D1BC, 0x80098858), (0x8008D25C, 0x8009885C), (0x8008D2FC, 0x80098860))),
               *((a, call(0x8006E46C), call(pat["cars_figures"]), "engine, weight and driven wheels: the Panda has its own") for a in (0x8006E958, 0x8006F468)),
               *((a, call(0x80065454), call(pat["rivals"]), "who races in the arcade: with one of our cars, six of it") for a in calls(d, TEXT_BLOBS, 0x80065454, (0x8008ACC8, 0x8008AE60), 3)),
               (0x80082598, None, go(pat["cars_open"]), "its list in a rally: one line a car"),
               (0x8008A060, None, go(pat["cars_open"]), "and in the arcade"),
               (0x800664C8, word(0x2C6301F5), word(0x2C630001), "the title picture: it stood still for five seconds"),
               (0x80065D0C, call(0x8002C478), call(pat["cars_scene"]), "the menus' empty 3D scene: the car goes in it"),
               *((x, call(0x8007F9C8), call(pat["order"]), "every page is made: the order of the menus (src/caccia.c)") for x in calls(d, TEXT_BLOBS, 0x8007F9C8, (0x8008C998, 0x8008CF18), 1)),
               *((x, word(0x24040010), word(0x240400CB), "Single Race alone is the game's time trial (mode 7): its pages said «Time Trial» at the top") for x in (0x8006B080, 0x8006B488, 0x8006B84C, 0x8006C0CC, 0x80070490)),
               *((x, call(0x80068620), call(pat["track_hint"]), "the last line of the page of the tracks: up and down turn the track round (src/pages.c)") for x in calls(d, TEXT_BLOBS, 0x80068620, (0x80073BB0, 0x800749EC), 1)),
               (0x8008C7B0, None, go(pat["duo_go"]), "after the track with two: start and the laps (src/caccia.c)"),
               (0x8008C78C, None, go(pat["cup_go"]), "after the cars of the championship: the tournament starts (src/caccia.c)"),
               *((a, word(0x2404000C), word(0x24040000 | TOURNAMENT_LINE), "the heading of its pages") for a in (0x8006B060, 0x8006B82C, 0x8006C0AC, 0x80070470)),
               (0x80065CE4, call(0x8008CF18), call(pat["sfondo"]), "a page is drawn: after what lives behind it (src/sfondo.c)"),
               (DRAWN, None, cars, "all the cars, packed, where their drawings were"),
               *((t, None, word(a) * n, "nothing looks for the drawings there any more") for t, a, n in zip((FRONTS, REARS, BADGES), empty, (13, 13, 21))),
               (MENU_BUILD, call(0x800897E0), call(pat["pages"]), "the builder of the arcade lap records page"),
               (0x8008CC58, call(0x80088374), call(pat["choice_page"]), "the builder of the page that asks who drives"),
               (0x8008CA30, call(0x80086614), call(pat["drivers_page"]), "the builder of Drivers in the main menu"),
               (0x80082340, word(0x2A42002B), word(0x2A420000 | 10), "a name is at most 10 letters"),
               (0x80082390, word(0x2A42002B), word(0x2A420000 | 10), "the same"),
               (0x80082478, call(0x80089F00), call(pat["name_done"]), "after the name: the race, not the birthday"),
               (0x80066224, call(0x8006423C), call(pat["after_race"]), "back from a race: no questions"),
               (0x80060AFC, None, go(pat["load_file"]), "the window that loads a file"),
               (0x80064300, None, go(pat["save_driver"]), "saving a driver by hand"),
               (0x80082E44, None, go(pat["save_settings"]), "saving the settings by hand"),
               (0x800867A8, call(0x80046D4C), word(0), "a driver's page: no line Identity (the name again and a birthday)"),
               (0x80086804, call(0x80046B24), word(0), "nor Update Driver Profile: it is always saved"),
               (0x80086A40, call(0x80046D4C), word(0), "Options: no line Load / Save Data"),
               (0x8008CC70, call(0x800886DC), call(pat["name_page"]), "the builder of the page of the letters")],
    }
    d.replace("/CMR2/FONT_GAM.BFL", caratteri.font(d.read("/CMR2/FONT_GAM.BFL")))
    d.replace("/CMR2/EFFECTS.TXB", contagiri.bar(contagiri.dial(d.read("/CMR2/EFFECTS.TXB"))))
    if prim:
        todo[slus].append((GATE_PRIM, None, pgate.ljust(0x50, b"\0"), "who wrote the list of the disc's files, near its end: the records by driver"))
        todo[race] += [(x, call(was), call(pri[now]), why) for was, now, zone, n, why in (      # always there, and each does the game's own thing when no race of ours is on (src/ancora.c)
            (0x8003408C, "from_afar", (0x800CD258, 0x800CD43C), 1, "the road is loaded: the run-up"), (0x8002215C, "own_best", (0x800E8664, 0x800E8920), 1, "a lap: a driver's own best,"), (0x80023428, "day_best", (0x800E8664, 0x800E8A20), 1, "the best of the day,"),
            (0x8001CA90, "after_race", (0x8006CFCC, 0x8006DE0C), 4, "a race ends: which program, or another race"),
            (0x800FC620, "far_grid", (0x8007F1A8, 0x8007F460), 1, "the cars' places: the loading,"), (0x800FC620, "far_grid", (0x8006CCC4, 0x8006CFCC), 1, "a restart,"), (0x800FC620, "far_grid", (0x800B8FC0, 0x800B92A4), 1, "a replay"),
            (0x80039A94, "race_tune", (0x8006BB44, 0x8006C09C), 1, "the go against others: our tracks' own music"), (0x80021280, "with_tune", (0x8006BFF0, 0x8006C09C), 1, "and alone in Arcade too"), (0x80099EFC, "still_black", (0x800CED10, 0x800CF1A4), 1, "the loading ends in black"), (0x800AA6AC, "cup_results", (0x8006C298, 0x8006C7E0), 1, "the pages after the finish"), (0x80019DF0, "dial_text", (0x800C8848, 0x800C8EF0), 2, "the dial's numbers: an edge, for the snow"))
            for x in calls(d, race[0], was, zone, n)]
        # between the menus and a race two black bands close over the screen, 4 lines a refresh, and nothing went on before the 80th even with the file long there: 1,3 s
        todo[slus] += [(0x8001AFE0, word(0x00118840), word(0x001188C0), "the bands close four times as fast"),
                       (0x8001B224, word(0x2C420050), word(0x2C420014), "and are waited for 20 refreshes")]
    todo[slus].append((LISTING, words(0x27BDFFC8, 0xAFB10024), door.ljust((GATE_PRIM if prim else GATE60 if sixty else LISTING_END) - LISTING, b"\0"), "who wrote the list of the disc's files: the figures of our cars, the door to the two-wheeler"))
    if blend:
        todo[slus].append((LISTING, words(0x27BDFFC8, 0xAFB10024), blend.ljust((GATE_PRIM if prim else GATE60 if sixty else LISTING_END) - LISTING, b"\0"), "who wrote the list of the disc's files: from one ground to another"))
        todo[race] += [(a, call(GRIP), call(bat["placed_grip"]), "a car is placed on the road") for a in (0x8008A7B4, 0x8008DAF0, 0x800D3590)]
        print("from one ground to another: %d bytes of %d" % (len(blend), LISTING_END - LISTING))
    if "-DMB8" in compila.EXTRA:                  # two on one screen: the game took a third off the haze, saw 80 m, 12 squares, only the scenery marked as always there, and cut the near ground half as fine
        lens, _ = compila.link("coppia.c", 0x8007CCAC, 0xE4)
        todo[race].append((0x8007CCAC, words(0x27BDFFE8), lens.ljust(0xE4, b"\0"), "the lens: wider on a split screen (src/coppia.c)"))
        todo[race] += [(0x800B4CC8, word(0x10400021), word(0), "two side by side: the box of times too (src/riquadro.c)"),
                       (0x8007FAC0, word(0x24150045), word(0x24150044), "two on one screen in the arcade: each car from the file it has alone against others (D3), not from a rival's (E3)")]
        todo[race] += [(x, word(0x2C420002), word(0x2C420009), "two on one screen: %s puts the view back at 150 m as for one, not at 80 for good" % w) for x, w in ((0x8007CF60, "a restart"), (0x800C9CD4, "a mark of the road"))]
        if "--two-scenery" in sys.argv: todo[slus].append((0x8001B44C, word(0x00002021), word(0x24040001), "TRIAL: all the scenery for two"))
        if "--two-ground" in sys.argv: todo[slus].append((0x8001B450, word(0x3C040008), word(0x3C040010), "TRIAL: the near ground as for one"))
        todo[slus] += [(0x8001B3D8, word(0x3C150050), word(0x3C150096), "a split screen: 150 m, as one view (the near ground and the scenery stay the game's for two: with all of it Finland does not hold 60)"),
                       (0x8001B484, word(0x2404000C), word(0x24040010), "16 squares")]
    if tracks:                                    # its hook is always in memory and looks for the mark of a track that moves
        hook, hat = compila.link("tracks.c", 0x80010998 + len(code), 0x7A4 - len(code))
        code += hook
        todo[slus][0] = (0x80010998, None, code.ljust(0x7A4, b"\0"), todo[slus][0][3])
        snow, sno = compila.link("gancio.c", 0x80010010, 0x6C)
        todo[slus] += [(0x80010010, words(0x1080000E, 0, 0x3C088005), snow.ljust(0x6C, b"\0"), "a leftover nobody calls (it swapped two stacks): the snow of a redrawn track"),
                       (0x8001B7F4, call(0x800D3A98), call(sno["gancio"]), "once a view, the weather: and ours after it")]
        todo[race] += [(0x8006B9CC, call(0x800BB374), call(hat["scene"]), "once a step of the race, before drawing: people and trees"),
                       *((SKY_WORDS[t] + len(TRACKS[t]["sky"]) - 1, None, b"z", "a redrawn arcade track has a sky file of its own (only the arcade reads these names: GAME/8005C81C)") for t in tracks if t < 9)]
    if tracks and 9 in tracks:                    # a ninth arcade track (src/pages.c, src/lap.c): group 2, race 2
        bank = d.read("/CMR2/GAME.OVR")[0x800D7E34 - OVR_LOAD]
        todo[menu] += [(0x8008CAF0, call(0x8008BD6C), call(pat["tracks_race"]), "the builder of the list of tracks of a single race: nine lines"),
                       (0x8008CAF8, call(0x8008BED0), call(pat["tracks_trial"]), "and of the time trial"),
                       *((a, call(0x80073BB0), call(pat["track_info"]), "the facts of the track under the cursor: tables of 8") for a in (0x80074B54, 0x80074CE4)),
                       (MAPS + 4 * (8 * 11 + 8), bytes(4), word(pat["ninth_map"]), "the ninth track's small map: ours")]
        at_map = pat["ninth_map"] - MENU_FREE
        pages = pages[:at_map] + small_map(os.path.join(ROOT, "build/pista", "1" + ninth[1:], "CHA01.BFL")) + pages[at_map + 324:]
        todo[race] += [(0x8005C81C + 0x68, call(0x80020ED8), call(lat["sky_group"]), "the sky: a table of 8 names"),
                       (0x8005C81C + 0x70, call(0x80020EE8), call(lat["sky_race"]), "the same"),
                       (0x8005C81C + 0x10C, call(0x800264A0), call(lat["sky_file"]), "the name of the sky's file: the ninth has its own"),
                       (0x80067FA4 + 0xA34, call(0x80034044), call(lat["track_name"]), "the loading screen: the track's name, from a table of 8"),
                       (0x800D7E34 + 8, bytes(1), bytes([bank]), "the road sounds of the ninth race: those of the first (surf0 does not exist)")]
    # On gravel the dust on the tyres marked the driver's file as changed at every step, and src/always.c saved it over and over (every 38 pictures): opening the
    # file stops the race for more than a refresh, at 30 and at 60. The dust still goes on the card, with whatever
    # else marks the file (a lap, a record, the start of a stage).
    todo[race].append((0x800A73FC, call(0x8001EC9C), word(0), "dust on a tyre: not a reason to save in the middle of a race"))
    if sixty:
        todo[slus].append((GATE60, None, gate, "who wrote the list of the disc's files, its end: 60 pictures"))
        todo[race] += [(0x8006E3AC, call(0x8003459C), call(gat60["sixty_gate"]), "a step of the race is drawn: twice"),
                       (0x80067518, call(0x800CFE5C), word(0), "the tyres' marks: once a step, not once a picture"),
                       (0x80067520, call(0x800CF3AC), call(gat60["sixty_marks"]), "the same")]
    boot_at = d.find("/CMR2/BOOT.OVR")[0]
    for (path, base), changes in todo.items():
        f = bytearray(d.read(path))
        for a, was, now, why in changes:
            o = a - base
            if was is not None and bytes(f[o:o + len(was)]) != was:
                raise SystemExit("%s %08X is not what we expect (%s)" % (path, a, why))
            f[o:o + len(now)] = now
        if path == race[0]:                      # the pause and result pages and the title of the replay (800ABDC4): every text they write, through our routine
            was, now, n = call(0x80019DF0), call(pri["lowered"] if prim else ours["placed"]), 0
            for a, b in ((0x80061B2C, 0x8006384C), (0x80064160, 0x800649B8), (0x80064B4C, 0x80065764),
                         (0x800ABDC4, 0x800AF058), (0x800AF85C, 0x800B2EC0), (0x800F3C5C, 0x800F43D4), (0x800F44EC, 0x800F68B4)):
                for o in range(a - base, b - base, 4):
                    if f[o:o + 4] == was:
                        f[o:o + 4], n = now, n + 1
            names, now = 0, call(sat["loading"])
            for o in range(0x80067FA4 - base, 0x8006918C - base, 4):
                if f[o:o + 4] == was:
                    f[o:o + 4], names = now, names + 1
            was, now, boxes = call(0x80036394), call(sat["boxed"]), 0
            for a, b in ((0x800B5E4C, 0x800B62C4), (0x800B6C3C, 0x800B75B0), (0x800B7900, 0x800B7DE0)):      # the rally's clock, its places, a time in a box
                for o in range(a - base, b - base, 4):
                    if f[o:o + 4] == was:
                        f[o:o + 4], boxes = now, boxes + 1
            if (n, names, boxes) != (104, 11, 4):
                raise SystemExit("GAME.OVR: %d texts in the pause and result pages, %d in the loading page, %d boxes: expected 104, 11, 4" % (n, names, boxes))
        if path == menu[0]:
            if base + len(f) != MENU_END:
                raise SystemExit("the menu program does not end where we think")
            was, now, n = call(0x80019DF0), call(pat["column"]), 0
            for a, b in ((0x80078FE0, 0x80079B1C), (0x8007A4DC, 0x8007B098), (0x8007BB2C, 0x8007C5BC), (0x8007CFC8, 0x8007DB68),
                         (0x8007E5C8, 0x8007F034), (0x80070A98, 0x80071948), (0x80073BB0, 0x800749EC)):      # five pages of records, two of stages
                for o in range(a - base, b - base, 4):
                    if f[o:o + 4] == was:
                        f[o:o + 4], n = now, n + 1
            if n != 76:
                raise SystemExit("FRONTEND.OVR: %d texts in the pages of records and stages, expected 76" % n)
            more = d.move("/CMR2/INTRO.OVR", SPARE)      # the file after it on the disc makes room, and the one before
            more += d.move("/CMR2/BOOT.OVR", SPARE + more)
            d.begin(path, boot_at)
            f = bytearray(caratteri.menu(bytes(f)))
            caratteri.capitals(f, base)
            d.replace(path, bytes(f) + pages + more_cars + always + (prim or b"") + (sixty or b""), more)
        else:
            d.replace(path, bytes(f))
    print("page of the cars: %d bytes of %d, %d more after the pages" % (len(cars.rstrip(b"\0")), DRAWN_END - DRAWN, len(more_cars)))
    print("records: always %d of %d, resident %d of %d bytes, box %d of %d, corner %d of %d, shared %d of %d, pages %d, panda %d of %d, service %d of %d" % (len(always), NAMES_AT - ALWAYS, len(code), 0x7A4, len(panel), 0x838, len(corner), 0x9E8, len(shared), 0x1C0, len(pages), len(panda), FIGURES_END - FIGURES - 0x20, len(service), 0x11C))
    return pri if prim else None, {**six, **gat60} if sixty else None


def main():
    cambi = {}
    name = NAME
    if "--prova" in sys.argv:
        cambi.update(PROVA)
        name += " (prova)"
    looks = next((a[8:].split(",") for a in sys.argv if a.startswith("--piste=")), [])
    for x in looks:                              # a ninth track: its name on the loading screen and its sky (src/lap.c), its facts (src/pages.c), its drawing memory (src/always.c)
        if x[0] == "9":
            w = PLACES[x]
            compila.EXTRA += ['-DNINTH_NAME="%s"' % x[2:], '-DNINTH_SKY="%s"' % w["sky"], '-DNINTH_PLACE="%s"' % w["place"], "-DNINTH_KM=%d" % w["km"][0], "-DNINTH_HM=%d" % w["km"][1],
                              "-DNINTH_SURF=" + ",".join("{%d,%d}" % s for s in w["surfaces"]), "-DAREA9=%d" % w["area8" if "--mb8" in sys.argv or "--console" in sys.argv and CONSOLE["ram_mb"] == 8 else "area"]]
    compila.EXTRA += ["-DAREA=%d" % int(a[7:]) for a in sys.argv if a.startswith("--area=")]      # the race's two drawing areas, bytes each (108000 as the game has them; src/always.c)
    compila.EXTRA.append("-DCARD=0x%X" % CARD)
    if looks:
        name += " (piste %s)" % " ".join(looks)
    if CONSOLE["ram_mb"] not in (2, 8):
        raise SystemExit("console.json: ram_mb is 2 or 8")
    if "--mb8" in sys.argv or "--console" in sys.argv and CONSOLE["ram_mb"] == 8:
        compila.EXTRA.append("-DMB8")
        name += " (mb8)"
    if "--record" in sys.argv:
        if "--mb8" not in sys.argv or "--senza-record" in sys.argv:
            raise SystemExit("--record: only with --mb8, and not with --senza-record")
        global HIGH_END
        HIGH_END = 0x801C5300                   # then the first lap of src/fantasma.h (G_LOW). the menus' file must stay within MENUS_ROOM (src/scaffale.h). The tables of src/sessanta.c go near the top of memory, its stack goes above SHELF, after the race's program, its place is for src/primati.c
        compila.EXTRA += ["-DRECORD", "-DALL_AT=0x%X" % ALL_AT, "-DSHELF=0x%X" % SHELF, "-DSTACK=0x%X" % (SHELF + 0xA3FE0), "-DTABLES=0x807D5000"]
        name += " (record)"
    if "--sessanta" in sys.argv:
        if "--mb8" not in sys.argv or "--senza-record" in sys.argv:
            raise SystemExit("--sessanta: only with --mb8, and not with --senza-record")
        compila.EXTRA.append("-DSIXTY")
        name += " (sessanta)"
    metres = next((float(a[10:]) for a in sys.argv if a.startswith("--mescola=")), None)
    if metres is not None:
        if not 0 <= metres <= 100 or "--senza-record" in sys.argv:
            raise SystemExit("--mescola: from 0 to 100 metres, and not with --senza-record")
        compila.EXTRA += ["-DMESCOLA=%d" % (metres * 65536), "-DPER_METRE=%d" % (65536 / metres if metres else 0)]      # 0: all of it runs and nothing changes (the control)
        name += " (mescola %g)" % metres
    if "--plain-name" in sys.argv:               # build.py: one disc, one short name
        name = NAME
    os.makedirs(OUT, exist_ok=True)
    out_bin = os.path.join(OUT, name + " (Track 1).bin")
    tmp = out_bin + ".new"
    if os.path.exists(tmp):
        os.unlink(tmp)
    shutil.copyfile(TRACKS_OF[0], tmp)
    os.chmod(tmp, 0o644)
    with open(tmp, "r+b") as f:
        d = Disco(f)
        for path, ours in sorted(cambi.items()):
            d.replace(path, open(os.path.join(ROOT, ours), "rb").read())
        for path, ours in OURS.items():
            new = open(os.path.join(ROOT, ours), "rb").read()
            if ours.split("/")[-1][:7] in ("MOTO_C1", "MOTO_D1", "MOTO_D3", "MOTO_E3"):      # the bike's own code is its piece 11
                code, at = compila.link("moto.c", MOTO_AT, MOTO_SIZE)
                global MOTO_ENTRY; MOTO_ENTRY = at["moto_after"]
                b = bfl.blocks(new); b[11] = code.ljust(MOTO_SIZE, b"\0"); new = b"".join(struct.pack("<I", len(x)) + x for x in b)
                if len(new) > auto.room(ours[-6:-4]) + (auto.EXTRA if ours[-6:-4] == "E3" else 0):
                    raise SystemExit("%s: %d bytes with its code, room for %d" % (ours, len(new), auto.room(ours[-6:-4])))
                print("the two-wheeler's code: %d bytes of %d" % (len(code), MOTO_SIZE))
            d.place(path, new)
        sys.path.insert(0, os.path.join(ROOT, "cars/ancillotti")); import suono
        d.place("/CMR2/SOUNDS/ANC.PPV", suono.build(d.read("/CMR2/SOUNDS/MIN.PPV")))      # the bike's engine
        if "-DRECORD" in compila.EXTRA:
            records_name(d)                       # before the tracks: it looks for a name they change
        for look in looks:
            if "was" in PLACES.get(look, ()):
                rename_track(d, look)
            if look[0] == "9":
                ninth_name(d, look[2:].encode())
        prim = sixty = None
        if "--senza-record" not in sys.argv:
            prim, sixty = records(d, [int(x[0]) for x in looks], next((x for x in looks if x[0] == "9"), None))
        if looks:
            tracks(d, looks, sixty and sixty["sixty_half"])
        if prim or sixty:                         # where the routines and the counters are, for the tests
            if set(prim or ()) & set(sixty or ()) - {""}:
                raise SystemExit("the records by driver and the 60 pictures have a name in common: %s" % (set(prim) & set(sixty) - {""}))
            json.dump({**(prim or {}), **(sixty or {})}, open(os.path.join(OUT, name + ".json"), "w"))
        if sixty:
            stopwatch(d, False)
        print("%d sectors still free, the data track longer by %d" % (sum(b - a for a, b in d.free), getattr(d, "grown", 0)))
        index(d)                                  # the last thing: it holds the places and lengths of all the others
        n = d.written
    os.replace(tmp, out_bin)
    cue = CUE_TEXT
    for i, old in enumerate(TRACKS_OF):
        new = name + " (Track %d).bin" % (i + 1)
        if i:
            shutil.copyfile(old, os.path.join(OUT, new))
        cue = cue.replace('"%s"' % os.path.basename(old), '"%s"' % new)
    out_cue = os.path.join(OUT, name + ".cue")
    open(out_cue, "w").write(cue)
    print("DISCO %s: %d cars added, %d files replaced by a car of ours, %d sectors written (checksums proven on each)" % (out_cue, len(nostre.CARS), len(cambi), n))


if __name__ == "__main__":
    main()
