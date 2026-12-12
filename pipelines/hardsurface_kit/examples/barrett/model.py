B, A = "Base", "Attachments"
# y=0 start of the top rail, muzzle forward; z=0 bore axis. Rail 550 mm, folding-chassis bolt gun like the references.
HG = [(6,-30),(12,-30),(14.5,-27.6),(20.5,-21.6),(23,-19),(25.5,-13),(25.5,-5),(25.5,5),(25.5,12),(23,14.8),(17,21.6),(13.5,25.5),(13,31)]
def upper(bm):
    o = mir(HG); n = len(o)
    def inn(x,z): v = Vector((x,z)); return tuple(v.normalized()*min(v.length-3.5, 20.5))
    i = [inn(*p) for p in o]
    xs = [(-5,1),(0,1),(32,1),(58,1),(166,1),(178,1),(181,1.045),(212,1.045)]; win = {(3,j) for j in (6,7,8)} | {(0,7),(1,5),(1,6),(1,7)}
    for k in range(11):                                       # M-LOK slots on sides and floor, diagonal vents between them
        a = 212+k*30; idx = len(xs)-1; xs += [(a+21,1.045)]+([(a+30,1.045)] if k<10 else [])
        for j in (2,9): win |= {(idx,j),(idx,n-2-j)}
        win |= {(idx,6),(idx,n-2-6),(idx,n-1)}
    xs += [(548,1.045),(550,1.02)]
    tubewin(bm, o, i, xs, win)
    rail(bm, 0, 549, 29.6, 38)
    sil(bm, [(1,30),(1,38-5),(-4,30),(-12,20),(1,20)], -11, 11)
    # rear housing: low hump behind the rail with the bolt-handle raceway open on the right
    h = mir([(12,-32),(23,-21),(25.5,-13),(25.5,4.5),(24.9,5.1),(24.6,12.4),(23.8,13),(19,18.6),(11,22)])
    def solid(b): loft(b, [[Vector((x*k,y,z*k)) for x,z in h] for y,k in ((-176,.97),(-174,1),(-5,1))], seam=0)
    precut(bm, solid, lambda b: box(b, 13.5, 40, -138, 10, 4.8, 12.8))
    for y in (181,197,211): pass
    for s in (-1,1): sil(bm, [(184,4),(208,4),(208,-3),(184,-3)], s*26, s*27.4)         # blank panel ahead of the port
    lathe(bm, [(168,20.4),(175,20.4)], seg=20)                                        # barrel extension seen through the port
    # hinge knuckles at the rear right
    for z0,z1 in ((-52,-38),(-36.4,-16),(-14.4,-2)): lathe(bm, [(z0,5.4),(z0+.8,6.2),(z1-.8,6.2),(z1,5.4)], (23.5,-177,0), 'Z', 14)
    box(bm, 8, 24, -175.4, -160, -50, -18)
part("BAR_Upper", upper, org=(0,0,0), bevel=.6, angle=33, kind="paint")

def well(bm): box(bm, -16.6, 16.6, 63.4, 171, -130, -36)
def lower(bm):
    paint_layer(bm)
    P = [(-172,-24),(-172,-46),(-72,-50),(-46,-61),(-37,-75),(4,-75),(9,-65),(48,-65),(57,-72),(57,-105),(62.5,-107),(70,-96),(84,-85),(122,-75),(175,-71),(177,-61),(192,-57),(204,-46),(207,-24)]
    def pockets(b):
        for s in (-1,1):
            for c in range(3):
                for r in range(2): b_ = (74+c*31, -40-r*15); box(b, s*19.4, s*25, b_[0], b_[0]+25, b_[1]-12, b_[1])
    precut(bm, lambda b: sil(b, P, -20.4, 20.4), well, pockets)
    # one-piece trigger guard
    sil(bm, [(6,-72),(6,-110),(11,-116.5),(52,-118),(62,-113),(64,-104),(57,-100),(55.6,-108),(50,-112.2),(16,-111),(12,-107),(12,-72)], -7.5, 7.5)
    for y,z in ((194,-37),(180,-37)):
        for s in (-1,1): PAINT(bm, lathe(bm, [(s*19,4.4),(s*20.6,4.4)], (0,y,z), 'X', 14), 2)
    for y,z,r in ((206,-31,5.5),(-150,-38,4.5),(26,-57,3.2),(-20,-40,3.2)):
        lathe(bm, [(-21.6,r*.8),(-21,r),(21,r),(21.6,r*.8)], (0,y,z), 'X', 12)
    sil(bm, [(48,-78),(57,-76),(57,-98),(52,-100),(49,-94)], -9, 9)                       # magazine release
