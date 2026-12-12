B, A = "Base", "Attachments"
# y=0 slide rear, muzzle forward; z=0 bore axis. Slide 183 mm long, 29 mm wide.
FR = 183
def serr(bm):
    for s in (-1,1):
        for k in range(10):
            y = 6.5+k*3.3
            prism(bm, [Vector((s*13.7,y+a,z)) for a,z in ((0,-10.6),(1.6,-10.6),(3.0,2.6),(1.4,2.6))], [Vector((s*16,y+a,z)) for a,z in ((0,-10.6),(1.6,-10.6),(3.0,2.6),(1.4,2.6))])
def slide(bm):
    o = mir([(6,-12.4),(13.4,-12.4),(14.5,-11.4),(14.5,1.5),(14.0,4.5),(9.0,11.2),(4.0,11.8)])
    def inn(x, z):
        v = Vector((x, z)); return tuple(v.normalized()*8.7)
    i = [inn(x,z) for x,z in o]
    port = {(1,j) for j in (3,4,5,6)}                       # right side over the top
    precut(bm, lambda b: tubewin(b, o, i, [(0,1),(86,1),(122,1),(172,1),(181,.985),(FR,.95)], port), serr)
    silY(bm, [(9.4*C(a),9.4*Sn(a)) for a in range(0,360,30)], 1.2, 12)             # breech face plug
    lathe(bm, [(3,2.6),(.4,2.6),(.4,1.4),(1.6,1.4)], (0,0,-1), seg=10)
    # nose around the recoil spring guide
    silY(bm, mir([(5,-21.2),(8.6,-18.6),(10.2,-11.6)]), 166, 181.5)
    lathe(bm, [(176,4.4),(182,4.4),(182.6,3.8),(182.6,2.0),(181,2.0)], (0,0,-14.6), seg=14)
    sil(bm, [(84,-3.4),(112,-3.4),(112,1.2),(84,1.2)], 13, 15)                      # extractor
part("USP_Slide", slide, bevel=.45, angle=30, kind="slide")


def sights(bm):
    paint_layer(bm)
    silY(bm, [(-11,11),(11,11),(10.2,20.4),(2.0,20.4),(2.0,16.4),(-2.0,16.4),(-2.0,20.4),(-10.2,20.4)], 6, 17)
    yz = [(17,11),(24,11),(17,19)]; sil(bm, yz, -10, -2); sil(bm, yz, 2, 10)
    sil(bm, [(166,11),(178,11),(177,20.4),(172,20.4)], -1.9, 1.9)
    for x in (-5.8,5.8): PAINT(bm, lathe(bm, [(6.4,1.15),(5.85,1.15)], (x,0,17.4), seg=12))
    # front dot follows the raked rear face of the blade
    for y,z in ((169.55,17.2),): PAINT(bm, lathe(bm, [(y+1.5,1.15),(y+.15,1.15)], (0,0,z), seg=12))
part("USP_Sights", sights, org=(0,12,11), bevel=.3)

def barrel(bm):
    paint_layer(bm)
    pr = [(60,7.2),(FR-2,7.2),(FR-1.6,8.1),(FR+.2,8.1),(FR+.6,7.2),(FR+3,7.2),(FR+3.2,5.9)]
    y = FR+4
    while y < FR+15: pr += [(y,5.9),(y+.5,6.6),(y+1.1,6.6),(y+1.6,5.9)]; y += 1.9
    pr += [(FR+17,5.9),(FR+17.6,5.4),(FR+17.6,4.4)]
    lathe(bm, pr+[(FR+6,4.3)], seg=18)
    PAINT(bm, lathe(bm, [(FR+5,4.28),(FR+6.3,4.28)], seg=18), 2)
    silY(bm, mir([(4,-8.0),(8.4,-5),(13.3,-2),(13.3,3.6),(8.4,10.4),(4,11.0)]), 86.4, 121.6)   # chamber block filling the port
part("USP_Barrel", barrel, org=(0,100,0), bevel=.35)

def groove_h(bm):
    for s in (-1,1): sil(bm, [(116,-18.6),(170,-18.6),(170,-21.8),(116,-21.8)], s*11.4, s*16)
def groove_v(bm):
    for s in (-1,1): sil(bm, [(133,-18),(138,-18),(138,-30),(133,-30)], s*11.4, s*16)
