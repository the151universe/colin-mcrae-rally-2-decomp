# How our version works

Colin McRae Rally 2.0 (USA, SLUS-01222) with new vehicles, tracks, records and pages, as a disc for a PS1 emulator with 8 MB. No file or picture
of the game is in this repo, only the few bytes needed to recognise what we change: what comes from the disc is read from your own disc while building, and lives only in `remaster/build/`,
which git ignores.

What the original game is inside: [INSIDE.md](../../INSIDE.md) and [decomp/](../../decomp). An address like GAME/8005E560 is
a function of that program: its C is in `decomp/GAME/`, its name in `decomp/names.tsv`. Paths below start from `remaster/`.

## The build
`python3 remaster/build.py "<disc.cue>"` does these steps. Each can be run again on its own, with your disc's `.cue` in the variable `CMR2_CUE`:

| step | what it does | what comes out |
|---|---|---|
| `tools/panda_esporta.py`, inside Blender, five times a car | the model as plain data, whole and four times lighter | `build/<car>*/` |
| `tools/auto.py [car]` | each car's five files, in the game's format | `build/auto/` |
| `tools/disegno.py [car]` | the two technical drawings of the car page; the Panda's were traced by hand, the others are worked out from the model | `build/<car>/{front,rear}.tim`, `.png` |
| `tools/dipingi.py` | cuts the game's own pictures out of your disc (`ritagli.py`) and paints the ones of ours that lean on them | `build/ritagli/`, and in `pista/` the files of its `.gitignore` |
| `tools/pista.py <track> [look]` | an arcade track with our pictures, plants, people and sky (`tools/piste.py` says what each has) | `build/pista/` |
| `tools/disco.py --piste=... --mb8 --area=400000 --record --sessanta` | compiles `src/`, changes the programs, writes the disc | `build/disco/` |

What the switches of `disco.py` do is at the top of the file. Used by it: `caratteri.py` (letters), `contagiri.py` (rev counters), `pagina.py` (the packed cars), `sfondo.py` (the hills
behind the menus), `tutti.py` (the ghosts' light cars), `cielo.py`, `piante.py` and `neve.py` (skies, plants, snow), `compila.py` (our C, compiled and linked).
`tools/ordine.py [car]` works out which piece of a car is drawn over which, about five minutes a car: only when a model changes, after a build. Its answer is kept in
`tools/ordine.json`, then build again. `tools/unisci.py` joins two memory cards. `python3 remaster/tools/bfl.py <file>` lists what is in a car file, `tim.py` the pictures in it.

A file that takes the place of another must fit its sectors. New files go where the maker's intro film was, and then at the end of the data track, which can grow up to a disc of 74
minutes. INTRO.OVR and BOOT.OVR go to the empty sectors at the end, so that the menu program between them can grow. Before it changes anything, `disco.py`
checks that the bytes there are the ones it expects.

## Where our cars sit
The game has 21 cars, 0 to 20. Ours come after them: 21 the Panda, 22 the Terios, 23 the Ancillotti. None takes the place of a car or of a paint. The one list is `tools/nostre.py`.
The game's routines that give a car its base model, its file and its name (SLUS/8001C074, 8001C028, 8001BFD8) jump to ours in `src/always.c`.
- A base model gives size, sound and the view from inside: the Mini for the Panda and the bike, the Peugeot 205 for the Terios.
- Engine, weight, driven wheels and grip are our own: a row each in `own[]` (`src/moto_porta.c`, used by `src/panda.c`).
- The bike (`src/moto.c`) is a car for the game: four corners, narrow. Body and wheels are drawn from two matrices written after the physics (GAME/800A183C), so leaning and lifting the front
  wheel change neither grip nor bumps. Its view stays level. Its voice is made from nothing by `cars/ancillotti/suono.py`.
- The leash of the Terios is one of the game's aerials, drawn as a cord that swings (`src/leash.c`).

## A car file (`tools/bfl.py`, `tools/auto.py`)
A pack of items, each with its length in front: 0 car data (lamps, aerial, on-car cameras, inside-view measures), 1 the 3D
model, 3 the inside-view model, 4 mud areas, 5 and 6 the paint (raw picture memory at 640,0 and 768,0), 7-10 four small
pictures. Ours has one more, 11: the colour tables of the yellow Panda, to load over item 5's; C1 also has 12, the same for a
rally's light. In the bike's files 11 is its own code and 12 its two other paints. Each car has 5 files: C1 (alone on screen, service area), D1 (two players), D3 (arcade), E3 (rivals), F3 (far
away), with less and less detail.

The model, in this order:
- header, 0x18 bytes: counts and two sizes;
- paints, 4 bytes: picture page, place of the colour table;
- nodes, 0xBC: links, piece number at +0x14, place at +0x3C and +0x6C;
- meshes, 0x4C: radius +8, triangles +0x1A, where they start +0x1C and +0x20, drawing options +0x24, order number +0x4A;
- corners, 12 bytes: x, y, z, then the surface direction in 3 bytes;
- triangles, 12 bytes: 3 picture positions, paint number, 3 corner numbers x3 in 10 bits each, bit 31 = shiny.

Space: x forward, y up, z to the car's LEFT, 1 unit = 1/32 m (fixed in the game's code): nothing finer than 3.1 cm.

