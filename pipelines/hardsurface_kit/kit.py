"""Hard-surface kit pipeline: build -> assemble -> UV -> bake -> check -> preview -> export.
Start it with go.py. README.md describes the model/cfg format."""
import argparse, contextlib, hashlib, inspect, io, json, logging, math, os, sys, time, types
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import surface
from surface import lin, look_of, row_of
from freeze import freeze

D = bpy.data.objects
DEFAULTS = dict(PRE="KIT", NAME=None, ROOT=None, SOCK={}, MOUNT={}, SETS=None, FULL=[], BARE=[], STIPPLE={}, CHECKER={}, DECALS={}, OPEN={}, SKINS={}, HIDDEN={},
                WEAR_W=1., GROUPS={}, RIDES={}, HOSTS={}, MERGE={}, MOVES={}, LOOKS={}, VIEWS=None, BARE_TEXT="base model", DETAIL={}, TIER="medium", KIND=None, RES=1024)
PLAIN = ("glass", "neon", "ink")            # untextured kinds
def say(*a): print("KIT", *a, flush=True)

# ---------------------------------------------------------------- setup
def gpu():
    """Fastest discrete GPU only: with an integrated GPU enabled too, every bake waits for the slow one."""
    p = bpy.context.preferences.addons["cycles"].preferences
    for t in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
        try: p.compute_device_type = t
        except TypeError: continue
        p.get_devices(); ds = [d for d in p.devices if d.type == t]
        if ds: break
    else: return None
    best = next((d for d in ds if not any(w in d.name for w in ("(TM) Graphics", "UHD", "Iris"))), ds[0])
    for d in p.devices: d.use = d == best
    bpy.context.scene.cycles.device = 'GPU'; return best.name

def load(path):
    K = types.SimpleNamespace(**DEFAULTS); K.dir = os.path.abspath(path).replace("\\", "/"); f = K.dir+"/cfg.py"
    if os.path.exists(f):
        g = {}; exec(compile(open(f, encoding="utf8").read(), f, "exec"), g)
        for k in DEFAULTS:
            if k in g: setattr(K, k, g[k])
    K.NAME = K.NAME or K.PRE; return K

def group(c): return list(bpy.data.collections[c].objects) if c in bpy.data.collections else []
def parts(): return [o for c in ("Base", "Attachments") for o in group(c) if o.type == 'MESH']
def solid(): return [o for o in parts() if not o.get("linked") and o["kind"] not in PLAIN]
def visible_all():
    for o in D: o.hide_render = o.hide_viewport = False; o.hide_set(False)
def select(obs):
    for o in bpy.context.view_layer.objects.selected: o.select_set(False)
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]

def build(K):
    for o in list(D): D.remove(o)
    g = {"__name__": "model"}
    for f in (HERE+"/lib.py", K.dir+"/model.py"): exec(compile(open(f, encoding="utf8").read(), f, "exec"), g)
    if not K.SETS: K.SETS = {"Main": [o.name for o in solid()]}
    have = {n for s in K.SETS.values() for n in s}
    miss = [o.name for o in solid() if o.name not in have]; gone = [n for n in have if n not in D]
    assert not miss and not gone, f"cfg SETS: in no set {miss}, do not exist {gone}"

def base_of(K, n): return max((m for m in K.MOUNT if n == m or n.startswith(m+"_")), key=len, default=n)
def assemble(K):
    if K.SOCK:
        c = bpy.data.collections.new("Sockets"); bpy.context.scene.collection.children.link(c)
        for n, v in K.SOCK.items():
            o = D.new(n, None); c.objects.link(o); o.empty_display_type = 'ARROWS'; o.empty_display_size = .015
            o.location = Vector(v[:3])*.001; o.rotation_euler = (0, v[3] if len(v) > 3 else 0, 0)
    for o in group("Attachments"):
        b = base_of(K, o.name)
        if b in K.MOUNT: s = D[K.MOUNT[b]]; o.location = s.location+Vector(o["org"])*.001; o.rotation_euler = s.rotation_euler
    for n, a in K.OPEN.items(): D[n].rotation_euler.x = a
    bpy.context.view_layer.update()
def show(K, att):
    for o in group("Attachments"): o.hide_render = o.hide_viewport = base_of(K, o.name) not in att

