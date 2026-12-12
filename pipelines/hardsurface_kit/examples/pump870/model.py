# Pump shotgun, 14 inch police pattern, 875 mm, measured from a side photo. y=0 rear of the receiver, z=0 bore axis, muzzle at y=549.
# Receiver runs from 16 above the bore to 44 below; the magazine tube sits 32 below the bore.
A = "Attachments"
def pill(y0, y1, z0, z1, r, n=4):                        # rounded rectangle in (y, z)
    return [(cy+r*C(a+90*k/n), cz+r*Sn(a+90*k/n)) for cy,cz,a in ((y1-r,z1-r,0),(y0+r,z1-r,90),(y0+r,z0+r,180),(y1-r,z0+r,270)) for k in range(n+1)]
def receiver(bm):
    def sec(y, top, s, hx=16.3):
        arc = [(math.copysign(abs(C(a))**.87,C(a))*hx, s+(top-s)*Sn(a)**.87) for a in range(18,163,16)]
        return [Vector((x,y,z)) for x,z in [(-14.6,-44),(14.6,-44),(hx,-42.3),(hx,s)]+arc+[(-hx,s),(-hx,-42.3)]]
    body = lambda b: loft(b, [sec(y,t,s) for y,t,s in ((0,0,-13),(8,4.8,-8.5),(28,12,-2),(50,15.2,1.4),(66,16,2.2),(198,16,2.2))], seam=0)
    precut(bm, body, lambda b: sil(b, pill(107,184,-13,10,8), -12.6, 40), lambda b: box(b, -10.5, 10.5, 70, 168, -60, -33))
    lathe(bm, [(190,13.6),(199.4,13.6),(200.4,12.8)], seg=24)
    for y,z in ((20,-29.5),(71,-29.5)):                  # trigger plate pins
        for s in (-1,1): lathe(bm, [(s*16,3.1),(s*16.9,3.1),(s*17.2,2.4)], (0,y,z), 'X', 12)
    box(bm, -9.6, 9.6, 73, 165, -41, -38.6)              # shell lifter
part("SG_Receiver", receiver, org=(0,100,-14), bevel=.55, angle=36, kind="park")
def guard(bm):
    sil(bm, smooth([(9.5,-42.5),(9.5,-50),(12,-65),(21.5,-72.5),(37,-74),(52,-71.6),(67.7,-60.5),(83.6,-52.5),(106,-47)],2)+[(106,-42.5)]+smooth([(61.3,-42.5),(61.3,-48.6),(59.7,-57.3),(49.4,-67),(39,-69.3),(28,-68.5),(20,-62),(18.3,-50),(18.3,-42.5)],2), -5.4, 5.4)
    sil(bm, [(9,-42),(9,-46.4),(60,-47.2),(69,-46),(69,-42)], -9.8, 9.8)
    lathe(bm, [(-7.4,3),(-6.8,3.6),(6.8,3.6),(7.4,3)], (0,14,-52), 'X', 14)
part("SG_TriggerGuard", guard, org=(0,50,-46), bevel=.7, angle=40, kind="park")
def trigger(bm): sil(bm, smooth([(24,-44),(25.5,-54),(29,-61),(33.6,-65.6),(35.6,-64),(32,-58.6),(30.4,-52),(31.4,-44)],2), -3.4, 3.4)
part("SG_Trigger", trigger, org=(0,28,-45), bevel=.7, seg=2, angle=45, kind="park")
def bolt(bm):
    lathe(bm, [(105,8.4),(116,12.4),(184,12.4),(185,11.8)], (0,0,-1.4), seg=24)
    sil(bm, [(150,.6),(183,.6),(183,4.6),(150,4.6)], 11, 13.2); lathe(bm, [(11,1.6),(12.8,1.6)], (0,155,-6), 'X', 10)  # extractor and pin
part("SG_Bolt", bolt, org=(0,140,0), bevel=.4, angle=38, kind="bolt")

