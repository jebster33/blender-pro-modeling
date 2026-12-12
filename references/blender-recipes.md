# bpy recipes (Blender 4.2+ / 5.x)

Check the version once per session: `print(bpy.app.version)`. Auto Smooth no longer exists
(removed in 4.1); use `shade_smooth_by_angle` / `mesh.set_sharp_from_angle` instead.
Keep every call small, idempotent and printing a summary.

## Scene setup
```python
import bpy
s = bpy.context.scene
s.unit_settings.system = 'METRIC'; s.unit_settings.scale_length = 1.0
col = bpy.data.collections.get("ASSET") or bpy.data.collections.new("ASSET")
if col.name not in s.collection.children: s.collection.children.link(col)

def ref_empty(name, path, loc, rot, size):
    """Reference image plane for front/side views. rot in radians."""
    old = bpy.data.objects.get(name)
    if old: bpy.data.objects.remove(old)
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = 'IMAGE'; e.data = bpy.data.images.load(path, check_existing=True)
    e.empty_display_size = size; e.location = loc; e.rotation_euler = rot
    e.color[3] = 0.5; e.use_empty_image_alpha = True
    e.show_empty_image_perspective = True; e.hide_select = True
    s.collection.objects.link(e)
# front view ref: ref_empty("REF_front", r"C:/ref.jpg", (0, 1, 0), (1.5708, 0, 0), 1.0)
```

## Helpers used below
```python
import bpy, bmesh
def new_obj(name, col="ASSET"):
    old = bpy.data.objects.get(name)
    if old: bpy.data.objects.remove(old)
    me = bpy.data.meshes.new(name); ob = bpy.data.objects.new(name, me)
    bpy.data.collections[col].objects.link(ob)
    return ob
def finish(ob, bm):
    bm.normal_update(); bm.to_mesh(ob.data); bm.free(); ob.data.update()
    print(ob.name, len(ob.data.vertices), "v", len(ob.data.polygons), "f")
```

## Lathe (anything round: bottles, vases, barrels, lamp posts, wheels)
Profile points from the grid measurement, (radius, height) in meters, bottom to top.
Start/end on the axis (radius 0) only if the shape is closed there; otherwise cap later.
```python
import math
ob = new_obj("Bottle"); bm = bmesh.new()
prof = [(0.0,0.0),(0.036,0.0),(0.038,0.005),(0.038,0.17),(0.03,0.20),(0.013,0.23),(0.013,0.26),(0.0,0.26)]
vs = [bm.verts.new((r, 0, z)) for r, z in prof]
es = [bm.edges.new((vs[i], vs[i+1])) for i in range(len(vs)-1)]
seg = 16  # from topology.md segment table
bmesh.ops.spin(bm, geom=vs+es, cent=(0,0,0), axis=(0,0,1), angle=math.tau, steps=seg, use_merge=True)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)  # spin direction can leave normals inward
finish(ob, bm)
```
Profile tips: add a point just before/after each sharp profile turn to hold it (medium/high);
for subsurf, put holding points 1-3 mm from the corner. Points on the axis create triangle
fans: fine at low/medium; at high, end with a small radius ring and fill with a grid instead.

## Extruded silhouette (planks, brackets, signs, flat cutouts)
```python
ob = new_obj("Bracket"); bm = bmesh.new()
pts = [(0,0),(0.3,0),(0.3,0.05),(0.08,0.05),(0.08,0.25),(0,0.25)]  # x,z in meters, CCW
f = bm.faces.new([bm.verts.new((x, 0, z)) for x, z in pts])
ext = bmesh.ops.extrude_face_region(bm, geom=[f])
bmesh.ops.translate(bm, vec=(0, 0.02, 0), verts=[e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
finish(ob, bm)
```
The caps are ngons: fine for low/medium flat parts. For subsurf, cut the cap into quads
(`bmesh.ops.connect_verts` between matching corners) before adding support loops.

## Box modeling with bmesh (inset, extrude, loop cuts)
```python
ob = new_obj("Crate"); bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0)
bmesh.ops.scale(bm, vec=(0.6, 0.4, 0.4), verts=bm.verts)
top = max(bm.faces, key=lambda f: f.calc_center_median().z)
r = bmesh.ops.inset_region(bm, faces=[top], thickness=0.03, depth=0)
bmesh.ops.translate(bm, vec=(0,0,-0.02), verts=top.verts)  # recessed lid panel
# loop cut: subdivide a ring of edges
ring = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 0.3]
bmesh.ops.subdivide_edges(bm, edges=ring, cuts=1, use_grid_fill=True)
finish(ob, bm)
```
Select geometry by position/normal (as above), never by index: indices change after every op.

