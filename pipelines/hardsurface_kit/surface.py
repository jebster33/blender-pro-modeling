"""Worn-surface looks and the procedural shader that gets baked. Edge wear follows convex edges only."""
import bpy, types
def lin(h):
    c = [int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)
#         base     variation  dirt      worn      metal wear chips dirtAmt rough  roughWorn
LOOK = {
 "recv":  ("3d3e3b","2b2b2a","6b5c45","c0beb4", .85, .55, .50, .36, .26),
 "dark": ("2b2c2d","1f2021","594e40","b0afa9", .80, .52, .36, .32, .24),
 "mag":   ("41423d","2f2e2a","66523a","c2bfb3", .85, .62, .60, .38, .28),
 "poly": ("242526","1b1c1d","5a5143","7d7b75", .55, .26, .34, .40, .34),
 "optic": ("2d2e2f","222324","5c5342","a3a29d", .75, .40, .32, .40, .30),
 "peq":   ("585b5f","484a4d","6d6553","c6c7c8", .70, .38, .32, .42, .34),
 "supp":  ("373532","262421","6c5d48","b3aea2", .95, .66, .40, .30, .22),
 "bolt":  ("8a8a86","6a6a67","4c443a","c9c8c2", .60, .10, .40, .26, .22),
 "slide": ("2c2d2f","232426","5a5044","c2c1ba", .88, .58, .16, .30, .22),
 "rubber":("1b1b1c","141415","5a5143","4a4947", .10, .12, .34, .62, .55),
 "paint": ("a0855a","8f734d","55462f","62605c", .85, .68, .46, .46, .30),
 "bronze": ("7a5f45","6b523b","4c3d2a","b3a796", .88, .58, .36, .36, .26),
 "black": ("1c1d1e","141516","4a4238","8e8d88", .88, .60, .26, .44, .30),
 "white": ("c9c7bf","b3b0a6","6b6150","55534f", .85, .68, .52, .48, .32),
 "wood":  ("8a4a20","54260f","2a1a10","b98450", 0., .50, .40, .42, .55),
 "walnut":("6a4325","3d2413","24180f","9a7248", 0., .55, .46, .50, .60),
 "brass": ("c79c50","a3803d","5a4628","e2bd78", .60, .10, .25, .24, .20)}
COAT = {"recv":.45,"dark":.45,"mag":.45,"optic":.25,"slide":.6,"bronze":.35,"black":.25}
ALIAS = {"metal":"dark","polymer":"poly"}
def look_of(K, name, skin=""):
    looks, _, kinds = K.SKINS[skin] if skin else ({}, [], {})
    k = kinds.get(name, bpy.data.objects[name]["kind"]); k = ALIAS.get(k,k); return looks.get(k,k)
