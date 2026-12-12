# M9 bayonet, 305 mm, measured from a side photo. y=0 front face of the guard, z=0 handle axis, tip at y=174.6, edge faces down.
A = "Attachments"
def pill(y0, y1, z0, z1, r, n=4):
    return [(cy+r*C(a+90*k/n), cz+r*Sn(a+90*k/n)) for cy,cz,a in ((y1-r,z1-r,0),(y0+r,z1-r,90),(y0+r,z0+r,180),(y1-r,z0+r,270)) for k in range(n+1)]
def blade(bm):
    #      y     spine  grind  edge  half widths: spine, grind, edge
    S = [(-5,16,-5.5,-16,3,3,3),(18.4,16,-5.5,-16,3,3,3),(20.6,17.6,-5.5,-16,3,3,2.4),(25,17.6,-5.5,-17.4,3,3,.18),(62,17.6,-5.4,-17.3,3,3,.18),(101.5,17.8,-5.2,-17.1,3,3,.18),(111,16.2,-4.4,-16.5,2.6,3,.18),
         (123,14,-2.8,-14.3,2.1,2.9,.18),(137,11.4,-.4,-10.4,1.6,2.6,.18),(152,8.7,2.2,-5.2,1.1,2.1,.16),(164,6.5,3.7,-.2,.7,1.4,.14),(171,5.2,4.2,2.8,.4,.7,.12),(174.6,4.7,4.5,4.3,.12,.14,.1)]
    solid = lambda b: loft(b, [[Vector(p) for p in ((h,y,t),(g,y,m),(e,y,k),(-e,y,k),(-g,y,m),(-h,y,t))] for y,t,m,k,h,g,e in S], seam=0)
    cutv = precut(bm, solid, lambda b: [sil(b, pill(19.6,100,1.6,12.6,5.4), s*1.9, s*8) for s in (-1,1)], lambda b: sil(b, pill(111.4,125.2,.2,8.4,3.9), -10, 10))
    NB(bm, cutv)                                         # thin blade: hard edges get split normals, no bevel
    z = 17.2; T = [(28,z-1.2)]                           # saw teeth on the spine
    for k in range(19): T += [(28+k*3.85,z),(28+k*3.85+1.1,z+1.7),(28+k*3.85+2.6,z+1.7),(28+k*3.85+3.6,z)]
    sil(bm, T+[(101.2,z-1.2)], -2.5, 2.5)
part("M9_Blade", blade, org=(0,60,0), bevel=0, angle=11, kind="blade")

def guard(bm):
    half = [(5,-35.6),(9.6,-33.6),(11.6,-29),(12.6,-14),(13.4,0),(12.6,14),(12.2,17)]
    ring = [(14.2*C(a), 30+14.2*Sn(a)) for a in range(-38,91,16)]                                           # muzzle ring in the upper arm
    precut(bm, lambda b: silY(b, half+ring+[(-x,z) for x,z in reversed(half+ring[:-1])], -5.2, 0), lambda b: lathe(b, [(-20,11.2),(20,11.2)], (0,0,30), seg=28))
part("M9_Guard", guard, org=(0,-2.6,0), bevel=.5, angle=40, kind="steel")
def handle(bm):
    R = [(-120,13.6),(-119,14.6),(-100,14.8),(-97,14.4),(-90,13.8)]
    for y in (-88.4,-72.2,-55.5,-38.7,-22): R += [(y-1.9,13.8),(y-.9,11.9),(y+.9,11.9),(y+1.9,13.8)]
    precut(bm, lambda b: lathe(b, R+[(-6,13.6),(-5,13)], seg=28), lambda b: [box(b, s*12.6, s*20, -88.4, -22, -1.1, 1.1) for s in (-1,1)])
part("M9_Handle", handle, org=(0,-60,0), bevel=.3, angle=34, kind="od")
def pommel(bm):
    paint_layer(bm)
    lathe(bm, [(-130.4,12.6),(-129.4,14),(-119,14)], seg=20)
    PAINT(bm, box(bm, -4.6, 4.6, -130.6, -126, 5.2, 14.2), 2)                                               # slot for the rifle lug
    for s in (-1,1):                                     # latch plates and the spring bar across them
        sil(bm, [(-129.6,-12.6),(-120.6,-12.6),(-120.6,12.6),(-129.6,12.6)], s*11.4, s*14.6)
        sil(bm, [(-127,-16),(-124,-16),(-124,14.6),(-127,16)], s*14.2, s*15.8)
    lathe(bm, [(-131.6,4.4),(-130,4.4)], seg=14)
