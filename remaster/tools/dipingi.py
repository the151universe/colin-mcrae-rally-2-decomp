#!/usr/bin/env python3
"""dipingi.py — paints the pictures of the tracks that lean on the disc's own (their light, outlines, where things lie): they are not in this repo, each
one is made here, from YOUR disc. Their names: pista/.gitignore. About a minute.

    CMR2_CUE=<disc.cue> python3 remaster/tools/dipingi.py
"""
import os, shutil, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
run = lambda *a: subprocess.Popen([sys.executable, *a], stdout=subprocess.DEVNULL)


def main():
    subprocess.run([sys.executable, os.path.join(ROOT, "tools/ritagli.py")], check=True)
    at = lambda *p: os.path.join(ROOT, "pista", *p)
    ours = [l.strip().lstrip("/") for l in open(at(".gitignore")) if l.strip() and l[0] != "#"]
    work = {t: run(at("%dr" % t, "disegna.py"), *[os.path.basename(x)[:-4] for x in ours if x.startswith("%dr/" % t)]) for t in range(3, 9)}      # only those: the others are in the repo
    subprocess.run([sys.executable, at("2/suoli.py")], check=True)
    with tempfile.TemporaryDirectory() as d:              # the edges of Sweden's road, softened after
        for n in "ab":
            shutil.copy(at("2/neve_bordo_%s.png" % n), d)
        subprocess.run([sys.executable, at("2/bordi.py"), d], check=True)
    bad = [t for t, p in work.items() if p.wait()]
    if bad:
        raise SystemExit("the painter of track %s stopped" % ", ".join(map(str, bad)))
    lost = [x for x in ours if not os.path.exists(at(x))]
    if lost:
        raise SystemExit("not painted: " + ", ".join(lost))
    print("DIPINGI: every picture is there")


if __name__ == "__main__":
    main()
