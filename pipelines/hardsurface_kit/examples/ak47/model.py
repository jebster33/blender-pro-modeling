# AKM, 880 mm, measured from a side photo of a real one. y=0 rear of the receiver, z=0 bore axis, barrel shoulder at y=614.
# The bore runs through the middle of the receiver: 33 mm below it, 32 mm above. The cover, gas tube and upper handguard share one top line.
A = "Attachments"; DOWN = Matrix.Rotation(math.pi, 4, 'Y')
def receiver(bm):
    def well(b): box(b, -12.9, 12.9, 146.5, 209, -60, 4)
    def dimple(b):
        for s in (-1,1): sil(b, [(175+7*(1 if abs(t)<90 else -1)+4*C(t), -15+4*Sn(t)) for t in range(-84,276,24)], s*14.6, s*20)
    precut(bm, lambda b: sil(b, [(0,7),(0,-31),(2.5,-33),(252,-33),(255.5,-30),(255.5,10),(6,10)], -15.6, 15.6), well, dimple)
    for y,z in ((15.5,1),(40,-11),(228,2),(245,1),(198,-15),(228,-24),(245,-24),(12,-25)):                # rivets
        for s in (-1,1): lathe(bm, [(s*15.2,2.9),(s*16.2,2.7),(s*16.8,1.5)], (0,y,z), 'X', 10)
    sil(bm, [(66,-32),(66.6,-60),(71,-66),(118,-67.4),(123.4,-64),(124.4,-32),(122.2,-32),(121.4,-62.6),(117.6,-65.2),(71.8,-63.8),(68.8,-59),(68.4,-32)], -6.5, 6.5)
    sil(bm, [(123,-32),(141,-32),(139,-50),(134,-58),(123,-59)], -5, 5)                                     # magazine catch bracket
    silY(bm, [(-15.2,-26),(-18.6,-26),(-20.4,-23.5),(-20.4,-10.5),(-18.6,-8),(-15.2,-8)], 44, 138)           # side optic rail
    sil(bm, [(-36,-5),(2,2),(2,5.4),(-36,-1.8)], -6, 6)                                                      # tang let into the stock
    for y,z in ((-10,3.2),(-29,-.4)): lathe(bm, [(z-2,2.8),(z+.6,2.8),(z+1,2)], (0,y,0), 'Z', 10)
    # rear sight block: only a few mm taller than the cover
    sil(bm, [(234,-8),(234,36),(237,38.8),(284,38.8),(296,35.5),(298,32),(298,13),(257,13),(257,-8)], -12.2, 12.2)
    for s in (-1,1): sil(bm, [(266,37.5),(296,36),(296,41),(292,44.6),(287,44.6),(281,42),(266,41)], s*7.2, s*10)
    lathe(bm, [(-11.4,3),(-10.6,4),(10.6,4),(11.4,3)], (0,291,40.4), 'X', 12)
part("AK_Receiver", receiver, org=(0,130,-12), bevel=.5, angle=38, kind="worn")

COV = [(15.2,8.8),(15.2,17.6),(14.4,22.6),(11.4,27.4),(6.6,31),(2.4,32.3)]
def cover(bm):
    i = [(13.8,9),(13.8,17.2),(13.1,21.8),(10.4,26.2),(6,29.6),(2.2,30.8)]
    win = {(3,0),(3,1),(3,2),(2,0)}                      # ejection port, plus the slot the handle runs in
    tubewin(bm, mir(COV), mir(i), [(5,1),(31,1),(116,1),(157,1),(231,1),(234.4,1)], win)
    for y in (52,78,104): silY(bm, mir([(14.9,18.5),(14.7,22.8),(11.6,27.7),(6.7,31.35),(2.45,32.7)]), y, y+7)   # pressed stiffeners
    for v in bm.verts:
        if v.co.y < 6: v.co.z = 8.8+(v.co.z-8.8)*.2                                                          # the back slopes down to the receiver
    for s in (-1,1): sil(bm, [(14,11.2),(110,11.2),(110,13.4),(14,13.4)], s*14.8, s*15.8)                     # rolled lower edge
    lathe(bm, [(-1.5,3),(-.6,4),(8,4)], (0,0,12.4), 'Y', 14)                                                 # recoil spring button
part("AK_Cover", cover, org=(0,110,10), bevel=.45, angle=30, kind="worn")

