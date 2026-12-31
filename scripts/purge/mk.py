#!/usr/bin/env python3
"""Purge station for the simplecore printer (world mm, Printer assembly frame). A mount bolted to the left mid 2020
carries the height-adjustable brush holder and the drop tray that the toolhead holds up. The bucket is separate: it
hangs below them on two pegs of the mount and comes out without touching the brush or the tray. Writes run.json for
`rcad run`; that builds the Part Studio and saves bucket-doc.json. splice.py adds it to the printer.
`mk.py bucket|mount|holder|arm|tray|wiper` writes run-<part>.json, which exports that part alone as STEP and STL in its print
orientation, no supports. linkage.py simulates the tray's lever and taking the bucket out."""
import json,math,sys
ONLY=sys.argv[1] if len(sys.argv)>1 else ''   # bucket, mount, holder, arm, tray or wiper: export just that part
# --- where things are in the printer (measured from the model) ---
BED_EDGE=382.84      # MIC6 left (+Y) edge
PIR_FACE=452.1       # inner face of the left lower PIR board (top at z 398)
RAIL_FACE=456.5      # inner face of the left mid 2020 (z 401..421, slot centre z 411)
WIPER_Z=394.83       # underside of the gantry's wiper bracket (sweeps y 386.5..436.5)
NOZZLE_Z=401.76
# --- mount plate (screwed to the rail) ---
ZC0,ZC1=401.0,421.0
YC=450.5                     # plate front face = bucket back face
ZS=411.0                     # screw height = rail slot centre
KX=(131.0,201.4)             # M5 screws (v2, Jonas 2026-12-31: both reachable from the bed with everything fitted, bucket too).
                             # The first is above the brush beam; the second is under the lever, between the tray's end
                             # (x 196.5) and the knock-off wall (x 206). linkage.py checks the way in
KHEAD=5.2                    # radius kept clear in front of the screws. Second one: a cap head (8.5) passes the tray, a button head (9.5) barely
PEGX=(104.0,217.0)           # peg centres, outside the brush and the tray
PEGW=5.0                     # peg width
PEGL=7.0                     # peg reach from the plate
PEGZ0,PEGZ1=403.0,411.0      # peg underside, and top where it meets the plate; the top rises 45 deg away from the rail
# --- bucket: lift 3, pull toward the bed (lowered), and it slides out from under the station ---
X0,X1=97.5,223.5             # along the gap, front to back. The front-left Z idler mount ends at x 95.1
Y0=389.5                     # bed-side wall (6.7 off the bed edge)
Y1=YC
ZB,ZR=215.0,360.0            # underside, rim. Underside is above the bed's top at the END_PRINT height (z 186.8)
T=2.4                        # walls and floor
RIM=NOZZLE_Z-3.0             # top of the end walls and most of the bed-side wall (Jonas, 2026-12-30: as high as it goes, to
                             # catch more). ZR is only the back wall, which slides out under the brush holder and the tray
