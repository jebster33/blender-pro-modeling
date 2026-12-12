# hardsurface_kit

A model is a folder with `model.py` (geometry) and optionally `cfg.py` (everything else). The engine does the rest in a
separate windowless Blender, so the user's open scene is never touched and several models can build at once.

```
python go.py DIR --shape               geometry only, EEVEE contact sheet
python go.py DIR                       draft: half-size textures, all checks, contact sheet
python go.py DIR --final --out OUT     full textures, Cycles renders, GLBs, Luau, two .blend files
               --views NAME ...        render only these views
python go.py --list                    models ready to reuse, shipped and your own, with part names
```

It prints tris, texel density, what was baked or reused, overlaps that would flicker (`ZFIGHT`), attachments that cut into each other (`CLASH`), audit FAILs, the
contact sheet path and timings. Read the one sheet, not the single renders.

## Loop

1. Run `--list` and copy the closest model to the project folder.
2. Edit `model.py`, run `--shape` until the form is right. Write many parts per round, not one.
3. Fill in `cfg.py`, run a draft, fix what the sheet and checks show.
4. `--final` once, at the end. If the audit has no FAILs, the model is saved to `~/.blender-pro-modeling/models/` for next time.

Bakes are cached per texture set in `DIR/.cache`. Only sets whose geometry, UVs, look or decals changed are baked again.

## model.py

`lib.py` is already loaded. Millimetres, +Y front/muzzle, +Z up, +X right. Side profiles are `(y, z)`.

```python
def body(bm): sil(bm, [(0,0),(100,0),(100,40),(0,40)], -10, 10)
part("X_Body", body, org=(0,0,0), bevel=.6, angle=35, kind="paint")      # coll="Attachments" for swappable parts
```

- **Shapes:** `sil` side outline, `silY` front outline, `silZ` top outline, `box`, `lathe` round, `tube` bar through points, `loft` rings, `sweep` grips, `oring` sections for wooden stocks, `tubewin` hollow tube with real cut windows, `rail` / `clamp` Picatinny, `smooth`, `mir`, `rrect`, `oval`.
- **Cuts:** `precut(bm, solid, *cutters)` cuts one clean shell. Use one cutter per direction: crossing cutters in a single boolean break the mesh.
- **Marks:** `paint_layer(bm)` first, then `PAINT(bm, lathe(...))` white dot or `PAINT(bm, ..., 2)` black hole.
- **Copies:** `link("Rail_Left", "Rail_Right")` shares mesh and texture.
- **Kinds:** `metal poly wood walnut rubber paint bronze slide optic brass bolt supp mag recv peq`, or your own in `LOOKS`. Untextured: `glass`, `neon` (red glow), `ink` (flat black crosshair).

## cfg.py (all optional)

| Field | Meaning |
|---|---|
| `PRE`, `NAME`, `ROOT` | file prefix, display name, root part. `ROOT` switches on the Luau module |
| `SETS` | `{texture set: [parts]}`, one 1024 page each. Default: everything on one page |
| `SOCK`, `MOUNT` | `{socket: (x,y,z mm[, roll])}`, `{attachment: socket}`. `Mount_Glass`, `Mount_Cap` and so on follow their mount |
| `FULL`, `BARE` | attachments in the full look, default attachments in game |
| `SKINS` | `{name: ({kind: look}, [sets to re-bake], {part: kind override})}` |
| `LOOKS` | `{kind: (base, variation, dirt, worn hex, metal, wear, dirt amount, rough, worn rough)}` |
| `DECALS` | `{part: [(png in decal/, y0, z0, width, height, 'L' or 'R')]}`, white on black, text at least 4.5 mm tall |
| `STIPPLE` | `{part: (z0, z1, front limit)}` grip texture |
| `CHECKER` | `{part: [(y0, z0, width, height, lean, pitch)]}` diamond checkering on both sides, in the normal map only. `lean` is mm of y per mm of z |
| `DETAIL` | `{part: fn(c)}` for colours that need a formula, see `examples/barrett` |
| `HIDDEN` | `{part: fn(centre mm, normal)}` faces that get less texture space (tube interiors) |
| `WEAR_W` | edge wear width, about 1 for a pistol, 1.7 for a rifle |
| `MOVES` | `{part: ((turn x,y,z Roblox degrees) or None, (travel mm) or None)}` |
| `MERGE` | `{new name: [parts]}` joined into one mesh after the bake, for things that never animate separately. Use the new name in `ROOT`, `GROUPS` and `MOVES`. The `_source_editable.blend` keeps the parts apart |
| `RIDES`, `HOSTS`, `GROUPS`, `OPEN` | part carried by a moving part, part that needs another, parts exported together, resting hinge angle |
| `VIEWS` | `{name: dict(dir=, att=, skin=, pose={part: 0..2}, at=, size=, aim=, lens=)}`. `aim` puts the eye behind a sight |
| `TIER`, `KIND`, `RES` | audit tier (`low`, `medium`, `high`), budget (`small_prop`, `prop`, `hero`; default hero with a `ROOT`, else prop), texture size |

## Parts to reuse

- `examples/usp_s`: pistol frame, slide, magazine, suppressor, thread cap, mini reflex sight, under-barrel laser.
- `examples/barrett`: long rail receiver, fluted barrel, bolt, stock, scope with crosshair and flip caps, bipod, two muzzle brakes, large suppressor, rail sections, tan / white / black skins.
- `examples/ak47`: stamped receiver with rivets, open ejection port, ribbed curved magazine, wooden furniture, checkered grip, side-mounted tube red dot, slant brake, clamp-on rail, vertical grip, flashlight.
- `examples/mosin`: one-piece wooden rifle stock, round bolt-action receiver with open loading port, old fixed scope with post reticle, spike bayonet, stripper clip with rounds.
- `examples/pump870`: pump shotgun receiver with ejection and loading ports, grooved wooden pump that carries the bolt, buttstock with vented pad, top rail with mini reflex, barrel-clamped light, breacher, side saddle with shells.
- `examples/m9`: bayonet with fuller, saw back, muzzle ring and knurled handle, scabbard with buckle, straps and wire cutter. No moving gun parts, a good start for other knives and hand tools.
- `examples/minimal`: ammo can, no config.

## Lessons already built in

- Only the discrete GPU is used, and all parts bake as one joined mesh with the rest of the scene hidden.
- UV packing is AABB. CONCAVE gained almost nothing and took up to 40 s.
- Add a `dict(dir=(1,0,0))` side view and put it next to the reference photo at the same length before texturing. Wrong heights along the main axis show up there and nowhere else.
- Attachments on different sockets get worn together: the `CLASH` line lists any pair that cuts into each other. Fix the sockets, or tell the user if the real object has the same conflict.
- Surface patterns such as checkering and knurling belong in the normal map (`CHECKER`, `STIPPLE`). Built as geometry they stick out.
- Thin blades: `bevel=0` plus `NB` on their vertices. A bevel wider than the edge ruins the unwrap (look for `fill` under 0.1).
- Check every sight with an `aim` view. A solid end cap inside a scope tube looks fine from outside and blocks the view.
- Pose every moving part once in `VIEWS`, clipping only shows at the end of travel.
- Split very long parts under a band or ring, with a few millimetres of overlap. One long UV island limits the whole page.
- A ring around a scope tube needs `loop=True` and an inner profile, else it is a solid disc across the view.
- A flat face that looks white in a render can be a lamp reflection. Check the texture before changing the model.