def frame(bm):
    paint_layer(bm)
    # receiver and dust cover
    precut(bm, lambda b: sil(b, [(-1,-12.7),(165,-12.7),(165,-22.5),(162,-25.8),(113,-25.8),(109,-27.5),(58,-27.5),(54,-31.5),(3,-30.5),(-1,-28),(-8.5,-21.5),(-9.2,-18.6),(-4,-15.2)], -13.2, 13.2), groove_h, groove_v)
    # grip with magazine well
    st = [(57,-25,1,-23,13.6),(54.5,-34,3.2,-30,14.6),(51.5,-44,1.5,-40,15.2),(47.8,-57,-4,-50,15.6),(44.2,-69.5,-10,-60.5,15.9),(40.2,-82,-14.4,-71,15.9),(36.2,-94.5,-17.6,-81.5,15.7),(32.6,-106,-20.2,-91.5,15.6),(30.4,-114,-22.6,-99.5,15.8)]
    vs = sweep(bm, [((a,b),(c,d),w) for a,b,c,d,w in smooth(st,2)], 20, 3.1)
    cap = next(f for f in bm.faces if set(f.verts)==set(vs[-1])); bm.faces.remove(cap)
    c = sum((v.co for v in vs[-1]), Vector())/len(vs[-1]); rings = [vs[-1]]
    for k, d in ((1,0),(1,1)):                              # dark magazine well going up the grip
        rings.append([bm.verts.new(Vector((v.co.x*.80, c.y+(v.co.y-c.y)*.86, c.z+(v.co.z-c.z)*.86))+Vector((0,13,43))*d) for v in vs[-1]])
    for p, q in zip(rings, rings[1:]): faces_between(bm, p, q)
    bm.faces.new(rings[-1]); NB(bm, rings[1]+rings[2]); PAINT(bm, [rings[2]], 2)
    # squared trigger guard with hooked front
    sil(bm, [(104,-26),(112,-26),(112.8,-34),(111.2,-44),(113,-54),(110,-59.5),(104,-61),(70,-59.5),(58,-54.5),(50,-46),(50,-38),(55,-38)]+smooth([(56.5,-43),(61,-50.5),(70,-55.6),(98,-57),(104,-55),(107,-50),(106.6,-40),(106,-33),(102,-28),(98,-26)],1)+[(98,-24),(104,-24)], -5.8, 5.8)
    for k in range(5): sil(bm, [(111.6,-36-k*3.2),(113.4,-36.6-k*3.2),(113.4,-37.6-k*3.2),(111.6,-38.2-k*3.2)], -5, 5)
    # controls that never move: magazine catch, takedown pin
    sil(bm, [(47,-40.5),(60,-41.5),(62,-44),(60,-47),(52,-48.5),(47,-46)], -17.2, 17.2)
    lathe(bm, [(12.8,4.2),(14.4,4.2),(15,3.4)], W(88,-17.5), 'X', 14); lathe(bm, [(12.8,2.4),(14.2,2.4),(14.6,1.8)], W(40,-21), 'X', 10); lathe(bm, [(-12.8,2.4),(-14.2,2.4),(-14.6,1.8)], W(40,-21), 'X', 10)
part("USP_Frame", frame, org=(0,40,-12), bevel=.6, angle=38, kind="polymer")


def trigger(bm):
    sil(bm, smooth([(72.5,-24),(72.2,-31),(71.6,-38),(72.6,-45),(75.6,-51.6),(78,-51.2),(77.2,-45.5),(77.4,-39),(80.2,-32),(81.5,-24)],2), -4.4, 4.4)
part("USP_Trigger", trigger, org=(0,77,-25), bevel=.8, seg=2, angle=45)
def hammer(bm):
    sil(bm, [(-1,-16),(-.5,-12),(-.5,1),(-2.4,3.6),(-7,5.4),(-11.6,6.6),(-12.6,5),(-11,3),(-7.6,1.2),(-6,-3),(-6.8,-12),(-6.6,-16)], -3.6, 3.6)
    for k in range(3): sil(bm, [(-7.2-k*1.5,5.0+k*.45),(-6.5-k*1.5,6.5+k*.45),(-7.9-k*1.5,6.9+k*.45),(-8.3-k*1.5,5.2+k*.45)], -3.4, 3.4)
