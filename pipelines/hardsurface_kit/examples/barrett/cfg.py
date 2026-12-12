import math as _m
PRE, ROOT, NAME = "BAR", "BAR_Lower", "Barrett"
SOCK = {"Optic_Att":(0,66,38),"RailRight_Att":(26.6,448.5,0,_m.pi/2),"RailLeft_Att":(-26.6,448.5,0,-_m.pi/2),"RailBottom_Att":(0,470,-31.35),"Bipod_Att":(0,470,-40.75),
 "Muzzle_Att":(0,865,0),"Magazine_Att":(0,117,-40),"Grip_Att":(0,-25,-110),"Eject_Att":(26,112,6),"Stock_Att":(0,-177,0),"AimScope_Att":(0,-190,76),
 "MuzzleFlash_Att":(0,950,0),"SuppressedFlash_Att":(0,1185,0)}
MOUNT = {"Optic_Scope":"Optic_Att","Rail_Right":"RailRight_Att","Rail_Left":"RailLeft_Att","Rail_Bottom":"RailBottom_Att","Bipod":"Bipod_Att",
 "Muzzle_Suppressor":"Muzzle_Att","Muzzle_BrakeArrow":"Muzzle_Att","Muzzle_BrakePorted":"Muzzle_Att"}
SETS = {"Upper":["BAR_Upper"],"Chassis":["BAR_Lower","BAR_Stock"],"Muzzle":["BAR_Barrel","Muzzle_Suppressor","Muzzle_BrakeArrow","Muzzle_BrakePorted"],
 "Black":["BAR_Trigger","BAR_Selector","BAR_Grip","BAR_Bolt","BAR_ButtPad","BAR_CheekRest","BAR_Magazine","BAR_Rounds","Rail_Right","Rail_Bottom","Muzzle_Suppressor_Cap"],
 "Scope":["Optic_Scope","Optic_Scope_CapFront","Optic_Scope_CapRear"],"Bipod":["Bipod","Bipod_LegL","Bipod_LegR"]}
FULL = ["Optic_Scope","Rail_Right","Rail_Left","Rail_Bottom","Bipod","Muzzle_Suppressor"]; BARE = ["Muzzle_BrakeArrow"]
STIPPLE = {"BAR_Grip":(-170,-74,999)}
DECALS = {"BAR_Lower":[("bar_l.png",-146,-44.5,74,12,'L'),("bar_r.png",-136,-44.5,74,12,'R'),("sel_s.png",2,-57,6,6,'L'),("sel_f.png",-6,-35,6,6,'L')]}
OPEN = {"Optic_Scope_CapFront":_m.radians(105),"Optic_Scope_CapRear":_m.radians(-105)}      # flip caps stand open
SKINS = {"White":({"paint":"white","bronze":"dark"},["Upper","Chassis","Muzzle"],{"Muzzle_Suppressor":"paint"}),
 "Black":({"paint":"black","bronze":"black"},["Upper","Chassis","Muzzle","Scope"],{})}
HIDDEN = {"BAR_Upper":lambda c,n: c.y>-5 and (c.x**2+c.z**2)**.5<23.5 and n.x*c.x+n.z*c.z<-.5*(c.x**2+c.z**2)**.5, "BAR_Lower":lambda c,n: False}
WEAR_W = 1.7
GROUPS = {"Magazine":["BAR_Magazine","BAR_Rounds"],"Stock":["BAR_Stock","BAR_CheekRest","BAR_ButtPad"],"PistolGrip":["BAR_Grip"]}
RIDES = {"BAR_Rounds":"BAR_Magazine"}
HOSTS = {"Bipod":"Rail_Bottom"}
MOVES = {"BAR_Bolt":((0,0,35),(0,-128,0)),"BAR_Trigger":((-8,0,0),None),"BAR_Selector":((45,0,0),None),"BAR_Magazine":(None,(0,0,-120)),
 "Optic_Scope_CapFront":((-105,0,0),None),"Optic_Scope_CapRear":((105,0,0),None),"Bipod_LegL":((90,0,0),None),"Bipod_LegR":((90,0,0),None)}
BARE_TEXT = "rifle with muzzle brake, no scope"
VIEWS = {
 "tan": dict(dir=(1.9,1.3,.18)), "white": dict(dir=(-1.9,1.3,.18), skin="White"), "black": dict(dir=(1.9,1.3,.18), skin="Black"),
 "tan_close": dict(dir=(.52,-.42,.19), at=(0,20,-30), size=210), "white_close": dict(dir=(-.56,-.15,.14), at=(0,50,-30), size=210, skin="White"),
 "scope": dict(aim=(0,-190,76), lens=170),
 "bolt": dict(dir=(.45,.18,.15), at=(0,20,-20), size=170, pose={"BAR_Bolt":2,"BAR_Magazine":.5})}
def scope_detail(c):                                           # flat black tube interior, tan cap on the side knob
    m = c.mth; z = m('SUBTRACT',c.Z,38.); r = m('SQRT', m('ADD', m('MULTIPLY',c.X,c.X), m('MULTIPLY',z,z)))
    inward = m('ADD', m('MULTIPLY',c.NX,c.X), m('MULTIPLY',c.NZ,z))
    c.flat(m('MULTIPLY', m('LESS_THAN',inward,-2.), m('LESS_THAN',r,28.9)), "0d0d0d", .95)
    if c.skin!="Black": c.col = c.mix(m('LESS_THAN',c.X,-36.4), c.col, c.lin("a5804e"))
def collar_detail(c):                                          # black collar on the white silencer
    if c.skin=="White": c.col = c.mix(c.mth('LESS_THAN',c.Y,26.6), c.col, c.lin("2b2c2d"))
DETAIL = {"Optic_Scope":scope_detail, "Muzzle_Suppressor":collar_detail}