Rules found in the game's code (GAME/8005E560, GAME/80094DB4, SLUS/8003166C) and on the running game:
- pieces: 1-4 wheels, 5 and 8 body, 6 glass (drawn at a fixed half brightness), 7 what lies on the windows, 9-12 the
  panels that can come loose (bonnet, bumper, boot, spoiler), 13 and 14 lamps (fixed full brightness);
- a piece holds at most 341 corners;
- paints 0-6 are the wheels' (the game swaps them as tyres get dirty): wheel triangles use only those;
- with a piece 7, paints 9-20 are three groups of four (clean, cracked, broken glass): the game copies the first of
  each group over the other three;
- every piece gets a fixed nudge in drawing distance (wheels +1, 5 +1, 8 -1, 6 +2, 7 0, 13 -3, 14 -1; smaller =
  nearer), added to the order number in its mesh. A nudge is a real distance: +5 hides a piece behind the road;
- pictures: 16 colours each, two pages of 256x241 for the outside. Colour 0 is a hole. The see-through mark of a
  colour makes glass, always half see-through: a fainter glass must be darker instead;
- the four wheels are ONE shape with a face on both sides. The places of the right-hand wheels turn it half round, and in a
  race the game shows it from either side by where the camera is (GAME/800A26F4);
- with a piece 14, the colours of paints 7 and 8 are blanked until the lamps are lit (the way lamps light up);
- the lighter files (D1, D3, E3: one page at 640,0; F3: half a page at 832,256, one piece, wheels in the body) must
  share one layout of pictures: in arcade, cars 0 and 3, 1 and 4, 2 and 5 load their pictures onto the same place.

## The page of the cars (`src/cars.c`, part of `pages.c`)
One line a car; up and down change its colour, and the real model turns in front of its technical drawing.
- The menus already draw an empty 3D scene at every picture. The car goes in it.
- **Nothing is read from the disc while cars change.** The game kept two drawings a car in the menu program, 618 KB. Packed they are 92 KB,
  and in the room left `tools/pagina.py` puts the full model and paint of every car and colour, read from your disc's C1 files. A second colour
  is kept as what differs from the first.
- `src/unpack.c` opens them (RFC 1951, the usual deflate, without "stored" blocks). It is a job on a stack of its own that hands the
  console back to the menu after so many screen lines. Two cars are kept ready: the one on screen and the one the next press will most likely ask for.
- Cars that are one car in several colours, by the game's own data: 0-3 the Focus, 4-7 the Lancer, 12-13 the Integrale.
  Records of all colours count together (`rec_best()` in `always.c`, `src/skins.h`).
- The game's stack is the 1 KB of fast memory at 0x1F800000. A whole car on a stand goes too deep for it and the game stops:
  `cars_scene` runs on a stack of its own.
- The last number of SLUS/80036548 is the drawing order: 0 in front of everything, 1 behind everything, 2 just above the 3D. Any other
  number is taken as an ADDRESS and breaks memory.
- Shiny paint uses a picture that is there only in a race: in the menus `func_8004760C(0)` turns it off, or the body takes the
  colour of the background.
- The menus' music comes from the disc, and every file read stops it. That is why the cars are in memory.
- Free picture memory in the menus: x 768-1023, y 256-511.

