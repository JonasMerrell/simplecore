#!/usr/bin/env python3
"""Purge bucket, frame cleat, sliding brush holder and blob shelf for the simplecore printer
(world mm, Printer assembly frame). Writes run.json for `rcad run`; that builds the Part Studio and saves
bucket-doc.json. splice.py adds it to the printer. `mk.py bucket|cleat|holder|shelf` writes run-<part>.json,
which exports that part alone as STEP and STL in its print orientation. All parts print without supports."""
import json,sys
ONLY=sys.argv[1] if len(sys.argv)>1 else ''   # bucket, cleat, holder or shelf: export just that part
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
KX=(122.0,198.0)             # M5 screws
PEGX=(140.0,180.0)           # peg centres
PEGW=10.0                    # peg width
PEGL=5.0                     # peg reach from the cleat face
PEGZ0,PEGZ1=403.0,411.0      # peg underside, and top where it meets the cleat face; the top rises 45 deg away from the rail
# --- bucket ---
X0,X1=110.0,210.0            # along the gap, front to back (purge spot: x 160)
Y0=389.5                     # bed-side wall (6.7 off the bed edge, so the bucket can come 5.3 forward off the pegs)
Y1=YC
ZB,ZR=215.0,390.0            # underside, rim. Underside is above the bed's top at the END_PRINT height (z 186.8)
T=2.4                        # walls and floor
ZW=420.0                     # top of the back wall
WINZ0=399.5                  # window bottom
WINZ1=PEGZ1+T                # window top: sits on the peg's slope with the wall against the cleat face
# --- sliding mounts: brush holder and blob shelf hang on the inside of the bed-side wall, two M3 screws each ---
UP,DOWN=1.5,4.5              # how far each can slide up and down from the drawn height
SCZ=380.0                    # screw height (holes in the bucket wall, countersunk on the bed side so nothing sticks out)
YT0=Y0+T+0.1                 # tongue against the wall's inner face
WEB=2.0                      # tongue thickness under the nut
YT1=YT0+WEB+2.6              # tongue inner face: the M3 nut sits in a channel in it
NUTW=5.7                     # nut channel width (M3 nut 5.5 across flats)
TB=373.0                     # bottom of the tongues
# --- brush holder, front half of the bucket ---
BR_L,BR_W,BR_H=30.0,10.0,5.0    # silicone nozzle brush: length (front to back), width, height. GUESS from Jonas, not measured
BNAME='Silicone nozzle brush %gx%gx%g'%(BR_L,BR_W,BR_H)
ENGAGE=1.0                   # bristle tips this far above the nozzle tip
W=1.6                        # pocket walls
KNOCK=3.0                    # rear pocket wall: blobs are knocked off against it
POCKET=2.0                   # pocket depth
HX0=X0+4.0                   # holder starts behind the corner fillet
BX0=HX0+W                    # pocket, x
BX1=BX0+BR_L+0.4
HX1=BX1+KNOCK
BY0=Y0+W                     # pocket, y (brush centre y 396.3 = firmware X about +3 to +6)
BY1=BY0+BR_W+0.4
BZ=NOZZLE_Z+ENGAGE-BR_H      # pocket floor
BTOP=BZ+POCKET               # top of the pocket walls
HB=BZ-2.0                    # underside of the holder's head, over the bucket's rim
assert BTOP+UP<=NOZZLE_Z-0.5, 'raised pocket walls too close to the nozzle'
assert HB-DOWN>=ZR+0.5, 'lowered holder would sit on the rim'
HSX=(HX0+7.0,HX1-7.0)        # holder screws, x
# --- blob shelf: filament piles up on it under the nozzle instead of hanging down as a string ---
GAP=5.0                      # shelf top this far below the nozzle tip
PX=189.6                     # purge spot (firmware Y about 156)
SX0,SX1=PX-12.0,PX+12.0      # shelf; between it and the holder is the gap the blobs drop through
SY1=411.0                    # shelf inner edge (nozzle is at y 400 to 403 over it)
ST=NOZZLE_Z-GAP              # shelf top
SSX=(SX0+5.0,SX1-5.0)        # shelf screws, x
assert SX0-HX1>=25, 'blob gap too narrow'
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
# bucket
BODY=top(ZB,'Bucket footprint',[r((X0,Y0),(X1,Y1))],'Bucket body','bucket_depth','new')
top(ZR,'Back wall',[r((X0,Y1-T),(X1,Y1))],'Back wall up to the cleat',ZW-ZR,'add')
top(ZB+T,'Cavity',[r((X0+T,Y0+T),(X1-T,Y1-T))],'Cavity',ZR-ZB-T,'remove')
feat('fillet','Outer corners',{'edges':[{'kind':'edge','point':[X0,Y0,(ZB+ZR)/2]},{'kind':'edge','point':[X1,Y0,(ZB+ZR)/2]}],'radius':'4'})
pw=plane('Front',-(Y1-T),'Back wall inner face')     # Front plane normal is -Y; sketch x = world x, y = world z
ex(sketch(pw,'Hanging windows',[r((px-PEGW/2-0.5,WINZ0),(px+PEGW/2+0.5,WINZ1)) for px in PEGX]),'Windows that hang on the cleat pegs',T+1,'remove',opp=True)
for k,v in (('brush_len',BR_L),('brush_w',BR_W),('brush_h',BR_H)): add({'tool':'set_variable','args':{'name':k,'expr':str(v)}})
# countersunk M3 holes for the holder and the shelf (cone on the bed side)
for i,sx in enumerate(HSX+SSX):
    pc=plane('Right',sx,'Mount screw %d'%(i+1))
    c=sketch(pc,'Mount screw %d profile'%(i+1),[poly([(Y0-0.5,SCZ),(Y0-0.5,SCZ+3.3),(Y0+0.2,SCZ+3.3),(Y0+1.7,SCZ+1.7),(Y0+T+0.5,SCZ+1.7),(Y0+T+0.5,SCZ)])])
    feat('revolve','Countersunk M3 hole %d'%(i+1),{'profiles':[{'sketch':c}],'axis':{'kind':'sketch_curve','sketch':c,'curve':12},'angle':'360','op':'remove'})
