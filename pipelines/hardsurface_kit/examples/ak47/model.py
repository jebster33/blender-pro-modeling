# AK-47 (AKM pattern), 890 mm. y=0 rear of the receiver, z=0 bore axis, muzzle shoulder at y=640.
A = "Attachments"; DOWN = Matrix.Rotation(math.pi, 4, 'Y')
def receiver(bm):
    P = [(0,-11),(0,-58),(5,-62),(258,-62),(264,-56),(264,-11)]
    def well(b): box(b, -13.6, 13.6, 118, 186, -80, -24)
    def dimple(b):
        for s in (-1,1): sil(b, [(130,-50),(133,-53),(171,-53),(174,-50),(174,-40),(171,-37),(133,-37),(130,-40)], s*15.2, s*20)
    precut(bm, lambda b: sil(b, P, -16, 16), well, dimple)
    for y,z in ((12,-20),(12,-48),(92,-54),(106,-54),(202,-54),(226,-22),(250,-22),(238,-50),(252,-50)):      # rivets
        for s in (-1,1): lathe(bm, [(s*15.5,3.4),(s*16.8,3.2),(s*17.5,1.9)], (0,y,z), 'X', 10)
    sil(bm, [(20,-61),(20,-64),(31,-65),(36,-93),(42,-96),(92,-96),(98,-93),(103,-65),(119,-64),(119,-61.5),(101,-62),(95.6,-91.5),(91,-93.2),(43,-93.2),(38.6,-91.5),(33,-61)], -8, 8)
    silY(bm, [(-15.6,-46),(-19,-46),(-20.6,-43.5),(-20.6,-30.5),(-19,-28),(-15.6,-28)], 44, 148)             # side optic rail
    box(bm, -9, 9, -26, 2, -15.5, -10.4)                                                                  # rear tang
    # rear sight block, the gas tube plugs into its front
    sil(bm, [(203,-12),(203,18),(208,31),(216,36),(272,36),(274,32),(274,12),(264,8),(264,-12)], -13.2, 13.2)
    for s in (-1,1): sil(bm, [(214,35),(270,35),(270,39.5),(262,41.5),(250,39),(214,38)], s*7.2, s*10.4)
    lathe(bm, [(-14.6,3.2),(-13.8,4.2),(13.8,4.2),(14.6,3.2)], (0,262,28), 'X', 12)
part("AK_Receiver", receiver, org=(0,130,-36), bevel=.6, angle=38, kind="worn")

COV = [(15.8,-11.5),(15.8,2.5),(15.8,6),(13.6,13.5),(8.4,19.5),(3,21.5)]
def cover(bm):
    o = mir(COV); i = mir([(14.2,-10.4),(14.2,2.2),(14.2,5.2),(12.2,12.2),(7.4,17.8),(2.6,19.6)])
    win = {(3,0),(3,1),(3,2),(2,0)}                      # ejection port, plus the slot the handle runs in
    tubewin(bm, o, i, [(1,.97),(3,1),(62,1),(118,1),(194,1),(203,1)], win)
    for y in (16,32,48): silY(bm, mir([(16.6,-6),(16.6,6.4),(14.3,14.2),(8.8,20.5),(3.1,22.5)]), y, y+6)
    silY(bm, mir([(16.5,5.2),(14.2,14.1),(8.7,20.3),(3.1,22.3)]), 197, 201)
    lathe(bm, [(-4,4),(-3,5),(2,5)], (0,0,4), 'Y', 14)
part("AK_Cover", cover, org=(0,100,0), bevel=.5, angle=33, kind="worn")

def bolt(bm):
    silY(bm, mir([(12.8,-10),(12.8,2),(9.5,9),(4,11.5)]), 108, 193)
    tube(bm, [(10,180,-3.4),(22,180,-3.4),(31,183,-2),(39,187,0),(41,188,.4)], [4.6,4.6,5.4,5,3.4], 12)
    sil(bm, [(112,-6),(164,-6),(164,1),(112,1)], 12, 13.6)
part("AK_Bolt", bolt, org=(0,150,0), bevel=.6, angle=35, kind="bolt")

