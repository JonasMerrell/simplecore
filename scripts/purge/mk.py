#!/usr/bin/env python3
"""Purge station for the simplecore printer: bucket, frame cleat, height-adjustable brush holder, and a drop tray that
the toolhead holds up (world mm, Printer assembly frame). Writes run.json for `rcad run`; that builds the Part Studio
and saves bucket-doc.json. splice.py adds it to the printer. `mk.py bucket|cleat|holder|arm|tray` writes
run-<part>.json, which exports that part alone as STEP and STL in its print orientation, no supports.
linkage.py simulates the tray's lever."""
import json,math,sys
ONLY=sys.argv[1] if len(sys.argv)>1 else ''   # bucket, cleat, holder, arm or tray: export just that part
# --- where things are in the printer (measured from the model) ---
BED_EDGE=382.84      # MIC6 left (+Y) edge
PIR_FACE=452.1       # inner face of the left lower PIR board (top at z 398)
RAIL_FACE=456.5      # inner face of the left mid 2020 (z 401..421, slot centre z 411)
WIPER_Z=394.83       # underside of the gantry's wiper bracket (sweeps y 386.5..436.5)
NOZZLE_Z=401.76
# --- cleat (screwed to the rail, stays on the printer) ---
ZC0,ZC1=401.0,421.0
YC=450.5                     # cleat front face = bucket back face
ZS=411.0                     # screw height = rail slot centre
KX=(122.0,180.0)             # M5 screws
PEGX=(140.0,200.0)           # peg centres
PEGW=10.0                    # peg width
PEGL=5.0                     # peg reach from the cleat face
PEGZ0,PEGZ1=403.0,411.0      # peg underside, and top where it meets the cleat face; the top rises 45 deg away from the rail
# --- bucket ---
X0,X1=110.0,210.0            # along the gap, front to back 
Y0=389.5                     # bed-side wall (6.7 off the bed edge, so the bucket can come 5.3 forward off the pegs)
Y1=YC
ZB,ZR=215.0,390.0            # underside, rim. Underside is above the bed's top at the END_PRINT height (z 186.8)
T=2.4                        # walls and floor
ZW=422.7                     # top of the back wall
WINZ0=399.5                  # window bottom
WINZ1=PEGZ1+T                # window top: sits on the peg's slope with the wall against the cleat face
# --- brush holder: slides on the inside of the bed-side wall, two M3 screws ---
UP,DOWN=1.2,4.5              # how far each can slide up and down from the drawn height
SCZ=380.0                    # screw height (holes in the bucket wall, countersunk on the bed side so nothing sticks out)
YT0=Y0+T+0.1                 # tongue against the wall's inner face
WEB=2.0                      # tongue thickness under the nut
YT1=YT0+WEB+2.6              # tongue inner face: the M3 nut sits in a channel in it
NUTW=5.7                     # nut channel width (M3 nut 5.5 across flats)
TB=373.0                     # bottom of the tongues
# --- brush holder, front half of the bucket ---
BR_L,BR_W,BR_H=37.0,8.0,4.2     # silicone nozzle brush: length (front to back), width, height, as measured by Jonas 2026-12-29
BNAME='Silicone nozzle brush %gx%gx%g'%(BR_L,BR_W,BR_H)
ENGAGE=1.0                   # bristle tips this far above the nozzle tip
W=1.6                        # pocket walls
POCKET=1.5                   # pocket depth
HX0=X0+4.0                   # holder starts behind the corner fillet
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
assert HB-DOWN>=ZR+0.5, 'lowered holder would sit on the rim'
HSX=(121.0,140.6)            # holder screws, x: fixed, so another brush length changes only the holder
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
TUP,TDOWN=2.0,3.0            # tray height adjustment
TSZ=407.0; TSX=(174.5,185.5) # tab screws
NUTC=(175.0,186.0); NUTY=396.5   # two M6 nuts as ballast, in the underside; the tape wraps round the front edge and holds them
CK=((164.0,168.0),(206.0,210.0)) # hinge cheeks on the back wall
AX0,AX1=168.4,205.6          # arm, between the cheeks
RIMR=399.5                   # the rear wall is raised to here: it knocks the blob off the nozzle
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
BODY=top(ZB,'Bucket footprint',[r((X0,Y0),(X1,Y1))],'Bucket body','bucket_depth','new')
top(ZR,'Back wall',[r((X0,Y1-T),(X1,Y1))],'Back wall up to the cleat',ZW-ZR,'add')
top(ZB+T,'Cavity',[r((X0+T,Y0+T),(X1-T,Y1-T))],'Cavity',ZR-ZB-T,'remove')
feat('fillet','Outer corners',{'edges':[{'kind':'edge','point':[X0,Y0,(ZB+ZR)/2]},{'kind':'edge','point':[X1,Y0,(ZB+ZR)/2]}],'radius':'4'})
pw=plane('Front',-(Y1-T),'Back wall inner face')     # Front plane normal is -Y; sketch x = world x, y = world z
ex(sketch(pw,'Hanging windows',[r((px-PEGW/2-0.5,WINZ0),(px+PEGW/2+0.5,WINZ1)) for px in PEGX]),'Windows that hang on the cleat pegs',T+1,'remove',opp=True)
for k,v in (('brush_len',BR_L),('brush_w',BR_W),('brush_h',BR_H)): add({'tool':'set_variable','args':{'name':k,'expr':str(v)}})
for k,(a,b) in enumerate(CK):      # hinge cheeks, underside 45 deg
    ex(sketch(plane('Right',a,'Cheek %d side'%(k+1)),'Cheek %d profile'%(k+1),[poly([(Y1-1,ZW),(HY,ZW),(HY-HR,HZ),(HY-HR,HZ-1.5),(Y1-1,HZ-1.5-(Y1-1-HY+HR))])]),'Hinge cheek %d'%(k+1),b-a,'add')