## Bevel (modeled) on selected edges
```python
sharp = [e for e in bm.edges if e.calc_face_angle(0) > math.radians(60)]
bmesh.ops.bevel(bm, geom=sharp, offset=0.004, segments=2, profile=0.5, affect='EDGES', clamp_overlap=True)
```

## Modifier stacks
```python
def mod(ob, name, kind, **kw):
    m = ob.modifiers.get(name) or ob.modifiers.new(name, kind)
    for k, v in kw.items(): setattr(m, k, v)
    return m
# symmetric: model the +X half
mod(ob, "Mirror", 'MIRROR', use_clip=True, use_mirror_merge=True)
# medium-poly hard surface
mod(ob, "Bevel", 'BEVEL', limit_method='ANGLE', angle_limit=math.radians(30), width=0.004, segments=2, harden_normals=True)
mod(ob, "WN", 'WEIGHTED_NORMAL', keep_sharp=True, use_face_influence=True)
# high-poly
mod(ob, "Subsurf", 'SUBSURF', levels=2, render_levels=3)
# thin shells
mod(ob, "Solidify", 'SOLIDIFY', thickness=0.003, offset=-1)
# export triangulation
mod(ob, "Tri", 'TRIANGULATE', quad_method='BEAUTY', ngon_method='BEAUTY')
```
Order matters: Mirror > Solidify > Bevel > Weighted Normal > Subsurf/Triangulate.
Edge creases for subsurf (4.x/5.x attribute): 
```python
cr = ob.data.attributes.get("crease_edge") or ob.data.attributes.new("crease_edge", 'FLOAT', 'EDGE')
cr.data[edge_index].value = 1.0
```

## Shading
```python
def shade(ob, angle_deg=30):
    ob.data.shade_smooth()                       # Mesh.shade_smooth, no context needed
    ob.data.set_sharp_from_angle(angle=math.radians(angle_deg))
# flat style: ob.data.shade_flat()
```

## Running edit-mode operators (UV unwrap etc.) safely
```python
def in_edit(ob, fn):
    vl = bpy.context.view_layer
    for o in vl.objects.selected: o.select_set(False)
    vl.objects.active = ob; ob.select_set(True)
    win = bpy.context.window_manager.windows[0]
    area = next(a for a in win.screen.areas if a.type == 'VIEW_3D')
    with bpy.context.temp_override(window=win, area=area, active_object=ob, object=ob):
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        try: fn()
        finally: bpy.ops.object.mode_set(mode='OBJECT')
```

## UVs
```python
# seams on hard edges + one hidden seam per cylinder, via bmesh
bm = bmesh.new(); bm.from_mesh(ob.data)
for e in bm.edges:
    e.seam = (not e.is_manifold) or e.calc_face_angle(0) > math.radians(60)
bm.to_mesh(ob.data); bm.free()
def uv():
    bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=0.005)
    bpy.ops.uv.pack_islands(margin=0.01, rotate=True)
in_edit(ob, uv)
```
Cylinders need one vertical seam placed where nobody looks (back, under a handle).
`smart_project` is only acceptable for low-value background props; say so if you use it.
Check texel density with `mesh_audit.py`; scale islands of small parts so density matches.

### Palette atlas (low-poly flat style)
Image of N x N swatches; map every face of a material group to the center of its swatch:
```python
def palette_uv(ob, face_ids, cell, n):           # cell = (col, row), n = grid size
    u = (cell[0] + 0.5) / n; v = 1 - (cell[1] + 0.5) / n
    uvl = ob.data.uv_layers.active or ob.data.uv_layers.new(name="UVMap")
    for fi in face_ids:
        for li in ob.data.polygons[fi].loop_indices: uvl.data[li].uv = (u, v)
```
Atlas image: `bpy.data.images.new("Palette", n*16, n*16)` filled per cell with numpy, Image
Texture interpolation 'Closest'.

## Colors: sRGB to linear
```python
def lin(hexstr):
    c = [int(hexstr.lstrip('#')[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x/12.92 if x <= 0.04045 else ((x+0.055)/1.055)**2.4 for x in c) + (1.0,)
```

