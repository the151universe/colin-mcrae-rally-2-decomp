# Sources of the pictures of `pista/5r` (Finland, the remaster)
- Every picture: painted by our own code, `disegna.py` (grounds `suoli.py`, fences, halls and boulders `cose.py`, plants `piante.py`) with the brushes of `../2r/tela.py`. No photographs, no fonts, no image generator, nothing from other games.
- The disc's own pictures were used only as a measure, and stay out of the repo: which ground lies where in a cell and its broad light (blurred, `misto` and `come_ref`), sizes and outlines, the middle colour of plants and fences (`come_oggi`). `suoli.py` and `disegna. `tools/ritagli.py` cuts them out of your disc, and every picture that looks at them is painted on your computer by `tools/dipingi.py`: those pictures are not in this repo.
- The painter: `pista/5r/disegna.py [name...]`, after `tools/ritagli.py`.
- Not painted here (KEEP in `voci.tsv`): the people, the sponsors' banners, towers, arches and boards.
- The sky, `orizzonte.png`, `nubi.png`, `nubi_basse.png`: painted from nothing by our own code, `python3 tools/cielo.py laghi`. No photographs; hills, lake and cottages are invented.
