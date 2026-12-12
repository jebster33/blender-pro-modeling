"""Run the kit pipeline in a separate, windowless Blender. The user's open Blender stays free and untouched.
  python go.py MODEL_DIR --shape              geometry only, a few seconds
  python go.py MODEL_DIR                      draft: 512 px textures, quick renders
  python go.py MODEL_DIR --final --out DIR    1024 px textures, renders, GLBs, Luau, .blend
  add --views NAME ...                        render only these views
  python go.py --list                         models ready to reuse: shipped examples and your own
Prints only results, timings and errors. A --final build without audit FAILs is saved to your own cache, on this machine only."""
import glob, os, re, shutil, subprocess, sys

def blender():
    version = lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(os.path.dirname(p)))]
    found = [os.environ.get("BLENDER_EXE"), shutil.which("blender"), "/Applications/Blender.app/Contents/MacOS/Blender"]
    found += sorted(glob.glob("C:/Program Files/Blender Foundation/*/blender.exe"), key=version, reverse=True)
    return next((p for p in found if p and os.path.exists(p)), None) or sys.exit("Blender not found, set BLENDER_EXE")

HERE = os.path.dirname(os.path.abspath(__file__))
OWN = os.path.join(os.environ.get("BLENDER_PRO_CACHE") or os.path.expanduser("~/.blender-pro-modeling"), "models")   # outside the skill, so updating it never touches this

def read(*path):
    try:
        with open(os.path.join(*path), encoding="utf8") as f: return f.read()
    except FileNotFoundError: return ""

def save(model):
    src = os.path.abspath(model); base = name = os.path.basename(src); n = 1
    if any(all(read(d, f) == read(src, f) for f in ("model.py", "cfg.py")) for d in glob.glob(HERE+"/examples/*")): return    # unchanged example
    while os.path.exists(os.path.join(OWN, name)) and read(OWN, name, ".source") != src: n += 1; name = f"{base}-{n}"         # another project's model
    to = os.path.join(OWN, name); os.makedirs(to, exist_ok=True)
    for f in ("model.py", "cfg.py"):
        if os.path.exists(os.path.join(src, f)): shutil.copy(os.path.join(src, f), to)
    if os.path.isdir(os.path.join(src, "decal")): shutil.copytree(os.path.join(src, "decal"), os.path.join(to, "decal"), dirs_exist_ok=True)
    with open(os.path.join(to, ".source"), "w", encoding="utf8") as f: f.write(src)
    print("saved for reuse:", to)

if "--list" in sys.argv:
    for d in sorted(glob.glob(HERE+"/examples/*")) + sorted(glob.glob(OWN+"/*")):
        print(f"{d}\n    {' '.join(re.findall(r'^ *(?:part|link)[(].*?([A-Z][A-Za-z0-9_]+)', read(d, 'model.py'), re.M))}")
    sys.exit()
kit = os.path.join(HERE, "kit.py")
p = subprocess.run([blender(), "-b", "--factory-startup", "--python-exit-code", "1", "-P", kit, "--", *sys.argv[1:]],
                   capture_output=True, text=True, encoding="utf8", errors="replace")
print("\n".join(l[4:] for l in p.stdout.splitlines() if l.startswith("KIT ")))
if p.returncode:
    print("FAILED\n" + "\n".join((p.stdout + p.stderr).splitlines()[-25:]))
    sys.exit(1)
if "--final" in sys.argv:
    if " 0 FAIL" in p.stdout: save(sys.argv[1])
    else: print("not saved for reuse: fix the audit FAILs first")