part("BAR_Lower", lower, org=(0,20,-45), bevel=.7, angle=38, kind="paint")

def trigger(bm): sil(bm, smooth([(22,-62),(24,-72),(23.5,-82),(25.5,-92),(30,-102),(33,-101),(30.5,-91),(30,-82),(32,-72),(33,-62)],2), -4.2, 4.2)
part("BAR_Trigger", trigger, org=(0,27,-62), bevel=.8, seg=2, angle=45)
def selector(bm):
    c = (0,-24,-54)
    lathe(bm, [(-22.6,5.4),(-22,6.4),(22,6.4),(22.6,5.4)], c, 'X', 16)
    sil(bm, [(-29,-50.4),(-22,-49.4),(-4,-51.4),(0,-54),(-4,-56.6),(-22,-58.6),(-29,-57.4)], -26.5, -21.5)
part("BAR_Selector", selector, org=(0,-24,-54), bevel=.5)
def grip(bm):
    st = [(7,-70,-37,-68,13.4),(5,-82,-39,-79,13.8),(2,-95,-43,-90,14.2),(-2.5,-110,-49,-103,14.6),(-8,-126,-56,-117,14.8),(-13,-142,-62.5,-131,15),(-17.5,-157,-68,-145,15.2),(-21,-169,-71,-157,15),(-23,-176,-72,-166,14.2)]
    sweep(bm, [((a,b),(c,d),w) for a,b,c,d,w in smooth(st,2)], 20, 3.0)
part("BAR_Grip", grip, org=(0,-15,-75), bevel=1.0, angle=50, kind="poly")

LIFT = 35
def bolt(bm):
    lathe(bm, [(-60,12),(-58,13),(150,13),(152,11),(156,11),(157.5,14.2),(166,14.2),(167,13)], seg=22)
    # handle drawn lifted (clear of the raceway), then turned 35 degrees down to its locked position
    lift = Matrix.Rotation(math.radians(LIFT),4,'Y'); old = set(bm.verts)
    tube(bm, [(8,16,8.8),(19,16,8.8),(28,15.5,8.8),(35,11,7),(44,0,2.5),(51,-12,-1.5)], [3.8,3.8,3.8,4.2,4.2,4.8], 12)
    d = Vector((7,-13,-4)).normalized(); c = Vector((57,-23,-5))
    tube(bm, [c+d*a for a in (-13,-12,-9,-4,1,6,10,12.4)], [4.6,8.4,11.6,13.6,13.8,12.2,8.6,3.4], 18)
    for v in bm.verts:
        if v not in old: v.co = lift @ v.co
    for k in range(3):                                         # flutes read as raised lands
        m = Matrix.Rotation(math.radians(35+k*38),4,'Y'); loft(bm, [[m@Vector((x,y,z)) for x,z in ((-2.4,12.4),(2.4,12.4),(1.8,13.8),(-1.8,13.8))] for y in (40,146)], seam=None)
part("BAR_Bolt", bolt, org=(0,50,0), bevel=.4, angle=38, kind="dark")

