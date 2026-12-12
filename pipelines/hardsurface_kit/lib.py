"""Modeling helpers, loaded into the model file's namespace by kit.py.
Units while modeling: millimetres. World: +Y = front/muzzle, +Z = up, +X = right side.
Side profiles are (y, z) pairs; W(y, z, x) turns one into a point."""
import bpy, bmesh, math
from mathutils import Vector, Matrix
S = .001
def W(y, z, x=0): return Vector((x, y, z))
C = lambda a: math.cos(math.radians(a)); Sn = lambda a: math.sin(math.radians(a))

def col(name):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c)
    return c

def faces_between(bm, a, b, closed=True):
    n = len(a); out = []
    for j in range(n if closed else n-1):
        k = (j+1) % n
        out.append(bm.faces.new((a[j], a[k], b[k], b[j])))
    return out

def NB(bm, vs):
    """Flag vertices whose edges skip the bevel (already chamfered profiles, hidden inner walls)."""
    l = bm.verts.layers.int.get("nb")
    for v in vs: v[l] = 1
def loft(bm, rings, loop=False, seam=0, nb=False):
    """Skin closed rings of equal count. loop=True joins last to first (hollow parts), else caps."""
    vs = [[bm.verts.new(p) for p in r] for r in rings]
    if nb: NB(bm, [v for r in vs for v in r])
    pairs = list(zip(vs, vs[1:])) + ([(vs[-1], vs[0])] if loop else [])
    for a, b in pairs: faces_between(bm, a, b)
    if not loop:
        bm.faces.new(vs[0]); bm.faces.new(vs[-1])
    if seam is not None:
        for a, b in pairs:
            e = bm.edges.get((a[seam], b[seam]))
            if e: e.seam = True
    return vs

AX = {'Y': lambda a, u, v: Vector((u, a, v)), 'X': lambda a, u, v: Vector((a, u, v)), 'Z': lambda a, u, v: Vector((u, v, a))}
def lathe(bm, prof, c=(0,0,0), axis='Y', seg=16, loop=False, phase=0.5):
    """prof = [(distance along axis, radius)]. Seam sits at the bottom/hidden side."""
    c = Vector(c); rings = []
    for a, r in prof:
        rings.append([c + AX[axis](a, r*math.cos(t), r*math.sin(t))
                      for t in (math.tau*(i+phase)/seg - math.pi/2 for i in range(seg))])
    return loft(bm, rings, loop, nb=True)

def prism(bm, a, b): return loft(bm, [a, b], seam=None)
def sil(bm, pts, x0, x1):
    """Side silhouette [(y, z)] extruded from x0 to x1."""
    return prism(bm, [W(p, q, x0) for p, q in pts], [W(p, q, x1) for p, q in pts])
def silY(bm, pts, y0, y1):
    """Front silhouette (x, z) extruded along the gun, plain coords."""
    return prism(bm, [Vector((x, y0, z)) for x, z in pts], [Vector((x, y1, z)) for x, z in pts])
def silZ(bm, pts, z0, z1):
    return prism(bm, [Vector((x, y, z0)) for x, y in pts], [Vector((x, y, z1)) for x, y in pts])
def box(bm, x0, x1, y0, y1, z0, z1): return silY(bm, [(x0,z0),(x1,z0),(x1,z1),(x0,z1)], y0, y1)
def mir(half): return half + [(-x, z) for x, z in reversed(half)]   # half listed for +X, no centre points
def oval(cx, cy, rx, ry, n=12): return [(cx+rx*math.cos(math.tau*i/n), cy+ry*math.sin(math.tau*i/n)) for i in range(n)]
def rrect(hx, hy, c, cx=0, cy=0):
    """Chamfered rectangle."""
    return [(cx+a, cy+b) for a, b in [(-hx+c,-hy),(hx-c,-hy),(hx,-hy+c),(hx,hy-c),(hx-c,hy),(-hx+c,hy),(-hx,hy-c),(-hx,-hy+c)]]