ZW=422.7                     # top of the hanging tabs and the hinge cheeks
TAB=((X0,109.5),(211.5,X1))  # tabs that reach up to the pegs, past the ends of the station
TABT=4.0                     # tab thickness
WINZ0=399.5                  # window bottom
WINZ1=PEGZ1+TABT             # window top: sits on the peg's slope with the tab against the plate
# --- brush holder: slides on the front of the mount's beam, two M3x10 screws from the bed side ---
UP,DOWN=1.2,4.5              # how far it can slide up and down from the drawn height
SCZ=383.0                    # screw height
YT1=392.5                    # tongue y Y0..YT1
YB=YT1+0.1                   # front face of the beam
BMX=(116.0,146.0)            # beam, x
BMZ0,BMZ1=372.0,389.5        # beam underside and top at the front
NUTW=5.7                     # nut channel width (M3 nut 5.5 across flats)
TB=376.0                     # bottom of the tongue
# --- brush ---
BR_L,BR_W,BR_H=37.0,8.0,4.2     # silicone nozzle brush: length (front to back), width, height, as measured by Jonas 2026-12-29
BNAME='Silicone nozzle brush %gx%gx%g'%(BR_L,BR_W,BR_H)
ENGAGE=1.0                   # bristle tips this far above the nozzle tip
W=1.6                        # pocket walls
POCKET=1.5                   # pocket depth
HX0=114.0                    # holder, front end
BX0=HX0+W                    # pocket, x
BX1=BX0+BR_L+0.4
HX1=BX1+W
BYC=396.3                    # brush centre line, y = firmware X5.7
BY0=BYC-BR_W/2-0.2           # pocket, y
BY1=BY0+BR_W+0.4
BZ=NOZZLE_Z+ENGAGE-BR_H      # pocket floor
BTOP=BZ+POCKET               # top of the pocket walls
HB=BZ-2.0                    # underside of the holder's head, over the bucket's rim
TX0MIN=163.0                 # the tray's hinge cheeks start at x 164
assert BTOP+UP<=NOZZLE_Z-0.5, 'raised pocket walls too close to the nozzle'
assert BY0-Y0>=1.2 and HX1<=TX0MIN, 'brush too wide or too long'
assert HB-2-DOWN>=BMZ1+0.5, 'lowered holder would sit on the beam'
assert min(BMZ0,TB-DOWN)>=ZR+3+2, 'bucket would catch the brush holder on its way out'
HSX=(121.0,140.6)            # holder screws, x: fixed, so another brush size changes only the holder
# --- drop tray: filament piles up on it under the nozzle. It hangs open on its hinge; the left edge of the toolhead's
# fan plate pushes the nose of its lever and lifts it, only in the last 7 mm of X travel. See linkage.py. ---
NY0=402.0                    # nozzle y at the X hard stop (firmware X0)
PLATE=25.0                   # fan plate edge is this far left (+y) of the nozzle, z 424..434, x 17.6..58.5 behind the nozzle
PX=180.0                     # purge spot x (firmware Y about 147)
HY,HZ=427.5,419.5            # hinge (M3x50 screw). Clear of the Beacon mount at the hard stop (y 421)
HR=3.2                       # hinge boss radius
REACH=float(sys.argv[2]) if len(sys.argv)>2 else 0.0   # nose this much further toward the bed, if the plate stops short of y 427
TX0,TX1=168.5,192.5          # tray
TY0=388.0                    # tray front edge, over the bucket's bed-side wall
TT=NOZZLE_Z-0.6              # tray top when fully up
LEGY0,LEGY1=HY-3.1,HY+1.3    # arm's leg; its front must stay behind the Beacon mount's reach (y 421 at X0)
LEGZ=404.0                   # bottom of the leg
TABY0,TABY1=LEGY1+0.1,LEGY1+4.7  # tray's tab, behind the leg, with nut channels like the brush holder
TUP,TDOWN=1.0,3.0            # tray height adjustment
TSZ=407.0; TSX=(174.5,185.5) # tab screws
NUTC=(175.0,186.0); NUTY=396.8   # two M6 nuts as ballast, in the underside; the tape wraps round the front edge and holds them
CK=((164.0,168.0),(206.0,210.0)) # hinge cheeks on the back wall
AX0,AX1=168.4,205.6          # arm, between the cheeks
KNOCK=399.5                  # the rear cheek runs forward as a wall up to here: it knocks the blob off the nozzle
FGAP=1.5                     # the bed-side wall steps down this far beside the brush holder and the tray
FHOLD=TB-DOWN-3-1.0          # its height under the brush holder at its lowest, with 3 of lift to take the bucket out
FTRAY=377.0                  # its height in front of the tray, which swings back and down from there
# --- cup in the tray (Jonas, 2026-12-29, after Bambu): the filament piles up in it, well below the nozzle. X stands
# still while purging; the tray only tips to drop the blob ---
CUPX=182.8                   # middle of the cup = the purge spot as jogged to (firmware Y185.7)
CUPD=11.5                    # floor this far below the walls' tops: 15 under the nozzle at X1, about what Bambu's P1 has
CW0,CW1=10.8,11.9              # half width of the floor, at the hinge end and at the open bed side: it widens so the blob slides out
CFL=0.6                      # the side walls lean out this much over their height
CY1=409.0                    # inner face of the wall on the hinge side; the bed side is open
CX0,CX1=CUPX-13.7,CUPX+13.7  # outside of the cup's walls
TF=TT-CUPD                   # cup floor
# --- PTFE wiper (Jonas, 2026-12-31, instead of silicone sheet): a piece of 4x3 bowden tube lies across the nozzle's way
# from the tray to the knock-off wall. It's held at one end only, so it gives; it slopes up toward the bed, so its holder
# stays low enough for the toolhead ---
TOD,TID=4.0,3.0              # tube. 4x2 fits too, but is stiffer
TUBE_UP=0.3                  # top of the tube this far above the nozzle tip, where the nozzle crosses it
TNY=401.0                    # and it crosses there: y at firmware X1 (x_purge)
TTILT=10.0                   # slope, degrees
TXC=202.2                    # tube centre, x
TY1,TY2,TY3=399.5,410.0,420.0   # free end, mouth of the holder, bottom of the hole
THOLE=4.1                    # hole for it: push fit
WY0,WY1=TY2-4.0,TY3+3.6      # holder, y. In front of the mouth only the part below the tube
WXF=198.5                    # holder's front face, 2 mm behind the cup
WZ0,WZ1=384.0,NOZZLE_Z       # holder, z: its top is level with the nozzle tip; the nozzle never gets there (y 402 at X0)
WZL=395.0                    # its top in front of the mouth: 1.4 under the tube, which bends down there
WSZ=389.5                    # screw height
WSY=(411.0,419.0)            # M3x8 screws into 2.5 mm holes in the wall
WUP,WDOWN=1.0,1.0            # height adjustment
def tz(y,off=0.0):           # z of the tube's axis (or a line parallel to it) at y
    c=math.cos(math.radians(TTILT)); return NOZZLE_Z+TUBE_UP-TOD/2/c-(y-TNY)*math.tan(math.radians(TTILT))+off/c
