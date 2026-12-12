PRE, ROOT, NAME = "USP", "USP_Frame", "USP-S"
SOCK = {"Muzzle_Att":(0,183.6,0),"Optic_Att":(0,46,11.5),"Laser_Att":(0,139,-25.8),"Magazine_Att":(0,30,-60),"Grip_Att":(0,15,-62),"Eject_Att":(14,104,6),"Beam_Att":(-4.6,164,-33.4),
 "AimIrons_Att":(0,-160,19.6),"AimOptic_Att":(0,-160,26.5),"MuzzleFlash_Att":(0,201,0),"SuppressedFlash_Att":(0,373,0)}
MOUNT = {"Muzzle_Suppressor":"Muzzle_Att","Muzzle_ThreadCap":"Muzzle_Att","Optic_Reflex":"Optic_Att","Tac_Laser":"Laser_Att"}
SETS = {"Frame":["USP_Frame","USP_Trigger","USP_Hammer","USP_Safety","USP_SlideStop","USP_Magazine","USP_Rounds"],
 "Slide":["USP_Slide","USP_Sights","USP_Barrel","Muzzle_Suppressor","Muzzle_ThreadCap"],"Attach":["Optic_Reflex","Tac_Laser"]}
FULL = ["Muzzle_Suppressor","Optic_Reflex","Tac_Laser"]; BARE = ["Muzzle_ThreadCap"]
STIPPLE = {"USP_Frame":(-112,-35,66)}
DECALS = {"USP_Slide":[("usp_l.png",62,-8.6,62,6.6,'L'),("usp_r.png",118,-9.4,44,5,'R')],"USP_Frame":[("usp_sn.png",46,-25.4,38,4.6,'R')]}
OPEN, SKINS = {}, {}
HIDDEN = {"USP_Slide":lambda c,n: (c.x**2+c.z**2)**.5<9.5 and n.x*c.x+n.z*c.z<-.5*(c.x**2+c.z**2)**.5}
WEAR_W = 1.0
GROUPS = {"Magazine":["USP_Magazine","USP_Rounds"],"Slide":["USP_Slide","USP_Sights"]}
RIDES = {"USP_Sights":"USP_Slide","Optic_Reflex":"USP_Slide","USP_Rounds":"USP_Magazine"}
HOSTS = {}
# name: (hinge turn in Roblox degrees, travel in Blender mm)
MOVES = {"USP_Slide":(None,(0,-40,0)),"USP_Trigger":((-12,0,0),None),"USP_Hammer":((40,0,0),None),"USP_Safety":((18,0,0),None),"USP_SlideStop":((-5,0,0),None),"USP_Magazine":(None,(0,-.2873*130,-.9578*130))}
BARE_TEXT = "pistol with iron sights"
VIEWS = {
 "full": dict(dir=(-.63,.77,.17)), "right": dict(dir=(.95,-.28,.23)), "bare": dict(dir=(-.82,.5,.23), att=BARE),
 "irons": dict(aim=(0,-220,20), lens=110, att=BARE), "reflex": dict(aim=(0,-160,26.5), lens=90),
 "open": dict(dir=(.95,-.2,.3), att=BARE, pose={"USP_Slide":1,"USP_Hammer":1,"USP_Trigger":1,"USP_Magazine":.6})}