## Tracks (`tools/pista.py`, `src/alive.c`, `src/vista.c`)
Same road, same walls, same ground: every triangle of the ground stays where it was. What changes is which picture it shows, the plants, houses, people and signs, the sky.
- A stage file is a pack of blocks: 0 the ground, 1 its search grid, 3 invisible walls, 4 small objects with their collision shapes, 5 big ones, 7 the route, 22-69 the light by hour.
- The file carries its own code: what moves (`src/alive.c`) and how far one sees (`src/vista.c`). The view goes by itself between 150 and 260 m, by how long the last picture took.
- With two players the game draws only what is marked as always there. `for_two()` in `tools/disco.py` marks the biggest things for what they cost.
- It snows in Sweden: `src/neve.c`, in the track's sky file.
- A ninth track can be added (`PLACES` in `tools/disco.py`, `src/nona.h`): a line in the menus, its small map, its sky, its music.

## Sixty pictures a second (`src/sessanta.c`)
The race still takes 30 steps a second, so every car drives to the bit as before. Each step is drawn twice, the second time halfway to the next.

## Records (`src/primati.c`, `src/records.h`)
- The game keeps one record a track. Ours keeps the best lap of each car on each track, with driver, gearbox and day (`src/records.h`, the last 2.5 KB of the first 2 MB, 0x801FF500), and in each
  driver's own file his best, his laps and his time with every car on every track, forwards and backwards.
- On the card the table travels in the game's own settings file, in a part the game never uses. A card without our table is fine: it starts empty and fills with what the card does know.
- **Ghosts** (`src/fantasma.h`, `src/giri.h`): a lap is kept as where the car was, not as the buttons pressed, packed small enough for the card. The record of the car you drive runs beside you; from the
  pages of Records you can watch it. Every driver's best lap goes on a second memory card, if there is one.
- The column "Claudio" in Records is for laps driven by a computer, which can travel on the disc (`laps/fantasma-*.csv`, read by `tools/tutti.py`). None is in here: the column stays empty.
- The console has no clock. Whoever starts the game can give it the day, as the cheat code
  `801FFEFC <day>+801FFEFE <day ^ FFFF>` (it works after a saved moment too), or in the card, in the last 4 bytes of the settings
  file's block. day = (year - 2000) << 9 | month << 5 | day. Without it, a record's day is "-".

## Drivers and saving
- **Names.** The game knows a driver by three letters: in every record, and in the name of his file on the card. The name people
  read, up to 10 letters, is ours (`src/drivers.h`, 0x801FF400), and sits on the card in the empty part of the settings file's
  header, +0x100. The routines that write, measure, build and copy texts jump to ours, and `real()` changes the three letters
  only when the text sits where the game keeps names.
- **Saving.** `saver()` in `src/always.c` runs once a picture and writes in small pieces, without stopping the race: options, records
  and drivers, whoever changed them. Before writing the settings it reads the card and keeps the best of the two (`take()`). Not joined:
  the championship tables, and the trophies in a driver's file. When the game wants the card, it waits for our writing to end (`card_free`).
- **Page.** `src/pilots.c` is one page for choosing who drives and for Drivers in the main menu. The drivers' files are read in the background
  as soon as it opens (`books_on()`), and again after any of them is written, so choosing a driver doesn't stop the game.

## From power-on to the menus (`tools/disco.py`)
- The two films at power-on are skipped, with the black after them, and the title picture no longer stands still for five seconds.
- At every power-on the game walked all the folders of the disc to write its own list of files. `index()` writes that list on the disc, ready.
  It holds the place and length of every file, so it is made last.

## Which piece is drawn on top
The console has no true depth. The game sorts a car's triangles by their middle distance, in steps of 29 cm; within one step, the triangle
written first in the file ends up on top. So `auto.py` writes the triangles in the order `tools/ordine.py` found, and some small ones go to piece 8, which is
drawn nearer. If you change the model and not the order, the build stops or pieces show through.

