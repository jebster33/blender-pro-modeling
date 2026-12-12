# blender-pro-modeling

A [Claude Code](https://claude.com/claude-code) skill for building clean, game-ready 3D models in Blender: deliberate topology, real scale, proper UVs and baked worn PBR textures. It keeps every pipeline it builds, so the next model starts from tested code instead of from zero.

![Models made with the skill](docs/preview.jpg)

## Install

```
git clone https://github.com/jebster33/blender-pro-modeling ~/.claude/skills/blender-pro-modeling
```

On Windows, use `$HOME\.claude\skills\blender-pro-modeling` as the target folder. Update later with `git pull`.

You need:
- Blender. Found automatically in the usual places, otherwise set `BLENDER_EXE` to its full path.
- Python 3 on your PATH. The pipeline needs no extra packages.
- Optional: the [BlenderMCP](https://github.com/ahujasid/blender-mcp) add-on, for working live in an open Blender. `pip install pillow numpy` if you want to run the reference image tools outside Blender.

Then ask Claude Code for a model, for example "make a game-ready fire extinguisher, medium poly, worn".

## How the cache works

| Where | What | Who fills it |
|---|---|---|
| `pipelines/` in this repo | The hard-surface pipeline and seven example models | Comes with the skill |
| `~/.blender-pro-modeling/` on your machine | Your own pipelines and finished models | Grows by itself as you use the skill |

- The skill checks both places before it writes any script.
- A final build that passes its checks is saved for reuse automatically.
- When no pipeline fits a job, Claude is told to write the new one into your own cache and list it there.
- Baked textures are cached per model, so a small edit only re-bakes what changed.
- Your cache stays on your machine and `git pull` never touches it. Set `BLENDER_PRO_CACHE` to move it.

## Use the pipeline directly

```
cd ~/.claude/skills/blender-pro-modeling/pipelines/hardsurface_kit
python go.py --list                                  # models and parts you can reuse
cp -r examples/minimal ~/my_model
python go.py ~/my_model --shape                      # geometry only
python go.py ~/my_model                              # draft textures and checks
python go.py ~/my_model --final --out ~/my_model/out # textures, renders, GLB, .blend
```

It runs in a separate windowless Blender, so an open scene is never touched. Models with a root part also get a Luau module for Roblox. See the [pipeline guide](pipelines/hardsurface_kit/README.md).

Timings on one desktop with an RX 9070 XT, for a 28-part rifle with three skins: shape 2 s, draft 12 s, unchanged draft 4 s, final 38 s.

## Tested

Blender 5.2 on Windows with an AMD GPU. NVIDIA, Intel, macOS and Linux have code paths but have not been tested.

The included pipeline covers hard-surface models such as weapons, tools, props and machines. Characters, terrain and foliage have no ready pipeline yet.
