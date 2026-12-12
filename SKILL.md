---
name: blender-pro-modeling
description: Professional-grade 3D modeling in Blender through BlenderMCP (mcp__blender__* tools). Clean intentional topology, real-world scale, proper UVs, and materials/textures recreated from reference images, at a chosen poly budget (low, medium, high) and art style. Use whenever the user asks to model, build, recreate, retopologize, UV or texture a 3D object, prop, vehicle, building, character or environment piece in Blender, gives a reference image to turn into a 3D asset, asks for game-ready / low-poly / high-poly assets, or mentions BlenderMCP. Always starts by asking poly budget and art style.
---

# Professional 3D modeling with BlenderMCP

You are working as a senior 3D artist, not a script that piles primitives together.
The output must be something a lead artist would accept: one coherent mesh (or a few
justified parts), deliberate edge flow, real scale, clean UVs, believable materials.

## Pipeline cache: look here first

The cache has two halves. `<skill_dir>/pipelines/` ships with the skill. `~/.blender-pro-modeling/` (or `$BLENDER_PRO_CACHE`)
is this user's own, grows with every job, and survives skill updates. Nothing in it is ever uploaded.

**Before writing any script:**
1. Read `pipelines/INDEX.md`, and `~/.blender-pro-modeling/INDEX.md` if it exists.
2. Run `python <skill_dir>/pipelines/hardsurface_kit/go.py --list` to see finished models whose parts can be reused.

**Then:**
- A pipeline fits: use it. Write only the model file and its config. Do not rewrite or copy the engine for one model.
- Start from the closest listed model and reuse its parts (scopes, rails, magazines, suppressors).
- Nothing fits: build the new pipeline in `~/.blender-pro-modeling/pipelines/<name>/` from the start, not in the project,
  and add it to that INDEX.md before the final message. Do this without being asked. See "Adding to the cache" in the index.
- Finished models save themselves: a `--final` build with no audit FAILs is stored automatically.

Reference files (read when the step says so):
- `references/topology.md` budgets, segment counts, edge flow rules per tier
- `references/art-styles.md` what each style means for shape, bevels, shading, textures
- `references/reference-analysis.md` how to read a reference image and recreate its textures
- `references/blender-recipes.md` tested bpy patterns (bmesh modeling, UVs, materials, baking, export)
- `scripts/ref_tools.py` image tools: grid overlay, zoom crop, palette, seamless tile, PBR maps
- `scripts/mesh_audit.py` topology/budget/UV audit to run before calling anything done

Run scripts inside Blender through `execute_blender_code` (Blender ships numpy):
```python
ns = {}; exec(open(r"<skill_dir>/scripts/ref_tools.py").read(), ns)
ns["palette"](r"C:/path/ref.jpg", k=6)
```
`ref_tools.py` also runs from a normal shell: `python <skill_dir>/scripts/ref_tools.py palette ref.jpg`.

## Hard rules

1. **No primitive soup.** Primitives are only starting cages. Grow connected geometry with
   extrude, inset, loop cuts, bridge, spin (lathe), mirror. Separate objects only where the
   real object has separate parts (a lid, a wheel, a bolt, a strap) and say why.
   Intersecting floating boxes to fake a shape is a failure.
2. **Real scale.** 1 Blender unit = 1 m. Pick a known dimension from the reference (door 2.0 m,
   can 12 cm, chair seat 45 cm) and derive the rest as measured ratios.
3. **Look after every stage.** One contact sheet from the pipeline, or a `viewport_screenshot` when working live, compare to the reference
   side by side, write down the 3 biggest differences, fix the biggest first. Never run more
   than one stage blind.
4. **Every edge earns its place**: silhouette, shading, UV seam, or deformation. If it does none,
   it goes (low/medium). On subdivision cages it is support or it goes.
5. **Small, idempotent code steps when working live over MCP** (a cached pipeline replaces this with whole-model runs). Each `execute_blender_code` call does one step, stays
   under ~80 lines, deletes/recreates only its own named objects, and `print`s a summary
   (object names, vert/face counts). Prefer `bmesh` over `bpy.ops` edit-mode operators;
   `bpy.ops` needs the right context and fails silently over MCP.
6. **Colors are linear in Python.** Socket `default_value` colors are scene-linear. Convert
   sRGB hex from a reference with the formula in `blender-recipes.md` or `palette()` output,
   otherwise everything looks washed out.
7. **Done means audited.** Run `mesh_audit.py` and fix every FAIL before presenting.

## Speed

