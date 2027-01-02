"""piste.py — what tools/pista.py and tools/piante.py must know of each arcade track: which of its pictures are road, grass, woods, rails, and
which of its pieces are trees and people. Numbers are the disc's own.

art       folders of the pictures, the first that has one wins (inside pista/)
crowd     folder of the people, <group>_<frame>.png: the first group takes the place of the first picture marked "people" in the list, and so on;
          groups in excess become new kinds, spread among the places of the others
road dry  pictures of the ground (block 0): the road; where plants take their dry colours
grass     where plants may stand
woods     pictures of block 5 that are flat woods -> the pieces of block 4 that may stand before them
stops     how far block 5's pictures are rails, fences, walls, tape: what hides the ground behind
panel     block 5: picture -> metres a panel should be; rail: which of them are a left end, a middle, a right end
sway      pieces of block 4 that are trees -> how far their top goes, in 1/32 (12 m high: 10 = 30 cm). Those that can be knocked down stay still
free      pieces of block 4 a plant may stand in front of (trees); before all the others, nothing
bush      the piece that stands alone on steep slopes, its sizes, its least light
most      low plants + twice the trees and people in 3 x 3 map squares: six cars keep 30 pictures a second
village   white houses, a chapel, dry-stone walls (their order, metres apart, off the road, tried out from its middle; how many runs of wall, how far apart) and the sides cut from their pictures
clear     pictures of the big things (block 5: the sponsors' banners) that no low plant may hide from the road, nor stand within two metres of
sight     metres: from so far on no low plant hides a dot of the pictures of clear from a car that comes
walls     pictures of solid walls: no low plant stuck through a rail or a wall (turned along it, or left out), none in the nine metres behind these
whole     none of our trees cut upright along the slabs of a painted wood: moved so many metres at most (True: six), or left out (tools/piante.py, cutter)
thin      share of the low plants left out everywhere, where memory is short (64 bytes a plant, 56 a piece of them; six cars must keep ~70 KB free)
cell      metres of a piece of low plants (16 if not said): a whole number of them in a map square (64); longer = fewer pieces, less memory
light     the light painted on the ground (tools/piante.py, shade): sun = where it stands, degrees from x to z; high = degrees above the ground; lift =
          power on today's light (under 1 = lighter middle tones); cast, foot = how much the shadow and the foot of a tree take away; road = the
          driven snow; crown, bank = its middle and the snow beside it; car = how dark the car goes (of 31); tops, roots = the flat woods; trees = pieces that throw a shadow
fewer     share of the new trees left out (24 bytes each)
horizon   False = the disc's own sky, though the folder has another
sizes     of the new trees, against today's (each size of each tree costs about 100 bytes)
moving    how many groups of people move (the first ones; the others stand still and cost nothing)
bank      a bank of ploughed snow on the seam between these two pictures of the ground (the second is the far one): metres high, metres it leans
skip      of the people's frames keep one every so many (2,048 bytes each), each shown as many times longer
half      share left out around the starting grid
lone      young firs alone on the open snow: share of the places where a shrub would stand, their sizes against the trees of the woods
poles     snow poles along the road (picture "palo"): metres between two on one side, metres outside the edge
fair      around the people: bunting, a fire in a drum, a parked snowmobile (pictures bandierine, falo, motoslitta)
cielo     the sky of tools/cielo.py: dome colours, horizon, clouds, sun glow
neve      it snows: tools/neve.py, src/neve.c (put in the sky file while the disc is made)
vista     how far one sees, on 8 MB of memory only (src/vista.c): metres of the far limit at most, how many lines of the television a picture may take
          (526 = 1/30 s), how wide around the eye the low plants are drawn, the haze's colour (0xBBGGRR: what lies behind the woods as they come out)
marks     False = the marks on the disc's route that shorten the view to 100 or 120 m are taken off (tracks 1, 5, 6, 8 have some); vista needs it
cold      start of a picture's name -> how blue its darker dots turn (snow in the sun has blue shadows; 1 = fully)
near      where plants must go ("most", 255 a map square) those farthest from the road go first
tight     True = the flat pictures fill the last row of page 0x0D first, so the tall ones find whole blocks (a sixth group of people in France)
broad     metres: a place of one person of the disc is made so wide for a whole group (tools/pista.py, alive)
crisp     start of a picture's name -> how much stronger its grain and lumps (tools/pista.py, crisp; the longest start wins), same middle light

LOOKS: another look of a track, to choose between ("<track>-<name>": only what differs; tools/pista.py <track> <name>, disc --piste=<track>-<name>).
"""
TRACKS = {
    1: dict(name="Italy", sky="ITALY", list="voci.tsv", art=("A",), crowd="gente",
            road={0, 3, 4, 26}, dry={23, 24, 25, 29, 30}, grass={1, 2, 20, 21, 22, 23, 24, 25, 27, 28, 29, 30},
            woods={19: (11, 12, 6, 5), 20: (11, 12, 5, 6), 21: (14, 15, 6, 4, 11), 22: (14, 15, 6, 4, 11), 23: (4, 16, 14, 4)},
            stops=set(range(19)), panel={15: 4.0, 16: 4.0, 17: 4.0, 18: 4.0}, rail={15: "sin", 16: "mid", 17: "des"},
            sway={4: 5, 5: 8, 6: 7, 8: 6, 9: 8, 10: 6, 11: 10, 12: 9, 14: 6, 15: 8, 16: 7, 19: 6, 20: 6, 21: 5, 22: 7},
            free=set(range(4, 24)), bush=(21, (.3, .4, .5, .6), 5), most=900, half=.5),
    2: dict(name="Sweden", sky="SWEDEN", list="2/voci.tsv", art=("2",), crowd="gente-inverno",
            road={0, 1, 5, 6} | set(range(10, 20)), dry=set(), grass={2, 3, 4, 20},
            woods={4: (1, 5, 12, 3, 6), 5: (5, 1, 0, 12, 6)},
            stops={0, 1, 2, 3, 6, 7, 8, 9, 10, 11}, panel={0: 5.0, 1: 5.0, 3: 4.0}, rail={},
            sway={0: 5, 1: 5, 5: 5, 6: 5, 11: 9, 12: 8, 13: 5, 14: 5, 15: 5, 18: 7, 30: 5},
            free=set(range(19)) | {24, 30, 32, 33, 34, 35, 36, 39, 40, 44, 45, 49, 50, 51, 66}, bush=(66, (1.2, 1.5, 1.8, 2.2), 5), most=900, half=.5, horizon=False, thin=.968, cell=64.0, skip=2, moving=2, fewer=.55, sizes=(.65, .85, 1.05),
            bank=dict(seam=(2, 3), high=1.5, lean=1.7),
            light=dict(sun=90, high=25, lift=.38, cast=.74, foot=.3, road=.8, crown=1.1, bank=.3, car=12, tops=1.1, roots=.7, trees={0, 1, 2, 3, 4, 5, 6, 8, 15, 39})),
    # Greece: classes from the disc's own surface codes (block 1's bytes: 3-12 the two roads and their edges, 21 22 32 fields, 25 scrub, 27 bare earth, 38-40 scrub
    # thinning out; out of "grass": 30 45 rock, 31 cut banks). Its woods are few (picture 0); 1-4 are hedges 4 m high on the slopes, 20-30 m from the road
    3: dict(name="Greece", sky="GREECE", list="3/voci.tsv", art=("3",), crowd="gente",
            road=set(range(20)), dry={20, 21, 24, 29, 30, 37, 38, 39, 46, 59, 60}, grass=set(range(20, 28)) | set(range(29, 47)) | {58, 59, 60},
            woods={0: (17, 18, 19, 20, 21, 22), 1: (14, 15, 16, 14, 17), 2: (14, 15, 16, 15, 18), 3: (14, 15, 16, 14, 19), 4: (14, 15, 16, 15, 21)},
            stops={5, 6, 7}, panel={5: 5.0}, rail={},
            sway={14: 2, 15: 2, 16: 2, 17: 6, 18: 6, 19: 6, 20: 6, 21: 9, 22: 9},          # all solid, none can be knocked down
            free=set(range(14, 23)), bush=(15, (.7, .9, 1.1, 1.4), 5), most=900, half=.5, fewer=.5),
    # Australia: classes from the surface codes again: 2 the road; 83 (surface 26) the red earth and every patch of scrub on it, 25 and 33 the scrub itself; out of
    # "grass": 8-10 the cut banks (codes 157 and 29), 6 the furrowed earth on slopes. No piece of its block 4 has a collision shape: walls stop the car, trees do not
    4: dict(name="Australia", sky="AUS", list="4/voci.tsv", art=("4",), crowd="gente",
            road=set(range(27, 33)), dry={5, 11, 12, 13} | set(range(21, 27)), grass=set(range(6)) | set(range(11, 27)),
            woods={5: (24, 25, 24, 22, 21), 6: (35, 29, 34, 24, 32), 7: (30, 32, 34, 36), 8: (30, 32, 34, 36), 9: (30, 32, 34, 36), 10: (30, 32, 34, 36, 29), 11: (29, 35, 32, 36, 21), 12: (29, 35, 32, 36, 21)},
            stops={0, 1, 2, 3, 4, 13, 14}, panel={0: 5.0, 2: 5.0, 3: 5.0}, rail={},
            sway={**{i: 2 for i in range(11, 21)}, 21: 5, 22: 5, 23: 4, 24: 6, 25: 5, 26: 2, 27: 2, 28: 2, **{i: 9 for i in range(29, 37)}, 31: 11, 33: 10, **{i: 5 for i in range(37, 42)}, 42: 11},
            free=set(range(11, 43)), bush=(13, (.7, .9, 1.1, 1.4), 5), most=900, half=.5, fewer=.5),
    # Finland: classes from the surface codes: 13 the grey road, 19 the pinkish one; 21 22 26 48 grass and earth beside it, 46 47 the forest floor, 32 37 mown fields;
    # out of "grass": 14 25 34 35 rocks, 36 37 40 41 banks (codes 5, 45), 38 42 planks and the yard (0), 39 47-49 the lake and its shores (59, 26). Trees with a
    # collision shape (3 5 8 11 13 14 37) have a twin without one: only the twins are planted
    5: dict(name="Finland", sky="FINLAND", list="5/voci.tsv", art=("5",), crowd="gente",
            road={0, 1, 2, 44, 45, 46}, dry={4, 5, 8, 11, 12, 13, 15, 17, 18, 19, 20, 24, 26, 27}, grass=set(range(3, 14)) | set(range(15, 25)) | set(range(26, 34)),
            woods={0: (10, 15, 12, 6, 38), 1: (38, 6, 7, 10, 18), 2: (18, 17, 21, 23, 10), 3: (23, 18, 17, 20, 22), 4: (18, 23, 22, 19, 17), 5: (0,), 6: (0,), 7: (0,), 11: (10, 15, 12, 10, 38), 12: (10, 15, 12, 10, 38)},
            stops={8, 9, 10, 13, 14, 15, 16, 17, 18}, panel={8: 5.0, 10: 5.0, 18: 5.0}, rail={},
            sway={0: 2, 2: 4, **{i: 10 for i in (3, 4, 5, 6, 7, 8, 37, 38)}, **{i: 7 for i in range(9, 17)}, **{i: 9 for i in range(17, 24)}, 32: 9, 39: 11, 40: 9, 41: 9, 42: 8},
            free=set(range(24)) | {32} | set(range(37, 43)), bush=(0, (.7, .9, 1.1, 1.4), 5), most=900, half=.5, fewer=.5),
    # France: classes from the surface codes: 25 the asphalt (0-5; 1 = the upright sides of the road on banks and bridges); 21 the grass, 33 34 26 grass and earth under the
    # woods, 35 grass and gravel, 29 28 the beige lay-bys; out of "grass": 6 7 16 17 (codes 81 209) cut banks, 8 9 18-20 30 31 42 (45 173) walls and rock, 38 39 41 slabs of
    # rock, 22 23 25-29 gravel, 43 a wall. Nothing of its block 4 has a collision shape. Its people are single and stay the disc's own ("KEEP" in the list)
    6: dict(name="France", sky="FRANCE", list="6/voci.tsv", art=("6",), crowd="gente",
            road=set(range(6)), dry={15, 21, 24} | set(range(32, 38)), grass={10, 11, 12, 13, 14, 15, 21, 24, 40} | set(range(32, 38)) | {44, 45, 46, 47},
            woods={11: (0, 1, 2, 1, 3), 12: (4, 3, 4, 2, 6), 13: (6, 7)},
            stops=set(range(10)) | set(range(14, 23)), panel={1: 5.0, 2: 5.0, 3: 5.0, 6: 5.0}, rail={},
            sway={0: 2, 1: 2, 2: 5, 3: 5, 4: 7, 5: 4, 6: 5, 7: 6, 28: 4, 29: 4, 70: 5, 71: 5},
            free=set(range(8)) | set(range(28, 72)), bush=(0, (.7, .9, 1.1, 1.4), 5), most=900, half=.5, fewer=.5),
    # Kenya: classes from the surface codes: 27 (code 93, 92) the road, 0 1 golden, 2 brown, 7 8 between them, 20 21 where it widens; 1 (17, 72) its laterite shoulders 3-6; 4 the
    # savanna, 15 16 olive, 13 14 straw, 17-19 between them; out of "grass": 9-12 22 (surface 12) the cut banks. Trees with a collision shape have a twin without one: only
    # the twins are planted. No mark on its route shortens the view. Its people are groups, a picture each, and stay the disc's own until ours are drawn ("KEEP" in the list).
    # Before the thickets (0-3, 4 m high) mostly bushes, a tree in five to seven: it must stay an open savanna
    7: dict(name="Kenya", sky="KENYA", list="7/voci.tsv", art=("7",), crowd="gente",
            road=set(range(9)) | {20, 21}, dry={13, 14, 17, 18, 19}, grass=set(range(13, 20)),
            woods={0: (21, 22, 25, 8, 31), 1: (21, 22, 24, 25, 23, 8, 3), 2: (22, 21, 23, 25, 24, 10, 46), 3: (22, 21, 25, 3, 32), 4: (6, 9, 27, 28, 26), 5: (28, 27, 9, 6, 26)},
            stops=set(range(6, 12)), panel={6: 5.0, 7: 5.0, 8: 5.0}, rail={},
            sway={**{i: 6 for i in (1, 3, 5, 8, 10, 12, 14, 55)}, **{i: 9 for i in (2, 6, 7, 9, 27, 28, 30, 44, 48, 49, 50, 59, 63)}, **{i: 7 for i in (11, 26, 29, 45, 57, 62)}, **{i: 4 for i in (31, 32, 46, 54, 60, 61)}},
            free=set(range(38)) | set(range(44, 58)) | set(range(59, 64)), bush=(21, (.7, .9, 1.1, 1.4), 5), most=900, half=.5),
    # United Kingdom: classes from the surface codes: 20 the brown track (5 10), 0 the grey lane (6 7 8); 21 grass and every verge (0-4 9 29), 19 grass with a dark ditch (22-25),
    # 23 the two sown fields (20 21), 59 the ford (26); out of "grass": 22-25 the ditches, 27 28 19 the beige yard, 18 tops of walls, 30 log steps, 11-17 the ivy walls, 31-38 church and
    # timber house. One tree (125) has a collision shape and is left as it is. Every wall and fence stops the car (stops); 24-26 are crowns of trees that hang over the walls.
    # No "fewer", "thin", "panel": it is made for 8 MB, and its walls (a picture = 10 m) get pictures twice as wide instead of twice the triangles
    8: dict(name="United Kingdom", sky="UK", list="8/voci.tsv", art=("8",), crowd="gente",
            road={5, 6, 7, 8, 10}, dry=set(), grass={0, 1, 4, 9, 29},
            woods={22: (66, 68, 74, 72, 70), 23: (66, 74, 68, 67, 72)},
            stops=set(range(22)) | set(range(27, 32)), panel={}, rail={},
            sway={64: 4, 65: 4, 66: 9, 67: 9, 68: 10, 69: 10, 70: 11, 71: 11, 72: 5, 73: 5, 74: 6, 75: 6, 76: 3, 85: 5},
            free=set(range(64, 77)) | {85, 125}, bush=(76, (.35, .45, .55, .7), 5), most=900, half=.5),
}
LOOKS = {
    # Sweden, richer: spends about 100 KB more than the light one where the eye lands: twice the firs before the woods and firs alone
    # on the open slopes, higher banks, deeper shadows, every group of people moving, more tufts by the road; and the
    # grain of snow, road and rock made stronger (free). The disc's own horizon stays: ours read as blotches in the game.
    "2-ricca": dict(thin=.92, fewer=.1, sizes=(.55, .7, .85, 1.0, 1.15), moving=5, lone=(.3, (.4, .5, .65)), crisp={"strada": 2.0, "neve_strada": 2.0, "neve_bordo": 1.5, "roccia": 1.5, "neve": .8},
                    bank=dict(TRACKS[2]["bank"], high=1.9), light=dict(TRACKS[2]["light"], cast=.82, bank=.4)),
}
# Sweden, the remaster: the rich one with every
# picture redrawn (pista/2r first, then pista/2), its own list (the houses, signs and cars are no longer kept as they are) and our horizon.
LOOKS["2-remaster"] = dict(LOOKS["2-ricca"], thin=.8, fewer=0, skip=1, art=("2r", "2"), list="2r/voci.tsv", horizon=True, poles=(28., .9), cielo="inverno", crowd="gente-2r", fair=True, neve=True, near=True,
                           vista=dict(far=260, time=465, low=160, colour=0x97806E, grow=50),
                           cold={"neve": 1.0, "banco": 1.0, "neve_strada": .55, "strada": .55, "roccia": .5})
