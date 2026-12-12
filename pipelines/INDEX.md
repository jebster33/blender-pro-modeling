# Pipeline cache

These ship with the skill. The user's own pipelines are listed the same way in `~/.blender-pro-modeling/INDEX.md`.
Check both before writing any build, bake, render or export script. If a row fits, use it as it is.

| Pipeline | Use it for | Start | Time (Barrett rifle, 28 parts, 3 skins) |
|---|---|---|---|
| [hardsurface_kit](hardsurface_kit/README.md) | Weapons, tools, props, machines, vehicle parts: anything built from bevelled parts with baked worn PBR. Swappable attachments, moving parts, skins, GLB and Roblox export are optional. | `python <skill>/pipelines/hardsurface_kit/go.py MODEL_DIR --shape` | shape 2 s, draft 12 s, unchanged 4 s, final 37 s |

Not covered yet: characters and organic sculpts, hand-painted or toon textures, terrain, foliage.

## Adding to the cache

Everything new goes in `~/.blender-pro-modeling/` (or `$BLENDER_PRO_CACHE`), created on first use. Never into the skill
folder: an update would remove it or clash with it.

```
~/.blender-pro-modeling/
  INDEX.md              same table as above, one row per own pipeline
  pipelines/<name>/     scripts, README.md, examples/minimal/
  models/<name>/        filled automatically by go.py --final
```

- **New kind of job:** write the scripts there from the start. Anything that differs per model goes in a config file, never in
  the pipeline. Add a README, one tiny example and an INDEX row with the start command and measured times.
- **Second time you use an own pipeline:** improve it in place, then rerun its minimal example.
- **Bug in a pipeline that ships with the skill:** fix it in the skill folder, run `examples/minimal` plus one larger example,
  and tell the user, since the next update replaces that file unless the fix is also sent upstream.
- **Finished models** save themselves. Delete a folder in `models/` to forget one.
- Keep keys, passwords, client files and personal names out of all of it.