def selector(bm):
    sil(bm, [(38,-45),(50,-46),(57,-39),(150,-24),(186,-15),(189,-11),(187,-7.4),(176,-7.4),(148,-13),(54,-27),(41,-29),(35,-36)], 16.3, 18.3)
    lathe(bm, [(16,6),(19.4,6),(20,5)], (0,46,-37), 'X', 16)
    sil(bm, [(176,-15),(184,-13),(184,-9),(176,-10)], 18, 23)
part("AK_Selector", selector, org=(0,46,-37), bevel=.4, kind="worn")
def trigger(bm): sil(bm, smooth([(60,-58),(62,-68),(60.5,-77),(63,-85),(69,-90.5),(71.5,-89),(67.5,-82),(66.5,-75),(69,-66),(71,-58)],2), -4.2, 4.2)
part("AK_Trigger", trigger, org=(0,66,-60), bevel=.8, seg=2, angle=45)
def catch(bm): sil(bm, [(106,-60),(117,-60),(117,-70),(112.5,-84),(107,-88),(104.6,-86),(108.4,-78)], -8.6, 8.6)
part("AK_MagCatch", catch, org=(0,112,-62), bevel=.6)

def leaf(bm):
    box(bm, -6.6, 6.6, 212, 266, 37.4, 40.4); box(bm, -10.6, 10.6, 228, 238, 36.6, 42)                       # leaf and slider
    silY(bm, [(-7,40),(7,40),(7,51.4),(1.5,51.4),(1.5,47.6),(-1.5,47.6),(-1.5,51.4),(-7,51.4)], 212, 215.5)
part("AK_RearSight", leaf, org=(0,264,38), bevel=.3)

def barrel(bm):
    paint_layer(bm)
    pr = [(250,12),(300,10.5),(425,9.2),(600,8),(638,8),(640,8)]; y = 641
    pr += [(640.2,6.6)]
    while y < 654: pr += [(y,6.6),(y+.5,7.2),(y+1.1,7.2),(y+1.6,6.6)]; y += 1.9
    lathe(bm, pr+[(656,6.6),(656.6,6),(656.6,4.2),(648,4.1)], seg=20)
    PAINT(bm, lathe(bm, [(645,4.08),(648.6,4.08)], seg=14), 2)
    lathe(bm, [(270,9),(424,9)], (0,0,25), seg=18)                                                          # gas tube
    for k in range(3):
        for s in (-1,1): PAINT(bm, lathe(bm, [(s*8.2,2.3),(s*9.06,2.3)], (0,403+k*7.5,25), 'X', 10), 2)
    lathe(bm, [(418,11.4),(419,12.2),(447,12.2),(448,11)], (0,0,25), seg=18)                               # gas block
    lathe(bm, [(420,12.5),(421,13.5),(457,13.5),(458,12.5)], seg=18)
    sil(bm, [(422,4),(456,4),(447,25),(422,25)], -8.5, 8.5); sil(bm, [(428,-19),(452,-19),(456,-10),(424,-10)], -5, 5)
    lathe(bm, [(404,3),(630,3),(631,4),(639,4),(640,3)], (0,0,-17), seg=10)                                # cleaning rod
    lathe(bm, [(598,11.3),(599,12.3),(631,12.3),(632,11.3)], seg=18)                                        # front sight block
    sil(bm, [(601,8),(629,8),(622,36),(608,36)], -6.2, 6.2); sil(bm, [(602,-20),(628,-20),(630,-8),(600,-8)], -5, 5)
    for s in (-1,1): sil(bm, [(608,33),(622,33),(622,51),(618.5,57),(611.5,57),(608,51)], s*5, s*7.6)
    lathe(bm, [(35,3),(39,3),(39.4,1.5),(51.4,1.25)], (0,615,0), 'Z', 10)
    # handguard ferrules: front cap and the two on the gas tube
    loft(bm, [oring(y_,h,a,b) for y_,h,a,b in ((397,19.2,-34.4,9.4),(408,18.6,-33.6,9),(411,17,-31.6,8))])
    for y0 in (274,388): lathe(bm, [(y0,14.6),(y0+.8,15.6),(y0+7.2,15.6),(y0+8,14.6)], (0,0,25), seg=20)