def bolt(bm):
    silY(bm, mir([(12.6,6),(12.6,17),(11.6,21.5),(9,25.4),(4,28.6)]), 158, 228)
    tube(bm, [(9,224,14.4),(20,224,14.4),(27,225,15),(33,228,17),(35.4,229.4,18)], [4.2,4.2,4.8,4.6,3], 12)
part("AK_Bolt", bolt, org=(0,190,14), bevel=.6, angle=35, kind="bolt")

def selector(bm):
    sil(bm, [(54,-11.5),(60,-13),(67,-11),(140,-3.4),(156,-1.6),(158.6,1),(158,6.6),(151,7.6),(138,5),(67,-1),(60,2.4),(53.6,0),(51.6,-5)], 16, 17.6)
    lathe(bm, [(15.4,5.2),(18.8,5.2),(19.4,4.2)], (0,60,-5.2), 'X', 16)
    sil(bm, [(148,1),(157,2),(157,6),(148,5)], 17.2, 21)
part("AK_Selector", selector, org=(0,60,-5.2), bevel=.35, kind="worn")
def trigger(bm): sil(bm, smooth([(81,-30),(83,-41),(86.5,-50),(92,-57),(97.6,-60),(98.4,-58),(94,-53),(90.6,-46),(89.4,-38),(90,-30)],2), -3.8, 3.8)
part("AK_Trigger", trigger, org=(0,86,-32), bevel=.7, seg=2, angle=45, kind="worn")
def catch(bm): sil(bm, [(135,-38),(145,-34),(145,-40),(140.4,-54),(138,-70),(134.6,-71),(133.4,-58)], -7.4, 7.4)
part("AK_MagCatch", catch, org=(0,140,-38), bevel=.5, kind="worn")

def leaf(bm):
    box(bm, -6.2, 6.2, 230, 288, 39.4, 42); box(bm, -9.6, 9.6, 270, 279, 38.8, 43.8)
    silY(bm, [(-7.4,39.2),(7.4,39.2),(7.4,47.4),(1.3,47.4),(1.3,44.6),(-1.3,44.6),(-1.3,47.4),(-7.4,47.4)], 227.6, 231)
part("AK_RearSight", leaf, org=(0,290,40.5), bevel=.3, kind="worn")

GZ = 24.2                                                # gas tube axis
def barrel(bm):
    paint_layer(bm); y = 617; pr = []
    while y < 629: pr += [(y,6.4),(y+.5,7),(y+1.1,7),(y+1.6,6.4)]; y += 1.9
    lathe(bm, [(250,10.5),(330,10),(412,8.6),(520,7.6),(612,7.4),(613,8.6),(614,8.6),(614.2,6.4)]+pr+[(631,6.2),(631,4.2),(622,4.1)], seg=20)
    PAINT(bm, lathe(bm, [(619,4.08),(622.6,4.08)], seg=14), 2)
    lathe(bm, [(296,8),(468,8)], (0,0,GZ), seg=18)                                                           # gas tube
    for s in (-1,1): sil(bm, oval(439,GZ+1.5,19,2.6,14), s*7, s*8.7)                                          # pressed flutes
    # gas block: straight tube, then the long 45 degree slope down to the barrel
    lathe(bm, [(464,8.4),(465,9.3),(488,9.3),(490,8.4)], (0,0,GZ), seg=18)
    sil(bm, [(467,15.6),(467,31),(489,32),(491,31),(504,12.6),(510,8.6),(517,7),(517,-6),(490,-6),(490,5),(484,12),(478,15.6)], -7, 7)
    lathe(bm, [(489,9),(490,10),(517,10),(518,9)], seg=18); sil(bm, [(505,-7),(515,-7),(515,-17),(505,-17)], -4, 4)
    lathe(bm, [(404,2),(603,2),(604,2.9),(611,2.9),(612,2)], (0,0,-13.4), seg=10)                              # cleaning rod
    # front sight: band, narrow tower with a window, two ears, post
    lathe(bm, [(587,9),(588,10),(610,10),(611,9)], seg=18); sil(bm, [(590,-7),(609,-7),(608,-17),(593,-17)], -4.4, 4.4)
    precut(bm, lambda b: sil(b, [(588.6,6),(610,6),(608,46),(605.6,50),(597,50),(594.6,47)], -7.2, 7.2),
           lambda b: sil(b, rrect(5,4,1.6,599.6,18.6), -20, 20), lambda b: box(b, -4.3, 4.3, 580, 620, 28.4, 60))
    lathe(bm, [(27,2.4),(34,2.4),(34.4,1.2),(46.4,1.1)], (0,601,0), 'Z', 10)
    # handguard ferrules
    loft(bm, [oring(y_,h,a,b,p=2.8) for y_,h,a,b in ((404.5,18.6,-23.4,15),(411,18.6,-23.4,15),(414,16.6,-21,13))])
    for y0,w in ((299,6),(404,7)): lathe(bm, [(y0,12.4),(y0+.8,13.4),(y0+w-.8,13.4),(y0+w,12.4)], (0,0,25.4), seg=20)
