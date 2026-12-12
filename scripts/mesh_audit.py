"""Topology / budget / UV audit for the blender-pro-modeling skill. Run inside Blender.

    ns = {}; exec(open(r"<skill>/scripts/mesh_audit.py").read(), ns)
    ns["audit"](tier="medium", kind="prop")            # selected meshes, else ASSET collection, else all
    ns["audit"](["Bottle"], tier="high", kind="small_prop", tex_res=4096)

kind: small_prop | prop | hero | character | building
Prints PASS / WARN / FAIL lines; returns a dict. Fix every FAIL before presenting.
"""
import math
import bpy
import bmesh

# (min, max): triangles for low/medium (evaluated), cage quads for high (base mesh)
BUDGET = {
    "low":    {"small_prop": (50, 500), "prop": (300, 1500), "hero": (1000, 5000), "character": (800, 4000), "building": (200, 2000)},
    "medium": {"small_prop": (500, 3000), "prop": (2000, 10000), "hero": (8000, 40000), "character": (8000, 30000), "building": (2000, 15000)},
    "high":   {"small_prop": (300, 3000), "prop": (2000, 10000), "hero": (10000, 40000), "character": (10000, 30000), "building": (5000, 30000)},
}
TEX = {"low": 512, "medium": 2048, "high": 4096}
DENSITY = {"low": (128, 256), "medium": (512, 1024), "high": (1024, 2048)}  # px per meter


def _pick(names):
    if names:
        return [bpy.data.objects[n] for n in names]
    sel = [o for o in bpy.context.selected_objects if o.type == "MESH"]
    if sel:
        return sel
    col = bpy.data.collections.get("ASSET")
    if col:
        return [o for o in col.all_objects if o.type == "MESH"]
    return [o for o in bpy.context.scene.objects if o.type == "MESH" and o.visible_get()]


def _tris_evaluated(ob, dg):
    me = ob.evaluated_get(dg).to_mesh()
    n = sum(len(p.vertices) - 2 for p in me.polygons)
    ob.evaluated_get(dg).to_mesh_clear()
    return n