def tubewin(bm, outer, inner, stations, windows):
    """Hollow tube along Y with real cut-through windows on clean quads.
    stations = [(y, scale)], windows = {(station index, profile index)}."""
    n = len(outer)
    O = [[bm.verts.new((x*s, y, z*s)) for x, z in outer] for y, s in stations]
    I = [[bm.verts.new((x, y, z)) for x, z in inner] for y, s in stations]
    NB(bm, [v for r in I for v in r]); m = len(stations)
    win = lambda i, j: (i, j % n) in windows
    for i in range(m-1):
        for j in range(n):
            k = (j+1) % n
            if not win(i, j):
                bm.faces.new((O[i][j], O[i][k], O[i+1][k], O[i+1][j]))
                bm.faces.new((I[i][j], I[i+1][j], I[i+1][k], I[i][k]))
            else:
                if not win(i, j-1): bm.faces.new((O[i][j], O[i+1][j], I[i+1][j], I[i][j]))
                if not win(i, j+1): bm.faces.new((O[i][k], I[i][k], I[i+1][k], O[i+1][k]))
                if i and not win(i-1, j): bm.faces.new((O[i][j], I[i][j], I[i][k], O[i][k]))
                if not win(i+1, j): bm.faces.new((O[i+1][j], O[i+1][k], I[i+1][k], I[i+1][j]))
    for i in (0, m-1):
        for j in range(n):
            k = (j+1) % n
            if i or not win(0, j): bm.faces.new((O[i][j], O[i][k], I[i][k], I[i][j]))
    bmesh.ops.delete(bm, geom=[v for r in O+I for v in r if not v.link_faces], context='VERTS')             # left inside wide windows
    for i in range(m-1):
        for R in (O, I):
            e = bm.edges.get((R[i][0], R[i+1][0]))
            if e: e.seam = True