# ---------------------------------------------------------------- UV
def uv(K):
    visible_all()
    for o in parts():
        if not o.get("linked"): freeze(o)
    for o in parts():
        if o.get("linked"): o.modifiers.clear(); o.data = D[o["linked"]].data
    for m in list(bpy.data.meshes):
        if not m.users: bpy.data.meshes.remove(m)      # otherwise exported mesh names get .001 suffixes
    for o in parts():
        if not o.get("linked"): o.data.name = o.name
    for s, names in K.SETS.items():
        obs = [D[n] for n in names]
        for o in obs:
            if not o.data.uv_layers: o.data.uv_layers.new(name="UVMap")
        select(obs); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
        bpy.ops.uv.unwrap(method='CONFORMAL', margin=.002); bpy.ops.uv.average_islands_scale()
        for o in obs:                                  # walls nobody sees up close give their texels to the outside
            if o.name not in K.HIDDEN: continue
            bm = bmesh.from_edit_mesh(o.data); l = bm.loops.layers.uv.active
            for f in bm.faces:
                if K.HIDDEN[o.name](f.calc_center_median()*1000, f.normal):
                    for x in f.loops: x[l].uv *= .3
            bmesh.update_edit_mesh(o.data)
        # AABB fills the page within a few percent of CONCAVE and is instant; CONCAVE took up to 40 s
        bpy.ops.uv.pack_islands(margin=.004, margin_method='FRACTION', rotate=True, shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT')
        a = u = 0
        for o in obs:
            m = o.data; m.calc_loop_triangles(); w = m.uv_layers.active.data
            for t in m.loop_triangles: p, q, r = (w[i].uv for i in t.loops); u += abs((q-p).cross(r-p))/2; a += t.area
        say(f"uv {s}: {K.RES*math.sqrt(u/a):.0f} px/m, fill {u:.2f}")

# ---------------------------------------------------------------- bake
def code_key(f):
    walk = lambda c: c.co_code.hex()+repr(c.co_names)+"".join(walk(k) if hasattr(k, "co_code") else repr(k) for k in c.co_consts)
    return walk(f.__code__)
def bake_key(K, st, skin, spp):
    h = hashlib.sha1(repr((K.RES, spp, K.WEAR_W, surface.COAT, inspect.getsource(surface.material), skin)).encode())
    for n in K.SETS[st]:
        o = D[n]; m = o.data
        for seq, a, w in ((m.vertices, "co", 3), (m.loops, "vertex_index", 1), (m.uv_layers.active.data, "uv", 2), (m.loops, "normal", 3)):
            x = np.empty(len(seq)*w, np.int32 if w == 1 else np.float32); seq.foreach_get(a, x); h.update((x if w == 1 else np.round(x, 5)+0.).tobytes())
        for a in ("chamfer", "paint"):
            at = m.attributes.get(a)
            if at: x = np.empty(len(at.data), np.int32 if at.data_type == 'INT' else np.float32); at.data.foreach_get("value", x); h.update(x.tobytes())
        h.update(repr((n, look_of(K, n, skin), row_of(K, n, skin), list(o["org"]), K.STIPPLE.get(n), K.CHECKER.get(n), K.DECALS.get(n), n in K.DETAIL and code_key(K.DETAIL[n]))).encode())
        for d in K.DECALS.get(n, ()): h.update(open(K.dir+"/decal/"+d[0], "rb").read())
    return h.hexdigest()

def bake(K, final):
    """Every stale set of every skin goes into ONE joined mesh, so a full bake is 3 Cycles calls however many parts there are.
    Sets whose geometry, UVs and look did not change are loaded from disk instead."""
    tex = K.out+"/textures" if final else K.dir+"/.cache/draft"; os.makedirs(tex, exist_ok=True); spp = 16 if final else 4
    stamp = K.dir+f"/.cache/bake_{'final' if final else 'draft'}.json"; old = json.load(open(stamp)) if os.path.exists(stamp) else {}
    jobs = [(st, "") for st in K.SETS]+[(st, sk) for sk, v in K.SKINS.items() for st in v[1]]
    keys = {st+sk: bake_key(K, st, sk, spp) for st, sk in jobs}
    path = lambda st, sk, k: f"{tex}/{K.PRE}_{st}{sk}_{k}.png"; maps = lambda sk: ("Color", "ORM")+(() if sk else ("Normal",))
    todo = [(st, sk) for st, sk in jobs if old.get(st+sk) != keys[st+sk] or not all(os.path.exists(path(st, sk, k)) for k in maps(sk))]
    img = {}
    for st, sk in jobs:
        for k in maps(sk):
            if (st, sk) in todo:
                im = bpy.data.images.new(f"{K.PRE}_{st}{sk}_{k}", K.RES, K.RES, alpha=False)
                im.generated_color = {"Normal": (.5, .5, 1, 1), "ORM": (1, .4, .35, 1), "Color": lin(row_of(K, K.SETS[st][0], sk)[0])}[k]   # strips thinner than a texel keep the base colour
            else: im = bpy.data.images.load(path(st, sk, k)); im.name = f"{K.PRE}_{st}{sk}_{k}"
            im.colorspace_settings.name = "sRGB" if k == "Color" else "Non-Color"; img[st+sk, k] = im
    if todo:
        s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = spp; s.cycles.use_denoising = s.cycles.use_adaptive_sampling = False
        b = s.render.bake; b.use_selected_to_active = False; b.margin = 6; b.margin_type = 'EXTEND'; b.use_clear = False; b.normal_g = 'POS_Y'
        hidden = {o.name: o.hide_render for o in D}; copies = []; modes = []; x = 0
        for st, sk in todo:
            for n in K.SETS[st]:
                o = D[n]; w = [v[0] for v in o.bound_box]; x -= min(w)
                c = D.new("bake", o.data.copy()); s.collection.objects.link(c); c.location.x = x
                m, mode = surface.material(K, n, sk, x); c.data.materials.clear(); c.data.materials.append(m)
                c.data.polygons.foreach_set("material_index", [0]*len(c.data.polygons))
                x += max(w)+.05; copies.append(c); modes.append((m, mode, st, sk))
        j = D.new("bake_all", bpy.data.meshes.new("bake_all")); s.collection.objects.link(j); j.data.uv_layers.new(name="UVMap")
        bpy.context.view_layer.update(); select([j]+copies); bpy.ops.object.join()
        for o in D: o.hide_render = o is not j and o != j      # a bake syncs every renderable object, so leave only this one
        skip = bpy.data.images.new("skip", 8, 8)
        for k in ("Color", "ORM", "Normal"):
            if k == "Normal" and all(sk for _, sk in todo): continue
            for m, mode, st, sk in modes: mode(k, img[st+sk, k] if k in maps(sk) else skip)
            bpy.ops.object.bake(type='NORMAL' if k == "Normal" else 'EMIT')
        me = j.data; D.remove(j); bpy.data.meshes.remove(me); bpy.data.images.remove(skip)
        for m, *_ in modes: bpy.data.materials.remove(m)
        for n, v in hidden.items(): D[n].hide_render = v
        for st, sk in todo:
            for k in maps(sk): im = img[st+sk, k]; im.filepath_raw = path(st, sk, k); im.file_format = 'PNG'; im.save()
            if final:                                            # engines that want separate maps
                px = np.empty(K.RES*K.RES*4, np.float32); img[st+sk, "ORM"].pixels.foreach_get(px)
                for k, ch in (("Roughness", 1), ("Metalness", 2)):
                    g = np.repeat(px[ch::4], 4); g[3::4] = 1; t = bpy.data.images.new("t", K.RES, K.RES, alpha=False); t.colorspace_settings.name = "Non-Color"
                    t.pixels.foreach_set(g); t.filepath_raw = path(st, sk, k); t.file_format = 'PNG'; t.save(); bpy.data.images.remove(t)
        json.dump(keys, open(stamp, "w"))
    for st, sk in jobs:
        m = bpy.data.materials.new(f"{K.PRE}_{st}{sk}"); m.use_fake_user = True; nt = m.node_tree; nt.nodes.clear(); new = nt.nodes.new
        pb = new("ShaderNodeBsdfPrincipled"); ou = new("ShaderNodeOutputMaterial"); t = {}
        for i, k in enumerate(("Color", "ORM", "Normal")):
            t[k] = new("ShaderNodeTexImage"); t[k].image = img.get((st+sk, k)) or img[st, k]; t[k].location = (-700, 300-300*i)
        sp = new("ShaderNodeSeparateColor"); sp.location = (-350, 0); nn = new("ShaderNodeNormalMap"); nn.location = (-350, -300); ou.location = (350, 0)
        for a, z in ((pb.outputs[0], ou.inputs[0]), (t["Color"].outputs[0], pb.inputs["Base Color"]), (t["ORM"].outputs[0], sp.inputs[0]), (sp.outputs[1], pb.inputs["Roughness"]),
                     (sp.outputs[2], pb.inputs["Metallic"]), (t["Normal"].outputs[0], nn.inputs["Color"]), (nn.outputs[0], pb.inputs["Normal"])): nt.links.new(a, z)
    for st, names in K.SETS.items():
        for n in names: D[n].data.materials.clear(); D[n].data.materials.append(bpy.data.materials[f"{K.PRE}_{st}"])
    surface.plain(K, parts()); say("baked", ", ".join(a+b for a, b in todo) or "nothing", f"| reused {len(jobs)-len(todo)} of {len(jobs)} sets")
def merge(K):
    """After the bake, join parts that never move on their own into one mesh. Same texture page, so still one material per page."""
    visible_all()
    for new, names in K.MERGE.items():
        select([D[n] for n in names]); bpy.ops.object.join(); o = D[names[0]]; o.name = o.data.name = new
        for st, v in K.SETS.items():
            if set(v) & set(names): K.SETS[st] = [n for n in v if n not in names]+[new]
def skin(K, sk, on=True):
    for st in (K.SKINS[sk][1] if sk else ()):
        for n in K.SETS[st]: D[n].data.materials[0] = bpy.data.materials[f"{K.PRE}_{st}{sk if on else ''}"]

# ---------------------------------------------------------------- checks
def zfight():
    """Visible coplanar faces from different shells of one part flicker in game."""
    for o in solid():
        m = o.data; m.calc_loop_triangles()
        V = [v.co.copy() for v in m.vertices]; T = [tuple(t.vertices) for t in m.loop_triangles]; N = [t.normal.copy() for t in m.loop_triangles]; A = [t.area for t in m.loop_triangles]
        b = BVHTree.FromPolygons(V, T); bad = {}
        for i, t in enumerate(T):
            if A[i] < 2e-7: continue
            for w in ((.34, .33, .33), (.7, .15, .15), (.15, .7, .15), (.15, .15, .7)):
                p = V[t[0]]*w[0]+V[t[1]]*w[1]+V[t[2]]*w[2]
                hit = any(j != i and n.dot(N[i]) > .999 and A[j] > 1e-7 and not set(T[j]) & set(t) for co, n, j, d in b.find_nearest_range(p, 8e-6))
                if hit and b.ray_cast(p+N[i]*2e-5, N[i], .05)[0] is None: bad[tuple(round(c*1000) for c in p)] = 1
        if bad: say("ZFIGHT", o.name, "at (mm, local)", list(bad)[:5])
def clash(K):
    """Attachments on different sockets can be worn together, so they may not cut into each other. A clamp on its own host may."""
    dg = bpy.context.evaluated_depsgraph_get(); tree = {}
    for o in solid():
        b = base_of(K, o.name)
        if b in K.MOUNT: e = o.evaluated_get(dg).data; tree.setdefault(b, []).append(BVHTree.FromPolygons([o.matrix_world @ v.co for v in e.vertices], [tuple(p.vertices) for p in e.polygons]))
    for a in tree:
        for b in tree:
            if a < b and K.MOUNT[a] != K.MOUNT[b] and b != K.HOSTS.get(a) and a != K.HOSTS.get(b) and any(x.overlap(y) for x in tree[a] for y in tree[b]): say("CLASH", a, "cuts into", b)

def audit(K):
    g = {}; exec(open(HERE+"/../../scripts/mesh_audit.py", encoding="utf8").read(), g); b = io.StringIO()
    with contextlib.redirect_stdout(b): g["audit"]([o.name for o in solid()], tier=K.TIER, kind=K.KIND or ("hero" if K.ROOT else "prop"), tex_res=1024)
    name = ""
    for l in b.getvalue().splitlines():
        if l.startswith("["): name = l.split("]")[0]+"] "
        if "RESULT" in l or "BUDGET" in l: say("audit", l.strip())
        elif l.strip().startswith("FAIL"): say("audit", name+l.strip())

# ---------------------------------------------------------------- previews
def studio(center, r):
    s = bpy.context.scene; w = s.world = bpy.data.worlds.get("Kit") or bpy.data.worlds.new("Kit"); w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.32, .35, .4, 1); bg.inputs[1].default_value = .6; k = r/.48
    for n, loc, e, c, sz in (("Key", (1.1, .6, 1.0), 60, (1, .97, .92), .9), ("Fill", (-1.2, .9, .5), 40, (.85, .92, 1), 1.2), ("Rim", (.2, -1.3, .9), 48, (1, .86, .68), .7),
                             ("Under", (.4, .3, -1.1), 8, (1, .85, .65), 1.2), ("Top", (-.2, .1, 1.4), 24, (.9, .95, 1), 1.0)):
        o = D.get("L_"+n)
        if not o: o = D.new("L_"+n, bpy.data.lights.new("L_"+n, 'AREA')); s.collection.objects.link(o)
        o.location = center+Vector(loc)*k; o.data.energy = e*k*k*.75; o.data.color = c; o.data.size = sz*k; o.rotation_euler = (-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .2
def backdrop(on):
    """Flat checker range, so aim views prove the glass is clear and the reticle lines up."""
    for o in list(D):
        if o.name.startswith("BG_"): D.remove(o)
    if not on: return
    def add(n, v, a, b, sc):
        m = bpy.data.materials.get(n) or bpy.data.materials.new(n); nt = m.node_tree; nt.nodes.clear(); e, c, t, ou = (nt.nodes.new("ShaderNode"+x) for x in ("Emission", "TexChecker", "TexCoord", "OutputMaterial"))
        c.inputs[1].default_value = a; c.inputs[2].default_value = b; c.inputs[3].default_value = sc
        for p, q in ((t.outputs["Object"], c.inputs[0]), (c.outputs[0], e.inputs[0]), (e.outputs[0], ou.inputs[0])): nt.links.new(p, q)
        me = bpy.data.meshes.new(n); me.from_pydata(v, [], [(0, 1, 2, 3)]); me.materials.append(m); bpy.context.scene.collection.objects.link(D.new(n, me))
    add("BG_wall", [(-20, 25, -2), (20, 25, -2), (20, 25, 12), (-20, 25, 12)], (.30, .42, .55, 1), (.36, .48, .60, 1), .5)
    add("BG_floor", [(-20, 2, -1.5), (20, 2, -1.5), (20, 25, -1.5), (-20, 25, -1.5)], (.22, .2, .15, 1), (.28, .25, .19, 1), 1)
    for i, x in enumerate((0, -2.6, 2.6)): add(f"BG_t{i}", [(x-.45, 20, -1.4), (x+.45, 20, -1.4), (x+.45, 20, .65), (x-.45, 20, .65)], (.75, .35, .08, 1), (.85, .8, .7, 1), 4)
def pose(K, n, a):
    """Same order as the Luau pose(): travel along the rest axes, then turn. Riders follow."""
    o = D[n]; turn, sl = K.MOVES[n]; t = s = a; M = o.matrix_world.copy()
    if turn and sl: t, s = min(a, 1), max(a-1, 0)
    if sl: M = M @ Matrix.Translation(Vector(sl)*.001*s)
    if turn: M = M @ Matrix.Rotation(math.radians(turn[0]*t), 4, 'X') @ Matrix.Rotation(math.radians(turn[1]*t), 4, 'Z') @ Matrix.Rotation(math.radians(-turn[2]*t), 4, 'Y')
    move = M @ o.matrix_world.inverted(); ride = [r for r, h in K.RIDES.items() if h == n]
    for x in parts():
        if x == o or x.name in ride or base_of(K, x.name) in ride: x.matrix_world = move @ x.matrix_world
def previews(K, final, only=None):
    s = bpy.context.scene; out = K.out+"/previews" if final else K.dir+"/.cache/draft"; os.makedirs(out, exist_ok=True); r = s.render
    r.engine = 'CYCLES' if final else 'BLENDER_EEVEE'; s.cycles.samples = 32; s.cycles.use_denoising = s.cycles.denoising_use_gpu = s.cycles.use_adaptive_sampling = r.use_persistent_data = True; s.cycles.adaptive_threshold = .03
    if not final: s.eevee.taa_render_samples = 16
    W, H = (1600, 900) if final else (960, 540); r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'
    cam = D.new("KitCam", bpy.data.cameras.new("KitCam")); s.collection.objects.link(cam); s.camera = cam; cam.data.clip_start = .005; shots = []
    for name, v in (K.VIEWS or {"front": dict(dir=(1, 1, .35)), "back": dict(dir=(-1, -1, .35)), "side": dict(dir=(1, 0, .02))}).items():
        if only and name not in only: continue
        sk = v.get("skin") if K.SKINS else None; show(K, v.get("att", K.FULL)); skin(K, sk); rest = {o: o.matrix_world.copy() for o in parts()}
        for n, a in v.get("pose", {}).items(): pose(K, n, a)
        bpy.context.view_layer.update(); P = [o.matrix_world @ Vector(c) for o in parts() if not o.hide_render for c in o.bound_box]
        lo = Vector(map(min, zip(*P))); hi = Vector(map(max, zip(*P))); mid = (lo+hi)/2; studio(mid, (hi-lo).length/2); cam.data.lens = v.get("lens", 50); aim = v.get("aim")
        if aim: cam.location = Vector(aim)*.001; cam.rotation_euler = (math.pi/2, 0, 0)
        else:
            d = Vector(v["dir"]).normalized(); q = d.to_track_quat('Z', 'Y'); cam.rotation_euler = q.to_euler(); inv = q.inverted(); tx = 18/cam.data.lens; ty = tx*H/W
            if "at" in v: cam.location = Vector(v["at"])*.001+d*(v["size"]*.0005/ty)          # close-up: size = visible height in mm
            else: cam.location = mid+d*max(max(abs(p.x)/tx, abs(p.y)/ty)*1.06+p.z for p in (inv @ (p-mid) for p in P))      # back off until every corner fits
        backdrop(bool(aim)); r.film_transparent = not aim; r.filepath = f"{out}/{name}.png"; bpy.ops.render.render(write_still=True); shots.append(r.filepath)
        for o, m in rest.items(): o.matrix_world = m
        skin(K, sk, False)
    backdrop(False); show(K, K.FULL)
    cols = 2 if len(shots) < 5 else 3; w, h = 800, 450; rows = -(-len(shots)//cols); sheet = np.zeros((rows*h, cols*w, 4), np.float32); sheet[:] = (.09, .09, .1, 1)
    for i, p in enumerate(shots):                                 # one contact sheet, so reviewing costs one image
        im = bpy.data.images.load(p); im.scale(w, h); a = np.empty(w*h*4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4); bpy.data.images.remove(im)
        y = (rows-1-i//cols)*h; x = (i % cols)*w; k = a[..., 3:4]; cell = sheet[y:y+h, x:x+w]; cell[..., :3] = a[..., :3]*k+cell[..., :3]*(1-k)
    im = bpy.data.images.new("sheet", cols*w, rows*h); im.pixels.foreach_set(sheet.ravel()); im.filepath_raw = out+"/sheet.png"; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)
    say("SHEET", out+"/sheet.png", "| left to right, top to bottom:", ", ".join(os.path.basename(p)[:-4] for p in shots))

# ---------------------------------------------------------------- export
def export(K):
    """Kit GLB per skin, one GLB per swappable part (origin = mount point), Luau module when the kit has a ROOT."""
    logging.disable(logging.WARNING); visible_all(); ps = parts(); socks = group("Sockets")
    def out(path, obs):
        select(obs); bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_apply=False, export_tangents=False, export_animations=False, export_cameras=False, export_lights=False)
    kids = {m: [o.name for o in ps if o.name != m and base_of(K, o.name) == m] for m in K.MOUNT}
    for n in K.GROUPS.values(): kids[n[0]] = n[1:]
    def each(folder, names):
        os.makedirs(folder, exist_ok=True)
        for g, obs in names.items():
            obs = [D[n] for n in obs]; keep = [(o, o.matrix_world.copy()) for o in obs]; inv = obs[0].matrix_world.inverted()
            for o, m in keep: o.matrix_world = inv @ m
            bpy.context.view_layer.update(); out(f"{folder}/{g}.glb", obs)
            for o, m in keep: o.matrix_world = m
            bpy.context.view_layer.update()
    ALL = {**K.GROUPS, **{m: [m]+kids[m] for m in K.MOUNT if not D[m].get("linked")}}; kit = f"{K.out}/{K.PRE}_Kit"
    out(kit+".glb", ps+socks)
    if ALL: each(K.out+"/parts", ALL)
    for sk, (_, sets, _) in K.SKINS.items():
        skin(K, sk); out(f"{kit}_{sk}.glb", ps+socks); hit = {n for s in sets for n in K.SETS[s]}
        each(f"{K.out}/parts/{sk}", {g: o for g, o in ALL.items() if hit & set(o)}); skin(K, sk, False)
    if K.ROOT: luau(K, kids)
    show(K, K.FULL); say("exported to", K.out, "|", 1+len(K.SKINS), "kits,", len(ALL), "parts")
def luau(K, kids):
    v3 = lambda v: "Vector3.new(%.4f, %.4f, %.4f)" % tuple(x+0. for x in v); conv = lambda v: (v[0], v[2], -v[1])   # Blender (x,y,z) -> Roblox (x,z,-y)
    mv = []
    for n, (turn, slide) in K.MOVES.items():
        c = D[n].bound_box; lo = Vector(map(min, zip(*c))); hi = Vector(map(max, zip(*c))); mid, s = (lo+hi)/2, hi-lo; f = []
        if turn: f += ["hinge = "+v3(conv([-mid[i]/s[i] for i in range(3)])), "turn = Vector3.new(%g, %g, %g)" % turn]
        if slide: f += ["slide = "+v3(conv([slide[i]/1000/s[i] for i in range(3)]))]
        mv.append(f"\t{n} = {{ {', '.join(f)} }},")
    kv = lambda d: ", ".join(f'{a} = "{b}"' for a, b in d.items()); rides = dict(K.RIDES)
    for a, b in K.RIDES.items(): rides.update({e: b for e in kids.get(a, [])})
    kits = " or ".join(f"{K.PRE}_Kit_{s}" for s in K.SKINS); t = open(HERE+"/Kit.template.lua").read()
    for k, v in {"PRE": K.PRE, "PREFIX": K.PRE+"_", "ROOT": K.ROOT, "NAME": K.NAME, "DEFAULT": ", ".join(f'"{b}"' for b in K.BARE), "HOSTS": kv(K.HOSTS), "RIDES": kv(rides),
                 "EXTRA": "\n".join("\t%s = { %s }," % (a, ", ".join(f'"{x}"' for x in b)) for a, b in kids.items() if b), "MOVES": "\n".join(mv), "BARE": K.BARE_TEXT,
                 "ATT": next(iter(K.FULL), "Part"), "POSE": next(iter(K.MOVES), "Part"),
                 "NOTE": f"\n-- Skins: pass the imported {kits} model as the kit, everything else is the same." if kits else ""}.items(): t = t.replace(f"@{k}@", v)
    assert "@" not in t, "unfilled field in Kit.template.lua"; open(f"{K.out}/{K.PRE}Kit.lua", "w").write(t)

# ---------------------------------------------------------------- run
def run(path, out=None, final=False, shape=False, views=None):
    K = load(path); K.out = os.path.abspath(out or K.dir+"/out").replace("\\", "/"); os.makedirs(K.dir+"/.cache", exist_ok=True); t0 = time.time(); lap = []
    if not final: K.RES //= 2
    def step(f, *a):
        t = time.time(); f(*a); lap.append(f"{f.__name__} {time.time()-t:.1f}s")
    dev = gpu(); step(build, K); step(assemble, K); step(clash, K); dg = bpy.context.evaluated_depsgraph_get()
    say(len(parts()), "parts,", sum(len(p.vertices)-2 for o in parts() for p in o.evaluated_get(dg).data.polygons), "tris | device", dev or "CPU, no GPU found")
    if final: os.makedirs(K.out, exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=f"{K.out}/{K.PRE}_source_editable.blend", copy=True)
    if shape: K.SKINS = {}; surface.plain(K, parts()); step(previews, K, False, views)
    else:
        step(uv, K); step(bake, K, final); step(merge, K); step(zfight); step(audit, K); step(previews, K, final, views)
        if final: step(export, K); bpy.ops.wm.save_as_mainfile(filepath=f"{K.out}/{K.PRE}_modular.blend")
    say("time:", ", ".join(lap), f"| total {time.time()-t0:.1f}s")

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("path"); a.add_argument("--out"); a.add_argument("--final", action="store_true"); a.add_argument("--shape", action="store_true"); a.add_argument("--views", nargs="*")
    run(**vars(a.parse_args(sys.argv[sys.argv.index("--")+1:])))
