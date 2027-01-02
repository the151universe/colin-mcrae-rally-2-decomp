# Daihatsu Terios (J100, first series)
- What: `terios.py` paints `tex/*.png` and builds `terios.glb`. Rebuild: `blender --background --factory-startup --python cars/terios/terios.py` (stops by itself if a corner leaves the grid or a budget is passed).
- Axes: x forward, y left, z up, metres, origin on the ground at mid wheelbase. Written in game units (1 u = 1/32 m), every corner of body and wheels a whole number.
- Sources: photos of real ones, only looked at for shape, colours and sizes. Every picture is painted by the script, none is a photo. The licence plate is invented.
- Colours: body 46,46,71 (lit 60,61,90 and 82,84,114, shade 37,38,56 and 25,25,38); silver 170,168,172 (lit 194,195,204, shade 144,141,144 and 98,96,102).
- `tex/wheel.png` (88x64): the alloy's face is the square x 0-63, y 0-63 (round, clear corners, centre 32,32); the tread is x 64-87, y 0-63.
- Windscreen and rear window ARE the shell there (black frame painted in `vetri`): no double layer. Side windows are holes in the side pictures, with a pane 1 u inside.
- Wheels have no inner face: `tools/auto.py` makes the twin. `leash`: origin = the knot on the spare wheel.
