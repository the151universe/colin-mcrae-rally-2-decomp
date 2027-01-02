#!/usr/bin/env python3
"""suono.py — the voice of the Ancillotti: a 125 with one cylinder and two strokes, made here from nothing. No recording is used; it is what such an engine does, a bang at every turn through an expansion pipe.

    python3 cars/ancillotti/suono.py [wav]      # build/suono/ANC.PPV (tools/disco.py writes it on the disc) and, with wav, a run up and down through the gears to listen to: build/suono/prova.wav

A car's sound file (SLUS/800278DC) is a head of tables, then the samples. The numbers 0-12 are the engine's: 0,1 low revs, 2,3 off the throttle, 5,6 on it (the first of each heard from the car, the second from
outside), 4 the gears' whine, 7-12 the bangs. The rest (hits, beeps) is the same in every car: ours starts from the Mini's file, keeps all that, and puts six loops of its own after it. The game turns revs into pitch
with one curve for all cars (GAME D_800D73A8, D_800D73FC, D_800D7590): note 60 = the loop as it is, at 5,500 of the game's revs (2,000-8,500), and 2,000 for the first two."""
import os, struct, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, "tools"))
OUT = os.path.join(ROOT, "build/suono"); HEAD, OWN = 676, 71392                  # where the samples start; from here on they are the engine's own
FILTERS = ((0, 0), (60, 0), (115, -52), (98, -55), (122, -60))
RATE = lambda note: 44100 * 2 ** ((60 - note) / 12)
#        number: turns a second at note 60, seconds, dull (0-1), how often a bang is weak, loudness
LOOPS = {0: (41, .72, .25, .30, 6500), 1: (41, .72, .60, .30, 9500), 2: (84, .80, .30, .45, 6000), 3: (84, .80, .65, .45, 8000), 5: (84, .95, .05, .04, 8500), 6: (84, .95, .35, .04, 10500)}


def loop(turns, seconds, dull, weak, loud, rate, seed):
    """a whole number of turns, long a whole number of blocks: the end runs into the start"""
    rng = np.random.default_rng(seed); n = int(seconds * rate / 28) * 28; bangs = round(n * turns / rate); x = np.zeros(n)
    t = np.arange(int(.045 * rate)) / rate
    for k in range(bangs):
        a = rng.uniform(.25, .5) if rng.random() < weak else rng.uniform(.88, 1.08)
        at = (k + rng.normal(0, .012)) * n / bangs; first = int(np.ceil(at)); s = t + (first - at) / rate
        one = 1.5 * np.exp(-s / .0016) - 1.05 * np.exp(-s / .0042)                 # the port opens; the pipe sucks back
        for hz, tau, gain in ((185, .011, .55), (430, .0075, .75), (820, .005, .7), (1430, .0032, .55), (2500, .002, .4), (4100, .0012, .25)):       # the pipe and the silencer ring
            one = one + gain * np.exp(-s / tau) * np.sin(2 * np.pi * hz * s + .4)
        one = one + .5 * rng.normal(0, 1, len(s)) * np.exp(-s / .003)              # the gas
        np.add.at(x, (first + np.arange(len(s))) % n, a * one)
    f = np.fft.rfft(x); hz = np.fft.rfftfreq(n, 1 / rate)
    f *= 1 / np.sqrt(1 + (hz / (6500 * (1 - dull) + 700 * dull)) ** 2) * (hz > 25)      # dull = from behind the bodywork of the air
    x = np.fft.irfft(f, n); x = np.tanh(x / x.std() * .75)
    return x / x.std() * loud


def pack(x, looped=True):
    """samples -> the console's blocks of 16 bytes (28 samples). The block the loop comes back to leans on nothing before it"""
    out, a, b = bytearray(), 0., 0.; n = len(x) // 28
    for k in range(n):
        w, best = np.clip(x[28 * k:28 * k + 28], -30000, 30000), None
        for fi, (f0, f1) in enumerate(FILTERS if k > 2 else FILTERS[:1]):
            p, q, top = a, b, 0.
            for v in w: top = max(top, abs(v - (p * f0 + q * f1) / 64)); p, q = v, p
            s0 = int(np.clip(np.floor(np.log2(7 * 4096 / max(top, 1))), 0, 12))
            for s in {s0, min(s0 + 1, 12)}:
                p, q, e, code = a, b, 0., []
                for v in w:
                    guess = (p * f0 + q * f1) / 64; c = int(np.clip(np.round((v - guess) * (1 << s) / 4096), -8, 7)); d = float(np.clip(guess + c * 4096 / (1 << s), -32768, 32767))
                    e += (d - v) ** 2; code.append(c & 15); p, q = d, p
                if best is None or e < best[0]: best = e, fi, s, code, p, q
        _, fi, s, code, a, b = best
        out += bytes((fi << 4 | s, 3 if k == n - 1 else 6 if k == 2 else 2 if k else 0)) + bytes(code[i] | code[i + 1] << 4 for i in range(0, 28, 2))
    return bytes(out)