part("AK_Barrel", barrel, org=(0,300,0), bevel=.45, angle=34, kind="worn")

def handguard(bm):
    paint_layer(bm)
    loft(bm, [oring(*a, p=2.9) for a in ((255,17.6,-31,12),(258,19.2,-33.2,13.6),(272,20.8,-34,14),(287,21.2,-32.6,14),(300,20.2,-28.6,14),(314,19,-25.2,14),(335,18.6,-24,14),(375,18.2,-23,13.8),(405,17.6,-22.4,13.4))])
    loft(bm, [oring(*a, p=2.3) for a in ((304.5,12.6,13.8,37.2),(309,13.6,13.2,38.2),(355,14,13,38.4),(400,13.4,13.2,38),(404.5,12.6,13.8,37.2))])
    for y in (321,381): PAINT(bm, sil(bm, oval(y,17.6,10,1.9,14), -11.8, 11.8), 2)                            # vent slots
part("AK_Handguard", handguard, org=(0,330,0), bevel=.8, seg=2, angle=45, kind="wood")

def shear(bm):
    for v in bm.verts:
        if v.co.y < -200: v.co.y += (v.co.z+50)*.05
def stock(bm):
    loft(bm, [oring(*a, p=2.7) for a in ((1,13.4,-34.5,3.6),(-5,14.2,-37,3.6),(-30,14.6,-44.5,-1.6),(-54,15.2,-51.6,-7),(-68,15.8,-55.6,-8.8),(-80,16.4,-59,-6.6),(-92,16.9,-62.4,-4.8),(-110,17.6,-67,-4.2),(-165,19.4,-81,-4),(-228,20.6,-96.4,-4))]); shear(bm)
part("AK_Stock", stock, org=(0,0,-16), bevel=.8, seg=2, angle=45, kind="wood")
def butt(bm):
    loft(bm, [oring(*a, p=2.7) for a in ((-227.5,20.9,-97,-3.4),(-234,20.9,-97.8,-3.6),(-236,19.2,-95.6,-5.8))])
    for z in (-24,-78): lathe(bm, [(-235,4.2),(-236.6,4),(-237.2,2.8)], (0,0,z), 'Y', 12)
    lathe(bm, [(-235,8.2),(-236.5,8.2),(-237,7.2)], (0,0,-50), 'Y', 18); shear(bm)
    sil(bm, [(-190,-85),(-168,-80),(-168,-83.4),(-190,-88.6)], -5, 5)                                       # sling swivel
    tube(bm, [(-9,-178,-85),(-11,-173,-92),(-8,-169,-97),(8,-169,-97),(11,-173,-92),(9,-178,-85),(-9,-178,-85)], [1.5]*7, 8)
part("AK_ButtPlate", butt, org=(0,-230,-50), bevel=.5, angle=40, kind="worn")
def grip(bm):
    st = [(69,-31,14,-31,13.4),(69,-38,14,-38,13.6),(64,-46,15,-46,13),(57.6,-54,16,-54,12.2),(54.6,-66,14.4,-66,12),(48.6,-91,8.4,-90,12.6),(41,-116,1.6,-113,13.4),(39,-125,.6,-121,13.4),(35,-132,4.5,-130,11.6),(31,-134.4,10,-133.4,8.4)]
    sweep(bm, [((a,b),(c,d),w) for a,b,c,d,w in st], 20, 3)
    # checkered side panels: a flat raised plate, two crossing sets of ridges, a frame; then pushed out to follow the swell
    e = lambda t,u: Vector((9.5+13*t+u*(24.5+t), -114+54*t, 0)); old = set(bm.verts)
    def ridge(p, q, w, h):
        d = (q-p).normalized()*w; m = Vector((-d.y,d.x,0))
        for s in (-1,1): sil(bm, [tuple(v)[:2] for v in (p+m,q+m,q-m,p-m)], s*18, s*(20+h))
    for s in (-1,1): sil(bm, [tuple(e(*c))[:2] for c in ((0,0),(0,1),(1,1),(1,0))], s*17, s*20)
    for a,b in (((0,0),(1,0)),((0,1),(1,1)),((0,0),(0,1)),((1,0),(1,1))): ridge(e(*a), e(*b), .9, .6)
    for k in range(1,16):
        c = k/16*1.45; u0, u1 = max(0,(c-1)/.45), min(1,c/.45)
        if u1-u0 > .05: ridge(e(c-.45*u0,u0), e(c-.45*u1,u1), .42, .32); ridge(e(1-c+.45*u0,u0), e(1-c+.45*u1,u1), .42, .38)
    for v in bm.verts:
        if v not in old: v.co.x += math.copysign(12.5+(-58-v.co.z)*.018-20, v.co.x)
