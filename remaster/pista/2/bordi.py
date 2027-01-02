"""bordi.py <folder of the pictures before>: neve_bordo_a, neve_bordo_b with softer, neutral flecks: under the brighter light of 28/12 the dark lilac
ones read as lines on the snow. Reads the old ones, writes beside itself."""
import os, sys
import numpy as np
from PIL import Image
for n in ("neve_bordo_a", "neve_bordo_b"):
    a = np.array(Image.open(os.path.join(sys.argv[1], n + ".png")).convert("RGB")).astype(float)
    g = a.mean(2)
    f, q = np.fft.fft2(g), [np.fft.fftfreq(s) for s in g.shape]
    broad = np.real(np.fft.ifft2(f * np.exp(-2 * (np.pi * 9) ** 2 * (q[0][:, None] ** 2 + q[1][None] ** 2))))
    d = g - broad
    v = broad + np.where(d < 0, .45, .8) * d
    Image.fromarray(np.clip(np.stack([v] * 3, 2) + (a.mean((0, 1)) - a.mean()) * .5, 0, 255).astype(np.uint8)).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), n + ".png"))