def barrel(bm):
    paint_layer(bm)
    N = 32; rings = []
    def ring(y, r, d):
        return [Vector((1,0,0))*((r-(d if k%4 in (1,2) else 0))*math.cos(math.tau*k/N))+Vector((0,y,0))+Vector((0,0,1))*((r-(d if k%4 in (1,2) else 0))*math.sin(math.tau*k/N)) for k in range(N)]
    for y,r,d in ((174,17,0),(230,16,0),(250,15.6,0),(262,15.5,2.2),(806,13.2,2.2),(818,13.1,0),(864,13,0),(865,12.4,0),(865.1,9.6,0)): rings.append(ring(y,r,d))
    loft(bm, rings, nb=True)
    pr = [(864.6,9.2)]; y = 867
    while y < 890: pr += [(y,9.2),(y+.8,10.2),(y+1.7,10.2),(y+2.5,9.2)]; y += 3
    lathe(bm, pr+[(893,9.2),(894,8.2),(894,5.2),(885,5)], seg=20)
    PAINT(bm, lathe(bm, [(880,4.98),(885.4,4.98)], seg=16), 2)
part("BAR_Barrel", barrel, org=(0,200,0), bevel=0, angle=30, kind="bronze")

# ---------- stock ----------
def stock(bm):
    P = [(-180,9),(-300,9),(-307,3),(-307,-142),(-302,-147),(-202,-147),(-195,-140),(-195,-110),(-201,-102),(-222,-98),(-232,-91),(-231,-80),(-215,-68),(-180,-62)]
    def w1(b): sil(b, [(-296,-24),(-274,-18),(-272,-54),(-296,-58)], -30, 30); sil(b, [(-224,-18),(-200,-18),(-200,-56),(-214,-60),(-224,-64)], -30, 30)
    def w2(b): sil(b, [(-284,-67),(-246,-67),(-240,-74),(-244,-90),(-284,-90)], -30, 30); sil(b, [(-298,-112),(-250,-112),(-238,-118),(-238,-139),(-298,-139)], -30, 30)
    def w3(b): sil(b, [(-262,-22),(-236,-22),(-239,-56),(-259,-56)], -30, 30)
    precut(bm, lambda b: sil(b, P, -14, 14), w1, w2, w3)
    sil(bm, [(-177.4,10),(-196,10),(-196,-60),(-177.4,-57)], -21, 21)                        # hinge block
    for s in (-1,1):
        sil(bm, [(-290,-97),(-228,-101),(-228,-107),(-290,-103)], s*12, s*15.6)
        lathe(bm, [(s*13,5.6),(s*16,5.6),(s*16.8,4.6)], (0,-213,-106), 'X', 14)
        lathe(bm, [(s*13,3.4),(s*15,3.4),(s*15.6,2.6)], (0,-294,-78), 'X', 10)
    for z in (-20,-112): lathe(bm, [(-322,5),(-300,5)], (0,0,z), seg=14)
    sil(bm, [(-310.5,14),(-324,14),(-324,-138),(-310.5,-138)], -17, 17)                       # sliding butt plate
    lathe(bm, [(17,4.5),(21,4.5),(22,3.6)], (0,-317,-64), 'X', 14)
part("BAR_Stock", stock, org=(0,-177,0), bevel=.8, angle=38, kind="paint")
def pad(bm):
    sil(bm, smooth([(-324.2,15),(-336,16),(-341,10),(-343,-20),(-343,-62),(-343.5,-104),(-341,-134),(-336,-140),(-324.2,-139)],1), -18.5, 18.5)
    for k in range(8): sil(bm, [(-326.5,4-k*17),(-333,4-k*17),(-333,-5-k*17),(-326.5,-5-k*17)], -19.2, 19.2)
part("BAR_ButtPad", pad, org=(0,-324,0), bevel=1.6, seg=2, angle=40, kind="rubber")
def cheek(bm):
    arc = mir([(19,-4),(19,10),(17.4,18),(12.6,24),(5,27)]); inn = [(x,z) for x,z in mir([(15,-4),(15,8.6),(14.8,9),(13,9.2),(5,9.2)])]
    loft(bm, [[Vector((x,y,z)) for x,z in p] for y,p in ((-299,[(x*.96,z-.8) for x,z in arc]),(-297,arc),(-186,arc),(-184,[(x*.96,z-.8) for x,z in arc]),(-184,inn),(-299,inn))], loop=True, seam=0)
    for s in (-1,1): sil(bm, [(-292,2),(-190,2),(-212,-8),(-232,-40),(-240,-60),(-254,-60),(-260,-40),(-276,-8)], s*14.4, s*18.6)
    lathe(bm, [(-21,4.2),(-19.6,5),(19.6,5),(21,4.2)], (0,-247,-48), 'X', 14)
