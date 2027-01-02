#!/usr/bin/env python3
"""ritagli.py — the arcade tracks' own pictures, cut out of YOUR disc for the painters of pista/: they look at them for where things lie, broad light and outlines.

    CMR2_CUE=<disc.cue> python3 remaster/tools/ritagli.py      -> build/ritagli/<track>/<block>_<texture>.png and raw_<name>.png (names: pista/<track>/voci.tsv)

They are pieces of the game: they live only in build/, which git ignores, and never go anywhere else."""
import os, struct, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bfl, disco, pista
OUT = os.path.join(pista.ROOT, "build/ritagli")


def cut(d, track):
    out, stage = os.path.join(OUT, str(track)), pista.STAGE % track
    os.makedirs(out, exist_ok=True)
    blocks = [bytes(b) for b in bfl.blocks(d.read(stage + ".BFL"))]
    vram = np.zeros((512, 1024), np.uint16)
    for b in bfl.blocks(d.read(stage + ".BTX")):
        _, x, y, w, h = struct.unpack_from("<I4H", b, 8)
        vram[y:y + h, x:x + w] = np.frombuffer(bytes(b), "<u2", w * h, 20).reshape(h, w)
    models = {b: pista.Model(blocks[b]) for b in (0, 5, 4)}
    made = {}
    for (b, i), z in pista.spans(models).items():
        made[b, i] = Image.fromarray(pista.dots(vram, *models[b].tex[i])).crop((z[0], z[1], z[2] + 1, z[3] + 1))
        made[b, i].save(os.path.join(out, "%d_%d.png" % (b, i)))
    for name, w, h, _, where, _, people in pista.voices("%d/voci.tsv" % track):
        if where != ["new"] and not people:
            made[tuple(map(int, where[0].strip("+~").split(":")))].save(os.path.join(out, "raw_%s.png" % name))


if __name__ == "__main__":
    with open(disco.TRACKS_OF[0], "rb") as f:
        for t in range(2, 9):
            cut(disco.Disco(f), t)
    print("RITAGLI: the disc's own pictures of tracks 2-8, in " + OUT)