assert tz(TY2,-TOD/2)-WZL>=1.0, 'no room for the tube to bend'
assert tz(TY2,THOLE/2)+1.0<=WZ1, 'too little plastic over the tube'
assert tz(TY1,TOD/2)<=NOZZLE_Z+0.8, 'free end too high for the Beacon'
S=[]; add=S.append
def poly(pts): return {'type':'polyline','closed':True,'points':[[round(a,3),round(b,3)] for a,b in pts]}
def r(a,b): return {'type':'rect','corner1':[round(a[0],3),round(a[1],3)],'corner2':[round(b[0],3),round(b[1],3)]}
n=[0]
def feat(kind,name,params):
    add({'tool':'add_feature','args':{'kind':kind,'name':name,'params':params}}); n[0]+=1; return n[0]
def plane(base,off,name): return feat('plane',name,{'base':{'kind':'origin_plane','plane':base},'offset':str(round(off,3))})
def sketch(pl,name,items):
    add({'tool':'create_sketch','args':{'plane':{'kind':'feature_plane','feature':pl},'name':name}}); n[0]+=1
    add({'tool':'sketch_add','args':{'sketch_id':n[0],'items':items}}); return n[0]
def ex(sid,name,depth,op,opp=False):
    return feat('extrude',name,{'profiles':[{'sketch':sid}],'depth':str(depth),'opposite':opp,'op':op})