## Materials
```python
def pbr_mat(name, base_hex="#808080", rough=0.5, metal=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if bpy.app.version < (5, 0): m.use_nodes = True
    nt = m.node_tree; p = nt.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = lin(base_hex)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    return m
def assign(ob, mat):
    if mat.name not in [s.name for s in ob.data.materials if s]: ob.data.materials.append(mat)
```
Metal base colors (linear, metallic 1.0): iron (0.56,0.57,0.58), aluminum (0.91,0.92,0.92),
silver (0.97,0.96,0.91), gold (1.0,0.77,0.34), copper (0.95,0.64,0.54), brass ~(0.91,0.78,0.42).
Socket names (4.0+): "Base Color", "Metallic", "Roughness", "Normal", "Emission Color",
"Emission Strength", "Coat Weight", "Subsurface Weight", "Specular IOR Level", "Alpha".

### Texture set from `ref_tools.pbr`
```python
def tex(nt, path, noncolor, x):
    n = nt.nodes.new("ShaderNodeTexImage"); n.location = (x, 0)
    n.image = bpy.data.images.load(path, check_existing=True)
    if noncolor: n.image.colorspace_settings.name = "Non-Color"
    return n
nt = m.node_tree; p = nt.nodes["Principled BSDF"]; L = nt.links
L.new(tex(nt, base+"_albedo.png", False, -600).outputs["Color"], p.inputs["Base Color"])
L.new(tex(nt, base+"_rough.png", True, -600).outputs["Color"], p.inputs["Roughness"])
nm = nt.nodes.new("ShaderNodeNormalMap"); nm.location = (-250, -300)
L.new(tex(nt, base+"_normal.png", True, -600).outputs["Color"], nm.inputs["Color"])
L.new(nm.outputs["Normal"], p.inputs["Normal"])
```
Real-world texture scale: Texture Coordinate (UV) > Mapping (scale = UV units per tile) or,
for un-UV'd blockouts, Object coords with box projection (Image Texture projection 'BOX', blend 0.2).

### Procedural edge wear / dirt (render) 
Geometry > Pointiness (Cycles only) or Ambient Occlusion node / Bevel node difference >
ColorRamp > Mix factor between base and wear color/roughness. For game export, bake these
to textures (curvature and AO bakes) because engines do not have them.

## Baking (Cycles)
```python
s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = 64
img = bpy.data.images.new("T_Prop_N", 2048, 2048, float_buffer=False)
img.colorspace_settings.name = "Non-Color"
# target object's active material needs an Image Texture node holding img, set active:
#   nt.nodes.active = that_node
b = s.render.bake; b.use_selected_to_active = True; b.cage_extrusion = 0.01; b.margin = 8
# select high, then make low active, then:
bpy.ops.object.bake(type='NORMAL')   # or 'AO', 'EMIT', 'DIFFUSE' (b.use_pass_direct/indirect False for pure color)
img.filepath_raw = r"C:/out/T_Prop_N.png"; img.file_format = 'PNG'; img.save()
```
Bake needs an Image Texture node selected/active in the target material; it fails with
"No active image found" otherwise. Hard edges on the low poly must be UV seams.

## Viewport for screenshots
```python
def view(shading='SOLID', wire=False, matcap=False):
    for a in bpy.context.window_manager.windows[0].screen.areas:
        if a.type == 'VIEW_3D':
            sp = a.spaces.active; sp.shading.type = shading
            sp.overlay.show_wireframes = wire
            if matcap: sp.shading.light = 'MATCAP'
            sp.overlay.show_floor = not wire
# frame the asset: override VIEW_3D area/region then bpy.ops.view3d.view_selected()
# match a reference angle: sp.region_3d.view_rotation / view_distance / view_location
```
Use SOLID + matcap + wireframe for topology review, MATERIAL for texture review.

## Export
```python
# Unreal / Unity: FBX, transforms applied, origin at base, names SM_*, collision UCX_SM_*
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
bpy.ops.export_scene.fbx(filepath=r"C:/out/SM_Prop.fbx", use_selection=True,
    apply_scale_options='FBX_SCALE_UNITS', mesh_smooth_type='FACE',
    add_leaf_bones=False, use_mesh_modifiers=True)
# Godot / web: glTF
bpy.ops.export_scene.gltf(filepath=r"C:/out/prop.glb", use_selection=True, export_apply=True)
```
3D print: apply all modifiers, `mesh_audit` must show zero non-manifold edges, export STL,
wall thickness at least ~1 mm.