part("AK_Barrel", barrel, org=(0,300,0), bevel=.5, angle=34, kind="worn")

def handguard(bm):
    loft(bm, [oring(*a) for a in ((264.5,18,-33,8.4),(268,19.6,-35.6,9.6),(285,21,-37.4,9.8),(310,22.6,-38.6,9.8),(340,22.4,-38.4,9.8),(375,20.4,-36.6,9.6),(398,18.8,-34,9))])
    loft(bm, [oring(*a, p=2.2) for a in ((281,14.6,11,40.4),(290,15.4,10.6,41),(335,15.8,10.6,41.2),(380,15.2,10.6,40.8),(389,14.6,11,40.2))])
part("AK_Handguard", handguard, org=(0,330,0), bevel=1, seg=2, angle=45, kind="wood")
def stock(bm):
    loft(bm, [oring(*a, p=2.7) for a in ((1,13.6,-53,-14.6),(-5,14.8,-54,-14),(-40,15.2,-60,-16),(-80,16,-72,-19),(-130,17.6,-92,-23),(-185,19.2,-114,-28),(-228,20,-130,-32))])
    for y,z in ((-12,-15),(-21,-15.6)): lathe(bm, [(z-2,3.2),(z+2.4,3.2),(z+2.9,2.4)], (0,y,0), 'Z', 10)
part("AK_Stock", stock, org=(0,0,-34), bevel=1, seg=2, angle=45, kind="wood")
def butt(bm):
    loft(bm, [oring(*a, p=2.7) for a in ((-227.5,20.3,-130.6,-31.6),(-233,20.3,-131.6,-32),(-235,18.6,-129.6,-34))])
    for z in (-50,-112): lathe(bm, [(-234,4.4),(-235.8,4.2),(-236.4,3)], (0,0,z), 'Y', 12)
    lathe(bm, [(-234,8.6),(-235.7,8.6),(-236.2,7.6)], (0,0,-80), 'Y', 18)
part("AK_ButtPlate", butt, org=(0,-230,-80), bevel=.5, angle=40, kind="worn")
def grip(bm):
    st = [(37,-61,-7,-59,12.4),(34,-76,-9,-72,13),(28,-92,-15,-86,13.4),(21,-110,-23,-102,14),(13,-130,-31,-119,14.4),(5,-149,-38.5,-136,14.6),(0,-162,-43,-148,14.2),(-3,-168,-44,-154,12.6)]
    sweep(bm, [((a,b),(c,d),w) for a,b,c,d,w in smooth(st,2)], 20, 2.7)
part("AK_Grip", grip, org=(0,14,-62), bevel=1, angle=50, kind="wood")

# magazine runs along an arc that starts straight down and curves forward
R, TOP = 300., (152, -42)
def arc(s):
    f = s/R; return Vector((0, TOP[0]+R*(1-math.cos(f)), TOP[1]-R*math.sin(f))), Vector((0, math.cos(f), math.sin(f)))
def magsec(s, hx, a, b, c):
    p, u = arc(s); return [p+Vector((x,0,0))+u*y for x,y in rrect(hx, (b-a)/2, c, 0, (a+b)/2)]
def magazine(bm):
    loft(bm, [magsec(s,12.8,-31.5,31.5,3) for s in (0,26,52,78,104,130,156,182)], seam=3)
    loft(bm, [magsec(s,h,a,b,3) for s,h,a,b in ((181,14.6,-33.4,34),(188,14.6,-33.4,34),(190.5,12.8,-31.5,32))], seam=3)
    for s_ in (-1,1):                                    # pressed ribs follow the curve
        for a,b in ((-24,-18),(-4,3),(17,23)):
            rows = []
            for s in (34,60,86,112,138,164,176):
                p, u = arc(s); rows.append([p+Vector((s_*x,0,0))+u*y for x,y in ((12.2,a),(14.1,a+1.2),(14.1,b-1.2),(12.2,b))])
            loft(bm, rows, seam=None)
    for s in (34,56,78,100,122,144,166):                 # ribs across the spine
        loft(bm, [magsec(t,h,24,k,2) for t,h,k in ((s,13.2,32.4),(s+1.4,13.8,33.6),(s+6.6,13.8,33.6),(s+8,13.2,32.4))], seam=None)
    p, u = arc(10); sil(bm, [(183,-52),(187.5,-53),(187.5,-60),(183,-62)], -7, 7)
