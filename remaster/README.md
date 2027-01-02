# Colin McRae Rally 2.0, our version

The PlayStation rally game with our own things in it. It comes out as a disc that plays in a PS1 emulator. It lives on the branch `our-version` of
[this repo](https://github.com/the151universe/colin-mcrae-rally-2-decomp), next to the decompiled game it is built on.

**What's new in it**
- **Three vehicles of ours,** next to the 21 cars of the game: the Fiat Panda, the Daihatsu Terios with a surf leash on the spare wheel, and the
  Ancillotti 125, a motorcycle that leans in bends, lifts its front wheel and has a two-stroke voice of its own.
- **The eight arcade tracks drawn again:** ground, houses, trees, skies with moving clouds, people who move, snow in Sweden. Same roads, same walls.
- **60 pictures a second,** and you see up to 260 metres ahead (150 in the original).
- **Records by car, track and driver,** saved by themselves. You can watch the lap of a record, and race against it as a ghost with a name over its roof.
- **A tournament:** choose a car, drive all the tracks, the sum of your best laps is your score. Any track can be driven backwards too.
- **Two players** side by side or one above the other, with as many laps as you like.
- **New menus:** every car changes at once and turns in front of its drawing, hills at night behind the pages, all eight cheats open.

Three of our cars and eight tracks, all built from what is in here. One track we play at home is not in here, so some of the code speaks of "a ninth track": it is the
place where a new one goes.

**No files of the game in here.** You build it from your own disc (USA version, SLUS-01222). The disc that
comes out contains the original game: never share it, never upload it, never add it to this repo.

## Build it
You need `git`, `python3` with `numpy`, `pillow` and `zopfli`, `clang`, Blender (we use 5.3) and the font Liberation Sans. About 2 GB of free disk space.
On Ubuntu: `sudo apt install git clang python3-numpy python3-pil python3-zopfli fonts-liberation`; elsewhere `python3 -m pip install numpy pillow zopfli`. Then:

```bash
git clone -b our-version https://github.com/the151universe/colin-mcrae-rally-2-decomp
cd colin-mcrae-rally-2-decomp
python3 remaster/build.py "/path/to/Colin McRae Rally 2.0 (USA).cue"
```

If something is missing, or the disc is not the right one, it says so before it starts. Your disc is only read. At the
end, the line that starts with `DISCO` says where the new one is: `remaster/build/disco/`.

**Windows and Mac: nobody has tried it yet.** We build on Linux. On Windows type `python` instead of `python3`, or use
[WSL](https://learn.microsoft.com/windows/wsl/install) (Ubuntu). On a Mac, Apple's own clang can't make PlayStation code: install LLVM. If Blender, clang or the font are
not found, put their full path in the variables `BLENDER`, `CLANG` and `CMR2_FONT`. If a step fails, open an issue with what it printed.

## Play it
**This disc needs more than a real PlayStation:** 8 MB of memory instead of 2, and a faster processor. An emulator can give it both. Without them it stops while loading.

Open `remaster/build/disco/Colin McRae Rally 2.0 - our version.cue` in RetroArch with the **SwanStation** core, and set in the core's options:

| option | value | name in the options file |
|---|---|---|
| 8 MB of memory | `true` | `swanstation_Console_Enable8MBRAM` |
| processor speed | `400` | `swanstation_CPU_Overclock` |

The core wants a PlayStation BIOS in RetroArch's `system` folder; the free OpenBIOS works: `openbios.bin`, named in `swanstation_BIOS_PathNTSCU`.

Records save themselves on the memory card. A second memory card, if the core has one, keeps every driver's best lap too. A moment saved in the emulator with an older
disc freezes on a new one: start from the menu.

We play it on a Raspberry Pi 4 and test it on a Linux PC. On other devices we haven't tried it. `tools/nucleo-8mb.patch` adds the 8 MB to the PCSX ReARMed core,
for PCs only: you don't need it with SwanStation.

## Add your own car: what's true today
- Every car of ours is one entry in the list `remaster/tools/nostre.py`: its name, its model, which of the game's cars it borrows size and sound from. None takes the place of a
  car of the game. There is room for one more.
- How it drives (engine, grip, calm) is a line of `own[]` in `remaster/src/moto_porta.c`.
- Up close a car has about 800 to 1,000 triangles; each picture on it has at most 16 colours. The game accepts at most
  341 corners in one piece, and nothing finer than 3 cm shows. `remaster/cars/terios/terios.py` makes a whole car by code, pictures included: a good one to start from.

Make the model, put it in `remaster/cars/<your car>/` with its line in the list, and send a proposal. Only models you made yourself, or are free to share. No real number plates.

## Change a track
What each track has (trees, people, sky, how far you see) is a row of `remaster/tools/piste.py`, explained at the top of that file. The pictures are in `remaster/pista/`, one
folder a track, each with a `FONTI.md` that says where they come from. Change a PNG, keep its size, build again.
Some of them look at the game's own pictures, for the light and the outlines: those are not in here, the build paints them from your disc (`remaster/tools/dipingi.py`). To change one, change its
painter, `remaster/pista/<track>r/disegna.py`.

## Propose a change
You work on your own copy, so you can't break ours. With [git](https://git-scm.com) and [GitHub CLI](https://cli.github.com), once:

```bash
gh auth login
gh repo fork the151universe/colin-mcrae-rally-2-decomp --clone
cd colin-mcrae-rally-2-decomp
git checkout --track origin/our-version
```

Then a new branch for every car, map or menu, always started from `our-version`:

```bash
git checkout our-version
git pull upstream our-version
git checkout -b my-car
# change things, build, play it
git add -A
git commit -m "What changed, in one line"
git push -u origin my-car
gh pr create --repo the151universe/colin-mcrae-rally-2-decomp --base our-version
```

The last command sends the proposal. We try it, then we add it or answer you there. What gets in goes into
`our-version`, so every disc built from it has everything together. One idea per proposal; a screenshot helps.

## What's free, what isn't
- **Free, go wild:** cars, tracks, colours, menus, screens, bugs, tools.
- **Ask first:** what the game is about and how it should feel. Those ideas are ours to decide; agents ask, they don't invent.
- **Never in here:** discs, files taken from the game, memory cards, saved moments.

## For your agents
Read [docs/how-it-works.md] before touching anything: where our code sits in memory, what a car file
is, the traps. How the original game works: [INSIDE.md](../INSIDE.md).
`src/` is our C, `tools/` makes the pieces and the disc, `cars/` holds the models, `pista/` the pictures of the tracks, `build.py` runs it all. Many names of files are Italian: pista = track, gente = people, scheda = memory card, disegno = drawing, sfondo = background, nostre = ours.
