#!/usr/bin/env python3
"""Renders of the toolhead's low parts (hotend, cooling duct, Beacon and its mount) over the bucket, with the nozzle
over the brush, the knock edge and the shelf: writes small.json and clearance.json for `rcad run`.
Run in a scratch folder with the printer document as argument. rCAD's interference check stalls on these parts."""
import json,sys
KEEP={'Toolhead <1>','Purge bucket <1>'}
LOW=('Probe mount','Beacon','LSD Air','Part cooling duct')
NOZZLE0=(155.99,293.30)      # nozzle x, y in the model with the gantry slider at 0 and the pose x -836.3
AT={'brush':(130.8,396.3),'knock':(149.0,396.3),'shelf':(189.6,401.3)}   # where to put the nozzle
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
json.dump(d,open('small.json','w'))
ids={i['name']:i['id'] for i in P['instances']}
r=[{'tool':'open_document','args':{'path':'small.json'}}]
for spot,at in AT.items():
    x=round(-836.3+at[0]-NOZZLE0[0],3); y=round(at[1]-NOZZLE0[1],3)
    r.append({'tool':'assembly_move','args':{'assembly':pi,'instance':ids['Toolhead <1>'],'position':[x,y,0]}})
    r.append({'tool':'render_assembly','args':{'assembly':pi,'direction':[-1,-0.7,0.45],'width':1500,'height':1100,'fit_box':[[100,380,375],[215,455,420]],'path':'purge-%s.png'%spot}})
json.dump(r,open('clearance.json','w'),indent=0)