# Greece, the remaster (28/12, Sweden's recipe): every picture redrawn (pista/3r), the summer sky with its turning clouds, one sees far and the hills come out of
# the haze (its colour: the far country and the foot of the new sky behind the trees as they come out). No "crisp": the grain is already in the pictures, stronger
# it read as confetti on the road. Low plants gathered by whole map squares (cell), nothing left out.
LOOKS["3-remaster"] = dict(art=("3r", "3"), crowd="gente-grecia", near=True, most=1300, fewer=0, list="3r/voci.tsv", horizon=True, cielo="estate", cell=64.0, fair=True,
                           village=dict(order=("casa_bianca", "cappella", "casa_bianca", "casa_bianca", "casa_bianca"), apart=170, off=11, out=(18, 22, 27, 33), steep=2.2, walls=7, gap=90, edge=dict(casa_bianca=(.92, .92), cappella=(.74, .71)),
                                        size=dict(casa_bianca=(7.0, 6.5, 4.5, (5.1, 3.9), "casa_lato"), cappella=(5.0, 5.0, 5.0, (2.4, 2.4), "cappella_lato")),      # wide, high, deep, its two sides' heights and picture
                                        cuts=dict(casa_lato=("casa_bianca", 48, 25, 15, 39), cappella_lato=("cappella", 9, 35, 13, 29))),
                           vista=dict(far=260, time=465, low=160, colour=0xC1B294, grow=50))      # grow: bushes came out of thin air without it
