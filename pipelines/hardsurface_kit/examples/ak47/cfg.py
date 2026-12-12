PRE, ROOT, NAME = "AK", "AK_Receiver", "AK-47"
BARE_TEXT = "rifle with slant brake and iron sights"
LOOKS = {"worn":("303133","222325","5e4d3a","b4b2aa", .88, .66, .42, .34, .24)}
SOCK = {"Muzzle_Att":(0,640,0),"Optic_Att":(0,96,0),"RailLower_Att":(0,334,-37.6),"Grip_Att":(0,14,-110),"Foregrip_Att":(0,306,-47),"Light_Att":(0,364,-47),"Magazine_Att":(0,152,-42),
 "Eject_Att":(16,156,2),"AimIrons_Att":(0,-150,51),"AimOptic_Att":(0,-60,62),"MuzzleFlash_Att":(0,672,0),"SuppressedFlash_Att":(0,848,0)}
MOUNT = {"Muzzle_Slant":"Muzzle_Att","Muzzle_Suppressor":"Muzzle_Att","Optic_Dot":"Optic_Att","Rail_Lower":"RailLower_Att","Grip_Vertical":"Foregrip_Att","Tac_Light":"Light_Att"}
SETS = {"Receiver":["AK_Receiver","AK_Cover","AK_Bolt","AK_Selector","AK_Trigger","AK_MagCatch","AK_RearSight"],"Barrel":["AK_Barrel","Muzzle_Slant","Muzzle_Suppressor"],
 "Wood":["AK_Handguard","AK_Stock","AK_ButtPlate","AK_Grip"],"Mag":["AK_Magazine","AK_Rounds"],"Attach":["Optic_Dot","Rail_Lower","Grip_Vertical","Tac_Light"]}
FULL = ["Muzzle_Suppressor","Optic_Dot","Rail_Lower","Grip_Vertical","Tac_Light"]; BARE = ["Muzzle_Slant"]
DECALS = {"AK_Receiver":[("serial.png",196,-41.5,46,6.5,'L'),("auto.png",190,-25,9,5,'R'),("semi.png",186,-47,9,5,'R')]}
WEAR_W = 1.5
GROUPS = {"Magazine":["AK_Magazine","AK_Rounds"],"Stock":["AK_Stock","AK_ButtPlate"],"PistolGrip":["AK_Grip"],"Handguard":["AK_Handguard"],"DustCover":["AK_Cover"]}
RIDES = {"AK_Rounds":"AK_Magazine"}
HOSTS = {"Grip_Vertical":"Rail_Lower","Tac_Light":"Rail_Lower"}
MOVES = {"AK_Bolt":(None,(0,-104,0)),"AK_Trigger":((-10,0,0),None),"AK_Selector":((-14,0,0),None),"AK_MagCatch":((-10,0,0),None),"AK_Magazine":((16,0,0),(0,10,-150))}
VIEWS = {
 "bare": dict(dir=(1,.75,.2), att=BARE), "bare_left": dict(dir=(-1,.6,.2), att=BARE), "full": dict(dir=(1,.8,.15)), "full_left": dict(dir=(-1,.8,.15)),
 "close": dict(dir=(.8,-.35,.35), at=(0,110,-30), size=200, att=BARE), "action": dict(dir=(.9,.1,.3), at=(0,120,-50), size=300, att=BARE, pose={"AK_Bolt":1,"AK_Magazine":1.4,"AK_Selector":1}),
 "irons": dict(aim=(0,-150,51), lens=90, att=BARE), "dot": dict(aim=(0,-60,62), lens=60)}
