#!/usr/bin/env python3
"""build.py — our version of Colin McRae Rally 2.0, from your own disc (USA, SLUS-01222), in one go.

    python3 remaster/build.py "/path/to/Colin McRae Rally 2.0 (USA).cue"

Your disc is only read. The new one comes out in remaster/build/disco/. It holds the original game: never share it.
If blender or clang are not in the PATH, say where they are in the variables BLENDER and CLANG; the same for the font
Liberation Sans (LiberationSans-Regular.ttf), in CMR2_FONT.
"""
import glob, os, re, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "build")
TRACKS = ["1"] + ["%d-remaster" % n for n in range(2, 9)]      # the eight arcade tracks, and which look of each (tools/piste.py)
FONTS = ["/usr/share/fonts/liberation/LiberationSans-Regular.ttf", "/usr/share/fonts/truetype/liberation*/LiberationSans-Regular.ttf",
         "/usr/share/fonts/liberation-sans*/LiberationSans-Regular.ttf"]


def program(name, variable):
    """-> the path of a program we need, or None"""
    return shutil.which(os.environ.get(variable) or name)


def answer(*command):
    try:
        return subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace").stdout
    except OSError as e:
        return str(e)


def missing():
    """-> (what is missing, in words, one line each; blender; clang; the font)"""
    out = []
    blender, clang = program("blender", "BLENDER"), program("clang", "CLANG")
    if not blender:
        out.append("blender: not found. Install Blender (we use 5.3), or set BLENDER to its full path.")
    else:
        v = re.search(r"Blender (\d+)\.(\d+)", answer(blender, "--version"))
        if not v:
            out.append("blender: %s does not start." % blender)
        elif (int(v[1]), int(v[2])) < (4, 1):
            out.append("blender: this one is %s.%s, too old. We use 5.3." % (v[1], v[2]))
    if not clang:
        out.append("clang: not found. Install clang (LLVM), or set CLANG to its full path.")
    elif not re.search(r"^\s*mipsel\s", answer(clang, "--print-targets"), re.M):
        out.append("clang: this one cannot make PlayStation code (no mipsel target). Install the full LLVM and set CLANG to it.")
    for module, package, ubuntu in (("numpy", "numpy", "numpy"), ("PIL", "pillow", "pil"), ("zopfli", "zopfli", "zopfli")):
        try:
            __import__(module)
        except ImportError:
            out.append("%s: not found. Install it with: python3 -m pip install %s (on Ubuntu: sudo apt install python3-%s)" % (package, package, ubuntu))
    font = next((f for f in [os.environ.get("CMR2_FONT", "")] + [x for p in FONTS for x in sorted(glob.glob(p))] if os.path.isfile(f)), None)
    if not font:
        out.append("the font Liberation Sans: not found. Install it (on Ubuntu: sudo apt install fonts-liberation), or set CMR2_FONT to LiberationSans-Regular.ttf.")
    return out, blender, clang, font


def disc_problem(cue):
    """-> why this disc will not do, or None"""
    sys.path.insert(0, os.path.dirname(HERE))
    from psxkit.disc import Disc, DiscError
    if not cue.lower().endswith(".cue"):
        return "give the .cue file of the disc, not %s" % cue
    if not os.path.isfile(cue):
        return "there is no file %s" % cue
    try:
        with Disc(cue) as d:
            if d.mode != "MODE2/2352":
                return "the disc must be a raw copy (.cue and .bin, 2352 bytes a sector); this one is %s" % d.mode
            if not any(path == "/SLUS_012.22" for path, _, _ in d.files()):
                return "this is not Colin McRae Rally 2.0 USA (SLUS-01222): no file SLUS_012.22 on it. Other versions do not work."
    except (DiscError, OSError) as e:
        return "the disc cannot be read: %s" % e


def step(title, command, env):
    print("== " + title, flush=True)
    if subprocess.run(command, env=env).returncode:
        raise SystemExit("\nSTOPPED at: %s. The reason is in the lines just above." % title)


def main():
    if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"):
        raise SystemExit(__doc__)
    cue = os.path.abspath(sys.argv[1])
    wrong, blender, clang, font = missing()
    problem = disc_problem(cue)
    if problem:
        wrong.append("disc: " + problem)
    if wrong:
        raise SystemExit("Cannot build yet:\n  " + "\n  ".join(wrong))
    env = dict(os.environ, BLENDER=blender, CLANG=clang, CMR2_FONT=font, CMR2_CUE=cue)
    tool = lambda name: os.path.join(HERE, "tools", name)
    sys.path.insert(0, os.path.join(HERE, "tools"))
    import nostre                                # the list of our cars
    os.makedirs(os.path.join(BUILD, "auto"), exist_ok=True)
    for car in nostre.CARS:
        for tail, share in (("", None), *car["copies"].items()):      # the whole model, then the lighter ones for the files used far away
            name = car["src"] + (tail and "-" + tail)
            step("model %s" % name, [blender, "-b", "--factory-startup", "--python-exit-code", "1", "--python", tool("panda_esporta.py"),
                                     "--", car["glb"], os.path.join(BUILD, name)] + ([share] if share else []), env)
    step("the cars' files", [sys.executable, tool("auto.py")], env)
    for car in nostre.CARS:
        step("the drawings of %s" % car["title"], [sys.executable, tool("disegno.py"), car["src"]], env)
    step("the pictures that need your disc", [sys.executable, tool("dipingi.py")], env)
    for look in TRACKS:
        step("track %s of 8" % look[0], [sys.executable, tool("pista.py"), *look.split("-")], env)
    step("the disc", [sys.executable, tool("disco.py"), "--piste=" + ",".join(TRACKS), "--mb8", "--area=400000", "--record", "--sessanta", "--plain-name"], env)
    print("\nDone. Open the .cue in %s with a PS1 emulator set as the README says." % os.path.join(BUILD, "disco"))


if __name__ == "__main__":
    main()