def unpack(k):
    a = b = 0.; o = []
    for j in range(0, len(k), 16):
        f0, f1 = FILTERS[k[j] >> 4]
        for x in k[j + 2:j + 16]:
            for c in (x & 15, x >> 4): v = (c - 16 if c > 7 else c) * 4096 / (1 << (k[j] & 15)) + (a * f0 + b * f1) / 64; b, a = a, v; o.append(v)
    return np.array(o)


def build(mini):
    """the Mini's file -> ours"""
    size = struct.unpack_from("<I", mini, 32)[0]; tones = list(struct.unpack_from("<89I", mini, 36))
    if struct.unpack_from("<I", mini, 28)[0] != HEAD or len(mini) != HEAD + size or any(t & 0x7FFFF > OWN and i > 12 for i, t in enumerate(tones[:88])): raise SystemExit("suono.py: this is not the Mini's file as we know it")
    quiet = tones[7] & 0x7FFFF; end = min(t & 0x7FFFF for t in tones[:13] if t & 0x7FFFF > quiet); data = bytearray(mini[HEAD:HEAD + end])      # no bangs in the Mini's file: an empty sample, kept
    for i, (turns, seconds, dull, weak, loud) in LOOPS.items():
        note = tones[i] >> 19 & 0xFF; k = pack(loop(turns, seconds, dull, weak, loud, RATE(note), 125 + i)); tones[i] = tones[i] & ~0x7FFFF | len(data); data += k
    head = bytearray(mini[:HEAD]); struct.pack_into("<89I", head, 36, *tones); struct.pack_into("<I", head, 32, len(data))
    if len(data) > size: raise SystemExit("suono.py: %d bytes, the Mini's has %d" % (len(data), size))
    return bytes(head + data)


def listen(ppv, to):
    """what the game would mix from outside: idle, four gears, off the throttle"""
    import wave
    tones = struct.unpack_from("<13I", ppv, 36); one = {}
    for i in (1, 3, 6):
        k = ppv[HEAD + (tones[i] & 0x7FFFF):]; n = next(j for j in range(0, len(k), 16) if k[j + 1] & 1) + 16; one[i] = unpack(k[:n]), RATE(tones[i] >> 19 & 0xFF)
    R = 44100; revs = np.concatenate([np.full(R, 2000.)] + [np.linspace(a, 8300, int(R * s)) for a, s in ((2200, 1.1), (4800, 1.2), (5600, 1.5), (6100, 1.9))] + [np.linspace(8300, 2400, 2 * R), np.full(R // 2, 2000.)])
    on = np.zeros(len(revs)); on[R:int(R * 6.7)] = 1; on = np.convolve(on, np.ones(1500) / 1500, "same")
    ramp = 48 + (revs - 2200) * 22.9 / 6300; idle = np.clip((3000 - revs) / 700, 0, 1); y = np.zeros(len(revs))
    for i, note, gain in ((1, 60 + (revs - 2000) * .003, .8 * idle), (3, ramp, .62 * (1 - on) * (revs > 2200)), (6, ramp, on * (revs > 2200))):
        s, r = one[i]; at = np.cumsum(2 ** ((note - 60) / 12) * r / R) % len(s); y += gain * np.interp(at, np.arange(len(s)), s)
    w = wave.open(to, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((y / abs(y).max() * 29000).astype("<i2").tobytes()); w.close()


if __name__ == "__main__":
    import disco
    d = disco.Disco(open(disco.TRACKS_OF[0], "rb")); os.makedirs(OUT, exist_ok=True)
    mini = d.read("/CMR2/SOUNDS/MIN.PPV"); new = build(mini); open(os.path.join(OUT, "ANC.PPV"), "wb").write(new); print("ANC.PPV: %d bytes, the Mini's %d" % (len(new), len(mini)))
    if "wav" in sys.argv: listen(new, os.path.join(OUT, "prova.wav"))