MZ = -32                                                 # magazine tube axis
def barrel(bm):
    paint_layer(bm)
    lathe(bm, [(192,12.9),(226,12.7),(300,11.4),(400,10.8),(548,10.4),(549,10),(549,9.3),(532,9.2)], seg=26)
    PAINT(bm, lathe(bm, [(528,9.16),(532.5,9.16)], seg=18), 2)
    lathe(bm, [(190,10.4),(486,10.4)], (0,0,MZ), seg=20)                                                     # magazine tube
    lathe(bm, [(482,12.4),(483,14),(485,14.8)]+[(485.6+k*2+d,14.8-e) for k in range(5) for d,e in ((0,0),(.5,.7),(1.2,.7),(1.7,0))]+[(496.4,14.8),(499.6,12.4),(500.4,9)], (0,0,MZ), seg=24)  # knurled cap
    lathe(bm, [(499,3),(503,3),(503.6,4.2),(507.4,4.2),(508.4,3.2)], (0,0,MZ), seg=12)                        # sling stud
    sil(bm, [(486,-7),(497,-7),(496,-20),(487,-20)], -5, 5)                                                  # barrel lug
    sil(bm, [(523,9),(539,9),(536,13),(526,13)], -2.2, 2.2)
    PAINT(bm, lathe(bm, [(12,.9),(13.3,1),(13.9,2),(15.4,2.4),(16.8,1.9),(17.5,.8)], (0,531,0), 'Z', 12), -1)
part("SG_Barrel", barrel, org=(0,370,-8), bevel=.4, angle=34, kind="park")

def pump(bm):
    full = lambda y,hx=22,a=-53.5,b=-4.8: oring(y,hx,a,b,p=2.7)
    def groove(y): return [q if p.z > -18 else q2 for p,q,q2 in ((p,p,g) for p,g in zip(full(y),full(y,20.9,-52.4,-5.6)))]
    R = [full(287,20,-51.6,-7),full(289.4,21.4,-53,-5.4),full(306)]
    for k in range(17): y = 317+k*8; R += [full(y),groove(y+1.2),groove(y+3),full(y+4.2)]
    loft(bm, R+[full(462),full(477,21.2,-52.6,-5.4),full(483,19,-49.6,-8)])
part("SG_Pump", pump, org=(0,385,-30), bevel=.3, angle=50, kind="walnut")
def bars(bm):                                            # what the pump pushes: rear collar and two action bars
    lathe(bm, [(280,13.4),(281,14.6),(288,14.6)], (0,0,MZ), seg=22)
    for s in (-1,1): sil(bm, [(180,-36),(284,-36),(284,-27),(180,-27)], s*11.4, s*13.6)
part("SG_ActionBars", bars, org=(0,240,-32), bevel=.35, kind="park")

def lean(bm, y0=-225):                                   # the butt face leans forward at the toe
    for v in bm.verts:
        if v.co.y < y0: v.co.y += (-106-v.co.z)*.085*min(1,(y0-v.co.y)/60)
def stock(bm):
    loft(bm, [oring(*a, p=2.5) for a in ((5,15.2,-45.6,2.6),(0,15.9,-47.4,0),(-20,15.4,-51.7,-8.8),(-38,14.8,-59.4,-16.6),(-49,14.6,-69,-21),(-56,14.6,-79,-23.6),(-61,14.5,-91,-25.4),(-65.6,14.2,-101.4,-26.8),(-71,14.2,-103.6,-27.8),(-79,14.8,-99,-27),(-91,15.8,-94,-25.6),(-107,16.8,-92.4,-26.8),(-155,19,-107.5,-32),(-225,21,-136.5,-40),(-297,22,-166,-47.8))]); lean(bm)
    lathe(bm, [(-151,3.4),(-147.6,3.4),(-147,2),(-136,2)], (0,-246,0), 'Z', 10)
