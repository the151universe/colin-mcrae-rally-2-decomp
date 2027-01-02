# Sources of the pictures of `pista/4r` (Australia, the remaster)
- Every picture: painted by our own code, `disegna.py` (grounds `suoli.py`, things `cose.py`, plants `piante.py`) with the brushes of `../2r/tela.py`. No photographs, no fonts, no image generator, nothing from other games.
- The disc's own pictures were used only as a measure, and stay out of the repo: where bush, grit and the road's edge lie in a cell (blurred), broad light, sizes and outlines; the green of the grounds follows its blurred colour (`verdeggia`), that of plants, fences and bus its middle colour (`come_oggi`). `suoli.py` and `disegna. `tools/ritagli.py` cuts them out of your disc, and every picture that looks at them is painted on your computer by `tools/dipingi.py`: those pictures are not in this repo.
- Names on banners and boards are invented: OUTBACK, ROO 151, NEXT 15 KM, FIRE DANGER; number plate 151. No real brand.
- The painter: `pista/4r/disegna.py [name...]`, after `tools/ritagli.py`.
- Not painted here: the people.
- The sky, `orizzonte.png`, `nubi.png` (the larger heaps overhead), `nubi_basse.png` (the small ones far away): painted from nothing by our own code, `python3 tools/cielo.py outback`. No photographs; the plain, its flat hills, wind pumps and tanks are invented.