def move(body,steps):
    for m in steps: feat('transform','To print orientation',dict({'bodies':[{'kind':'body','body':[body,0]}]},**m))
def T3(dx,dy,dz): return [{'mode':'translate','direction':{'kind':'axis','axis':a},'distance':str(round(d,3))} for a,d in enumerate((dx,dy,dz)) if d]
def export_only(part,steps):
    move({'bucket':BODY,'holder':HOLDER,'shelf':SHELF,'cleat':CLEAT}[part],steps)
    for k,b in (('bucket',BODY),('holder',HOLDER),('shelf',SHELF),('brush',BRUSH),('cleat',CLEAT)):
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
    ex(sketch(pn,name+' slots',[r((x-1.7,z0-1.7),(x+1.7,z1+1.7)) for x in screws]),name+' screw slots',YT1-YT0+1,'remove')
    ex(sketch(pn,name+' nut channels',[r((x-NUTW/2,z0-3.3),(x+NUTW/2,z1+3.3)) for x in screws]),name+' nut channels',YT1-YT0-WEB,'remove')
    return b
CH=SCZ+DOWN+3.3               # top of the nut channels; the heads' gussets start above
HOLDER=slider('Brush holder',HX0,HX1,[(YT0,TB),(YT1,TB),(YT1,CH+0.5),(BY1+W,HB-0.2),(BY1+W,BTOP),(Y0,BTOP),(Y0,HB),(YT0,HB)],HSX)
top(BZ,'Brush pocket',[r((BX0,BY0),(BX1,BY1))],'Pocket for the silicone brush',POCKET+1,'remove')
SHELF=slider('Blob shelf',SX0,SX1,[(YT0,TB),(YT1,TB),(YT1,CH+0.5),(SY1,ST-2.4),(SY1,ST),(YT0,ST)],SSX)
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
# print orientations: bucket and cleat on floor / rail face, holder and shelf standing on their front end
if ONLY=='bucket': export_only('bucket',T3(-X0,-Y0,-ZB))
if ONLY=='cleat': export_only('cleat',[{'mode':'rotate','axis':{'kind':'axis','axis':0},'angle':'-90'}]+T3(-X0,-ZC0,RAIL_FACE))
if ONLY=='holder': export_only('holder',[{'mode':'rotate','axis':{'kind':'axis','axis':1},'angle':'-90'}]+T3(BTOP,-Y0,-HX0))
if ONLY=='shelf': export_only('shelf',[{'mode':'rotate','axis':{'kind':'axis','axis':1},'angle':'-90'}]+T3(ST,-YT0,-SX0))
add({'tool':'set_part','args':{'body':[BODY,0],'name':'Purge bucket','color':[232,120,32]}})
add({'tool':'set_part','args':{'body':[HOLDER,0],'name':'Purge brush holder','color':[60,120,190]}})
add({'tool':'set_part','args':{'body':[SHELF,0],'name':'Purge blob shelf','color':[60,120,190]}})
add({'tool':'set_part','args':{'body':[BRUSH,0],'name':BNAME,'color':[200,60,50]}})
add({'tool':'set_part','args':{'body':[CLEAT,0],'name':'Purge bucket cleat','color':[40,40,44]}})
add({'tool':'describe','args':{}})
add({'tool':'render','args':{'path':'bucket.png','width':1200,'height':900,'direction':[-1,-0.8,0.7]}})
add({'tool':'render','args':{'path':'bucket-back.png','width':1200,'height':900,'direction':[0.6,1,0.6]}})
add({'tool':'export','args':{'format':'step','path':'purge-all.step'}})
add({'tool':'save_document','args':{'path':'bucket-doc.json'}})
json.dump(S,open('run.json','w'),indent=0)
json.dump({'bucket':[BODY,0],'brush':[BRUSH,0],'cleat':[CLEAT,0],'holder':[HOLDER,0],'shelf':[SHELF,0],'brush_name':BNAME},open('bodies.json','w'))