part("BAR_CheekRest", cheek, org=(0,-247,0), bevel=.9, angle=38, kind="poly")

# ---------- magazine ----------
def magazine(bm):
    sec = lambda z,hx,y0,y1,c: [Vector((x,y,z)) for x,y in rrect(hx,(y1-y0)/2,c,0,(y0+y1)/2)]
    loft(bm, [sec(-39,15.4,66,168,4),sec(-70,15.8,65.4,168.6,4),sec(-140,15.8,67,168.6,4)], seam=3)
    loft(bm, [sec(-139.5,18,62,174,6),sec(-146,18.6,61.4,175,6),sec(-150,17,64,172,6)], seam=3)
    zz = [(130,-78),(130,-139)]                              # moulded grip ribs wrap the front half
    for k in range(9): z = -139+k*6.8; zz += [(170.8,z),(170.8,z+4.2),(168.9,z+4.9),(168.9,z+6.1)]
    sil(bm, zz[:-2]+[(170.8,-78)] if False else zz, -16.9, 16.9)
    for s in (-1,1):
        for y in (80,104): sil(bm, [(y,-84),(y+18,-82),(y+18,-136),(y,-136)], s*15, s*16.7)
part("BAR_Magazine", magazine, org=(0,117,-40), bevel=.6, angle=38, kind="poly")
def rounds(bm):
    for x,z in ((5.2,-33.5),(-5.2,-41)):
        tube(bm, [(x,y,z) for y in (70,71,72.6,73.2,74.6,124,131,139,139.4,150,158,164)], [6.4,7.2,7.2,6.2,7.2,6.8,4.7,4.7,4.2,3.9,2.4,.6], 14)
part("BAR_Rounds", rounds, org=(0,117,-40), bevel=0, kind="brass")

# ---------- attachments ----------
def srail(bm):                                                # M-LOK rail section, origin on the slot face
    rail(bm, -60, 60, -.3, 9.4)
    for y in (-35,35): lathe(bm, [(4.4,2.8),(5.2,2.8),(5.6,2.2)], (0,y,0), 'Z', 10)
part("Rail_Right", srail, coll=A, bevel=.25)
link("Rail_Left", "Rail_Right")

