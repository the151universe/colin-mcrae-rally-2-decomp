# Sources of the pictures of `pista/7r` (Kenya, the remaster)
- Grounds (`suoli.py`) and things (`cose.py`: fences, tape, drums, huts, cars, animals, boulders): painted by our own code, `disegna.py`, with the brushes of `../2r/tela.py`. No photographs, no fonts, no image generator, nothing from other games.
- The disc's own pictures were used only as a measure, and stay out of the repo: which ground lies where in a cell and its broad light (blurred), sizes, middle colours (`come_oggi`), the outline of the two antelopes and the zebras (`sagoma`), the broad light and hue of the boulders and the animals (blurred: `tinte`, `lume`). `tools/ritagli.py` cuts them out of your disc, and every picture that looks at them is painted on your computer by `tools/dipingi.py`: those pictures are not in this repo.
- The painter: `pista/7r/disegna.py [name...]`, after `tools/ritagli.py`. The number plate is invented.
- Not painted here (KEEP in `voci.tsv`): the people, the sponsors' banners, arches and boards.
- Plants (`piante.py`): drawn by our own code on `../2r/tela.py`; of the disc's pictures only measures are used: outline, blurred light and hue. No picture from outside.
- The sky, `orizzonte.png`, `nubi.png`, `nubi_basse.png`: painted from nothing by our own code, `python3 tools/cielo.py savana`. No photographs; hills, plain and huts are invented.