part("M9_Pommel", pommel, org=(0,-125,0), bevel=.45, angle=38, kind="steel")

# ---------- scabbard, modelled sheathed ----------
def scab(bm):
    sec = lambda y,hx,hz,c=4: [Vector((x,y,z)) for x,z in rrect(hx,hz,c)]
    R = [sec(.6,12.4,29),sec(1.4,13.2,30),sec(5.6,13.2,30),sec(8.4,11.4,25.4),sec(24,11.4,25)]
    for k in range(19): y = 25.6+k*3.5; R += [sec(y,12.6,25.6),sec(y+1.9,12.6,25.6),sec(y+2.3,11.4,24.6),sec(y+3.1,11.4,24.6)]
    R += [sec(98,11.4,24.6),sec(101,13.6,30.6,6),sec(105,14.8,32.4,7),sec(112,14.8,32.4,7),sec(116,13.6,30.6,6),sec(119,10.4,24,4),sec(236,9,23,4)]
    loft(bm, R, seam=3)
    out = [(134,-22),(144,-31),(147,-32.2),(204,-32.2),(208,-31),(214,-22),(214,22),(208,31),(204,32.2),(147,32.2),(144,31),(134,22)]
    precut(bm, lambda b: sil(b, out, -4.6, 4.6), lambda b: sil(b, pill(149.6,189.6,24.8,28.6,1.8), -20, 20), lambda b: sil(b, pill(149.6,189.6,-28.6,-24.8,1.8), -20, 20))
part("Scabbard", scab, org=(0,110,0), coll=A, bevel=.4, angle=40, kind="od")
def plate(bm):                                           # wire cutter plate with its hook
    sil(bm, [(209,-22.4),(236,-22),(240,-15),(240,1),(243.6,4.6),(249,2.6),(249.6,-8.6),(254,-6),(258.4,7),(256,17),(237,19.4),(233,22.4),(209,22.4)], 8.6, 11.6)
    for z in (14,-14): lathe(bm, [(11.4,4.6),(13,4.6),(13.8,3.4)], (0,219,z), 'X', 14)
part("Scabbard_Plate", plate, org=(0,234,0), coll=A, bevel=.35, kind="steel")
def straps(bm):
    sec = lambda y,x,hz,t=1.2,tilt=0: [Vector((x+a,y+b*tilt,z)) for a,b,z in ((t,1,-hz),(t,1,hz),(-t,-1,hz),(-t,-1,-hz))]
    loft(bm, [sec(26,-12.6,20),sec(8,-13.6,20),sec(0,-17.6,21),sec(-60,-18.2,21),sec(-118,-18.2,21)], seam=0)                 # hanger behind the handle
    loft(bm, [sec(-60,-21.4,20.6),sec(-110,-21.6,20.6),sec(-117,-20,20.6)], seam=0)
    lathe(bm, [(-39,15.4),(-39,17.6),(-19,17.6),(-19,15.4)], seg=24, loop=True)                                              # keeper around the handle
part("Scabbard_Straps", straps, org=(0,-40,0), coll=A, bevel=.3, angle=40, kind="web")
def buckle(bm):
    paint_layer(bm)
    sil(bm, [(-98,-22),(-95,-24),(-72,-24),(-69,-20.6),(-60,-20.6),(-57,-24),(-47,-24),(-44,-22),(-44,22),(-47,24),(-57,24),(-60,20.6),(-69,20.6),(-72,24),(-95,24),(-98,22)], -25.6, -19.4)
    PAINT(bm, sil(bm, pill(-91,-84,-17,17,2), -25.7, -20), 2)
    lathe(bm, [(17,5.6),(18.8,5.6),(19.4,4.6)], (0,-29,0), 'X', 16)                                           # snap
part("Scabbard_Buckle", buckle, org=(0,-70,0), coll=A, bevel=.6, angle=40, kind="poly")
