# Mosin-Nagant 91/30, 1230 mm. y=0 cocking knob, z=0 bore axis, muzzle at y=880.
A = "Attachments"
def wood(bm):
    paint_layer(bm)
    st = [(-349,19.4,-131,-53),(-340,20.6,-132.5,-52),(-270,21,-119,-46),(-200,20,-101,-39.5),(-140,18,-82,-32),(-95,16.4,-66,-25.5),(-60,15.8,-55,-20.5),(-25,16.2,-48,-16),(10,18.4,-44,-12.8),(45,20.8,-42.5,-9.2),(100,22,-42.5,-7.6),(170,22,-42,-6),(225,20.4,-37,-2),(300,18.4,-31,0),(420,16.8,-26.5,.6),(560,15.2,-23,.8),(700,13.8,-20,.8),(786,12.8,-17.6,.6),(792,12.4,-17,.4)]
    J = [(468,15.6,-24.6,-.3),(470,16.4,-25.3,.6)]                                                           # split under the rear band: two shorter UV islands, twice the texel density
    for s in (st[:15]+J[1:], J[:1]+st[15:]): loft(bm, [oring(y,h,a,b,p=2.5) for y,h,a,b in s])
    for q in (((337,13.6,-4,14.2),(343,14.2,-4,14.8),(470,13.1,-4,13.5)),((468,12.4,-3.6,12.8),(640,12,-4,12.2),(762,11.2,-4,11.2),(768,10.6,-4,10.6))): loft(bm, [oring(*a, p=2.1) for a in q])          # upper handguard
    for y,z,hx in ((418,-13,17.4),(-214,-72,20.6)): PAINT(bm, sil(bm, oval(y,z,11,3.6,14), -hx, hx), 2)                                               # sling slots
part("MOS_Stock", wood, org=(0,0,-40), bevel=1, seg=2, angle=45, kind="walnut")

def furniture(bm):                                                                                          # steel on the stock
    loft(bm, [oring(y,h,a,b,p=2.5) for y,h,a,b in ((-348,20.8,-132.8,-51.6),(-353,20.6,-132.6,-51.6),(-354.5,19.4,-131,-53))])
    sil(bm, [(-352,-52.5),(-322,-50),(-322,-47.6),(-346,-49),(-352,-51)], -7, 7)
    for z in (-70,-112): lathe(bm, [(-353,4.2),(-355,4),(-355.6,2.8)], (0,0,z), 'Y', 12)
    for y0,h,a,b in ((462,17.4,-26.6,14.6),(714,14.8,-21.2,12.6)):                                          # barrel bands
        loft(bm, [oring(y,h-d,a+d,b-d,p=2.4) for y,d in ((y0,.8),(y0+.8,0),(y0+13.2,0),(y0+14,.8))]); lathe(bm, [(h-1,3),(h+1.6,3),(h+2.2,2)], (0,y0+7,-12), 'X', 10)
    loft(bm, [oring(*q, p=2.4) for q in ((784,13.6,-18.6,9.4),(785,14,-19,9.8),(803,13.4,-18,9.6),(805,12.2,-16.6,8.6))])                             # nose cap
    # magazine box and trigger guard in one piece
    sil(bm, [(90,-38),(172,-38),(172,-45),(167,-68),(158,-73),(150,-72.5),(100,-57),(91,-52)], -9.4, 9.4)
    sil(bm, [(16,-41),(16,-45),(30,-46.4),(37,-61),(46,-68.4),(80,-68.4),(95,-58),(95,-54),(80,-65.4),(47,-65.4),(40,-59.4),(33.6,-43),(33,-41)], -7, 7)
    sil(bm, [(160,-40),(206,-38),(206,-40.6),(200,-43.4),(160,-45)], -9, 9); lathe(bm, [(-44.4,5),(-41,5)], (0,194,0), 'Z', 12); lathe(bm, [(-46.4,5),(-42,5)], (0,20,0), 'Z', 12)
part("MOS_Furniture", furniture, org=(0,100,-45), bevel=.5, angle=38, kind="worn")
def floorplate(bm): sil(bm, [(98,-56.4),(150,-72.4),(158,-73.4),(163,-71.6),(163,-74.6),(157,-76.4),(149,-75.4),(97,-59.4)], -7.4, 7.4)
part("MOS_Floorplate", floorplate, org=(0,161,-73), bevel=.4, kind="worn")

