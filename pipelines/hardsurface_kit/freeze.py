"""Apply bevels, weighted normals and triangulation the way the bake and the engine both see them."""
import bpy, bmesh, math
def freeze(o):
    if not o.modifiers: return
    dg = bpy.context.evaluated_depsgraph_get()
    if "WN" in o.modifiers: o.modifiers.remove(o.modifiers["WN"])
    if o.modifiers:                                 # apply bevel first, then re-harden ~90 degree corners it left soft
        dg.update(); b = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        o.modifiers.clear(); o.data = b; bm = bmesh.new(); bm.from_mesh(b)
        for e in bm.edges:
            both = len(e.link_faces)==2 and all(f.material_index==1 for f in e.link_faces)   # two bevels meeting at a corner must not share normals
            if e.calc_face_angle(0) > math.radians(35 if both else 55): e.smooth = False
        bm.to_mesh(b); bm.free()
    o.modifiers.new("WN",'WEIGHTED_NORMAL').keep_sharp = True
    t = o.modifiers.new("Tri",'TRIANGULATE'); t.keep_custom_normals = True; t.min_vertices = 4
    dg.update(); new = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    o.modifiers.clear(); old = o.data; o.data = new; nm = old.name
    if not old.users: bpy.data.meshes.remove(old)
    new.name = o.name
    n = len(new.polygons); ix = [0]*n; new.polygons.foreach_get("material_index", ix)
    at = new.attributes.new("chamfer", 'FLOAT', 'FACE'); at.data.foreach_set("value", [float(i==1) for i in ix])
    new.polygons.foreach_set("material_index", [0]*n)
    bm = bmesh.new(); bm.from_mesh(new); moved = 0
    for _ in range(8):                                      # collinear sliver a-m-b: sliding m along its own straight edge changes nothing visible
        tm = {}
        for f in bm.faces:
            if f.calc_area() > 1e-10: continue
            e = max(f.edges, key=lambda e: e.calc_length()); m = next(v for v in f.verts if v not in e.verts)
            if m not in tm and not any(v in tm for v in e.verts): tm[m] = min(e.verts, key=lambda v: (v.co-m.co).length)
        if not tm: break
        bmesh.ops.weld_verts(bm, targetmap=tm); moved += len(tm)
    if moved: bm.to_mesh(new)
    if bmesh.ops.find_doubles(bm, verts=bm.verts, dist=1e-5)["targetmap"]:
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(new)
    bm.free()