def sweep(bm, st, n=12, p=2.6):
    """st = [(outer (y,z), inner (y,z), half width)] -> rounded bar through them."""
    rings = []
    for o, i, w in st:
        o, i = W(*o), W(*i); c = (o+i)/2; d = (o-i)/2; r = []
        for k in range(n):
            t = math.tau*k/n; ct, st_ = math.cos(t), math.sin(t)
            f = lambda v: math.copysign(abs(v)**(2/p), v)
            r.append(c + d*f(ct) + Vector((w*f(st_), 0, 0)))
        rings.append(r)
    return loft(bm, rings, seam=n//2)

def smooth(pts, k=2):
    """Catmull-Rom resample of open point list (any tuple length): k segments per span."""
    P = [Vector(p) for p in pts]; out = []
    for i in range(len(P)-1):
        a, b, c, d = P[max(i-1,0)], P[i], P[i+1], P[min(i+2,len(P)-1)]
        for j in range(k):
            t = j/k; out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return [tuple(v) for v in out+[P[-1]]]

def oring(y, hx, z0, z1, p=2.6, n=20, x=0):
    """Rounded cross-section at y for loft(): half width hx, from z0 up to z1. p=2 ellipse, higher = boxier. Stocks, handguards, bands."""
    f = lambda v: math.copysign(abs(v)**(2/p), v)
    return [Vector((x+hx*f(Sn(360*k/n)), y, (z0+z1)/2-(z1-z0)/2*f(C(360*k/n)))) for k in range(n)]

PITCH, SLOT = 10, 5.25             # MIL-STD-1913: 10 mm pitch, 5.25 mm slots
NECK, WIDE = 7.8, 10.56            # half widths, rail is 21.2 mm across
def rail(bm, y0, y1, z0, zt, xf=None):
    """Picatinny rail as one connected mesh: base bar, teeth extruded from its top. zt = top of teeth."""
    zn = zt-4.8; n = int((y1-y0+SLOT)//PITCH); L = n*PITCH-SLOT; s = (y0+y1-L)/2
    ys = []
    for i in range(n): ys += [s+i*PITCH, s+i*PITCH+PITCH-SLOT]
    ys[0], ys[-1] = y0, y1
    sec = lambda y: [(-NECK,y,z0),(NECK,y,z0),(NECK,y,zn),(-NECK,y,zn)]
    M = xf or Matrix()
    # only the top strip carries the tooth loops; side walls and floor stay single n-gons
    top = [[bm.verts.new(M @ Vector((sx*NECK, y, zn))) for y in ys] for sx in (-1, 1)]
    b = [bm.verts.new(M @ Vector(p)) for p in ((-NECK,y0,z0),(NECK,y0,z0),(NECK,y1,z0),(-NECK,y1,z0))]
    NB(bm, b+top[0]+top[1])
    bm.faces.new(b); bm.faces.new([b[0], b[3]] + top[0][::-1]); bm.faces.new([b[1], b[2]] + top[1][::-1])
    bm.faces.new((b[0], b[1], top[1][0], top[0][0])); bm.faces.new((b[3], b[2], top[1][-1], top[0][-1]))
    for i in range(len(ys)-1):
        lo = (top[0][i], top[1][i], top[1][i+1], top[0][i+1])
        if i % 2: bm.faces.new(lo); continue
        prev = lo
        for hw, z in ((WIDE, zt-3.0), (WIDE, zt-1.92), (8.52, zt)):
            cur = [bm.verts.new(M @ Vector((sx*hw, y, z))) for sx, y in ((-1,ys[i]),(1,ys[i]),(1,ys[i+1]),(-1,ys[i+1]))]
            if z < zt: NB(bm, cur)
            faces_between(bm, prev, cur); prev = cur
        bm.faces.new(prev)

def clamp(bm, y0, y1, top=5, half=13.5, low=-5.7):
    """Rail grabber, rail-local frame (z=0 is the rail top). Fits any rail in this kit."""
    silY(bm, [(half,low),(half,top),(-half,top),(-half,low),(-8.4,low),(-10.92,-3.24),(-10.92,-1.8),(-8.76,.18),(8.76,.18),(10.92,-1.8),(10.92,-3.24),(8.4,low)], y0, y1)

def screw(bm, c, axis, h, r, seg=10, slot=True):
    """Round head with a real slot: c = base centre, h = signed height."""
    c = Vector(c); vs = lathe(bm, [(0, r), (h*.75, r), (h, r*.82)], c, axis, seg, phase=0)
    return vs

def mark(ob, angle):
    """Hard edges: bevelled where the bevel pays off, split normals where the profile is already chamfered."""
    bm = bmesh.new(); bm.from_mesh(ob.data)
    todo = set(bm.faces)                       # every closed shell must face outward (engines cull backfaces)
    while todo:
        st = [todo.pop()]; isl = list(st)
        while st:
            for e in st.pop().edges:
                for f in e.link_faces:
                    if f in todo: todo.remove(f); st.append(f); isl.append(f)
        vol = 0
        for f in isl:
            v = [l.vert.co for l in f.loops]
            for k in range(1, len(v)-1): vol += v[0].dot(v[k].cross(v[k+1]))
        if vol < 0: bmesh.ops.reverse_faces(bm, faces=isl); print("flipped shell in", ob.name, len(isl))
    nb = bm.verts.layers.int.get("nb")
    w = bm.edges.layers.float.get("bevel_weight_edge") or bm.edges.layers.float.new("bevel_weight_edge")
    for e in bm.edges:
        hard = e.is_manifold and e.calc_face_angle(0) > math.radians(angle); e[w] = 0; e.smooth = True
        if hard:
            e.seam = True
            if any(v[nb] for v in e.verts): e.smooth = False
            else: e[w] = 1
    bm.to_mesh(ob.data); bm.free()

def cut(ob, fn):
    """Exact boolean difference with a temporary cutter built by fn(bm)."""
    me = bpy.data.meshes.new("cut"); c = bpy.data.objects.new("cut", me); bpy.context.scene.collection.objects.link(c)
    bm = bmesh.new(); bm.verts.layers.int.new("nb"); fn(bm); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    c.location = ob.location; me.transform(Matrix.Scale(S, 4) @ Matrix.Translation(-Vector(ob["org"])))
    m = ob.modifiers.new("B", 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = c; m.solver = 'EXACT'
    ob.modifiers.move(len(ob.modifiers)-1, 0)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    for k in ob.modifiers: k.show_viewport = (k == m)
    dg.update(); new = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.remove(m)
    for k in ob.modifiers: k.show_viewport = True
    old = ob.data; ob.data = new; bpy.data.meshes.remove(old); new.name = ob.name
    bpy.data.objects.remove(c); bpy.data.meshes.remove(me); mark(ob, 35)

def part(name, fn, org=(0,0,0), coll="Base", bevel=0.5, seg=1, angle=35, kind="metal"):
    """Build one object. org = pivot in modeling units; mesh is stored relative to it, in metres."""
    old = bpy.data.objects.get(name)
    if old:
        m = old.data; bpy.data.objects.remove(old)
        if m and not m.users: bpy.data.meshes.remove(m)
    bm = bmesh.new(); bm.verts.layers.int.new("nb"); fn(bm)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    org = Vector(org)
    bmesh.ops.transform(bm, matrix=Matrix.Scale(S, 4) @ Matrix.Translation(-org), verts=bm.verts)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.shade_smooth(); me.materials.append(None); me.materials.append(None)   # slot 1 tags bevel faces for the wear mask
    ob = bpy.data.objects.new(name, me); col(coll).objects.link(ob)
    ob.location = org*S; ob["org"] = list(org); ob["kind"] = kind
    mark(ob, angle)
    if bevel:
        b = ob.modifiers.new("Bevel", 'BEVEL'); b.width = bevel/1000; b.segments = seg
        b.limit_method = 'WEIGHT'; b.mark_seam = True; b.material = 1; b.use_clamp_overlap = True
        b.miter_outer = 'MITER_ARC' if seg > 1 else 'MITER_SHARP'; b.harden_normals = False
    ob.modifiers.new("WN", 'WEIGHTED_NORMAL').keep_sharp = True
    return ob

def PAINT(bm, rings, v=-1):
    """-1 = white mark, 2 = black hole, picked up by the bake. Layer must exist before geometry: call paint_layer first."""
    l = bm.verts.layers.int.get("paint")
    for r in rings:
        for x in r: x[l] = v
def paint_layer(bm): bm.verts.layers.int.new("paint")
def tube(bm, pts, radii, seg=10):
    """Round bar through 3D points."""
    P = [Vector(p) for p in pts]; rings = []; ref = None
    for i, p in enumerate(P):
        d = (P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized()
        u = d.orthogonal().normalized() if ref is None else (ref-d*ref.dot(d)).normalized()
        ref = u; w = d.cross(u); r = radii[i] if hasattr(radii,'__len__') else radii
        rings.append([p+u*r*math.cos(math.tau*k/seg)+w*r*math.sin(math.tau*k/seg) for k in range(seg)])
    return loft(bm, rings, nb=True)
def rot_all(bm, M):
    for v in bm.verts: v.co = M @ v.co
def precut(bm, solid, *cutters):
    """Boolean one clean shell on its own, then add it to bm. Exact booleans misbehave on overlapping shells."""
    o = part("_tmp", solid, bevel=0)
    for c in cutters: cut(o, c)
    me = o.data; old = set(bm.verts); bm.from_mesh(me)
    new = [v for v in bm.verts if v not in old]
    for v in new: v.co /= S
    bpy.data.objects.remove(o); bpy.data.meshes.remove(me); return new
def link(name, source, coll="Attachments"):
    """Second copy of a part that shares its mesh and texture (left and right rail). Give it its own MOUNT."""
    o = bpy.data.objects[source].copy(); o.name = name; o["linked"] = source; col(coll).objects.link(o); return o
