#!/usr/bin/env python3
"""sfondo.py — the skyline behind the menus (src/sfondo.c), worked out at build time into build/sfondo.h.

hills: invented, HILL directions, 4 distances, the nearest the tallest."""
import os
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HILL = 256
BANDS = ((6.5, 11, 3), (5.5, 9, 4), (5.5, 7, 5), (5.5, 6, 6))      # middle height, swing (degrees), how many big humps all around


def hills():
    """[4 distances][HILL]: how high the ground stands over the eye, in degrees, all around"""
    r, a, out = np.random.default_rng(151), np.arange(HILL) * 2 * np.pi / HILL, []
    for middle, swing, humps in BANDS:
        line = sum(r.uniform(.6, 1) / k * np.sin(k * humps * a / 2 * 2 + r.uniform(0, 2 * np.pi)) for k in range(1, 8))
        out.append(middle + swing * line / abs(line).max())
    return np.array(out)


def header():
    h = np.clip((hills() * 10).round(), -300, 400).astype(int)
    print("sfondo: hills %s degrees" % ", ".join("%.0f to %.0f" % (l.min() / 10, l.max() / 10) for l in h))
    return "#define HILL %d\nstatic const s16 hills[4][HILL] = {%s};\n" % (HILL, ",\n".join("{%s}" % ",".join(map(str, l)) for l in h))


def make(): open(os.path.join(ROOT, "build/sfondo.h"), "w").write(header())


if __name__ == "__main__": make()