part("SG_Stock", stock, org=(0,-60,-50), bevel=.8, seg=2, angle=45, kind="walnut")
def pad(bm):
    paint_layer(bm)
    loft(bm, [oring(*a, p=2.5) for a in ((-296.5,22.2,-166.4,-47.5),(-299,22.6,-167,-47),(-318,22.6,-168,-47),(-322,20.6,-165,-50))])
    for k in range(13):                                  # triangular vents down both sides
        z = -60-k*7.6; u = 1 if k%2 else -1
        PAINT(bm, sil(bm, [(-314,z+u*2.6),(-303,z+u*2.6),(-308.5,z-u*3)], -22.75, 22.75), 2)
    lean(bm)
part("SG_ButtPad", pad, org=(0,-308,-106), bevel=.5, angle=40, kind="rubber")

# ---------- attachments ----------
def trail(bm): rail(bm, -56, 56, -1.4, 9)
part("Rail_Top", trail, coll=A, bevel=.4)
def reflex(bm):                                          # origin on the rail top
    silZ(bm, [(-12.5,-23),(12.5,-23),(14,-20),(14,21),(12,23),(-12,23),(-14,21),(-14,-20)], -.5, 4.2)
    silZ(bm, [(-9,-22.4),(9,-22.4),(12,-17),(12,2),(-12,2),(-12,-17)], 4, 7.2); silZ(bm, [(-4,-18),(4,-18),(4,-9),(-4,-9)], 7, 8.2)
    ho = mir([(7,1),(14,1),(14.6,6),(14.6,19),(12.6,24.4),(7,27.4)]); hi = mir([(5.5,5.2),(10.6,5.2),(12,7.5),(12,18.4),(10.3,22.3),(5.8,24.4)])
    rr = lambda z: 5-max(0,z-5)*-.12-max(0,14-z)*.75; ff = lambda z: 20.5+max(0,z-10)*.03
    r = lambda pts, f, d=0: [Vector((x,f(z)+d,z)) for x,z in pts]
    sh = lambda k: [(x*k,14+(z-14)*k) for x,z in ho]; g = [(x*1.04,14+(z-14)*1.03) for x,z in hi]
    loft(bm, [r(ho,rr,.8), r(sh(.96),rr), r(g,rr), r(hi,rr,.8), r(hi,ff,-.8), r(g,ff), r(sh(.96),ff), r(ho,ff,-.8)], loop=True, seam=0)
    for s in (-1,1): lathe(bm, [(s*13.6,4.2),(s*15.4,4.2),(s*16,3.5)], (0,9,8), 'X', 14)
    for v in bm.verts: v.co.z += 5
    clamp(bm, -20, 20, 5.2, 13.2); lathe(bm, [(13,4.4),(17.6,4.4),(18.4,3.6)], (0,0,-1), 'X', 12)
part("Optic_Reflex", reflex, coll=A, bevel=.4, kind="optic")
def rglass(bm):
    g = mir([(5.6,10.1),(10.8,10.1),(12.2,12.4),(12.2,23.5),(10.4,27.5),(5.9,29.6)]); prism(bm, [Vector((x,15,z)) for x,z in g], [Vector((x,15.8,z)) for x,z in g])
part("Optic_Reflex_Glass", rglass, coll=A, bevel=0, kind="glass")
part("Optic_Reflex_Reticle", lambda bm: lathe(bm, [(14.7,.42),(14.8,.42)], (0,0,20), seg=14), coll=A, bevel=0, kind="neon")

def light(bm):                                           # barrel clamp with the light on the right
    lathe(bm, [(-9,11),(-9,13.4),(-8,14.2),(8,14.2),(9,13.4),(9,11)], seg=24, loop=True)
    box(bm, 12, 26, -7, 7, -5, 5); lathe(bm, [(-18,3.6),(-13,3.6)], (0,0,0), 'X', 10)
    lathe(bm, [(-40,7),(-39,8.2),(-28,8.2),(-27,9),(16,9),(22,12),(24,12.6),(42,12.6),(43,11.8),(43,10.8),(38,9.8)], (33,0,0), seg=22)
    lathe(bm, [(-42.6,5),(-39,5)], (33,0,0), seg=14)
    for y in (26,30.6,35.2): lathe(bm, [(y,12.2),(y+.5,13.1),(y+2,13.1),(y+2.5,12.2)], (33,0,0), seg=22)
