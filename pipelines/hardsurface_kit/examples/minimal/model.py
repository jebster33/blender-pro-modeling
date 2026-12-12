# Steel ammo can, 280 x 155 x 190 mm. Smallest useful model: no cfg.py needed. Origin at the centre of the floor.
def body(bm):
    rings = [[Vector((x, y, z)) for x, y in rrect(hx, hy, 9)] for z, hx, hy in ((0, 70, 132), (4, 74, 136), (168, 74, 136), (168, 71, 133), (164, 71, 133))]
    loft(bm, rings)
    for s in (-1, 1):                                    # pressed panels on the long sides
        for y in (-62, 62): sil(bm, [(y-48, 30), (y+48, 30), (y+48, 135), (y-48, 135)], s*73, s*76)
part("Can_Body", body, bevel=1.2, seg=2, kind="paint")

def lid(bm):
    loft(bm, [[Vector((x, y, z)) for x, y in rrect(hx, hy, 10)] for z, hx, hy in ((160, 78, 140), (184, 78, 140), (188, 74, 136))])
    for x in (-60, 60): lathe(bm, [(-12, 4), (-11, 5), (11, 5), (12, 4)], (x, -144, 178), 'X', 12)
part("Can_Lid", lid, org=(0, -144, 178), bevel=1, kind="paint")

def handle(bm):
    tube(bm, [(0, -48, 188), (0, -48, 202), (0, -38, 212), (0, 38, 212), (0, 48, 202), (0, 48, 188)], 4, 12)
    for y in (-48, 48): box(bm, -9, 9, y-9, y+9, 186, 193)
part("Can_Handle", handle, org=(0, 0, 188), bevel=.8)

def latch(bm):
    sil(bm, [(139, 176), (147, 176), (149, 168), (149, 118), (144, 112), (135, 112), (135, 120), (143, 124), (143, 166), (139, 168)], -24, 24)
    lathe(bm, [(-27, 3), (27, 3)], (0, 141, 172), 'X', 10)
part("Can_Latch", latch, org=(0, 141, 172), bevel=.8)