def top(z,name,items,exname,depth,op): return ex(sketch(plane('Top',z,name+' plane'),name,items),exname,depth,op)
add({'tool':'new_document','args':{}})
for k,v in (('bucket_len',X1-X0),('bucket_depth',ZR-ZB),('wall',T)): add({'tool':'set_variable','args':{'name':k,'expr':str(v)}})
def csk(x,z,y,t):
    """Countersunk M3 hole along y through a wall of thickness t whose front face is at y."""
    c=sketch(plane('Right',x,'Screw plane'),'Screw profile',[poly([(y-0.5,z),(y-0.5,z+3.3),(y+0.2,z+3.3),(y+1.7,z+1.7),(y+t+0.5,z+1.7),(y+t+0.5,z)])])
    feat('revolve','Countersunk M3 hole',{'profiles':[{'sketch':c}],'axis':{'kind':'sketch_curve','sketch':c,'curve':12},'angle':'360','op':'remove'})
# bucket
BODY=top(ZB,'Bucket footprint',[r((X0,Y0),(X1,Y1))],'Bucket body',RIM-ZB,'new')
top(ZB+T,'Cavity',[r((X0+T,Y0+T),(X1-T,Y1-T))],'Cavity',RIM-ZB-T,'remove')
feat('fillet','Outer corners',{'edges':[{'kind':'edge','point':[X0,Y0,(ZB+ZR)/2]},{'kind':'edge','point':[X1,Y0,(ZB+ZR)/2]}],'radius':'4'})
top(ZR,'Back wall above the rim',[r((X0+T,Y1-T-1),(X1-T,Y1+1))],'Low back wall',RIM-ZR+1,'remove')
top(FHOLD,'Under the brush holder',[r((HX0-FGAP,Y0-1),(HX1+FGAP,Y0+T+0.5))],'Gap for the brush holder',RIM-FHOLD+1,'remove')
top(FTRAY,'In front of the tray',[r((TX0-FGAP,Y0-1),(CX1+FGAP,Y0+T+0.5))],'Gap for the tray',RIM-FTRAY+1,'remove')
for k,(a,b) in enumerate(TAB):     # hanging tabs, with a rib in line with the bucket's end wall
    ex(sketch(plane('Right',a,'Tab %d side'%(k+1)),'Tab %d profile'%(k+1),[poly([(Y1,ZR-4),(Y1,ZW),(Y1-TABT,ZW),(Y1-TABT,ZR),(Y1-T,ZR-1.6),(Y1-T,ZR-4)])]),'Hanging tab %d'%(k+1),b-a,'add')
    ex(sketch(plane('Right',(X0,X1-T)[k],'Rib %d side'%(k+1)),'Rib %d profile'%(k+1),[poly([(Y1-1,ZR-1),(Y1-1,ZW-2),(Y1-6,ZW-2),(Y1-18,ZR+25),(Y1-18,ZR-1)])]),'Tab rib %d'%(k+1),T,'add')