part("Tac_Light", light, coll=A, bevel=.4, angle=34, kind="optic")
part("Tac_Light_Glass", lambda bm: lathe(bm, [(40.6,10.5),(41.2,10.5)], (33,0,0), seg=20), coll=A, bevel=0, kind="glass")

def breacher(bm):                                        # toothed standoff, origin at the muzzle
    paint_layer(bm)
    lathe(bm, [(-9,10.7),(-9,12.2),(-8,13),(26,13),(27,12.4),(27,9.6),(6,9.6),(6,10.7)], seg=24, loop=True)
    for k in range(8):
        m = Matrix.Rotation(math.tau*k/8,4,'Y'); loft(bm, [[m@Vector((x*f,y,z)) for x,z in ((-3.4,9.7),(3.4,9.7),(3.9,12.9),(-3.9,12.9))] for y,f in ((25,1),(31,.9),(35,.35))], seam=None)
    for s in (-1,1):
        for y in (10,18): PAINT(bm, lathe(bm, [(s*11,2.6),(s*13.12,2.6)], (0,y,0), 'X', 12), 2)
part("Muzzle_Breacher", breacher, coll=A, bevel=.35, angle=34, kind="park")
def supp(bm):
    paint_layer(bm)
    lathe(bm, [(-9,11),(-8,13.4),(4,13.4),(7,18),(9,19.4),(70,19.4),(71,18.7),(73,18.7),(74,19.4),(136,19.4),(137,18.7),(139,18.7),(140,19.4),(196,19.4),(198,18),(198,11.6),(196,10),(186,10)], seg=28)
    PAINT(bm, lathe(bm, [(182,9.96),(186.4,9.96)], seg=18), 2)
part("Muzzle_Suppressor", supp, coll=A, bevel=.4, kind="slide")

SH = [(-44+k*22) for k in range(5)]                      # shells in the side saddle; origin on the left receiver wall
def hull(bm, c, ax): lathe(bm, [(12,10),(58,10),(60,9.4),(60.6,8),(59,6.4),(58.6,2)], c, ax, 18)
def brass(bm, c, ax): lathe(bm, [(0,10.4),(.4,11),(1.6,11),(2,10.2),(15,10.2),(15.4,9.8)], c, ax, 18); lathe(bm, [(-.25,3),(.3,3)], c, ax, 12)
def saddle(bm):
    sil(bm, pill(-58,58,-24,12,4), -2.2, .6)
    for y in SH:
        d = .35*((y//22)%2); lathe(bm, [(-17-d,10.3),(-17-d,11.8),(1+d,11.8),(1+d,10.3)], (-13.4,y,0), 'Z', 18, loop=True)
    for y in (-33,33): lathe(bm, [(-1.5,3.6),(-3.6,3.6),(-4.2,2.8)], (0,y,7), 'X', 12)
part("Shell_Carrier", saddle, coll=A, bevel=.4, kind="poly")
part("Shell_Carrier_Hulls", lambda bm: [hull(bm, (-13.4,y,-40), 'Z') for y in SH], coll=A, bevel=0, kind="hull")
part("Shell_Carrier_Brass", lambda bm: [brass(bm, (-13.4,y,-40), 'Z') for y in SH], coll=A, bevel=0, kind="brass")
part("Ammo_Shell", lambda bm: hull(bm, (0,0,0), 'Y'), coll=A, bevel=0, kind="hull")                          # loose shell for loading
part("Ammo_Shell_Brass", lambda bm: brass(bm, (0,0,0), 'Y'), coll=A, bevel=0, kind="brass")