ex(sketch(plane('Right',CK[0][0]-1,'Hinge side'),'Hinge hole',[{'type':'circle','center':[HY,HZ],'radius':1.6}]),'Hinge hole for an M3x50',CK[1][1]-CK[0][0]+2,'remove')
top(ZR-1,'Raised rear wall',[r((X1-T,Y0+4),(X1,Y1-1))],'Rear wall that knocks the blobs off',RIMR-ZR+1,'add')
ex(sketch(plane('Front',-412,'Finger ledge end'),'Finger ledge profile',[poly([(X0+T-0.5,ZR),(X0+T+10,ZR),(X0+T+10,ZR-2),(X0+T-0.5,ZR-12.5)])]),'Finger ledge to lift the bucket',32,'add',opp=True)
ex(sketch(plane('Right',X0-1,'Front face'),'Level slots',[r((y-1.5,240),(y+1.5,360)) for y in (408,420,432)]),'Slots to see how full it is',T+2,'remove')
for i,sx in enumerate(HSX):        # countersunk M3 holes for the brush holder (cone on the bed side)
    csk(sx,SCZ,Y0,T)
def move(body,steps):
    for m in steps: feat('transform','To print orientation',dict({'bodies':[{'kind':'body','body':[body,0]}]},**m))
def T3(dx,dy,dz): return [{'mode':'translate','direction':{'kind':'axis','axis':a},'distance':str(round(d,3))} for a,d in enumerate((dx,dy,dz)) if d]
def export_only(part,steps):
    move({'bucket':BODY,'holder':HOLDER,'arm':ARM,'tray':TRAY,'cleat':CLEAT}[part],steps)
    for k,b in (('bucket',BODY),('holder',HOLDER),('arm',ARM),('tray',TRAY),('brush',BRUSH),('cleat',CLEAT)):
        if k!=part: feat('deleteBody','Drop '+k,{'bodies':[{'kind':'body','body':[b,0]}]})
    add({'tool':'printability','args':{}})
    for f in ('step','stl'): add({'tool':'export','args':{'format':f,'path':'purge-%s.%s'%(part,f)}})
    json.dump(S,open('run-%s.json'%part,'w'),indent=0); sys.exit()
def slider(name,x0,x1,prof,screws):
    """Profile (y,z) extruded along x, with a slot and a nut channel at each screw."""
    b=ex(sketch(plane('Right',x0,name+' side'),name+' profile',[poly(prof)]),name,x1-x0,'new')
    z0,z1=SCZ-UP,SCZ+DOWN     # screw travel in the part's own (drawn) position
    pn=plane('Front',-YT1,name+' tongue inner face')
    # the slot goes through the web, the channel stops at it
    ex(sketch(pn,name+' slots',[r((x-1.7,z0-1.7),(x+1.7,z1+1.7)) for x in screws]),name+' screw slots',YT1-YT0+0.05,'remove')     # ends in the 0.1 gap, so it doesn't cut the bucket wall
    ex(sketch(pn,name+' nut channels',[r((x-NUTW/2,z0-3.3),(x+NUTW/2,z1+3.3)) for x in screws]),name+' nut channels',YT1-YT0-WEB,'remove')
    return b