part("USP_Hammer", hammer, org=(0,-3.6,-15.5), bevel=.5)
def safety(bm):
    c = W(17,-17.5)
    lathe(bm, [(-16.6,4.4),(-16,5),(16,5),(16.6,4.4)], c, 'X', 16)
    sil(bm, [(13,-14.6),(20,-13.6),(34,-14.4),(38.5,-16),(38.5,-18.2),(34,-19.6),(20,-21.2),(13,-20.4)], -18.4, -13.4)
    for k in range(4): sil(bm, [(29+k*2.3,-14.6),(30+k*2.3,-14.6),(30+k*2.3,-19.2),(29+k*2.3,-19.2)], -19.2, -18)
part("USP_Safety", safety, org=(0,17,-17.5), bevel=.45)
def slidestop(bm):
    lathe(bm, [(-16.6,3.4),(-16,4.2),(-12.8,4.2)], W(88,-17.5), 'X', 14)
    sil(bm, [(47,-13.4),(60,-13.2),(64,-14.8),(86,-13.6),(91,-15),(91,-20),(86,-21),(64,-18.6),(58,-18),(47,-17.4)], -15.6, -13)
    for k in range(4): sil(bm, [(48.4+k*2.4,-13.8),(49.6+k*2.4,-13.8),(49.6+k*2.4,-17.2),(48.4+k*2.4,-17.2)], -16.6, -15.2)
part("USP_SlideStop", slidestop, org=(0,88,-17.5), bevel=.4)

GA = Vector((0,-.2873,-.9578))                               # grip axis, the magazine slides along it
def magazine(bm):
    top = Vector((0,36.0,-22)); n = GA; u = Vector((0,n.z,-n.y))*-1  # u = forward, square to the axis
    sec = lambda t,hx,hy,c: [top+n*t+Vector((x,0,0))+u*y for x,y in rrect(hx,hy,c,0,-11)]
    seb = lambda t,hx,hy: [top+n*t+Vector((x,0,0))+u*y for x,y in rrect(hx,hy,5,0,-7.4)]
    loft(bm, [sec(0,9.2,15.5,3.5),sec(8,11,16.6,3.5),sec(89.4,11,16.6,3.5)], seam=3)
    loft(bm, [seb(88.3,15.4,25.2),seb(93.4,15.4,25.8),seb(96.6,14,24.4)], seam=3)
    for s in (-1,1):                                         # witness holes
        for k in range(5): lathe(bm, [(s*10.6,1.3),(s*11.15,1.3)], top+n*(22+k*12)+u*-17, 'X', 8)
part("USP_Magazine", magazine, org=(0,30,-60), bevel=.5)
def rounds(bm):
    top = Vector((0,36.0,-22)); u = Vector((0,GA.z,-GA.y))*-1; c = top-GA*2.6-u*25
    P = [0,.6,1.6,2,2.8,19,19.3,23,26.4,28.6,29.4]; Rr = [4.2,4.9,4.9,4.2,4.9,4.8,4.4,4.2,3.2,1.7,.5]
    tube(bm, [c+u*a for a in P], Rr, 14)
part("USP_Rounds", rounds, org=(0,30,-60), bevel=0, kind="brass")

# ---------- attachments ----------
def supp(bm):
    paint_layer(bm)
    l = lambda a: a
    pr = [(.2,9),(1,12.6),(2,13.2),(12,13.2),(13,15),(15,16),(176,16),(177,15.4),(179,15.4),(180,16),(186,16),(188,14.6),(188,6),(186.5,4.8),(176,4.8)]
    lathe(bm, pr, seg=28)
    PAINT(bm, lathe(bm, [(174,4.78),(176.3,4.78)], seg=16), 2)
    for k in range(14):                                      # knurled mounting collar
        m = Matrix.Rotation(math.tau*k/14,4,'Y'); loft(bm, [[m@Vector((x,y,z)) for x,z in ((-1.7,12.6),(1.7,12.6),(1.1,13.9),(-1.1,13.9))] for y in (3,11.4)], seam=None)
part("Muzzle_Suppressor", supp, coll=A, bevel=.4, kind="slide")
def cap(bm):
    paint_layer(bm)
    lathe(bm, [(.2,7.4),(1,8.4),(14,8.4),(15.4,7.2),(15.4,4.6),(13,4.5)], seg=20)
    PAINT(bm, lathe(bm, [(12,4.48),(13.3,4.48)], seg=14), 2)
    for k in range(12):
        m = Matrix.Rotation(math.tau*k/12,4,'Y'); loft(bm, [[m@Vector((x,y,z)) for x,z in ((-1.3,7.9),(1.3,7.9),(.8,9),(-.8,9))] for y in (2.4,12.6)], seam=None)
part("Muzzle_ThreadCap", cap, coll=A, bevel=.25)