def scope(bm):                                                # origin on the rail top, optical axis 38 mm above it
    az = 38; c = (0,0,az)
    out = [(-168,19.5),(-166,21),(-146,21.6),(-144,20.6),(-140,20.6),(-138,22),(-112,22),(-110,20.4),(-106,20.4),(-104,22.6),(-88,22.6),(-86,20),(-78,17),(64,17),(84,20),(112,29),(120,30.5),(206,31),(208,32.4),(220,32.4),(221,31.4)]
    inn = [(221,28.6),(206,28.2),(112,26),(84,17.4),(64,16.3),(-78,16.3),(-104,18),(-168,18)]
    lathe(bm, out+inn, c, seg=32, loop=True)
    # turret saddle
    lathe(bm, [(-30,17.6),(-27,21.5),(11,21.5),(14,17.6),(14,16.7),(-30,16.7)], c, seg=20, loop=True)
    def drum(axis, s, r, h0, h1, n):
        lathe(bm, [(s*16.7,r+2),(s*h0,r+1.6),(s*(h0+.6),r-1),(s*(h0+2),r-1),(s*(h0+2.6),r),(s*(h1-1.2),r),(s*h1,r-1.4)], (0,-8,az), axis, 24)
        for k in range(n):
            t = math.tau*k/n; u = lambda a,b,w: Vector((w,-8+a,az+b)) if axis=='X' else Vector((a,-8+b,az+w))
            q = [(r*math.cos(t+d)*f, r*math.sin(t+d)*f) for d,f in ((-.07,.98),(.07,.98),(.05,1.05),(-.05,1.05))]
            loft(bm, [[u(a,b,s*w) for a,b in q] for w in (h0+9,h1-2.4)], seam=None)
    drum('Z', 1, 14.5, 23, 49, 18); drum('X', 1, 12.5, 22, 40, 16); drum('X', -1, 13.5, 22, 37, 16)
    for k in range(16):                                        # zoom ring ribs and throw lever
        m = Matrix.Translation(c)@Matrix.Rotation(math.tau*k/16,4,'Y'); loft(bm, [[m@Vector((x,y,z)) for x,z in ((-1.7,22),(1.7,22),(1.2,23.6),(-1.2,23.6))] for y in (-102,-90)], seam=None)
    m = Matrix.Translation(c)@Matrix.Rotation(math.radians(-50),4,'Y'); loft(bm, [[m@Vector((x,y,z)) for x,z in ((-4,21),(4,21),(2.6,33),(-2.6,33))] for y in (-101,-91)], seam=None)
    # one-piece mount: base, two ring pillars, split rings with screws
    clamp(bm, -62, 62, 6.5, 14.5)
    sil(bm, [(-60,5),(60,5),(56,11),(44,12),(-44,12),(-56,11)], -12, 12)
    for y in (-46,42):
        sil(bm, [(y-11,9),(y+11,9),(y+10,20.8),(y-10,20.8)], -11.5, 11.5)
        lathe(bm, [(y-11,20.6),(y-10.2,21.4),(y+10.2,21.4),(y+11,20.6),(y+11,16.6),(y-11,16.6)], c, seg=24, loop=True)
        for s in (-1,1):
            box(bm, s*18, s*26.5, y-10, y+10, az-6.5, az+6.5)
            for d in (-5,5): lathe(bm, [(az+6,2.6),(az+8.4,2.6),(az+9,2)], (s*22.8,y+d,0), 'Z', 10)
    for y in (-46,42): lathe(bm, [(13.8,6),(19,6),(19.8,5)], (0,y,-1), 'X', 6)
part("Optic_Scope", scope, coll=A, bevel=.45, angle=34, kind="optic")
def sglass(bm):
    lathe(bm, [(200,27.6),(201,27.6),(204,18),(205.4,9),(205.8,1)], (0,0,38), seg=28)
    lathe(bm, [(-160,17.6),(-159.4,17.6),(-158.8,9),(-158.6,1)], (0,0,38), seg=28)
part("Optic_Scope_Glass", sglass, coll=A, bevel=0, kind="glass")
def flat(bm):
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.y > -.5], context='FACES')
def cross(bm):                                                 # mil-hash crosshair, sheet facing the shooter
    az, y = 38, 0
    q = lambda x0,x1,z0,z1: silY(bm, [(x0,az+z0),(x1,az+z0),(x1,az+z1),(x0,az+z1)], y, y+.05)
    t, T = .035, .28
    for a,b in ((-15,-7.5),(7.5,15)): q(a,b,-T,T); 
    q(-T,T,-15,-7.5)
    for a,b in ((-7.5,-.45),(.45,7.5)): q(a,b,-t,t)
    q(-t,t,-7.5,-.45); q(-t,t,.45,15)
    for k in range(1,10):
        h = .55 if k%2 else .95; p = k*.8
        if p < 7.5: q(p-t,p+t,-h,h); q(-p-t,-p+t,-h,h); q(-h,h,-p-t,-p+t); q(-h*.7,h*.7,p-t,p+t)
    bm.normal_update(); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); flat(bm)
part("Optic_Scope_Crosshair", cross, coll=A, bevel=0, kind="ink")
def dot(bm):
    lathe(bm, [(-.02,.11),(.02,.11)], (0,0,38), seg=10); bm.normal_update(); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); flat(bm)
