"""palo.py: the snow pole at the roadside (palo.png, 32x64), painted by code: a thin red-orange stake with a reflecting band, a cap of snow on
top and a little heap at its foot. In the world it is 0.9 m wide and 1.8 m high, so the stake is about 11 cm."""
import os
import numpy as np
from PIL import Image
W, H = 32, 64
im = np.zeros((H, W, 4), np.uint8)
for y in range(5, 62):
    for x, c in zip(range(14, 18), ((236, 92, 40), (222, 64, 30), (196, 46, 24), (140, 30, 20))):
        im[y, x] = (*c, 255)
im[14:21, 14:18] = [(250, 250, 250, 255), (232, 236, 244, 255), (232, 236, 244, 255), (170, 180, 200, 255)]
im[27:29, 14:18] = (40, 30, 30, 255)
for y, (x0, x1) in zip(range(2, 7), ((14, 17), (13, 19), (12, 19), (12, 20), (13, 19))):
    im[y, x0:x1] = (250, 250, 252, 255)
im[6, 13:19] = (150, 164, 190, 255)
for y in range(57, 64):
    r = (y - 56) * 1.6 + 1
    for x in range(W):
        if abs(x - 15.5) < r:
            im[y, x] = (246, 248, 252, 255) if x < 15.5 + r * .3 else (176, 188, 210, 255)
Image.fromarray(im).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "palo.png"))