pw=plane('Front',-(Y1-TABT-1),'In front of the tabs')     # Front plane normal is -Y; sketch x = world x, y = world z
ex(sketch(pw,'Hanging windows',[r((px-PEGW/2-0.4,WINZ0),(px+PEGW/2+0.4,WINZ1)) for px in PEGX]),'Windows that hang on the pegs',TABT+2,'remove',opp=True)
for k,v in (('brush_len',BR_L),('brush_w',BR_W),('brush_h',BR_H)): add({'tool':'set_variable','args':{'name':k,'expr':str(v)}})
ex(sketch(plane('Front',-398,'Finger ledge end'),'Finger ledge profile',[poly([(X0+T-0.5,RIM),(X0+T+10,RIM),(X0+T+10,RIM-2),(X0+T-0.5,RIM-12.5)])]),'Finger ledge to lift the bucket',28,'add',opp=True)
ex(sketch(plane('Right',X0-1,'Front face'),'Level slots',[r((y-1.5,240),(y+1.5,350)) for y in (408,420,432)]),'Slots to see how full it is',T+2,'remove')
# mount: plate, beam for the brush holder, hinge cheeks. Prints on its back, so everything grows from the plate at 45 deg or steeper
MOUNT=top(ZC0,'Plate footprint',[r((X0,YC),(X1,RAIL_FACE))],'Mount plate',ZC1-ZC0,'new')
G=ZC0+0.2
ex(sketch(plane('Right',BMX[0],'Beam side'),'Beam profile',[poly([(YC+1,G),(YC,G),(YC-(G-BMZ0),BMZ0),(YB,BMZ0),(YB,BMZ1),(428,BMZ1),(YC,BMZ1+YC-428),(YC+1,BMZ1+YC-428)])]),'Brush beam',BMX[1]-BMX[0],'add')
HTOP=[(YC,ZC1-0.2),(YC-2,ZW),(HY,ZW),(HY-HR,HZ)]
ex(sketch(plane('Right',CK[0][0],'Cheek 1 side'),'Cheek 1 profile',[poly([(YC+1,G),(YC+1,ZC1-0.2)]+HTOP+[(HY-HR,HZ-1.5),(HY+8,G)])]),'Front hinge cheek',CK[0][1]-CK[0][0],'add')
ex(sketch(plane('Right',CK[1][0],'Cheek 2 side'),'Cheek 2 profile',[poly([(YC+1,G),(YC+1,ZC1-0.2)]+HTOP+[(HY-HR,HZ-9),(HY-HR-6,KNOCK),(393.5,KNOCK),(393.5,KNOCK-14),(YC-(G-KNOCK+14),KNOCK-14),(YC,G)])]),'Rear hinge cheek, running forward as the wall that knocks the blobs off',CK[1][1]-CK[1][0],'add')
ex(sketch(plane('Right',CK[0][0]-1,'Hinge side'),'Hinge hole',[{'type':'circle','center':[HY,HZ],'radius':1.6}]),'Hinge hole for an M3x50',CK[1][1]-CK[0][0]+1.5,'remove')
ex(sketch(plane('Front',-YB+0.05,'Beam front face'),'Holder screw holes',[{'type':'circle','center':[x,SCZ],'radius':1.7} for x in HSX]),'M3 holes for the brush holder',11,'remove',opp=True)
ex(sketch(plane('Top',BMZ1+0.5,'Beam top'),'Nut slots',[r((x-NUTW/2,YB+3),(x+NUTW/2,YB+5.7)) for x in HSX]),'Slots the M3 nuts drop into',BMZ1+0.5-SCZ+3.3,'remove',opp=True)
for i,(kx,l) in enumerate(zip(KX,(8,30))):    # the way in for the screw: a scoop out of the beam's slope, a groove 0.6 deep in the rear cheek
    ex(sketch(plane('Front',-YC,'Screw way %d'%(i+1)),'Way in for screw %d'%(i+1),[{'type':'circle','center':[kx,ZS],'radius':KHEAD}]),'Way in for screw %d'%(i+1),l,'remove')
for i,px in enumerate(PEGX):
    pr=plane('Right',px-PEGW/2,'Peg %d side'%(i+1))  # Right plane: sketch x = world y, y = world z
    ex(sketch(pr,'Peg %d profile'%(i+1),[{'type':'polyline','closed':True,'points':[[YC+0.5,PEGZ0],[YC-PEGL,PEGZ0],[YC-PEGL,PEGZ1+PEGL],[YC+0.5,PEGZ1-0.5]]}]),'Peg %d (top slopes 45 deg toward the rail)'%(i+1),PEGW,'add')
pf=plane('Front',-YC,'Plate front face')
ex(sketch(pf,'Screw holes',[{'type':'circle','center':[kx,ZS],'radius':2.75} for kx in KX]),'M5 clearance holes',RAIL_FACE-YC+1,'remove',opp=True)
ex(sketch(pf,'Counterbores',[{'type':'circle','center':[kx,ZS],'radius':5.0} for kx in KX]),'Counterbores for M5 button heads',3.0,'remove',opp=True)
def move(body,steps):
    for m in steps: feat('transform','To print orientation',dict({'bodies':[{'kind':'body','body':[body,0]}]},**m))