def row_of(K, name, skin=""): return {**LOOK, **K.LOOKS}[look_of(K, name, skin)]
def material(K, name, skin="", shift=0.):
    """shift = where the part sits along X in the joined bake mesh (metres)."""
    S = .001; ob = bpy.data.objects[name]; look = look_of(K, name, skin); base,var,dirt,worn,metal,wear,dirty,ro,row = row_of(K, name, skin); wood = look in ("wood","walnut"); poly = wood or look in ("poly","rubber")
    m = bpy.data.materials.new("BAKE_"+name); nt = m.node_tree; nt.nodes.clear(); N = nt.nodes; L = nt.links
    def n(t, **k):
        x = N.new(t)
        for a,b in k.items(): setattr(x,a,b)
        return x
    def mth(op, a, b=0., c=0., clamp=False):
        x = n("ShaderNodeMath", operation=op, use_clamp=clamp)
        for i,v in enumerate((a,b,c)):
            if hasattr(v,"links"): L.new(v, x.inputs[i])
            else: x.inputs[i].default_value = v
        return x.outputs[0]
    def ramp(v, lo, hi):
        x = n("ShaderNodeMapRange", interpolation_type='SMOOTHSTEP'); L.new(v, x.inputs[0]); x.inputs[1].default_value=lo; x.inputs[2].default_value=hi; return x.outputs[0]
    def mix(f, a, b, mode='MIX'):
        x = n("ShaderNodeMix", data_type='RGBA', blend_type=mode)
        for i,v in ((0,f),(6,a),(7,b)):
            if hasattr(v,"links"): L.new(v, x.inputs[i])
            else: x.inputs[i].default_value = v
        return x.outputs[2]
    sub = n("ShaderNodeVectorMath", operation='SUBTRACT'); L.new(n("ShaderNodeTexCoord").outputs["Object"], sub.inputs[0]); sub.inputs[1].default_value = (shift,0,0)
    tc = sub.outputs[0]; seed = (sum(map(ord,name))%97)*.137
    def noise(scale, det=4, rough=.6, stretch=(1,1,1), off=0, rot=(0,0,0)):
        mp = n("ShaderNodeMapping"); mp.inputs["Location"].default_value=(seed+off,seed-off,off); mp.inputs["Scale"].default_value=stretch; mp.inputs["Rotation"].default_value=rot; L.new(tc, mp.inputs[0])
        x = n("ShaderNodeTexNoise"); x.inputs["Scale"].default_value=scale; x.inputs["Detail"].default_value=det; x.inputs["Roughness"].default_value=rough; L.new(mp.outputs[0], x.inputs[0]); return x.outputs["Fac"]
    geo = n("ShaderNodeNewGeometry")
    def edge(r):
        b = n("ShaderNodeBevel", samples=8); b.inputs["Radius"].default_value=r
        d = n("ShaderNodeVectorMath", operation='DOT_PRODUCT'); L.new(b.outputs[0], d.inputs[0]); L.new(geo.outputs["Normal"], d.inputs[1]); return mth('SUBTRACT',1.,d.outputs["Value"])
    ao = n("ShaderNodeAmbientOcclusion", samples=16, only_local=True); ao.inputs["Distance"].default_value=.008; ao = ao.outputs["AO"]
    big, mid, fine, chipn = noise(28,5), noise(95,6,.65,off=3), noise(900,3,.6,off=7), noise(330,4,.72,off=11)
    # wear follows convex edges only: bevel faces (tagged attribute) + a rounded-normal test beside every hard edge
    a2 = n("ShaderNodeAmbientOcclusion", samples=64, only_local=True); a2.inputs["Distance"].default_value=.0036
    conv = mth('MULTIPLY', ramp(ao,.60,.88), ramp(a2.outputs["AO"],.95,.995))        # short test rejects inner corners and the base of pins
    at = n("ShaderNodeAttribute", attribute_name="chamfer").outputs["Fac"]
    core = mth('MULTIPLY', mth('MAXIMUM', at, ramp(edge(.0009*K.WEAR_W),.03,.15)), conv)      # ~1 mm line on the edge itself
    halo = mth('MULTIPLY', mth('MAXIMUM', at, ramp(edge(.0026*K.WEAR_W),.02,.18)), conv)     # rubbed finish next to it
    use = ramp(mth('ADD',mth('MULTIPLY',big,.6),mth('MULTIPLY',mid,.4)), .60-.28*wear, .76-.28*wear)   # some edges see more handling than others
    brk = ramp(mth('ADD',mth('MULTIPLY',chipn,.6),mth('MULTIPLY',mid,.4)), .40, .52)
    ed = mth('MULTIPLY', core, mth('MULTIPLY', mth('ADD',mth('MULTIPLY',brk,.75),.25), mth('ADD',mth('MULTIPLY',use,.8),.2)))
    chips = mth('MULTIPLY', mth('MULTIPLY', halo, use), ramp(chipn,.53,.58))         # flakes that spread inward from a worn edge
    scr = noise(190,2,.5,(1.2,.06,1.6),off=5,rot=(.5,0,.15)); scr2 = noise(210,2,.5,(1.5,1.8,.06),off=9,rot=(-.7,.2,0))
    sc = mth('MULTIPLY', mth('MAXIMUM', ramp(mth('ABSOLUTE',mth('SUBTRACT',scr,.5)),.008,.003), ramp(mth('ABSOLUTE',mth('SUBTRACT',scr2,.5)),.008,.003)), ramp(mid,.60,.68))
    bare = mth('MAXIMUM', mth('MAXIMUM', ed, mth('MULTIPLY',chips,.9)), mth('MULTIPLY',sc,.22), clamp=True)
    rub = mth('MULTIPLY', mth('MULTIPLY',halo,use), .42 if look in ('paint','white','bronze','black') else .24)
    # dust sits in cavities and in soft blotches
    cav = ramp(ao,.92,.50)
    dm = mth('MULTIPLY', mth('ADD', mth('MULTIPLY',cav,.9), mth('MULTIPLY',ramp(mth('ADD',mth('MULTIPLY',big,.5),mid),.86,1.04),.30), clamp=True), dirty, clamp=True)
    dm = mth('MULTIPLY', dm, ramp(chipn,.36,.56))
    col = mix(ramp(big,.35,.65), lin(var), lin(base)); col = mix(mth('MULTIPLY',ramp(fine,.5,.8),.07), col, lin(worn))
    if wood:                                                              # long grain along Y, dark pores, slow colour drift
        grain = mth('ADD', mth('MULTIPLY',noise(170,5,.62,(1,.035,1),off=13),.7), mth('MULTIPLY',noise(620,3,.6,(1,.02,1),off=17),.3)); pore = ramp(noise(1500,2,.5,(1,.018,1),off=19),.60,.70)
        col = mix(ramp(grain,.40,.60), lin(var), lin(base)); col = mix(mth('MULTIPLY',ramp(big,.60,.40),.35), col, lin(var)); col = mix(mth('MULTIPLY',pore,.5), col, lin(dirt))
    col = mix(dm, col, lin(dirt)); col = mix(rub, col, lin(worn)); col = mix(bare, col, lin(worn))
    col = mix(mth('MULTIPLY',ramp(ao,.80,.25),.80), col, (.006,.0055,.005,1))
    met = mth('ADD', mth('MULTIPLY', mth('SUBTRACT',1.,mth('MAXIMUM',dm,bare)), COAT.get(look,0.)), mth('MULTIPLY', bare, metal if not poly else 0.), clamp=True)
    if look in ("bolt","brass"): met = mth('SUBTRACT', 1., mth('MULTIPLY',dm,.8))
    rough = mth('ADD', ro, mth('MULTIPLY', mth('SUBTRACT',mid,.5), .32)); rough = mth('ADD', rough, mth('MULTIPLY',dm,.32)); rough = mth('SUBTRACT', rough, mth('MULTIPLY',rub,.25))
    mr = n("ShaderNodeMix"); L.new(bare, mr.inputs[0]); L.new(rough, mr.inputs[2]); mr.inputs[3].default_value=row; rough = mth('MINIMUM', mth('MAXIMUM',mr.outputs[0],.2), .95)
    h = mth('ADD', mth('MULTIPLY',fine,.22 if not poly else .5), mth('MULTIPLY',mid,.22)); h = mth('SUBTRACT', h, mth('MULTIPLY',bare,.30)); h = mth('ADD', h, mth('MULTIPLY',dm,.15))
    if wood: h = mth('ADD', mth('MULTIPLY',h,.5), mth('SUBTRACT', mth('MULTIPLY',grain,.5), mth('MULTIPLY',pore,.5)))
    sep = n("ShaderNodeSeparateXYZ"); L.new(tc, sep.inputs[0]); X,Y,Z = [mth('ADD', mth('DIVIDE',sep.outputs[i],S), ob["org"][i]) for i in range(3)]   # mm
    box_ = lambda v,lo,hi: mth('MULTIPLY', ramp(v,lo,lo+1), ramp(v,hi,hi-1))
    if name in K.STIPPLE:                                                   # moulded grip texture
        z0,z1,front = K.STIPPLE[name]; v = n("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value=560; L.new(tc, v.inputs[0])
        g = mth('MULTIPLY', mth('MULTIPLY', box_(Z,z0,z1), ramp(mth('SUBTRACT',Y,mth('MULTIPLY',Z,.31)),front,front-1)), ramp(v.outputs["Distance"],.62,.12)); h = mth('ADD', h, mth('MULTIPLY',g,1.3)); rough = mth('MINIMUM', mth('ADD', rough, mth('MULTIPLY',g,.12)), .95)
    for y0,z0,w,hh,lean,pitch in K.CHECKER.get(name,()):                     # diamond checkering, only in the normal map so it never sticks out
        t = mth('SUBTRACT',Z,z0); u = mth('SUBTRACT', mth('SUBTRACT',Y,y0), mth('MULTIPLY',t,lean)); zone = mth('MULTIPLY', box_(t,0,hh), box_(u,0,w))
        line = lambda k: mth('PINGPONG', mth('DIVIDE', mth('ADD', mth('MULTIPLY',u,k), mth('MULTIPLY',t,.62)), pitch), .5)
        g = mth('MULTIPLY', mth('MINIMUM', line(1.), line(-1.)), 2.); h = mth('ADD', h, mth('MULTIPLY', zone, mth('SUBTRACT', mth('MULTIPLY',g,1.5), 1.2)))
        col = mix(mth('MULTIPLY', zone, mth('MULTIPLY', ramp(g,.35,.0), .55)), col, lin(dirt))
    ns = n("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Normal"], ns.inputs[0])
    for img,y0,z0,w,hh,side in K.DECALS.get(name,()):                       # laser-marked text, planar from the side
        u = mth('DIVIDE', mth('SUBTRACT',Y,y0), w); u = mth('SUBTRACT',1.,u) if side=='L' else u
        cb = n("ShaderNodeCombineXYZ"); L.new(u,cb.inputs[0]); L.new(mth('DIVIDE',mth('SUBTRACT',Z,z0),hh),cb.inputs[1])
        t = n("ShaderNodeTexImage", extension='CLIP'); t.image = bpy.data.images.load(K.dir+"/decal/"+img, check_existing=True); t.image.colorspace_settings.name="Non-Color"; L.new(cb.outputs[0], t.inputs[0])
        k = mth('MULTIPLY', t.outputs["Color"], mth('GREATER_THAN', ns.outputs[0] if side=='R' else mth('MULTIPLY',ns.outputs[0],-1.), .8))
        col = mix(mth('MULTIPLY',k,.8), col, lin("3a3734") if wood or look in ("paint","white") else lin("6a6864") if look=="black" else lin("b5b2a6")); h = mth('SUBTRACT', h, mth('MULTIPLY',k,1.1))
    c = types.SimpleNamespace(name=name, look=look, skin=skin, n=n, mth=mth, ramp=ramp, mix=mix, noise=noise, lin=lin, X=X, Y=Y, Z=Z,
        NX=ns.outputs[0], NY=ns.outputs[1], NZ=ns.outputs[2], col=col, met=met, rough=rough)
    def flat(f, hexcol, r):                                               # paint a masked area one plain, unworn colour
        c.col = mix(f, c.col, lin(hexcol)); inv = mth('SUBTRACT',1.,f)
        c.met = mth('MULTIPLY',c.met,inv); c.rough = mth('ADD', mth('MULTIPLY',c.rough,inv), mth('MULTIPLY',f,r))
    c.flat = flat
    if name in K.DETAIL: K.DETAIL[name](c)
    pa = n("ShaderNodeAttribute", attribute_name="paint").outputs["Fac"]
    flat(mth('GREATER_THAN',pa,.9), "080808", .95); flat(mth('MULTIPLY',mth('LESS_THAN',pa,-.5),ramp(chipn,.28,.36)), "e9e7dc", .5)
    bv = n("ShaderNodeBevel", samples=8); bv.inputs["Radius"].default_value=.00035
    bp = n("ShaderNodeBump"); bp.inputs["Strength"].default_value=.55 if not poly else .45; bp.inputs["Distance"].default_value=.00025; L.new(h,bp.inputs["Height"]); L.new(bv.outputs[0], bp.inputs["Normal"])
    em = n("ShaderNodeEmission"); pb = n("ShaderNodeBsdfPrincipled"); L.new(bp.outputs[0], pb.inputs["Normal"]); out = n("ShaderNodeOutputMaterial")
    orm = n("ShaderNodeCombineColor"); orm.inputs[0].default_value = 1; L.new(c.rough, orm.inputs[1]); L.new(c.met, orm.inputs[2])   # glTF layout: G rough, B metal
    tgt = n("ShaderNodeTexImage"); N.active = tgt
    def mode(k, img):
        tgt.image = img
        if k=="Normal": L.new(pb.outputs[0], out.inputs[0]); return
        L.new(c.col if k=="Color" else orm.outputs[0], em.inputs[0]); L.new(em.outputs[0], out.inputs[0])
    return m, mode

