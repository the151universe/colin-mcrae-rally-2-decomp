"""banco.py: the ploughed bank of snow along the road (banco.png, 128x32), painted by code: a ragged row of lumps, bright on top, grey in
the hollows, melting into the ground below. Tiles left-right (one panel is about 10 m long and 1 m high)."""
import os
import numpy as np
from PIL import Image
W, H = 128, 32
rng = np.random.default_rng(22)
x, y = np.meshgrid(np.arange(W), np.arange(H))
top = 7 + 2.2 * np.sin(2 * np.pi * (x[0] / W * 2 + .1)) + 1.6 * np.sin(2 * np.pi * (x[0] / W * 5 + .4)) + 1.0 * np.sin(2 * np.pi * (x[0] / W * 11 + .7))
high = np.full((H, W), -9.)
for _ in range(110):                                # lumps: half balls, seen from the front, the nearest wins
    cx, cy, r = rng.random() * W, 0, 2.2 + rng.random() ** 2 * 5
    cy = top[int(cx)] + r * .7 + rng.random() * 20
    dx = (x - cx + W / 2) % W - W / 2
    q = 1 - (dx / (r * 1.7)) ** 2 - ((y - cy) / r) ** 2
    high = np.where(q > 0, np.maximum(high, np.sqrt(np.maximum(q, 0)) * r + cy * .25), high)
full = high > -9
h = np.where(full, high, 0)
up = np.roll(h, -1, 0) - np.roll(h, 1, 0)
side = np.roll(h, -1, 1) - np.roll(h, 1, 1)
v = 206 + 15 * np.clip(up, -3, 3) + 6 * np.clip(side, -3, 3) + rng.normal(0, 3, (H, W)) - np.clip(y - 16, 0, 16) * 1.1
v = np.clip(v, 128, 250)
a = full | (y > top[None] + 5)
v = np.rint(v / 255 * 31) * 255 // 31                # pure greys: the console has 32 levels a colour, a tint this faint turns lilac and yellow
rgb = np.stack([v, v, v], 2)
Image.fromarray(np.dstack([np.clip(rgb, 0, 255), np.where(a, 255, 0)]).astype(np.uint8)).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "banco.png"))