# Australia, the remaster: every picture redrawn (pista/4r), the outback sky with its turning clouds, one sees far. No "crisp", as in Greece. Low
# plants by whole map squares (cell), every kind of them there
# colour: the plain behind the far woods (pista/4r/orizzonte.png, rows 32-63); paler, a wood coming up out of the haze was a white patch in front of it (60 s of the lap)
LOOKS["4-remaster"] = dict(art=("4r", "4"), crowd="gente-australia", near=True, most=1300, fewer=0, list="4r/voci.tsv", horizon=True, cielo="outback", cell=64.0, clear={13, 14},
                           vista=dict(far=260, time=478, low=160, colour=0x587E84, grow=50))      # time: the few metres that grow costs, bought back (465: mean 248 m, 478: 252; without grow 251)
# Finland, the remaster: every picture redrawn (pista/5r), the lake sky with its turning clouds, one sees far. No "crisp", as in Greece. Low plants by whole map squares (cell)
LOOKS["5-remaster"] = dict(art=("5r", "5"), crowd="gente-finlandia", near=True, most=1300, fewer=0, list="5r/voci.tsv", horizon=True, cielo="laghi", cell=64.0, marks=False,
                           vista=dict(far=260, time=478, low=160, colour=0x988C78, grow=50))
# France, the remaster, made for the 8 MB disc: our art, the sky of Provence; the crowded places capped (most), or a picture takes more than its 526 lines
LOOKS["6-remaster"] = dict(tight=True, art=("6r", "6"), crowd="gente-francia", near=True, fewer=.42, list="6r/voci.tsv", horizon=True, cielo="provenza", cell=64.0, broad=1.7, clear={15, 16, 17, 18, 19, 20}, sight=70, walls={0, 6, 8}, whole=True, most=900, half=.5, marks=False, vista=dict(far=260, time=472, low=160, colour=0x9E9284, grow=50))
# United Kingdom, the remaster, made for the 8 MB disc: one sees far; its haze is the blue-grey of the hills behind the woods; every picture redrawn (pista/8r) but the people, the sky of the moors
LOOKS["8-remaster"] = dict(art=("8r", "8"), crowd="gente-uk", near=True, list="8r/voci.tsv", horizon=True, cielo="brughiera", cell=64.0, most=1200, clear={28, 29, 30}, walls={4, 6, 17, 18, 20} | set(range(8, 15)), whole=3, marks=False, vista=dict(far=260, time=478, low=160, colour=0x877364, grow=50))
# Kenya, the remaster, made for the 8 MB disc: one sees far; every picture redrawn (pista/7r) but the people, the sky of the savanna. No "thin", "fewer" or "moving": memory is no limit there
LOOKS["7-remaster"] = dict(art=("7r", "7"), crowd="gente-kenya", near=True, most=1300, list="7r/voci.tsv", horizon=True, cielo="savana", cell=64.0, clear={10, 11}, vista=dict(far=260, time=478, low=160, colour=0x948C71, grow=50))
