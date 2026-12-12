PRE, ROOT, NAME = "MOS", "MOS_Receiver", "Mosin-Nagant"
BARE_TEXT = "rifle with iron sights"
LOOKS = {"worn":("3b3835","2a2725","63472f","a8a59c", .86, .74, .62, .42, .28), "bolt":("7d7b76","5d5a55","4c3a2a","bdbbb3", .70, .30, .50, .34, .26)}   # older, rustier steel than the other guns
SOCK = {"Muzzle_Att":(0,880,0),"Optic_Att":(0,148,0),"Clip_Att":(0,88,17),"Grip_Att":(0,-60,-38),"Foregrip_Att":(0,380,-28),"Eject_Att":(14,130,8),"AimIrons_Att":(0,-150,28.6),"AimOptic_Att":(0,5,50),
 "MuzzleFlash_Att":(0,886,0),"SuppressedFlash_Att":(0,1024,0)}
MOUNT = {"Muzzle_Suppressor":"Muzzle_Att","Muzzle_Bayonet":"Muzzle_Att","Optic_PU":"Optic_Att","Ammo_Clip":"Clip_Att"}
SETS = {"Wood":["MOS_Stock"],"Metal":["MOS_Receiver","MOS_Bolt","MOS_Furniture","MOS_Floorplate","MOS_Trigger","MOS_Barrel","MOS_RearSight"],"Attach":["Optic_PU","Muzzle_Suppressor","Muzzle_Bayonet","Ammo_Clip","Ammo_Clip_Rounds"]}
FULL = ["Optic_PU","Muzzle_Suppressor"]; BARE = []
DECALS = {"MOS_Stock":[("year.png",-262,-92,34,12,'R')]}
WEAR_W = 1.6
RIDES = {}
MOVES = {"MOS_Bolt":((0,0,60),(0,-88,0)),"MOS_Trigger":((-10,0,0),None),"MOS_Floorplate":((70,0,0),None)}
VIEWS = {
 "bare": dict(dir=(1,.7,.2), att=BARE), "scoped": dict(dir=(1,.7,.2)), "scoped_left": dict(dir=(-1,.7,.2)), "bayonet": dict(dir=(1,.9,.2), att=["Muzzle_Bayonet"]),
 "close": dict(dir=(.8,-.3,.35), at=(0,120,-10), size=200), "reload": dict(dir=(.8,.1,.5), at=(0,90,10), size=230, att=["Ammo_Clip"], pose={"MOS_Bolt":2,"MOS_Floorplate":1}),
 "left_close": dict(dir=(-.8,.15,.3), at=(0,140,0), size=220), "irons": dict(aim=(0,-150,28.6), lens=110, att=BARE), "scope": dict(aim=(0,5,50), lens=110)}
