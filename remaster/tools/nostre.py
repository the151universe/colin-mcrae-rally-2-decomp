"""nostre.py — OUR cars: the one list. Every tool, every test and the C of src/ read a car's place and what is its own from here.

The game has 21 cars, 0-20 (GAME: some are one car in several paints). Ours come after them, in the order of CARS: 21, 22, ... None takes
the place of a car or of a paint. A new one goes at the END of CARS: a number once given never changes, it is in the records.
    tag      the first three letters of its five files on the disc (/CMR2/CARS/<tag>C1.BFL ...): no other car's (the game's are in SLUS D_800491CC)
    column   where its laps are in our table of records, 21 columns wide as on every card there is: a column of a paint, which has no laps
             of its own (a paint's laps are its car's). Still free: 2, 3, 5, 7, 13. 14 and 6 are where the two had them when they sat there
    title    the name one reads
    src      its folder in build/ (tools/panda_esporta.py: the full model there, the lighter copies in <src>-d, -d3, -e, -f)
    glb      the model
    copies   how much of shell and wheels the lighter copies keep
    base     the game's base model it borrows (0-12, SLUS table D_80049160): size, sound, view from inside
    donor    the car of that base model, on the disc: what is not ours yet comes from its files
    wheel_y  metres, height of the wheel centres in car space: the wheels stand where the base model's do
    skins    2 = its file carries a second paint (tools/auto.py YELLOW; src/panda.c)
    absent   objects of the model that are not in the file
    cures    what the shape needs to stand on the game's 3 cm grid (tools/auto.py weld, sink): a model made on that grid needs none
    aerial   what sways on a spring with speed and wind (item 0 of the file, section 3): each one its base in metres in car space (x forward, y up,
             z left; the wheels' middle is at wheel_y), the way it points at rest, its length in metres, its colour (a cord: src/leash.c).
             None = the donor's
    lamps    where its lights shine: x, y, z as the aerials, the way they look (1 ahead), size, the kind in the game's own numbers (0 and 1 brake, 0108 head, 0309 the exhaust's flame). None = the donor's
    liveries the pictures of its other paints, (folder, flat colours that change): only colours, the points are those of the first
    under    materials that go in piece 5 instead of the ones tools/auto.py knows for a car (part_of)
    ready    True = wheel.png is already the game's kind (face 64 x 64, tread beside it): used as it is
"""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PANDA = dict(
    key="PANDA", tag="PAN", column=14, title="Fiat Panda",
    src="panda", glb=os.path.join(ROOT, "cars/panda/panda.glb"),
    copies={"d": "body=0.65,wheel=0.25", "d3": "body=0.62,wheel=0.25", "e": "body=0.25,wheel=0.2", "f": "body=0.14,wheel=0.14"},
    base=8, donor="/CMR2/CARS/CARS4/MIN%s.BFL", wheel_y=-0.36, skins=2,
    absent=("volante", "leva_cambio"),           # too fine for 1/32 m
    cures=("weld", "sink"), aerial=None, ready=False)
TERIOS = dict(
    key="TERIOS", tag="TER", column=6, title="Daihatsu Terios",
    src="terios", glb=os.path.join(ROOT, "cars/terios/terios.glb"),
    copies={"d": "body=1", "d3": "body=1", "e": "body=0.7", "f": "body=0.3"},
    base=11, donor="/CMR2/CARS/CARS4/205%s.BFL", wheel_y=-0.328125, skins=1,
    absent=("leash", ),                          # the surf leash on the spare wheel: not a still shape, it swings (aerial)
    cures=(), aerial=(((-2.17, 0.203, 0.094), (0, -1, 0), 0.65, (226, 240, 40)), ), ready=True)      # the leash: where the model has it, hanging
MOTO = dict(                                     # the motorcycle: the wheels two and two on the middle line, the rest in src/moto.c
    key="MOTO", tag="ANC", column=1, title="Ancillotti 125",
    src="ancillotti", glb=os.path.join(ROOT, "cars/ancillotti/ancillotti.glb"),
    copies={"d": "body=0.8", "d3": "body=0.465", "e": "body=0.4", "f": "body=0.185"},
    base=8, donor="/CMR2/CARS/CARS4/MIN%s.BFL", wheel_y=-0.34375, skins=3,
    absent=(), cures=(), aerial=(), ready=True,
    liveries=(("cars/ancillotti/tex-blu", {"telaio": (150, 150, 154)}), ("cars/ancillotti/tex-rossa", {})),
    lamps=((-1.15, .14, 0, -1, .25, 0xFF0000), (-1.15, .14, 0, -1, .25, 0xFF0001), (.61, .23, .03, 1, .8, 0xFF0108), (.61, .23, -.03, 1, .8, 0xFF0108), (-1.03, -.156, -.22, -1, .25, 0xFF0309)),
    under=("tank_l", "tank_r", "tank_top", "fender", "mask", "seat", "seat_tail", "pouch", "dentro", "targa"))      # in piece 5; the rest in 8
CARS = (PANDA, TERIOS, MOTO)
GAME = 21                                        # the game's own cars
for _i, _c in enumerate(CARS):
    _c["slot"], _c["disc"] = GAME + _i, "/CMR2/CARS/%s%%s.BFL" % _c["tag"]      # its number in the game; its files
ALL = GAME + len(CARS)


def first(car, bases):
    """one car in several paints = its first paint (as first_of() in src/always.c); bases = the game's table D_80049160"""
    return car if car >= GAME else list(bases).index(bases[car])


def column(car, bases):
    """where a car's laps are in the table of records (as column_of() in src/always.c)"""
    return CARS[car - GAME]["column"] if car >= GAME else first(car, bases)


def car_of(record, bases):
    """a number found in a record -> the car it is today (as car_of() in src/always.c): the discs of before 27/12 wrote 14 for the Panda, 6 for the Terios"""
    return next((c["slot"] for c in CARS if c["column"] == record), None) or first(record, bases)


def number(name):
    """"panda", "terios" or a number -> the car's number"""
    return next((c["slot"] for c in CARS if c["src"] == name), None) or int(name)


def flags():
    """the same list for the C: -DPANDA=21 ..., ALL_CARS, and what always.c answers for each of ours"""
    one = lambda key, form: ",".join(form % c[key] for c in CARS)
    return ["-D%s=%d" % (c["key"], c["slot"]) for c in CARS] + ["-DALL_CARS=%d" % ALL, "-DOUR_BASES=" + one("base", "%d"), "-DOUR_COLUMNS=" + one("column", "%d"),
            "-DOUR_FILES=" + one("tag", '"%s"'), "-DOUR_NAMES=" + one("title", '"%s"')]


if __name__ == "__main__":                       # the commands that export the models: python3 tools/nostre.py | bash
    for c in CARS:
        for tail, keep in (("", ""), *c["copies"].items()):
            print("blender -b --factory-startup --python tools/panda_esporta.py -- '%s' build/%s%s" % (c["glb"], c["src"], tail and "-%s %s" % (tail, keep)))