CH=SCZ+DOWN+3.3               # top of the nut channels; the heads' gussets start above
HOLDER=slider('Brush holder',HX0,HX1,[(YT0,TB),(YT1,TB),(YT1,CH+0.5),(BY1+W,HB-0.2),(BY1+W,BTOP),(Y0,BTOP),(Y0,HB),(YT0,HB)],HSX)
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
# tray
TRAY=ex(sketch(plane('Right',TX0,'Tray side'),'Tray profile',[poly([(TY0,TT),(TABY0,TT),(TABY0,TSZ+TDOWN+3.4),(TABY1,TSZ+TDOWN+3.4),(TABY1,TT-3),(405,TT-3),(403.6,TT-6.4),(390,TT-6.4),(TY0,TT-3)])]),'Drop tray',TX1-TX0,'new')
tb=plane('Front',-TABY1,'Tab back face')
ex(sketch(tb,'Tab slots',[r((x-1.7,TSZ-TUP-1.7),(x+1.7,TSZ+TDOWN+1.7)) for x in TSX]),'Slots for the tray height',TABY1-TABY0+0.05,'remove')
ex(sketch(tb,'Tab nut channels',[r((x-NUTW/2,TT),(x+NUTW/2,TSZ+TDOWN+4)) for x in TSX]),'M3 nut channels',2.6,'remove')
top(TT-7,'Ballast pockets',[hexa(x,NUTY,10.1) for x in NUTC],'Pockets for two M6 nuts, from below',7-1.2,'remove')
# the brush itself, for reference (not printed)
BRUSH=top(BZ,'Brush footprint',[r((BX0+0.2,BY0+0.2),(BX1-0.2,BY1-0.2))],BNAME+' (bought)','brush_h','new')
# cleat
CLEAT=top(ZC0,'Cleat footprint',[r((X0,YC),(X1,RAIL_FACE))],'Cleat',ZC1-ZC0,'new')
for i,px in enumerate(PEGX):
    pr=plane('Right',px-PEGW/2,'Peg %d side'%(i+1))  # Right plane: sketch x = world y, y = world z
    ex(sketch(pr,'Peg %d profile'%(i+1),[{'type':'polyline','closed':True,'points':[[YC+0.5,PEGZ0],[YC-PEGL,PEGZ0],[YC-PEGL,PEGZ1+PEGL],[YC+0.5,PEGZ1-0.5]]}]),'Peg %d (top slopes 45 deg toward the rail)'%(i+1),PEGW,'add')
pf=plane('Front',-YC,'Cleat front face')
ex(sketch(pf,'Screw holes',[{'type':'circle','center':[kx,ZS],'radius':2.75} for kx in KX]),'M5 clearance holes',RAIL_FACE-YC+1,'remove',opp=True)
ex(sketch(pf,'Counterbores',[{'type':'circle','center':[kx,ZS],'radius':5.0} for kx in KX]),'Counterbores for M5 button heads',3.0,'remove',opp=True)
# print orientations: bucket and cleat on floor / rail face, the others standing on their front end
if ONLY=='bucket': export_only('bucket',T3(-X0,-Y0,-ZB))
if ONLY=='cleat': export_only('cleat',[{'mode':'rotate','axis':{'kind':'axis','axis':0},'angle':'-90'}]+T3(-X0,-ZC0,RAIL_FACE))
if ONLY=='holder': export_only('holder',[{'mode':'rotate','axis':{'kind':'axis','axis':1},'angle':'-90'}]+T3(BTOP,-Y0,-HX0))
if ONLY=='arm': export_only('arm',[{'mode':'rotate','axis':{'kind':'axis','axis':1},'angle':'-90'}]+T3(HZ+10.5,-HY+4,-AX0))
if ONLY=='tray': export_only('tray',[{'mode':'rotate','axis':{'kind':'axis','axis':1},'angle':'-90'}]+T3(TSZ+TDOWN+3.4,-TY0,-TX0))
add({'tool':'set_part','args':{'body':[BODY,0],'name':'Purge bucket','color':[232,120,32]}})
add({'tool':'set_part','args':{'body':[HOLDER,0],'name':'Purge brush holder','color':[60,120,190]}})
add({'tool':'set_part','args':{'body':[ARM,0],'name':'Purge tray arm','color':[70,150,90]}})
add({'tool':'set_part','args':{'body':[TRAY,0],'name':'Purge drop tray','color':[60,120,190]}})
add({'tool':'set_part','args':{'body':[BRUSH,0],'name':BNAME,'color':[200,60,50]}})
add({'tool':'set_part','args':{'body':[CLEAT,0],'name':'Purge bucket cleat','color':[40,40,44]}})
add({'tool':'describe','args':{}})
add({'tool':'render','args':{'path':'bucket.png','width':1200,'height':900,'direction':[-1,-0.8,0.7]}})
add({'tool':'render','args':{'path':'bucket-back.png','width':1200,'height':900,'direction':[0.6,1,0.6]}})
add({'tool':'export','args':{'format':'step','path':'purge-all.step'}})
add({'tool':'save_document','args':{'path':'bucket-doc.json'}})
json.dump(S,open('run.json','w'),indent=0)
json.dump({'bucket':[BODY,0],'brush':[BRUSH,0],'cleat':[CLEAT,0],'holder':[HOLDER,0],'arm':[ARM,0],'tray':[TRAY,0],'brush_name':BNAME},open('bodies.json','w'))