def _check_object(ob, dg, tier, tex_res):
    out = []  # (level, msg)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.transform(ob.matrix_world)
    faces = bm.faces
    tris = sum(1 for f in faces if len(f.verts) == 3)
    quads = sum(1 for f in faces if len(f.verts) == 4)
    ngons = sum(1 for f in faces if len(f.verts) > 4)
    nonman = [e for e in bm.edges if not e.is_manifold and not e.is_wire]
    wire = sum(1 for e in bm.edges if e.is_wire)
    loose = sum(1 for v in bm.verts if not v.link_edges)
    flipped = sum(1 for e in bm.edges if e.is_manifold and not e.is_contiguous)
    poles6 = sum(1 for v in bm.verts if len(v.link_edges) >= 6 and all(e.is_manifold for e in v.link_edges))
    degenerate = sum(1 for f in faces if f.calc_area() < 1e-10)
    doubles = len(bmesh.ops.find_doubles(bm, verts=list(bm.verts), dist=1e-5)["targetmap"])
    closed = not nonman and len(faces) > 0
    volume = bm.calc_volume(signed=True) if closed else None

    eval_tris = _tris_evaluated(ob, dg)
    stats = {"faces": len(faces), "tris": tris, "quads": quads, "ngons": ngons,
             "eval_tris": eval_tris, "verts": len(bm.verts)}

    if nonman:
        out.append(("WARN", f"{len(nonman)} non-manifold/open edges (fine only for sheets/cards; FAIL for 3D print)"))
    if wire or loose:
        out.append(("FAIL", f"{wire} wire edges, {loose} loose verts"))
    if doubles:
        out.append(("FAIL", f"{doubles} overlapping verts (merge by distance)"))
    if degenerate:
        out.append(("FAIL", f"{degenerate} zero-area faces"))
    if flipped:
        out.append(("FAIL", f"{flipped} edges with inconsistent winding (recalc normals)"))
    if volume is not None and volume < 0:
        out.append(("FAIL", "normals point inward (negative volume)"))
    if poles6:
        out.append(("WARN", f"{poles6} poles with 6+ edges"))
    if tier == "high":
        if tris or ngons:
            out.append(("WARN", f"subd cage has {tris} tris and {ngons} ngons (want all quads)"))
    elif tier == "medium" and ngons:
        out.append(("INFO", f"{ngons} ngons: OK only on flat, non-deforming faces"))

    sc = ob.matrix_world.to_scale()
    if any(abs(s - 1) > 1e-4 for s in sc) or any(abs(r) > 1e-4 for r in ob.rotation_euler):
        out.append(("WARN", f"unapplied rotation/scale (scale {tuple(round(s, 3) for s in sc)})"))
    if not ob.data.materials or any(m is None for m in ob.data.materials):
        out.append(("WARN", "missing material or empty material slot"))

    uv = bm.loops.layers.uv.active
    if uv is None:
        out.append(("FAIL" if tier != "low" else "WARN", "no UV map"))
    else:
        dens, out01 = [], 0
        a3_total = a2_total = 0.0
        for f in faces:
            a3 = f.calc_area()
            if a3 < 1e-10:
                continue
            uvs = [l[uv].uv for l in f.loops]
            a2 = 0.5 * abs(sum(uvs[i].x * uvs[i - 1].y - uvs[i - 1].x * uvs[i].y for i in range(len(uvs))))
            out01 += any(c.x < -1e-4 or c.x > 1.0001 or c.y < -1e-4 or c.y > 1.0001 for c in uvs)
            a3_total += a3
            a2_total += a2
            if a2 > 0:
                dens.append(math.sqrt(a2 / a3) * tex_res)
        zero_uv = len(faces) - len(dens)
        if zero_uv > 0 and len(dens) < 0.5 * len(faces):
            out.append(("INFO", f"{zero_uv} faces with zero UV area (expected for a palette atlas)"))
        elif zero_uv:
            out.append(("WARN", f"{zero_uv} faces with collapsed UVs"))
        if dens:
            dens.sort()
            avg = math.sqrt(a2_total / a3_total) * tex_res
            p10, p90 = dens[len(dens) // 10], dens[(len(dens) * 9) // 10]
            stats["texel_density"] = round(avg)
            lo, hi = DENSITY[tier]
            lvl = "PASS" if lo * 0.5 <= avg <= hi * 2 else "WARN"
            out.append((lvl, f"texel density {avg:.0f} px/m at {tex_res}px (target {lo}-{hi}), spread p10-p90 {p10:.0f}-{p90:.0f}"))
            if p10 > 0 and p90 / p10 > 2.5:
                out.append(("WARN", "inconsistent texel density between faces (stretching or unscaled islands)"))
        if out01:
            out.append(("INFO", f"{out01} faces outside 0-1 UV space (OK only if tiling on purpose)"))
    bm.free()
    return stats, out


def audit(names=None, tier="medium", kind="prop", tex_res=None, budget=None):
    tier = tier.lower()
    tex_res = tex_res or TEX[tier]
    dg = bpy.context.evaluated_depsgraph_get()
    obs = _pick(names)
    if not obs:
        print("FAIL no mesh objects found")
        return {"fail": 1}
    total = {"eval_tris": 0, "quads": 0}
    fails = warns = 0
    report = {}
    for ob in obs:
        stats, lines = _check_object(ob, dg, tier, tex_res)
        report[ob.name] = {"stats": stats, "issues": lines}
        total["eval_tris"] += stats["eval_tris"]
        total["quads"] += stats["quads"]
        print(f"[{ob.name}] faces {stats['faces']} (q {stats['quads']} / t {stats['tris']} / n {stats['ngons']}), "
              f"evaluated tris {stats['eval_tris']}")
        for lvl, msg in lines:
            print(f"   {lvl:4} {msg}")
            fails += lvl == "FAIL"
            warns += lvl == "WARN"

    lo, hi = budget or BUDGET[tier][kind]
    count = total["quads"] if tier == "high" else total["eval_tris"]
    unit = "cage quads" if tier == "high" else "tris"
    if count > hi:
        lvl = "FAIL"
    elif count < lo * 0.5:
        lvl = "WARN"
    else:
        lvl = "PASS"
    fails += lvl == "FAIL"
    warns += lvl == "WARN"
    print(f"BUDGET {lvl}: {count} {unit} for {tier}/{kind} (range {lo}-{hi})"
          + (f", render tris {total['eval_tris']}" if tier == "high" else ""))
    print(f"RESULT: {fails} FAIL, {warns} WARN")
    report["_total"] = {"count": count, "unit": unit, "fail": fails, "warn": warns}
    return report