## Where our code sits
| file | place | room |
|---|---|---|
| `resident.c` | SLUS/80010998, a drawing routine nobody calls | 0x7A4 bytes, in memory all the time |
| `always.c` | 0x801FD700, brought by the menus | up to 0x801FF400, in memory from the first menu on |
| `pages.c` + `cars.c`, `pilots.c` | 0x80176CB8, after the menu program | 0x7000 bytes, menus only |
| `unpack.c`, then the packed cars | FRONTEND/800BAF3C, where the drawings and badges of the cars were | up to 0x801591DC; what doesn't fit goes on after the pages |
| `panel.c` | GAME/800B6404, the box of times | 0x838 bytes |
| `shared.c` | GAME/800CB964, a leftover nobody calls | 0x1C0 bytes |
| `corner.c`, then `lap.c` | GAME/800F70C4, the arcade box | 0x9E8 bytes together, arcade only |
| `panda.c` | GAME/8008C8AC, inside the routine that gives a car its figures (8008C50C) | 0x5A4 bytes, races only |
| `moto_porta.c` | SLUS/80033620, the routines that wrote the list of the disc's files | in memory all the time; the gates of `primati.c` and `sessanta.c` come right after it |
| `moto.c` | 0x807E0000, carried by the bike's files | 0xA80 bytes |
| `leash.c` | GAME/80073130, the game's five routines of the aerials, made smaller | up to 0x80074060, races only |
| `riquadro.c`, `modo.c`, `primati.c`, `sessanta.c` | after the menus' file | only on a disc for 8 MB |
| `tutti.c` | 0x807FC080, brought by GHOSTCAR.BFL | 0xF80 bytes |
| `vista.c`, `alive.c`, `neve.c` | inside each track's own files | while that track is on |
| `who.c` | SLUS/80017C54, 27 empty instructions | 0x6C bytes, in memory all the time |
| `panda_service.c` | SETUP/80061190, a leftover nobody calls | 0x11C bytes, service area only |

With 8 MB the game's working memory is in the part a real console doesn't have, and ends at 0x80520000; above are the files read ahead (`memory()` in `resident.c`, `src/scaffale.h`). The half word at
8001B29C reads F500 on purpose: it's how a player can recognise this disc and give it the day.

`compila.py` stops the build if a piece is too long, or if the code would go wrong on the real console: a loaded value used at
once, a multiplication too soon after a result. A newer or older clang can make slightly longer code; we use clang 23.

## Letters, dials and boxes (`tools/caratteri.py`, `tools/contagiri.py`)
- Pictures with the same place are one drawing with several sets of colours, and the last one loaded wins (clock letters
  13-15 of FONT_GAM, digital rev counter 60-62 of EFFECTS.TXB): change the points in all of them, or only the colours.
- The menus' digits (font 3) have no "/": dates are written with dots.

## Traps
- A rally writes its own data over the race program from 800E57B4 on, where the arcade code is. What every race needs goes in
  `shared.c` or `resident.c`: in `corner.c` the rally froze while loading. `disco.py` refuses it (ARCADE).
- SLUS/8001011C looks unused, but only its first 52 bytes are: the rest is live data, and the game stopped at a black screen.
- A moment saved in an emulator with another disc freezes at the next loading. Make them again with every new disc.
- A number in `src/` that changes the card's table makes older cards unreadable: keep its shape.
- A disc built with `--mb8` on an emulator that really has 2 MB stops while loading.
- PCSX ReARMed with the fast processor translates code once and keeps it: words changed while the game runs must be written again with the ones before them (`src/nona.h`).

## State
Played on a Raspberry Pi 4 and tested on a Linux PC, SwanStation core, processor at 400: made for 60 pictures a second. With two players some pictures are repeated on the heaviest
tracks. Not tried: a real console.
Triangles of the Panda: 1,012 alone on screen (the game's own cars have 690-740), 411 in arcade, 178 farther, 128 far away. The bike has 772.

How the Panda drives, same computer driver, Italy: a lap in 87.8 s against 89.3 of the Peugeot 205 (92.0 with the 205's engine alone), slide
angle 13 degrees against 29. More tyre grip did not do it: with a wheel that spins, the game's sum (GAME/80085328) looks only at the
ratio of the two slips. So at every step an eighth of the car's sideways speed goes (at most 1.6 m/s), and an eighth of the turning
the tyres gave it: one without the other spins. Free with the handbrake, in the air, rolling. The other cars drive as before.
The yellow paint is colour tables only: item 11 of the car's file, and in the full file item 12, warmer, for a rally's cold light.

Still open:
- still the Mini's: the words in the service area, the view from inside, the bike's bumps and damage;
- left out of the Panda: steering wheel and gear lever (finer than 3.1 cm), the lamps that light up, mud on the bodywork;
- never measured: speed on a real console.
