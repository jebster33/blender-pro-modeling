PRE, ROOT, NAME = "SG", "SG_Receiver", "Pump shotgun"
BARE_TEXT = "shotgun with bead sight"
LOOKS = {"park":("26282a","1c1e20","4a3f33","a3a29c", .88, .50, .34, .42, .28), "hull":("7c1512","5c0f0d","2a1a14","b0564c", 0., .25, .25, .38, .5)}
SOCK = {"Muzzle_Att":(0,549,0),"RailTop_Att":(0,128,16),"Optic_Att":(0,118,25),"Light_Att":(0,511,0),"Saddle_Att":(-16.3,110,-12),"Shell_Att":(0,116,-1.4),"LoadPort_Att":(0,96,-52),"Grip_Att":(0,-40,-45),"Foregrip_Att":(0,385,-53),
 "Eject_Att":(18,145,0),"AimIrons_Att":(0,-150,18.6),"AimOptic_Att":(0,-40,45),"MuzzleFlash_Att":(0,555,0),"SuppressedFlash_Att":(0,752,0)}
MOUNT = {"Rail_Top":"RailTop_Att","Optic_Reflex":"Optic_Att","Tac_Light":"Light_Att","Muzzle_Breacher":"Muzzle_Att","Muzzle_Suppressor":"Muzzle_Att","Shell_Carrier":"Saddle_Att","Ammo_Shell":"Shell_Att"}
SETS = {"Wood":["SG_Stock","SG_Pump","SG_ButtPad"],"Metal":["SG_Receiver","SG_TriggerGuard","SG_Trigger","SG_Bolt","SG_Barrel","SG_ActionBars"],
 "Attach":["Rail_Top","Optic_Reflex","Tac_Light","Muzzle_Breacher","Muzzle_Suppressor","Shell_Carrier","Shell_Carrier_Hulls","Shell_Carrier_Brass","Ammo_Shell","Ammo_Shell_Brass"]}
FULL = ["Rail_Top","Optic_Reflex","Tac_Light","Muzzle_Breacher","Shell_Carrier"]; BARE = []
DECALS = {"SG_Receiver":[("serial.png",20,-40,34,5,'L')],"SG_Barrel":[("gauge.png",215,-2.5,62,5,'L')]}
WEAR_W = 1.2
GROUPS = {"Stock":["SG_Stock","SG_ButtPad"],"Pump":["SG_Pump","SG_ActionBars"]}
RIDES = {"SG_ActionBars":"SG_Pump","SG_Bolt":"SG_Pump"}; HOSTS = {"Optic_Reflex":"Rail_Top"}
MOVES = {"SG_Pump":(None,(0,-84,0)),"SG_Trigger":((-10,0,0),None)}
VIEWS = {
 "side": dict(dir=(1,0,0), att=BARE), "bare": dict(dir=(1,.6,.2), att=BARE), "full": dict(dir=(1,.8,.2)), "full_left": dict(dir=(-1,.8,.2)),
 "close": dict(dir=(.8,-.3,.3), at=(0,90,-15), size=190, att=BARE), "racked": dict(dir=(.9,.2,.2), at=(0,200,-20), size=260, att=["Ammo_Shell"], pose={"SG_Pump":1}),
 "front": dict(dir=(.9,.6,.25), at=(0,470,-10), size=190), "under": dict(dir=(.7,-.2,-.7), at=(0,90,-30), size=200, att=BARE), "stock": dict(dir=(1,-.6,.25), at=(0,-200,-80), size=260, att=BARE),
 "bead": dict(aim=(0,-150,19.4), lens=90, att=BARE), "dot": dict(aim=(0,-40,45), lens=60)}