part("Optic_Scope_Reticle", dot, coll=A, bevel=0, kind="neon")
def lid(y, r, s):
    """Flip cap in its closed position; origin sits on the hinge above the rim."""
    def fn(bm):
        lathe(bm, [(y,r),(y+s*3.4,r),(y+s*4.6,r-1.4)], (0,0,38), seg=28)
        lathe(bm, [(-7,2.4),(7,2.4)], (0,y+s*1.6,38+r+1.6), 'X', 10)
        silY(bm, [(-5,38+r-4),(5,38+r-4),(5,38+r+1.6),(-5,38+r+1.6)], y+s*.2, y+s*3.2)
        lathe(bm, [(y+s*4.4,r*.72),(y+s*5.1,r*.72),(y+s*5.1,r*.64),(y+s*4.4,r*.64)], (0,0,38), seg=28, loop=True)
    return fn
part("Optic_Scope_CapFront", lid(221.2,32.4,1), org=(0,222.8,72), coll=A, bevel=.3, kind="optic")
part("Optic_Scope_CapRear", lid(-168.2,21,-1), org=(0,-169.8,60.6), coll=A, bevel=.3, kind="optic")

DOWN = Matrix.Rotation(math.pi,4,'Y')                          # bipod is modelled hanging below its mount
def lrail(bm): rail(bm, -40, 40, -.3, 9.4); rot_all(bm, DOWN)
part("Rail_Bottom", lrail, coll=A, bevel=.25)
LEG = 24; LX = 24
def bipod(bm):
    clamp(bm, -24, 24, 7, 15)
    lathe(bm, [(14.4,6.5),(21,6.5),(22,5.4)], (0,10,-1), 'X', 12); sil(bm, [(6,-5),(14,-5),(20,12),(14,14)], 18, 21)
    lathe(bm, [(6,17),(12,17),(13,15.6),(16,15.6)], (0,0,0), 'Z', 20)                        # swivel
    silY(bm, [(-31,14),(31,14),(36,22),(36,38),(28,46),(-28,46),(-36,38),(-36,22)], -19, 19)
    for s in (-1,1): silY(bm, [(-12,30),(12,30),(16,56),(-16,56)], s*13, s*16.5)
    lathe(bm, [(19,7),(22,7),(23,6)], (0,0,30), 'Y', 14)
    lathe(bm, [(23,3),(29,3),(30,2)], (0,0,30), 'Y', 10)
    rot_all(bm, DOWN)
part("Bipod", bipod, coll=A, bevel=.6, angle=38)
def leg(s):
    """Leg splayed LEG degrees; origin on its pivot so it can fold forward."""
    def fn(bm):
        d = Vector((s*Sn(LEG),0,C(LEG))); p = Vector((s*LX,0,30)); at = lambda t: p+d*t
        tube(bm, [at(t) for t in (-9,-7,24,26)], [8,9.6,9.6,8], 14)
        tube(bm, [at(t) for t in (20,118,119,121,135,136)], [7,7,9,9.6,9.6,9], 14)
        tube(bm, [at(t) for t in (130,196)], [5.2,5.2], 12)
        for k in range(5): tube(bm, [at(t) for t in (146+k*9,147+k*9,149+k*9,150+k*9)], [5.2,5.7,5.7,5.2], 12)
        tube(bm, [at(t) for t in (188,190,206,212,217,222,224)], [7,9,9.4,12.5,13.5,12,8], 16)
        n = Vector((s*C(LEG),0,-Sn(LEG))); lathe_c = at(128)+n*9
        tube(bm, [lathe_c, lathe_c+n*5, lathe_c+n*6], [4.6,4.6,3.6], 10)
        a = at(6)+Vector((0,-13,0)); e = at(112)+Vector((0,-12,0)); ax = (e-a).normalized(); L = (e-a).length  # return spring
        P, Rr = [a], [2.2]; t = 8
        while t < L-12: P += [a+ax*t, a+ax*(t+1.8)]; Rr += [3.5,2.6]; t += 3.6
        tube(bm, P+[e], Rr+[2], 8)
        tube(bm, [a, a+Vector((0,12,0))], [2.2,2.2], 8); tube(bm, [e, e+Vector((0,10,0))], [2,2], 8)
        rot_all(bm, DOWN)
    return fn