def reflex(bm):                                              # origin on the slide top, between rear sight and port
    silZ(bm, [(-12.5,-23),(12.5,-23),(14,-20),(14,21),(12,23),(-12,23),(-14,21),(-14,-20)], -.5, 4.2)
    silZ(bm, [(-9,-22.4),(9,-22.4),(12,-17),(12,2),(-12,2),(-12,-17)], 4, 7.2)
    silZ(bm, [(-4,-18),(4,-18),(4,-9),(-4,-9)], 7, 8.2)
    ho = mir([(7,1),(14,1),(14.6,6),(14.6,19),(12.6,24.4),(7,27.4)]); hi = mir([(5.5,5.2),(10.6,5.2),(12,7.5),(12,18.4),(10.3,22.3),(5.8,24.4)])
    rr = lambda z: 5-max(0,z-5)*-.12-max(0,14-z)*.75; ff = lambda z: 20.5+max(0,z-10)*.03
    r = lambda pts, f, d=0: [Vector((x,f(z)+d,z)) for x,z in pts]
    sh = lambda k: [(x*k,14+(z-14)*k) for x,z in ho]
    loft(bm, [r(ho,rr,.8), r(sh(.96),rr), r([(x*1.04,14+(z-14)*1.03) for x,z in hi],rr), r(hi,rr,.8), r(hi,ff,-.8), r([(x*1.04,14+(z-14)*1.03) for x,z in hi],ff), r(sh(.96),ff), r(ho,ff,-.8)], loop=True, seam=0)
    for s in (-1,1):
        lathe(bm, [(s*13.6,4.2),(s*15.4,4.2),(s*16,3.5)], (0,9,8), 'X', 14)
        for y in (-17,): lathe(bm, [(3.8,2.6),(5.2,2.6),(5.6,2)], (s*12.2,y,0), 'Z', 10)
part("Optic_Reflex", reflex, coll=A, bevel=.4, kind="optic")
def rglass(bm):
    g = mir([(5.6,5.1),(10.8,5.1),(12.2,7.4),(12.2,18.5),(10.4,22.5),(5.9,24.6)]); prism(bm, [Vector((x,15,z)) for x,z in g], [Vector((x,15.8,z)) for x,z in g])
part("Optic_Reflex_Glass", rglass, coll=A, bevel=0, kind="glass")
part("Optic_Reflex_Reticle", lambda bm: lathe(bm, [(14.7,.42),(14.8,.42)], (0,0,15), seg=14), coll=A, bevel=0, kind="neon")

def laser(bm):                                               # origin under the dust cover, z up like the pistol
    paint_layer(bm)
    sec = lambda y,hx,z0,z1,c: [Vector((x,y,z)) for x,z in rrect(hx,(z1-z0)/2,c,0,(z0+z1)/2)]
    loft(bm, [sec(-21.5,10,-13,0,3),sec(-19,12,-15.5,.2,3.4),sec(17,12,-16.5,.2,3.4),sec(21,10.6,-15,-.6,3)], seam=0)
    for s in (-1,1):
        silY(bm, [(s*10.6,-3),(s*14.9,-3),(s*14.9,6.6),(s*13.6,7.4),(s*11.7,6.8),(s*11.7,4.6),(s*13.5,4.2),(s*13.5,.2),(s*10.6,.2)], -15, 15)
        sil(bm, [(-26,-9.6),(-19,-9.4),(-19,-3.6),(-25,-3.2),(-27.4,-5)], s*5.6, s*12.6)      # ambidextrous paddles
    lathe(bm, [(14.4,4.4),(16.6,4.4),(17.2,3.6)], (0,0,0), 'X', 14); box(bm, 17, 17.5, -3.4, 3.4, -.5, .5)
    lathe(bm, [(19,5.4),(24,5.4),(24.8,4.6),(24.8,3.2),(22.4,2.8)], (-4.6,0,-7.6), seg=18)
    lathe(bm, [(19,3.6),(22.6,3.6),(23.2,3)], (5.8,0,-7.6), seg=14)
    for k in range(5): box(bm, -8, 8, -14+k*5.4, -11.4+k*5.4, -17.2, -15)
part("Tac_Laser", laser, coll=A, bevel=.45, kind="optic")
part("Tac_Laser_Glow", lambda bm: lathe(bm, [(22.2,2.75),(22.9,2.75)], (-4.6,0,-7.6), seg=14), coll=A, bevel=0, kind="neon")