def T3(dx,dy,dz): return [{'mode':'translate','direction':{'kind':'axis','axis':a},'distance':str(round(d,3))} for a,d in enumerate((dx,dy,dz)) if d]
def export_only(part,steps):
    move({'bucket':BODY,'holder':HOLDER,'arm':ARM,'tray':TRAY,'mount':MOUNT,'wiper':CLAMP}[part],steps)
    for k,b in (('bucket',BODY),('holder',HOLDER),('arm',ARM),('tray',TRAY),('brush',BRUSH),('mount',MOUNT),('wiper',CLAMP),('strip',STRIP)):
        if k!=part: feat('deleteBody','Drop '+k,{'bodies':[{'kind':'body','body':[b,0]}]})
    add({'tool':'printability','args':{}})
    for f in ('step','stl'): add({'tool':'export','args':{'format':f,'path':'purge-%s.%s'%(part,f)}})
    json.dump(S,open('run-%s.json'%part,'w'),indent=0); sys.exit()
ex(sketch(plane('Right',CK[1][0]-0.5,'Knock-off wall face'),'Wiper screw holes',[{'type':'circle','center':[y,WSZ],'radius':1.25} for y in WSY]),'2.5 mm holes, the wiper holder screws cut their own thread',CK[1][1]-CK[1][0]+1,'remove')
HOLDER=ex(sketch(plane('Right',HX0,'Brush holder side'),'Brush holder profile',[poly([(Y0,TB),(YT1,TB),(YT1,HB-2),(YT1+2,HB),(BY1+W,HB),(BY1+W,BTOP),(Y0,BTOP)])]),'Brush holder',HX1-HX0,'new')
ex(sketch(plane('Front',-Y0+1,'In front of the tongue'),'Height slots',[r((x-1.7,SCZ-UP-1.7),(x+1.7,SCZ+DOWN+1.7)) for x in HSX]),'Slots for the brush height',YT1-Y0+1.05,'remove',opp=True)
top(BZ,'Brush pocket',[r((BX0,BY0),(BX1,BY1))],'Pocket for the silicone brush',POCKET+1,'remove')
# arm: hinge barrel, leg down to the tray, lever with a nose up into the fan plate's path (45 deg ramps both ways in x)
def hp(pts): return poly([(HY+a,HZ+b) for a,b in pts])
STEM=[(-2,1),(1.3,-2.5),(6.5,3),(6.5,7.5),(3.5,10.2),(3,10.2),(3,4)]
xs=plane('Right',AX0,'Arm front end')
ARM=ex(sketch(xs,'Hinge barrel',[{'type':'circle','center':[HY,HZ],'radius':HR}]),'Hinge barrel',AX1-AX0,'new')
ex(sketch(xs,'Leg profile',[poly([(LEGY0,LEGZ),(LEGY1,LEGZ),(LEGY1,HZ),(LEGY0,HZ)])]),'Leg',191-AX0,'add')
ex(sketch(xs,'Lever profile',[hp(STEM)]),'Lever',AX1-AX0,'add')
ex(sketch(plane('Right',195.5-REACH,'Nose side'),'Nose profile',[hp([(-.5-REACH,4.8),(6.5,4.8),(6.5,7.5),(3.5,10.2),(.5-REACH,10.5),(-.5-REACH,9.5)])]),'Nose',14+REACH,'add')
F=HY-0.6-REACH
top(HZ+3.9,'Nose ramps',[poly([(195.4-REACH,F),(199,F),(195.4-REACH,HY+3.1)]),poly([(203,F),(210,F),(210,HY+6.4)]),poly([(AX0-1,HY+2.9),(172,HY+2.9),(AX0-1,HY+6.5)])],'45 deg ramps, so passing sideways just pushes the lever',8,'remove')
ex(sketch(plane('Right',AX0-0.2,'Barrel end'),'Hinge bore',[{'type':'circle','center':[HY,HZ],'radius':1.75}]),'Hinge bore',AX1-AX0+0.4,'remove')      # stays in the gaps, off the cheeks
for x in TSX: csk(x,TSZ,LEGY0,LEGY1-LEGY0)
def hexa(x,z,af): return poly([(x+af/2*u,z+af/math.sqrt(3)*v) for u,v in ((1,.5),(0,1),(-1,.5),(-1,-.5),(0,-1),(1,-.5))])
# tray: a cup on a slab with a flat underside, and a tab up to the arm
ZT=TF-6.4                    # underside
TRAY=ex(sketch(plane('Right',TX0,'Tray side'),'Tray profile',[poly([(TY0,TF),(CY1+1.6,TF),(CY1+1.6,ZT+3.4),(CY1+4,ZT+3.4),(TABY0,ZT+3.4+TABY0-CY1-4),(TABY0,TSZ+TDOWN+3.4),(TABY1,TSZ+TDOWN+3.4),(TABY1,ZT+TABY1-CY1-4),(CY1+4,ZT),(TY0+2.5,ZT),(TY0,ZT+2.5)])]),'Drop tray',CX1-TX0,'new')
top(TF-0.5,'Cup walls',[r((CX0,TY0),(CX1,CY1+1.6))],'Cup walls',CUPD+0.5,'add')
ex(sketch(plane('Front',-CY1,'Inside of the hinge-side wall'),'Cup section',[poly([(CUPX-CW0,TF),(CUPX+CW0,TF),(CUPX+CW0+CFL,TT+0.01),(CUPX+CW0+CFL,TT+2),(CUPX-CW0-CFL,TT+2),(CUPX-CW0-CFL,TT+0.01)])]),'Inside of the cup',CY1-TY0+1,'remove')
top(TF,'Cup opening',[poly([(CUPX-CW0,CY1),(CUPX+CW0,CY1),(CUPX+CW1,TY0-1),(CUPX-CW1,TY0-1)])],'Cup widens toward the bed',CUPD+1,'remove')
tb=plane('Front',-TABY1,'Tab back face')
ex(sketch(tb,'Tab slots',[r((x-1.7,TSZ-TUP-1.7),(x+1.7,TSZ+TDOWN+1.7)) for x in TSX]),'Slots for the tray height',TABY1-TABY0+0.05,'remove')
ex(sketch(tb,'Tab nut channels',[r((x-NUTW/2,TT),(x+NUTW/2,TSZ+TDOWN+4)) for x in TSX]),'M3 nut channels',2.6,'remove')
top(TF-7,'Ballast pockets',[hexa(x,NUTY,10.1) for x in NUTC],'Pockets for two M6 nuts, from below',7-1.2,'remove')
# wiper: holder, and the tube (for reference, bought)
WX=CK[1][0]                  # wall face the holder sits on
CLAMP=ex(sketch(plane('Right',WXF,'Wiper holder front'),'Wiper holder profile',[poly([(WY0,WZ0),(WY1,WZ0),(WY1,WZ1-1.5),(WY1-1.5,WZ1),(TY2,WZ1),(TY2,WZL),(WY0,WZL)])]),'PTFE wiper holder',WX-WXF,'new')
def rod(rad,y0,y1,name,op):
    """Cylinder along the tube's sloping axis."""
    t=math.radians(TTILT); n=lambda y,o: (y+o*math.sin(t),tz(y)+o*math.cos(t))
    c=sketch(plane('Right',TXC,name+' plane'),name+' section',[poly([n(y0,0),n(y0,rad),n(y1,rad),n(y1,0)])])
    return feat('revolve',name,{'profiles':[{'sketch':c}],'axis':{'kind':'sketch_curve','sketch':c,'curve':8},'angle':'360','op':op})