for n, s in (("Bipod_LegL",1),("Bipod_LegR",-1)):              # after the flip s=+1 hangs on the left
    part(n, leg(s), org=(-s*LX,0,-30), coll=A, bevel=0, angle=38)

# ---------- muzzle devices: origin on the barrel shoulder (y=865) ----------
def supp(bm):
    paint_layer(bm)
    lathe(bm, [(.3,13.4),(1.5,17),(14,17),(16,23),(26,23),(28,26),(292,26),(294,25.2)], seg=32)
    silY(bm, [(27.6*C(a),27.6*Sn(a)) for a in range(20,161,14)]+[(21*C(a),21*Sn(a)) for a in range(160,19,-14)], 17, 25)   # quick-release latch
    silY(bm, [(-6,25),(6,25),(5,31),(-5,31)], 15.5, 23)
    for k in range(18):
        m = Matrix.Rotation(math.tau*(k+.5)/18,4,'Y'); loft(bm, [[m@Vector((x,y,z)) for x,z in ((-1.9,16.4),(1.9,16.4),(1.2,18),(-1.2,18))] for y in (3,13)], seam=None)
part("Muzzle_Suppressor", supp, coll=A, bevel=.6, angle=34, kind="bronze")
def suppcap(bm):                                               # black front cap with the ported face of the white reference
    paint_layer(bm)
    lathe(bm, [(293.6,24.6),(296,24.6),(297,26),(303,26),(304,24.6),(306,24.6),(307,26),(313,26),(316,23.6),(316,7.6),(314,6.4),(300,6.4)], seg=32)
    PAINT(bm, lathe(bm, [(299,6.38),(300.4,6.38)], seg=16), 2)
    for k in range(8):
        a = math.tau*k/8; PAINT(bm, lathe(bm, [(315.7,3.1),(316.15,3.1)], (15.6*math.cos(a),0,15.6*math.sin(a)), seg=12), 2)
part("Muzzle_Suppressor_Cap", suppcap, coll=A, bevel=0, angle=34)
def arrow(bm):                                                 # classic two-chamber arrowhead brake
    paint_layer(bm)
    lathe(bm, [(.3,13),(1.4,15),(20,15),(22,13.4)], seg=20)
    half = [(11,16),(13,30),(34,14),(39,17),(39,28),(16,47),(16,55),(34,42),(39,45),(39,56),(19,74),(17,80),(9,82)]
    silZ(bm, mir(half), -14.5, 14.5)
    PAINT(bm, lathe(bm, [(81,6.6),(82.25,6.6)], seg=18), 2)
    for s in (-1,1):
        for y in (22,50): lathe(bm, [(s*14.2,3),(s*15.3,3),(s*15.8,2.4)], (0,y,0), 'Z', 10)
part("Muzzle_BrakeArrow", arrow, coll=A, bevel=1.0, seg=2, angle=34, kind="bronze")
def ported(bm):
    paint_layer(bm)
    n = 24; o = [(math.cos(math.tau*(i+.5)/n),math.sin(math.tau*(i+.5)/n)) for i in range(n)]
    xs = [(.3,.85),(2,.94),(14,.94),(16,1.1),(22,1.1)]; win = set()
    for k in range(4):
        idx = len(xs)-1; xs += [(22+k*15+9,1.1)]+([(22+k*15+15,1.1)] if k<3 else [])
        for j in (22,23,0,10,11,12): win.add((idx,j))
        win |= {(idx,4),(idx,6)}
    xs += [(84,1.1),(86,1.0)]
    tubewin(bm, [(x*16,z*16) for x,z in o], [(x*8.4,z*8.4) for x,z in o], xs, win)
part("Muzzle_BrakePorted", ported, coll=A, bevel=.5, angle=34)