part("AK_Magazine", magazine, org=(0,184,-50), bevel=.5, angle=38, kind="mag")
def rounds(bm):
    for x,z in ((4.4,-37),(-4.4,-44)): tube(bm, [(x,y,z) for y in (123,124,125.4,126,127,156,161,165,165.4,172,178,180)], [5,5.7,5.7,4.8,5.7,5.3,4.4,4.3,3.9,3.4,1.6,.6], 14)
part("AK_Rounds", rounds, org=(0,150,-40), bevel=0, kind="brass")

# ---------- attachments ----------
def slant(bm):                                           # origin on the barrel shoulder
    paint_layer(bm)
    precut(bm, lambda b: lathe(b, [(.2,9.2),(1,10.2),(30,10.2),(31,9.4)], seg=22), lambda b: sil(b, [(12,12),(34,-5),(60,-5),(60,30),(12,30)], -20, 20))
    c = Vector((0,20.6,5.4)); n = Vector((0,17,22)).normalized()                                            # bore mouth on the slanted face
    PAINT(bm, tube(bm, [c-n*3+Vector((0,2.2,-2.8)), c+n*.12+Vector((0,2.2,-2.8))], 5.2, 16), 2)
part("Muzzle_Slant", slant, coll=A, bevel=.5, angle=34)
def supp(bm):
    paint_layer(bm)
    lathe(bm, [(.2,10),(1,12),(12,12),(14,15),(16,19),(17,19.6),(188,19.6),(189,19),(191,19),(192,19.6),(204,19.6),(206,18),(206,7),(204.6,5.6),(194,5.6)], seg=28)
    PAINT(bm, lathe(bm, [(190,5.58),(194.4,5.58)], seg=16), 2)
    for k in range(12):
        m = Matrix.Rotation(math.tau*k/12,4,'Y'); loft(bm, [[m@Vector((x,y,z)) for x,z in ((-1.6,11.4),(1.6,11.4),(1,13),(-1,13))] for y in (2.6,11.4)], seam=None)
part("Muzzle_Suppressor", supp, coll=A, bevel=.4, kind="slide")

AZ = 62                                                  # red dot axis above the bore; origin over the side rail at y=96
def dot(bm):
    sil(bm, [(-46,-50),(46,-50),(50,-46),(50,-26),(44,-22),(-44,-22),(-50,-26),(-50,-46)], -27, -21)
    for z0,z1 in ((-50,-46.6),(-27.4,-22.5)): box(bm, -22, -17.4, -44, 44, z0, z1)
    tube(bm, [(-27,-20,-37),(-32,-20,-37),(-33,-20,-37)], [6,6,5], 14); sil(bm, [(-24,-40),(14,-39),(20,-37),(14,-34.6),(-24,-33)], -33.5, -30)  # lock lever
    silY(bm, [(-27,-24),(-21,-24),(-21,18),(-13,30),(12,30),(12,38),(-17,38),(-27,24)], -34, 34)
    for y in (-26,12): silY(bm, mir([(13,35),(13,40.6),(8,42.4)]), y, y+14)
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
    rail(bm, -52, 52, -1, 9.4)
    for y in (-40,26):
        for s in (-1,1): silY(bm, [(s*6,-1.5),(s*9,4),(s*17,2),(s*25.4,-12),(s*25.4,-34),(s*22.4,-34),(s*22.4,-12.6),(s*15.4,-2)], y, y+14); lathe(bm, [(s*25,3.4),(s*27.4,3.4),(s*28,2.6)], (0,y+7,-24), 'X', 10)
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
