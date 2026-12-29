#!/usr/bin/env python3
"""Renders of the toolhead's low parts over the purge station: writes purge.json, drop.json and brush.json (cut-down
printer models: tray held up at the purge spot, tray dropped after a blob, nozzle on the brush) and clearance.json for
`rcad run`. Run in a scratch folder with the printer document as argument. linkage.py does the actual checking."""
import json,math,sys,copy
KEEP={'Toolhead <1>','Purge bucket <1>'}
LOW=('Probe mount','Beacon','LSD Air','Part cooling duct','Carriage fan plate')
NOZZLE0=(155.99,293.30)      # nozzle x, y in the model with the gantry slider at 0 and the pose x -836.3
AT={'purge':(180.0,401.0,3.0),'drop':(214.8,400.6,47.0),'brush':(130.8,398.0,47.0)}   # nozzle x, y, tray angle
HY,HZ=427.5,419.5            # tray hinge
d=json.load(open(sys.argv[1])); A=d['assemblies']
pi=[i for i,a in enumerate(A) if a['name']=='Printer'][0]; P=A[pi]
P['instances']=[x for x in P['instances'] if x['name'] in KEEP]; P['mates']=[]; P['relations']=[]
for a in A:
    if a['name']=='Toolhead': a['instances']=[x for x in a['instances'] if x['name'].startswith(LOW)]; a['mates']=[]; a['relations']=[]
use,seen=set(),set()
def walk(i):
    if i in seen: return
    seen.add(i)
    for x in A[i]['instances']:
        if x.get('sub') is not None: walk(x['sub'])
        elif not x['hidden']: use.add(x['studio'])
walk(pi)
for i,a in enumerate(A):
    if i not in seen: a['instances']=[]; a['mates']=[]; a['relations']=[]
for i,s in enumerate(d['studios']):
    if i not in use: s['doc']['features']=[]
d['drawings']=[]
ids={i['name']:i['id'] for i in P['instances']}; r=[]
for spot,(nx,ny,ang) in AT.items():
    e=copy.deepcopy(d); c,q=math.cos(math.radians(ang)),math.sin(math.radians(ang))
    for a in e['assemblies']:
        for x in a['instances']:
            if x['name'] in ('Purge tray arm <1>','Purge drop tray <1>'):
                x['pose']={'r':[1.0,0,0,0,c,q,0,-q,c],'t':[0.0,HY-c*HY+q*HZ,HZ-q*HY-c*HZ]}     # turned about the hinge
    json.dump(e,open(spot+'.json','w'))
    r.append({'tool':'open_document','args':{'path':spot+'.json'}})
    r.append({'tool':'assembly_move','args':{'assembly':pi,'instance':ids['Toolhead <1>'],'position':[round(-836.3+nx-NOZZLE0[0],3),round(ny-NOZZLE0[1],3),0]}})
    r.append({'tool':'render_assembly','args':{'assembly':pi,'direction':[-1,-0.75,0.4],'width':1500,'height':1100,'fit_box':[[105,385,372],[218,455,436]],'path':'purge-%s.png'%spot}})
    r.append({'tool':'render_assembly','args':{'assembly':pi,'direction':[1,-0.02,0.02],'width':1500,'height':1100,'fit_box':[[150,385,372],[218,455,436]],'path':'side-%s.png'%spot}})
json.dump(r,open('clearance.json','w'),indent=0)
