#!/usr/bin/env python3
"""Clearance check: writes small.json (printer model cut down to gantry, toolhead, bed and bucket, nozzle over the
brush) and clearance.json for `rcad run`. Run in a scratch folder with the printer document as argument.
Takes ~3 min; the whole printer did not finish in 50. In `interference`, 3 is the toolhead and 34 the bucket."""
import json,sys
KEEP={'X gantry <1>','Toolhead <1>','Bed (Z) <1>','Purge bucket <1>'}
NOZZLE0=(155.99,293.30)      # nozzle x, y in the model with the gantry slider at 0 and the pose x -836.3
AT=(130.8,396.3)             # where to put the nozzle: the brush centre
d=json.load(open(sys.argv[1])); A=d['assemblies']
pi=[i for i,a in enumerate(A) if a['name']=='Printer'][0]; P=A[pi]
P['instances']=[x for x in P['instances'] if x['name'] in KEEP]; P['mates']=[]; P['relations']=[]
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
x=round(-836.3+AT[0]-NOZZLE0[0],3); y=round(AT[1]-NOZZLE0[1],3)
ids={i['name']:i['id'] for i in P['instances']}
r=[{'tool':'open_document','args':{'path':'small.json'}}]
for n,p in (('X gantry <1>',[x,0,0]),('Toolhead <1>',[x,y,0])): r.append({'tool':'assembly_move','args':{'assembly':pi,'instance':ids[n],'position':p}})
r.append({'tool':'assembly_info','args':{'assembly':pi,'interference':True}})
for n,dr,box in (('purge-closeup',[-1,-0.25,0.3],[[80,340,370],[230,480,440]]),('purge-front',[-1,0,0.02],[[100,370,385],[160,430,415]])):
    r.append({'tool':'render_assembly','args':{'assembly':pi,'direction':dr,'width':1500,'height':1100,'fit_box':box,'path':n+'.png'}})
json.dump(r,open('clearance.json','w'),indent=0)