part("AK_Grip", grip, org=(0,42,-33), bevel=0, angle=50, kind="bakelite")

# magazine: every cross-section points at one centre, which gives the real 55 degree sweep
MC = Vector((0,368,-27))
def magsec(th, hx, a, b, c, out=0):                      # a..b: share of the depth, 0 back, 1 front
    t = th/55; back, front = 220-18*t+out, 161-17*t-out; ra, rb = back+(front-back)*a, back+(front-back)*b; m, h = (ra+rb)/2, (ra-rb)/2
    d = Vector((0,-C(th),-Sn(th))); return [MC+Vector((x,0,0))+d*(m+y) for x,y in rrect(hx, h, c, 0, 0)]
def magazine(bm):
    loft(bm, [magsec(th,12.4,0,1,2.6) for th in (-5,1,8,15,22,29,36,43,50,54)], seam=3)
    loft(bm, [magsec(th,h,0,1,2.6,o) for th,h,o in ((53.2,13.6,1.2),(55.2,13.6,1.2),(56,12.4,0))], seam=3)
    for s in (-1,1):
        for a,b,e in ((.05,.13,48),(.2,.28,48),(.35,.43,48),(.5,.58,48),(.72,.97,51)):                       # long pressed ribs, and the raised front band
            rows = []
            for th in (6,13,20,27,34,41,e):
                t = th/55; r0, r1 = 220-18*t, 161-17*t; d = Vector((0,-C(th),-Sn(th))); q = lambda f,x: MC+Vector((s*x,0,0))+d*(r0+(r1-r0)*f)
                rows.append([q(a,12),q(a+.02,13.3),q(b-.02,13.3),q(b,12)])
            loft(bm, rows, seam=None)
part("AK_Magazine", magazine, org=(0,206,-30), bevel=.45, angle=38, kind="blued")
def rounds(bm):
    for x,z in ((4.2,-17),(-4.2,-23)): tube(bm, [(x,y,z) for y in (151,152,153.4,154,155,184,189,193,193.4,200,205,207)], [5,5.6,5.6,4.7,5.6,5.2,4.3,4.2,3.9,3.4,1.6,.6], 14)
part("AK_Rounds", rounds, org=(0,178,-18), bevel=0, kind="brass")

# ---------- attachments ----------
def slant(bm):                                           # origin on the barrel shoulder
    paint_layer(bm)
    precut(bm, lambda b: lathe(b, [(.2,7.8),(1,8.6),(29,8.6),(30,7.8)], seg=22), lambda b: sil(b, [(13.5,10),(31.5,-7),(60,-7),(60,30),(13.5,30)], -20, 20))
    n = Vector((0,17,18)).normalized(); c = Vector((0,24.1,0))
    PAINT(bm, tube(bm, [c-n*3, c+n*.12], 4.6, 16), 2)
part("Muzzle_Slant", slant, coll=A, bevel=.4, angle=34, kind="worn")
def supp(bm):
    paint_layer(bm)
    lathe(bm, [(.2,10),(1,12),(12,12),(14,15),(16,19),(17,19.6),(188,19.6),(189,19),(191,19),(192,19.6),(204,19.6),(206,18),(206,7),(204.6,5.6),(194,5.6)], seg=28)
    PAINT(bm, lathe(bm, [(190,5.58),(194.4,5.58)], seg=16), 2)
    for k in range(12):
        m = Matrix.Rotation(math.tau*k/12,4,'Y'); loft(bm, [[m@Vector((x,y,z)) for x,z in ((-1.6,11.4),(1.6,11.4),(1,13),(-1,13))] for y in (2.6,11.4)], seam=None)
