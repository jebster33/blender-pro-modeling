PRE, ROOT, NAME = "AK", "AK_Receiver", "AK-47"
BARE_TEXT = "rifle with slant brake and iron sights"
LOOKS = {"bakelite":("84401c","5f2a11","2a1a12","b0703f", 0., .60, .45, .34, .42), "blued":("30373e","232a31","3d362c","9aa2a8", .90, .50, .34, .34, .26), "worn":("232426","191a1c","4a3e31","a5a49e", .88, .50, .34, .36, .26)}
SOCK = {"Muzzle_Att":(0,614,0),"Optic_Att":(0,92,20),"RailLower_Att":(0,355,-24.4),"Grip_Att":(0,40,-80),"Foregrip_Att":(0,325,-33.8),"Light_Att":(0,392,-33.8),"Magazine_Att":(0,178,-30),
 "Eject_Att":(16,190,20),"AimIrons_Att":(0,-150,46.4),"AimOptic_Att":(0,-60,68),"MuzzleFlash_Att":(0,645,0),"SuppressedFlash_Att":(0,822,0)}
MOUNT = {"Muzzle_Slant":"Muzzle_Att","Muzzle_Suppressor":"Muzzle_Att","Optic_Dot":"Optic_Att","Rail_Lower":"RailLower_Att","Grip_Vertical":"Foregrip_Att","Tac_Light":"Light_Att"}
SETS = {"Receiver":["AK_Receiver","AK_Cover","AK_Bolt","AK_Selector","AK_Trigger","AK_MagCatch","AK_RearSight"],"Barrel":["AK_Barrel","Muzzle_Slant","Muzzle_Suppressor"],
 "Wood":["AK_Handguard","AK_Stock","AK_ButtPlate","AK_Grip"],"Mag":["AK_Magazine","AK_Rounds"],"Attach":["Optic_Dot","Rail_Lower","Grip_Vertical","Tac_Light"]}
FULL = ["Muzzle_Suppressor","Optic_Dot","Rail_Lower","Grip_Vertical","Tac_Light"]; BARE = ["Muzzle_Slant"]
DECALS = {"AK_Receiver":[("serial.png",188,1.5,40,5.6,'L'),("auto.png",166,4.4,8,4.5,'R'),("semi.png",166,-5.6,8,4.5,'R')]}
CHECKER = {"AK_Grip":[(9,-114,25,56,.24,3.4)]}
WEAR_W = 1.1
GROUPS = {"Magazine":["AK_Magazine","AK_Rounds"],"Stock":["AK_Stock","AK_ButtPlate"],"PistolGrip":["AK_Grip"],"Handguard":["AK_Handguard"],"DustCover":["AK_Cover"]}
RIDES = {"AK_Rounds":"AK_Magazine"}
HOSTS = {"Grip_Vertical":"Rail_Lower","Tac_Light":"Rail_Lower"}
MOVES = {"AK_Bolt":(None,(0,-104,0)),"AK_Trigger":((-10,0,0),None),"AK_Selector":((-9,0,0),None),"AK_MagCatch":((-10,0,0),None),"AK_Magazine":((16,0,0),(0,10,-150))}
VIEWS = {
 "side": dict(dir=(1,0,0), att=BARE), "side_left": dict(dir=(-1,0,0), att=BARE), "bare": dict(dir=(1,.6,.2), att=BARE), "full": dict(dir=(1,.8,.15)), "full_left": dict(dir=(-1,.8,.15)),
 "close": dict(dir=(.8,-.3,.3), at=(0,120,0), size=190, att=BARE), "action": dict(dir=(.9,.1,.25), at=(0,130,-40), size=300, att=BARE, pose={"AK_Bolt":1,"AK_Magazine":1,"AK_Selector":1}),
 "under": dict(dir=(1,.1,-.15), at=(0,340,-40), size=170), "grip": dict(dir=(1,.15,.05), at=(0,36,-70), size=130, att=BARE), "front": dict(dir=(.9,.6,.25), at=(0,480,5), size=200, att=BARE), "irons": dict(aim=(0,-150,46.4), lens=90, att=BARE), "dot": dict(aim=(0,-60,68), lens=60)}
