"""neve.py — the falling snow of a redrawn track (src/neve.c) put in its sky file, while the disc is made (tools/disco.py): the code at the end of the
first block, where src/gancio.c looks for its mark, and the pictures of the flakes in a corner of the clouds' picture that the clouds leave empty.
build/pista/<look>/*.HZB stays as tools/pista.py wrote it: whoever redraws the clouds must leave FREE of block 14 empty (checked here)."""
import struct
import numpy as np
import pista
MARK = 0x4E455645                            # src/neve.h
SEEN = 2 * 24                                # two Seen
FREE = 64, 96, 64, 16                        # u, v, width, height: page 0E, 16 colours
TABLE = 960 >> 4 | 254 << 6                  # the clouds' table: 0 nothing, 1-15 from black to white, added to what is behind


def flakes():
    """4 pictures of 16x16: two flakes, soft at the edge, the second uneven; two puffs of powder"""
    y, x = (np.mgrid[0:64, 0:64] + .5) / 32 - 1
    out = []
    for k in range(4):
        r = np.hypot(x, y)
        a = np.arctan2(y, x)
        if k == 0:
            q = np.clip((1 - r) * 2.6, 0, 1)
        elif k == 1:
            q = np.clip((1 - r * (1 + .16 * np.cos(3 * a + .5) + .1 * np.cos(5 * a))) * 2.4, 0, 1)
        else:
            g = np.random.default_rng(k).random((8, 8)).repeat(8, 0).repeat(8, 1)
            q = np.clip(1 - r, 0, 1) ** 1.2 * (.45 + .6 * g)
        out.append(np.rint(q.reshape(16, 4, 16, 4).mean((1, 3)).clip(0, 1) * 15))
    return np.concatenate(out, 1).astype(np.uint8)


def clouds(low, high):
    """only the turning clouds, for a sky where nothing falls: what tools/cielo.py puts at the end of the first block. low, high: how far the two decks go, in C,
    from the race's count of steps `time` (30 a second; 4096 = once round)"""
    code = pista.anywhere("neve.c", ["-DONLY_CLOUDS", "-DLOW=" + low, "-DHIGH=" + high])
    return code + struct.pack("<2I", len(code) + 4, MARK)


def snow(hzb, half=None):
    """half: where src/cancello60.c says that a picture is the one between two steps (tools/disco.py --sessanta)"""
    b, o = [], 0
    while o < len(hzb):
        n, = struct.unpack_from("<I", hzb, o)
        b.append(bytearray(hzb[o + 4:o + 4 + n]))
        o += 4 + n
    u, v, w, h = FREE
    n, = struct.unpack_from("<I", b[14], 8)
    if struct.unpack_from("<4H", b[14], 8 + n + 4) != (896, 0, 32, 128):
        raise SystemExit("neve.py: block 14 of the sky file is not the left half of the clouds")
    p, first = flakes(), 8 + n + 12
    for j in range(h):
        at = first + 64 * (v + j) + u // 2
        if any(b[14][at:at + w // 2]):
            raise SystemExit("neve.py: the clouds are not empty where the flakes go (block 14, u %d v %d, %dx%d)" % FREE)
        b[14][at:at + w // 2] = bytes(p[j, 0::2] | p[j, 1::2] << 4)
    code = pista.anywhere("neve.c", ["-DHALF=0x%X" % half] if half else [])
    b[0] += bytes(-len(b[0]) % 4) + code + bytes(SEEN) + struct.pack("<3I", u | v << 8 | TABLE << 16, len(code) + SEEN + 8, MARK)
    print("snow: %d bytes in the sky file" % (len(code) + SEEN + 12))
    return b"".join(struct.pack("<I", len(x)) + bytes(x) for x in b)