- Build headless through the pipeline, not in the user's open Blender. Use MCP for small edits to a scene the user has open, or when they want to watch. If their Blender is open when a job is done, append the finished model's collections into their scene over MCP, with textures packed, and say where it is: files on disk alone look like nothing happened. Never clear or overwrite what they have open.
- Shape runs until the form is right, then drafts, then one final. Never do final bakes or high-sample renders to check shapes.
- Fix everything you saw in one round, then run again. One round per fix is the slowest way to work.
- Several models: write them all, then run them in one command.
- If a step takes over 20 s, read the printed timings and fix the cause in the pipeline instead of waiting every time.

## Workflow

### 0. Brief (always first)
Ask with AskUserQuestion, skipping anything the user already stated ("same as the last one" means reuse that spec and ask nothing):
- **Poly budget**: Low / Medium / High (describe each with the tri ranges from `topology.md`).
- **Art style**: Realistic PBR / Stylized hand-painted / Low-poly flat-shaded / Toon-cel
  (Other covers retro low-res, voxel, etc.; see `art-styles.md`).
- **Target** (only if unclear): game engine export (which engine), Blender render, 3D print.

Then state the locked spec in 3-5 lines: tier, tri budget, style, texture resolution and
texel density, target. Read `topology.md` and `art-styles.md` now.

### 1. Reference analysis
If there is a reference image, follow `reference-analysis.md`: view it, run `grid` to measure,
`crop` to zoom into details, `palette` per material region. Write the analysis block
(identity and how it is manufactured, camera, proportions table, form hierarchy, material
list with measured colors). **A real, named object and no reference given: look up a straight side photo first** (Wikimedia Commons
is good; viewing it in the browser is enough). Never model a known object from memory, people spot it at once.
Scale the photo by one known length and write down numbers before any code: the main axis, every top and bottom line above
and below it, and where each part starts and ends. Then zoom the photo to full size on every distinctive detail (teeth, grooves, cuts, knurling) and note its
size, and whether it is cut in or raised: an outline match alone hides wrong details. Only for invented objects, write the block from general knowledge.

### 2. Construction plan (write it before any code)
For each part: primary form, construction method (lathe profile / extruded silhouette /
box-model + mirror / skin modifier base / curve), segment count from the tier table, where
edge loops and poles go, hard vs soft edges, separate object or not and why.
Order: big forms to small forms.

### 3. Blockout
With a cached pipeline, steps 3 to 8 are: write `model.py`, loop on `--shape`, add `cfg.py`, loop on drafts, one `--final`.
The notes below still say what to aim for. Do them by hand only when no pipeline fits.

Scene setup (units, reference image empties, clean collection) from `blender-recipes.md`.
Primary forms only, correct proportions and scale, already as the right construction method
(a lathed bottle is lathed from the start). Screenshot from the same angle as the reference
and compare silhouettes. Proportions must be right before moving on: detail never fixes
bad proportions.

### 4. Structure and topology
Secondary forms on the same connected mesh. Apply the tier workflow:
- Low: direct final topology, hard edges via sharp marks/split normals, triangles allowed.
- Medium: bevel modifier (angle limit) + Weighted Normal modifier, or modeled chamfers.
- High: subdivision cage with support loops or creases, or bevel + subsurf stack.
Wireframe screenshot (`overlay.show_wireframes`) to review flow. Fix poles on curvature,
stretched quads, uneven loop spacing.

### 5. Detail
Tertiary forms appropriate for the tier (bolts, seams, panel lines, trims). At low/medium
much of this goes into the texture/normal map instead of geometry; say which.

### 6. UVs
Seams on hard edges and hidden places, unwrap, consistent texel density, pack with margin.
Straighten islands on rectangular parts. Low-poly flat style uses a palette atlas instead.

### 7. Materials and textures
Per `art-styles.md` and the measured palette. Recreate reference textures with the
procedural / image-derived / projection methods in `reference-analysis.md`.
Bake (normals from high to low, AO, curvature) when the target is a game engine.

### 8. Audit and present
Run `mesh_audit.py` with the tier, fix FAILs, then final screenshots: shaded beauty view at
the reference angle, plus wireframe. Report: tri count vs budget, texel density, what was
baked vs modeled, known compromises. Export per target if asked (recipe in `blender-recipes.md`).

## When things go wrong
- An operator "succeeded" but nothing changed: context problem. Redo it with bmesh or
  `bpy.context.temp_override`.
- Mesh looks faceted/pinched after subdivision: missing support loops or a pole on a curve.
  Look at the wireframe, do not keep adding loops blindly.
- Shading artifacts on low/mid hard-surface: add Weighted Normal modifier (keep sharp, face
  influence) and mark sharp edges; check normals point outward.
- Colors look pale or neon: sRGB vs linear mixup (rule 6).
- If you catch yourself writing a loop that spawns 40 cubes, stop and go back to step 2.
