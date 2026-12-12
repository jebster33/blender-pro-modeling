# Reading references and recreating textures

Eyeballing a whole image gives vague proportions and wrong colors. Measure instead.
All tools below are in `scripts/ref_tools.py` (load it as shown in SKILL.md). Every tool
writes its output next to the input image (or to `out=`) and prints the path; Read that
image to look at it.

## 1. Look and measure

1. **Read the original image** once for the overall impression.
2. **`grid(path)`** writes `<name>_grid.png` with a line every 10% (thick every 50%) and the
   pixel size printed. Read it and measure landmarks in grid units: top/bottom/left/right of
   the object, each major part's extents, where a profile changes direction.
3. **`crop(path, x0, y0, x1, y1)`** with fractions 0-1 (top-left origin) writes an upscaled
   crop. Use it on every area you cannot describe precisely: joints, edge profiles, logos,
   surface texture, wear patterns.
4. For a lathe/silhouette object, list profile points as (height, radius) in grid units
   straight from the grid image, then convert to meters with the known dimension.

## 2. Write the analysis block

```
Identity: what it is, how it was manufactured (cast / machined / sheet / carved / sewn / molded)
Camera: view (front / 3/4 / top), lens (wide = strong perspective, tele = flat), horizon height
Known dimension: X = N m (source: real-world standard or user)
Proportions: part | width | height | depth  (ratios from grid, then meters)
Form hierarchy: primary (big masses) / secondary (parts, cuts) / tertiary (details, texture)
Symmetry: axes, so you can mirror
Materials: region | material | palette colors | roughness guess | metal? | wear/dirt
Lighting in photo: direction, hardness, color cast (affects how you read colors)
```

Perspective: in a 3/4 or wide-angle photo, the near parts look bigger. Measure widths on the
plane closest to facing the camera, and cross-check depth with a second view if one exists.
Ask the user for a second view (side/top) when the depth is ambiguous and matters.

## 3. Colors

`palette(path, k=6, region=(x0,y0,x1,y1))` runs k-means on a region and prints for each
cluster: share %, sRGB hex, and **linear RGB to paste into Blender**. Sample each material
region separately; sampling the whole image mixes background into everything.

Photo colors include lighting. Correct before use:
- Pick the cluster from a lit-but-not-highlighted area, not the specular hotspot or shadow.
- Strong warm/cool cast in the photo (see white or gray objects): shift hue back toward neutral.
- Clamp non-metal albedo into the 30-240 sRGB range.

## 4. Recreating textures: pick a method

| Situation | Method |
|---|---|
| Tileable natural/industrial surface (wood, concrete, metal, fabric, stone) | A. Procedural, matched to the reference |
| A clean frontal patch of the surface exists in the photo | B. Image-derived seamless PBR set |
| Unique painting, label, logo, decal, specific damage | C. Projection bake from the photo |
| Stylized / flat styles | Palette + painted lighting (see `art-styles.md`) |

Combine freely: procedural base + projected label is normal.

### A. Procedural recreation
Analyze the crop before building nodes:
- **Base color statistics**: palette of the surface crop (2-4 clusters = base + variation).
- **Feature scale**: how many features (grains, pores, planks, weave cells) per meter.
  Noise/Voronoi `Scale` is features per unit on Object/UV coords, so set it from that count.
- **Directionality**: wood grain, brushed metal, fabric weave. Stretch the coordinate
  (Mapping node scale e.g. (1, 20, 1)) along the direction.
- **Character**: soft blotches (Noise), cells (Voronoi), streaks (Wave / stretched Noise),
  sharp speckle (Noise > ColorRamp constant).
- **Roughness**: brighter dirt/wear areas are usually rougher; polished areas darker and
  smoother. Drive roughness from the same masks as color, inverted where appropriate.
Build the graph, render a close-up screenshot next to the crop, compare scale, contrast and
hue, adjust. Two iterations minimum.

### B. Image-derived seamless PBR set
1. `crop` a flat, evenly lit, frontal patch (avoid perspective and highlights).
2. `tile(path, region=...)` makes it seamless (offset blend), writes `<name>_tile.png`.
3. `pbr(tile_path, normal_strength=2.0, rough_range=(0.4, 0.85))` writes:
   - `_albedo.png` delit: divided by large-scale blurred luminance, so lighting gradients go
     away and only the surface color remains;
   - `_height.png` high-pass luminance;
   - `_normal.png` OpenGL convention (green up), which is what Blender expects;
   - `_rough.png` from inverted high-pass luminance, remapped into `rough_range`.
4. Wire them up (recipe in `blender-recipes.md`: albedo sRGB, others Non-Color).
Luminance-derived height is a guess: dark is assumed low. That is right for cracks, grout,
pores and grain, wrong for dark paint on a light surface. Check the normal map visually and
lower the strength or invert when it reads inside-out.

### C. Projection bake (unique details from the photo)
1. Match a camera to the photo: same aspect ratio (render resolution = image size), place it
   so the model lines up with the photo shown as the camera background image (camera data >
   Background Images). Adjust focal length until perspective matches.
2. Duplicate the mesh, add a UV map `proj`, add a UV Project modifier using that camera
   (aspect = image aspect). Material on the duplicate: Image Texture of the photo using UV
   `proj` > Emission.
3. On the original mesh (with its clean UVs), select the duplicate then the original,
   Cycles bake type Emit with Selected to Active (small extrusion) into a new image.
4. Only faces facing the camera get good pixels; mask the rest with the procedural or tiled
   material (mix by a painted or facing-ratio mask). Several photos from different angles
   can each be projected and combined.

## 5. Compare loop (do this every time)
Put the reference and your screenshot from the same angle side by side (Read both). List
differences in this order and fix the top one: silhouette/proportion > big shapes > value
(light/dark) > hue > roughness/specular > small detail. Stop when the remaining differences
are below what the tier and style call for.