part("Muzzle_Suppressor", supp, coll=A, bevel=.4, kind="slide")

AZ = 48                                                  # red dot axis above its socket, which sits on the side rail
def dot(bm):
    sil(bm, [(-46,-50),(46,-50),(50,-46),(50,-26),(44,-22),(-44,-22),(-50,-26),(-50,-46)], -27, -21)
    for z0,z1 in ((-50,-46.6),(-27.4,-22.5)): box(bm, -22, -17.4, -44, 44, z0, z1)
    tube(bm, [(-27,-20,-37),(-32,-20,-37),(-33,-20,-37)], [6,6,5], 14); sil(bm, [(-24,-40),(14,-39),(20,-37),(14,-34.6),(-24,-33)], -33.5, -30)  # lock lever
    silY(bm, [(-27,-24),(-21,-24),(-21,9),(-14,15.6),(12,15.6),(12,23.6),(-18,23.6),(-27,14)], -34, 34)
    for y in (-26,12): silY(bm, mir([(13,21),(13,26.6),(8,28.4)]), y, y+14)
    c = (0,0,AZ)
    lathe(bm, [(-52,19.4),(-50.5,20.6),(-36,20.6),(-35,19),(30,19),(34,21.5),(52,21.5),(53.5,20.4),(53.5,18.6),(-52,16.8)], c, seg=28, loop=True)
    for y in (-26,12): lathe(bm, [(y,20),(y+1,21.4),(y+13,21.4),(y+14,20),(y+14,18),(y,18)], c, seg=28, loop=True)
    lathe(bm, [(18.4,9),(27,9),(28,8)], (0,-2,AZ), 'Z', 18); lathe(bm, [(18.4,8),(25,8),(26,7)], (0,-2,AZ), 'X', 16)
part("Optic_Dot", dot, org=(0,0,0), coll=A, bevel=.5, angle=34, kind="optic")
part("Optic_Dot_Glass", lambda bm: [lathe(bm, [(y,r_),(y+.6,r_)], (0,0,AZ), seg=24) for y,r_ in ((46,18),(-46,16.6))], coll=A, bevel=0, kind="glass")
def reticle(bm):
    lathe(bm, [(0,.42),(.05,.42)], (0,0,AZ), seg=12); bm.normal_update(); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.y > -.5], context='FACES')
part("Optic_Dot_Reticle", reticle, coll=A, bevel=0, kind="neon")

def lrail(bm):                                           # clamps around the lower handguard, rail faces down
    rail(bm, -43, 43, -1, 9.4)
    for y in (-36,22):
        for s in (-1,1): silY(bm, [(s*6,-1.5),(s*9,4),(s*16,2),(s*21.6,-6),(s*21.6,-33),(s*19,-33),(s*19,-7),(s*14.6,-1.6)], y, y+14); lathe(bm, [(s*21,3.4),(s*23.6,3.4),(s*24.2,2.6)], (0,y+7,-20), 'X', 10)
    rot_all(bm, DOWN)
part("Rail_Lower", lrail, coll=A, bevel=.4)
def vgrip(bm):
    clamp(bm, -19, 19, 7, 13.5)
    pr = [(6,13),(12,14)]
    for k in range(6): pr += [(20+k*11,14.2),(25+k*11,15.2),(29+k*11,14.2)]
    lathe(bm, pr+[(92,14.6),(98,15.4),(106,15.4),(108,13.6)], (0,0,0), 'Z', 22)
    rot_all(bm, DOWN)
part("Grip_Vertical", vgrip, coll=A, bevel=.6, angle=40, kind="poly")
def light(bm):
    clamp(bm, -15, 15, 8, 13)
    lathe(bm, [(-40,9.6),(-39,11),(-24,11),(-23,12.2),(16,12.2),(22,16),(24,17),(46,17),(47,16),(47,14.8),(40,13.4)], (0,0,21), seg=24)
    lathe(bm, [(-42.6,6),(-39,6)], (0,0,21), seg=14)
    for y in (27,32,37): lathe(bm, [(y,16.6),(y+.6,17.7),(y+2.2,17.7),(y+2.8,16.6)], (0,0,21), seg=24)
    rot_all(bm, DOWN)
part("Tac_Light", light, coll=A, bevel=.5, angle=34, kind="optic")
part("Tac_Light_Glass", lambda bm: lathe(bm, [(44,14.3),(44.6,14.3)], (0,0,-21), seg=20), coll=A, bevel=0, kind="glass")
