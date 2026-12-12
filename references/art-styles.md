# Art styles

Style changes shape language, edge treatment, shading and texture approach, not just the
material. Decide all four before modeling.

## Realistic PBR
- **Shape**: measured real proportions. Nothing is perfectly straight or perfectly sharp:
  every edge gets a small bevel (1-3 mm on props, 5-20 mm on architecture), or the edge
  catches no light and reads as CG.
- **Construction logic**: model how it was made. Cast metal has soft fillets, sheet metal has
  constant thickness and rolled edges, machined parts have crisp chamfers, wood has grain
  direction (UVs follow grain), sewn items have seams with puffed panels.
- **Shading**: smooth with weighted normals (medium) or subsurf (high).
- **Textures**: albedo with no baked lighting; roughness variation is the main realism cue
  (fingerprints, wear, dust in crevices); normal map for detail below the geometry budget.
  Wear where hands touch and edges get hit (curvature/AO driven), dirt in cavities.
- **Value sanity** (sRGB 0-255 albedo): non-metals 30-240 (charcoal ~50, concrete ~130,
  fresh snow ~240). Metals: metallic 1.0, base color = reflectance (see `blender-recipes.md`).
  Nothing is metallic 0.5 except blended transitions like rust over steel.

## Stylized hand-painted
- **Shape**: exaggerated proportions (chunky, top-heavy, tapered), readable silhouette at
  distance, slight irregularity (planks a little crooked, stones lumpy). Large bevels and
  chamfers, often a single wide chamfer instead of many small ones.
- **Shading**: smooth with weighted normals; normals kept simple because lighting is painted.
- **Textures**: lighting is painted into the albedo: top-down gradient (lighter top, darker
  bottom), painted AO in crevices, bright edge highlights, darker outlines between parts.
  Recipe: base palette color x baked AO (multiply, softened) + vertical gradient + curvature
  edge highlight (screen). Low roughness detail; often an Emission or Diffuse-only look.
- **Palette**: saturated but harmonious, 3-5 hues per asset, shadows hue-shifted cool, lights
  warm. Avoid pure black and pure white.
- **Budget**: usually medium tier; detail lives in shape and paint, not micro geometry.

## Low-poly flat-shaded
- **Shape**: faceted, deliberate planes. Facets are the art: control their direction so light
  breaks across them nicely. Silhouette and big planes only.
- **Shading**: flat shading (or Smooth by Angle at a low angle). No bevels, or one chunky one.
- **Textures**: a palette atlas: a small image (e.g. 64x64 or 256x256) of flat color swatches.
  Every face's UVs are scaled down into its swatch. One material, one texture, for the whole
  scene, which is the professional way to do this (cheap, batchable, recolorable).
  Alternative: per-face vertex colors.
- **Palette**: limited (8-16 colors scene-wide), gradients made by neighbouring swatches.
- **Budget**: low tier. Triangles are fine.

## Toon / cel
- **Shape**: clean simple forms, smooth surfaces, readable outline.
- **Shading**: normals are everything: smooth with weighted normals or custom normals so the
  cel bands fall cleanly; avoid tiny bevels that create noisy bands.
- **Material**: Eevee: Diffuse BSDF > Shader to RGB > Color Ramp (Constant, 2-3 steps) >
  Emission. Optional rim light by Fresnel/Layer Weight into the ramp.
- **Outline**: inverted hull: Solidify modifier (thickness -0.5 to -2 cm, Flip normals,
  material offset to an outline material that is black emission with Backface Culling on).
  Or Grease Pencil Line Art for renders.
- **Textures**: flat colors or simple painted shapes, no noise.

## Other styles (when the user picks Other)
- **Retro (PS1/N64 era)**: low tier, 64-128 px textures with nearest filtering
  (Image Texture node interpolation Closest), vertex colors for lighting, no normal maps,
  affine-looking textures, very limited palette.
- **Voxel**: build on a grid, one cube per voxel merged with hidden faces removed
  (or Remesh Blocks mode on a blockout), palette atlas texture, flat shading.
- **Sci-fi hard surface**: medium/high, panel lines (inset + small extrude inward), greebles
  only where they explain function (vents, hinges, fasteners), large/medium/small detail
  rhythm (roughly 60/30/10 percent of surface area).
- **Clay/sculpted look**: high tier subsurf, soft forms, single matte color, subsurface 0.05.

## Matching an existing reference's style
If the reference is itself 3D art (a game screenshot, a render), identify its style from:
edge sharpness, whether lighting is painted in, texture resolution and noise level, outline
presence, facet visibility, saturation. Then pick the closest style above and say which.