def receiver(bm):
    n = 24; a = [(math.cos(math.radians(15*i+7.5)), math.sin(math.radians(15*i+7.5))) for i in range(n)]
    port = {(1,j) for j in (22,23,0,1,2,3,4,5,6)}; slot = {(0,j) for j in (2,3,4)}                          # open loading port, slot for the handle in the rear bridge
    tubewin(bm, [(x*16.8,z*16.8) for x,z in a], [(x*12.6,z*12.6) for x,z in a], [(44,1),(90,1),(166,1),(190,1),(210,1),(214,.94)], port|slot)
    sil(bm, [(-30,-21),(44,-16),(44,-9),(20,-12.4),(-30,-18)], -7, 7)                                       # tang
    silY(bm, [(5,15.4),(8,15.4),(8,19),(5,19)], 84, 90); silY(bm, [(-8,15.4),(-5,15.4),(-5,19),(-8,19)], 84, 90)  # clip guide
    box(bm, -19, -15.6, 112, 184, -9, 9)                                                                    # scope base on the left wall
    for y in (124,172): lathe(bm, [(-18.6,3.6),(-20,3.4),(-20.6,2.4)], (0,y,0), 'X', 10)
part("MOS_Receiver", receiver, org=(0,130,0), bevel=.4, angle=33, kind="worn")

LIFT = 60
def bolt(bm):
    lathe(bm, [(22,9.6),(23,10.6),(52,10.6),(53,11.8),(158,11.8),(160,11)], seg=22)
    pr = [(0,8),(1.5,11.4)]
    for k in range(4): pr += [(3+k*3.2,11.6),(4+k*3.2,10.8)]
    lathe(bm, pr+[(16,11.4),(17,9),(23,9)], seg=20)                                                         # knurled cocking knob
    sil(bm, [(60,10),(158,10),(158,13.4),(60,13.4)], -3, 3)                                                 # guide rib, top left when locked
    for v in bm.verts:
        if v.co.z > 9.9 and abs(v.co.x) < 3.01 and 59 < v.co.y < 159: v.co = Matrix.Rotation(math.radians(-50),4,'Y') @ v.co
    tube(bm, [(9,99,0),(20,99,0),(31,99,-1),(40,99,-5),(48,98.4,-13),(53,98,-22)], [4.2,4.2,4.2,4.4,4.8,5], 12)
    d = Vector((4,-.4,-9)).normalized(); c = Vector((55.6,97.7,-29))
    tube(bm, [c+d*a for a in (-10,-8,-4,0,4,8,10)], [4.8,7.4,9.8,10.6,9.8,7,2.8], 16)
part("MOS_Bolt", bolt, org=(0,100,0), bevel=.4, angle=38, kind="bolt")
def trigger(bm): sil(bm, smooth([(56,-40),(57.5,-48),(56.5,-55),(59.5,-62),(62,-61),(60.5,-54),(62,-47),(64,-40)],2), -3.4, 3.4)
part("MOS_Trigger", trigger, org=(0,60,-42), bevel=.7, seg=2, angle=45, kind="worn")

def barrel(bm):
    paint_layer(bm)
    lathe(bm, [(205,15.8),(216,15.8),(222,15),(250,14.4),(330,11),(500,9.6),(700,8.6),(878,7.9),(880,7.2),(880,4.2),(870,4.1)], seg=22)
    PAINT(bm, lathe(bm, [(866,4.08),(870.6,4.08)], seg=14), 2)
    # rear sight base, front sight with its globe
    sil(bm, [(236,8),(334,6),(334,14),(328,17.4),(262,20.4),(240,20.4),(236,17)], -8.6, 8.6)
    for s in (-1,1): sil(bm, [(270,15),(326,14),(326,19.6),(318,21),(274,24),(270,22)], s*7, s*9)
    lathe(bm, [(846,9.4),(847,10.4),(869,10.4),(870,9.4)], seg=18)
    sil(bm, [(847,8),(869,8),(866,18.4),(850,18.4)], -4.2, 4.2)
    lathe(bm, [(851,8.6),(852,9.4),(864,9.4),(865,8.6),(865,7.8),(851,7.8)], (0,0,26.6), seg=20, loop=True)
    lathe(bm, [(16,1.8),(20,1.8),(20.4,1),(28.2,.9)], (0,858,0), 'Z', 10)
part("MOS_Barrel", barrel, org=(0,300,0), bevel=.4, angle=34, kind="worn")
def leaf(bm):
    sil(bm, [(243,21.2),(326,18.2),(326,20.4),(243,23.8)], -6, 6); silY(bm, [(-10,20.6),(10,20.6),(10,25),(-10,25)], 272, 282)
    silY(bm, [(-7,21),(7,21),(7,29.2),(1.5,29.2),(1.5,25.6),(-1.5,25.6),(-1.5,29.2),(-7,29.2)], 242.4, 246.4)
part("MOS_RearSight", leaf, org=(0,324,19), bevel=.3, kind="worn")