def plain(K, objs):
    PRE = K.PRE
    def mk(n, **k):
        m=bpy.data.materials.get(n) or bpy.data.materials.new(n); p=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
        for a,v in k.items(): p.inputs[a.replace("_"," ")].default_value=v
        return m
    gl=mk(PRE+"_Glass",Base_Color=lin("9fc4ba"),Roughness=.02,Metallic=0.,Alpha=.04); gl.surface_render_method='BLENDED'; gl.use_transparency_overlap=False
    rd=mk(PRE+"_Neon",Base_Color=(0,0,0,1),Emission_Color=(1,0,0,1),Emission_Strength=1.5)
    bk=mk(PRE+"_Ink",Base_Color=(.002,.002,.002,1),Roughness=1.,Metallic=0.)
    nt=rd.node_tree; ou=next(x for x in nt.nodes if x.type=='OUTPUT_MATERIAL'); pb=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED')   # hide the back in Cycles too
    if not any(x.type=='MIX_SHADER' for x in nt.nodes):
        mx=nt.nodes.new("ShaderNodeMixShader"); tr=nt.nodes.new("ShaderNodeBsdfTransparent"); ge=nt.nodes.new("ShaderNodeNewGeometry")
        nt.links.new(ge.outputs["Backfacing"],mx.inputs[0]); nt.links.new(pb.outputs[0],mx.inputs[1]); nt.links.new(tr.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],ou.inputs[0])
    rd.use_backface_culling=True
    for o in objs:
        if o.type=='MESH' and o.get("kind") in ("glass","neon","ink"):
            o.data.materials.clear(); o.data.materials.append({"glass":gl,"neon":rd,"ink":bk}[o["kind"]])
