PRE, ROOT, NAME = "M9", "M9_Handle", "M9 bayonet"
KIND = "prop"
BARE_TEXT = "knife without scabbard"
LOOKS = {"blade":("484b4e","3a3d40","3a342b","c4c5c2", .85, .55, .22, .40, .20), "steel":("2a2c2e","1f2123","4a3f33","a9a8a2", .88, .55, .32, .42, .28),
 "od":("393b26","2d2f1e","28241a","6c6b50", 0., .45, .42, .58, .55), "web":("37382a","2b2c20","2c281c","66654d", 0., .30, .50, .86, .80)}
SOCK = {"Scabbard_Att":(0,0,0),"Grip_Att":(0,-62,0),"Tip_Att":(0,174,4.6),"Belt_Att":(-22,-60,0),"Muzzle_Att":(0,-2.6,30)}
MOUNT = {"Scabbard":"Scabbard_Att"}
SETS = {"Knife":["M9_Blade","M9_Guard","M9_Handle","M9_Pommel"],"Scabbard":["Scabbard","Scabbard_Plate","Scabbard_Straps","Scabbard_Buckle"]}
FULL = ["Scabbard"]; BARE = []
CHECKER = {"M9_Handle":[(-118,-13,26,26,0,2.1)]+[(y,-13,12.8,26,0,2.1) for y in (-86.6,-70.2,-53.5,-36.8)]}
DECALS = {"M9_Blade":[("m9.png",3.6,-2,12,5,'R')]}
WEAR_W = .7
GROUPS = {"Knife":["M9_Handle","M9_Blade","M9_Guard","M9_Pommel"]}
RIDES = {k:"Scabbard" for k in ("Scabbard_Plate","Scabbard_Straps","Scabbard_Buckle")}
MOVES = {"Scabbard":(None,(0,245,0))}
VIEWS = {
 "side": dict(dir=(1,0,0), att=BARE), "hero": dict(dir=(1,.5,.35), att=BARE), "left": dict(dir=(-1,-.4,.3), att=BARE), "sheathed": dict(dir=(1,.4,.3)), "sheathed_back": dict(dir=(-1,.3,.3)),
 "blade": dict(dir=(1,.35,.25), at=(0,95,0), size=70, att=BARE), "handle": dict(dir=(1,-.5,.3), at=(0,-65,0), size=80, att=BARE), "drawn": dict(dir=(1,.1,.15), pose={"Scabbard":1})}