# ---------- attachments ----------
AZ = 50                                                  # PU scope axis; origin at the left receiver wall, y=148
def scope(bm):
    c = (0,0,AZ)
    sil(bm, [(-36,-10),(36,-10),(38,-6),(38,10),(22,16),(-22,16),(-38,10),(-38,-6)], -25, -19)                # side plate
    for y in (-24,24): lathe(bm, [(-24.6,5.4),(-28.6,5.4),(-29.4,4.4)], (0,y,0), 'X', 14)
    silY(bm, [(-24.4,9),(-19.6,9),(-19.6,26),(-10,32),(-10,37),(-17,38),(-24.4,30)], -21.4, 21.4)
    for y in (-30,18):
        lathe(bm, [(y,13.6),(y+.8,16),(y+11.2,16),(y+12,13.6),(y+12,12.3),(y,12.3)], c, seg=24, loop=True); sil(bm, [(y+1,30),(y+11,30),(y+11,37),(y+1,37)], -15, 2)
    lathe(bm, [(-86,14.2),(-85,15.4),(-62,15.4),(-58,13),(58,13),(64,15),(82,15),(83,14.2),(83,12.6),(62,12),(58,11.6),(-58,11.6),(-64,12.6),(-86,13)], c, seg=28, loop=True)
    for ax,s in (('Z',1),('X',-1)): lathe(bm, [(s*12.6,10),(s*17,10),(s*17.4,8.6),(s*19,8.6),(s*19.4,9.6),(s*25,9.6),(s*26,8.6)], (0,0,AZ), ax, 18)
part("Optic_PU", scope, coll=A, bevel=.4, angle=34, kind="optic")
part("Optic_PU_Glass", lambda bm: [lathe(bm, [(y,r_),(y+.6,r_)], (0,0,AZ), seg=22) for y,r_ in ((76,12.4),(-80,12.8))], coll=A, bevel=0, kind="glass")
def post(bm):                                            # German No.1 style: pointed post and two side bars
    f = lambda p: silY(bm, [(x,AZ+z) for x,z in p], 0, .05)
    f([(-.5,-11.5),(.5,-11.5),(.5,-1.2),(0,0),(-.5,-1.2)]); f([(-11.5,-.5),(-3,-.5),(-3,.5),(-11.5,.5)]); f([(3,-.5),(11.5,-.5),(11.5,.5),(3,.5)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update(); bmesh.ops.delete(bm, geom=[q for q in bm.faces if q.normal.y > -.5], context='FACES')
part("Optic_PU_Crosshair", post, coll=A, bevel=0, kind="ink")
def supp(bm):                                            # slip-on can, origin at the muzzle
    paint_layer(bm)
    lathe(bm, [(-7,8.2),(-6,10.4),(8,10.4),(10,16),(12,17),(60,17),(61,16.4),(63,16.4),(64,17),(140,17),(142,15.6),(142,6),(140.6,4.8),(130,4.8)], seg=26)
    PAINT(bm, lathe(bm, [(126,4.78),(130.4,4.78)], seg=14), 2)
    lathe(bm, [(9.4,2.6),(13,2.6),(13.6,2)], (0,0,0), 'Z', 10)
part("Muzzle_Suppressor", supp, coll=A, bevel=.4, kind="slide")
def bayonet(bm):                                         # socket bayonet: ring on the muzzle, spike offset to the right
    lathe(bm, [(-8,10.6),(-7,11.8),(-1,11.8),(0,10.9),(34,10.9),(35,10),(35,8.4),(-8,8.4)], seg=22, loop=True)
    tube(bm, [(8,12,0),(16,16,0),(20.4,26,0),(21,40,0)], [4.6,4.8,4.8,5], 12)
    star = lambda y,r: [Vector((21+(r if k%2==0 else r*.55)*C(45*k), y, (r if k%2==0 else r*.55)*Sn(45*k))) for k in range(8)]
    loft(bm, [star(y,r) for y,r in ((36,5.6),(60,6.4),(240,5.4),(380,4.2),(424,3),(440,.7))], seam=0)
part("Muzzle_Bayonet", bayonet, coll=A, bevel=.25, angle=40, kind="worn")
def clip(bm):                                            # five-round stripper clip standing in the guide; origin on the receiver bridge
    silY(bm, [(-6,0),(6,0),(6,70),(-6,70)], 1, 2.2)
    for s in (-1,1): silY(bm, [(s*5,-.5),(s*7.6,-.5),(s*7.6,70.5),(s*5,70.5)], .6, 5.4)
part("Ammo_Clip", clip, coll=A, bevel=.25, kind="dark")
def rounds(bm):
    for k in range(5): tube(bm, [(0,y,9+k*13.2) for y in (2.6,3.4,4.6,5,6,45,55,55.4,66,74,79)], [6.4,7.1,7.1,5.8,6.2,5.8,4.3,3.9,3.6,2,.5], 14)
part("Ammo_Clip_Rounds", rounds, coll=A, bevel=0, kind="brass")