rod(THOLE/2,TY2-3,TY3,'Hole for the tube','remove')
ws=plane('Right',WXF-0.5,'In front of the wiper holder')
ex(sketch(ws,'Wiper slots',[r((y-1.7,WSZ-WUP-1.7),(y+1.7,WSZ+WDOWN+1.7)) for y in WSY]),'Slots for the tube height',WX-WXF+1,'remove')
ex(sketch(ws,'Wiper screw head slots',[r((y-3.1,WSZ-WUP-3.1),(y+3.1,WSZ+WDOWN+3.1)) for y in WSY]),'Room for the screw heads',4.5,'remove')
STRIP=rod(TOD/2,TY1,TY3,'PTFE wiper tube','new')
rod(TID/2,TY1-1,TY3+1,'Tube bore','remove')
# the brush itself, for reference (not printed)
BRUSH=top(BZ,'Brush footprint',[r((BX0+0.2,BY0+0.2),(BX1-0.2,BY1-0.2))],BNAME+' (bought)','brush_h','new')
# print orientations: bucket and mount on floor / rail face, the tray on its flat underside, the others standing on their front end
if ONLY=='bucket': export_only('bucket',T3(-X0,-Y0,-ZB))
if ONLY=='mount': export_only('mount',[{'mode':'rotate','axis':{'kind':'axis','axis':0},'angle':'-90'}]+T3(-X0,-BMZ0,RAIL_FACE))
if ONLY=='holder': export_only('holder',[{'mode':'rotate','axis':{'kind':'axis','axis':1},'angle':'-90'}]+T3(BTOP,-Y0,-HX0))
if ONLY=='arm': export_only('arm',[{'mode':'rotate','axis':{'kind':'axis','axis':1},'angle':'-90'}]+T3(HZ+10.5,-HY+4,-AX0))
if ONLY=='tray': export_only('tray',T3(-TX0,-TY0,6.4-TF))
if ONLY=='wiper': export_only('wiper',[{'mode':'rotate','axis':{'kind':'axis','axis':1},'angle':'-90'}]+T3(WZ1,-WY0,-WXF))
add({'tool':'set_part','args':{'body':[BODY,0],'name':'Purge bucket','color':[232,120,32]}})
add({'tool':'set_part','args':{'body':[HOLDER,0],'name':'Purge brush holder','color':[60,120,190]}})
add({'tool':'set_part','args':{'body':[ARM,0],'name':'Purge tray arm','color':[70,150,90]}})
add({'tool':'set_part','args':{'body':[TRAY,0],'name':'Purge drop tray','color':[60,120,190]}})
add({'tool':'set_part','args':{'body':[BRUSH,0],'name':BNAME,'color':[200,60,50]}})
add({'tool':'set_part','args':{'body':[MOUNT,0],'name':'Purge station mount','color':[150,150,158]}})
add({'tool':'set_part','args':{'body':[CLAMP,0],'name':'Purge wiper holder','color':[70,150,90]}})
add({'tool':'set_part','args':{'body':[STRIP,0],'name':'PTFE wiper tube (4x3 bowden, 21 mm)','color':[240,240,235]}})
add({'tool':'describe','args':{}})
add({'tool':'render','args':{'path':'bucket.png','width':1200,'height':900,'direction':[-1,-0.8,0.7]}})
add({'tool':'render','args':{'path':'bucket-back.png','width':1200,'height':900,'direction':[0.6,1,0.6]}})
add({'tool':'export','args':{'format':'step','path':'purge-all.step'}})
add({'tool':'save_document','args':{'path':'bucket-doc.json'}})
json.dump(S,open('run.json','w'),indent=0)
json.dump({'bucket':[BODY,0],'brush':[BRUSH,0],'mount':[MOUNT,0],'holder':[HOLDER,0],'arm':[ARM,0],'tray':[TRAY,0],'wiper':[CLAMP,0],'strip':[STRIP,0],'brush_name':BNAME},open('bodies.json','w'))
