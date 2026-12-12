# Topology and poly budgets

## Tier table

Triangle counts are for the final exported/evaluated mesh (after modifiers).

| | Low | Medium | High |
|---|---|---|---|
| Small prop (cup, tool, bottle) | 50-500 | 500-3k | cage 300-3k quads, render 20k-200k |
| Medium prop (chair, crate, weapon) | 300-1.5k | 2k-10k | cage 2k-10k quads, render 100k-1M |
| Hero prop / vehicle | 1k-5k | 8k-40k | cage 10k-40k quads, render 500k+ |
| Character | 800-4k | 8k-30k | cage 10k-30k quads, render 1M+ |
| Building module | 200-2k | 2k-15k | cage 5k-30k quads |
| Texture res (prop) | 256-512 or palette atlas | 1024-2048 | 2048-4096 |
| Texel density | 128-256 px/m (or none) | 512-1024 px/m | 1024-2048 px/m |
| Edge treatment | hard edges, no bevels (or one big chamfer for style) | 1-2 segment bevels + weighted normals | support loops / creases + subsurf, or 3+ segment bevels |
| Detail goes into | silhouette + color | geometry for silhouette, normal map for small | geometry |
| Triangles | allowed anywhere | allowed on flat areas | avoid on cage |
| Ngons | flat caps OK, triangulate on export | flat non-deforming areas only | never on cage |

Always state the tier's number and check it with `mesh_audit.py`. Under budget by a lot is
also a smell at medium/high: silhouettes are probably too blocky.

## Segment counts for round things

Base the count on on-screen size, not on the tier alone. Use multiples of 4 so the mesh can
be mirrored and quads line up with adjacent geometry.

| Diameter on the asset | Low | Medium | High (cage, gets subsurf) |
|---|---|---|---|
| < 2 cm (bolt, rivet) | 4-6 or a texture | 6-8 | 8 |
| 2-10 cm (handle, can) | 6-8 | 12-16 | 12-16 |
| 10-50 cm (bucket, wheel) | 8-12 | 16-24 | 16-24 |
| > 50 cm (barrel, tank, pillar) | 12-16 | 24-32 | 24-32 |

A cylinder that meets another cylinder (pipe joint, handle into a mug) needs matching or
divisible segment counts so loops connect.

## Universal rules

1. **Edge flow follows form.** Loops run along the direction the surface bends; on a
   cylinder rings go around, on an arch loops follow the arch.
2. **Even spacing on curves.** Loop spacing proportional to curvature: denser where the
   surface turns fast, sparse on flat spans. Long thin quads only along flat directions.
3. **Poles (3 or 5+ edges per vertex)** go on flat areas, never on a curvature highlight or a
   deforming area. Valence 6+ poles are almost always mistakes.
4. **Planar faces.** Quads should be close to planar; a twisted quad shades badly and
   triangulates unpredictably.
5. **No hidden waste.** Delete faces nobody will ever see (bottoms of props that sit on the
   floor, backs against walls) at low/medium, unless the asset can be picked up or 3D printed.
6. **Manifold and closed** unless the object really is a sheet (cloth, paper, leaf card).
   Thin shells use Solidify, not single-sided planes, at medium/high.
7. **Hard edge = UV seam** on baked assets, otherwise the normal map shows a seam.
8. **Consistent density** between connected parts; a dense part welded to a sparse part
   needs a transition (2-to-1 or 3-to-1 reduction pattern) on a flat area.

## Per-tier workflow

### Low poly
- Model the final mesh directly. Every vertex is placed on purpose.
- Silhouette first: spend triangles where the outline is, not on flat interiors.
- Hard edges by marking sharp + Smooth by Angle (around 30-45 deg) or fully flat shading for
  the flat style.
- Triangulate on export (Triangulate modifier, Beauty) so the engine sees what you saw.
- Bevels only if the style wants one chunky chamfer; it is cheaper than smoothing errors.

### Medium poly (modern game-res "mid-poly")
- Moderate base mesh, then Bevel modifier (Limit Method Angle 30 deg, width 2-8 mm on props,
  1-2 segments, Harden Normals on) followed by Weighted Normal modifier (Keep Sharp,
  Face Influence). Large flat faces then shade flat and edges catch light.
- Booleans are allowed here, as long as the bevel + weighted normal stack goes after them and
  the result shades clean. Apply and clean up before export.
- Small details (screws, vents, stitching) go into a normal map or floaters, not geometry.

### High poly (subdivision)
- Build a quad cage, add Subdivision Surface (viewport 1-2, render 2-3).
- Hold edges with support loops placed close to the edge (tighter = sharper), or edge
  creases, or a Bevel modifier before the subsurf (3 segments, profile 0.5-0.7).
- No triangles or ngons on the cage. Terminate loops with 3/5 pole pairs on flat areas.
- Check with the subsurf on AND off: the cage itself should already read as the object.
- If a game asset is the goal, the high poly is baked onto a separate low/medium mesh that
  shares the silhouette (see baking in `blender-recipes.md`).

## Organic and deforming meshes
- Base mesh options over MCP: Skin modifier on a vertex skeleton (gives clean quads for limbs,
  trees, creatures), or box-model one half with Mirror modifier (clipping on).
- Joints (elbow, knee, finger) get 3 loops: one on the joint, one either side.
- Face: concentric loops around eyes and mouth, a loop from nose wing to mouth corner.
- Real organic detail needs sculpting, which MCP cannot do well; say so and deliver a clean
  subdivided base mesh ready for a sculptor rather than faking it with noise displacement.

## Anti-patterns (stop and redo if you see these)
- Many intersecting primitives standing in for one surface.
- UV sphere where a quad sphere (subdivided cube cast to sphere) is needed for subsurf.
- Default 32-segment cylinders on a 1 cm rivet; 8-segment cylinders on a 1 m barrel at medium.
- Loop cuts running across the whole model just to support one small detail (localize them).
- Decimate modifier as a "low poly" method. Low poly is hand-placed.
- Remesh/voxel on hard-surface output (destroys edges and flow).
