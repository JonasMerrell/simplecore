#!/usr/bin/env python3
"""Simulates the purge station's drop tray: how far the toolhead lifts it, the gap under the nozzle at each X, and
clearance over the whole swing. Usage: linkage.py <folder with the world-position STLs bucket, cleat, arm, tray>.
Slices the real shapes across x (the hinge axis), so it needs trimesh and shapely."""
import sys,math,trimesh,shapely
from shapely.geometry import Polygon,box
from shapely.affinity import rotate
from shapely.ops import unary_union
D=sys.argv[1]
HY,HZ,NZ,NY0,PLATE,PX,FX0,FX1=427.5,419.5,401.76,402.0,25.0,180.0,17.6,58.5     # see mk.py
def slices(name,xs):
    m=trimesh.load(f'{D}/{name}.stl'); out={}
    for x in xs:
        s=m.section([1,0,0],[x,0,0])
        g=[]
        if s is not None:
            # even-odd fill of the closed loops
            for loop in s.discrete:
                if len(loop)>3: g.append(Polygon(loop[:,1:]).buffer(0))
        a=Polygon()
        for q in g: a=a.symmetric_difference(q)
        out[x]=a
    return out
XS=[163.6+0.8*i for i in range(60)]
A,T,B,C=(slices(n,XS) for n in ('arm','tray','bucket','cleat'))
rot=lambda g,a: rotate(g,a,origin=(HY,HZ))
print('swing (0 = tray level, up to 55): smallest clearance to bucket and cleat')
for a in range(0,56,5):
    d=min((unary_union([rot(A[x],a),rot(T[x],a)]).distance(unary_union([B[x],C[x]])),x) for x in XS if not A[x].is_empty or not T[x].is_empty)
    own=max((rot(A[x],a).intersection(rot(T[x],a)).area for x in XS))
    ov=sum(unary_union([rot(A[x],a),rot(T[x],a)]).intersection(unary_union([B[x],C[x]])).area for x in XS)
    print('  %2d deg  %.2f mm at x %.0f  overlap %.2f, arm in tray %.2f'%(a,d[0],d[1],ov,own))
def plate(X): y=NY0-X+PLATE; return Polygon([(300,424),(y-1,424),(y,425),(y,434),(300,434)])
REST=49.0
def angle(X,nx):
    """Swing angle with the toolhead at firmware X and nozzle x nx: the largest one that doesn't touch the fan plate."""
    p=plate(X); xs=[x for x in XS if nx+FX0<=x<=nx+FX1]; n=0
    for i in range(int(REST*4),-9,-1):
        if not any(rot(A[x],i/4).intersects(p) for x in xs): return i/4
    return None
print('at the purge spot'); 
for X in (0,.2,.4,.6,.8,1,1.2,1.4,1.6,1.8,2,3,4,5,6,7,8):
    a=angle(X,PX); t=rot(T[min(XS,key=lambda x:abs(x-PX))],a if a is not None else 0)
    c=t.intersection(box(NY0-X-.05,300,NY0-X+.05,440)); print('  X%.1f'%X,'BLOCKED' if a is None else 'angle %.1f gap %s'%(a,'%.1f'%(NZ-c.bounds[3]) if not c.is_empty else 'open'))
# hanging angle: where the centre of mass is right below the hinge (ABS, plus two M6 nuts of 2.5 g)
m=[(trimesh.load(f'{D}/{n}.stl')) for n in ('arm','tray')]; W=[(abs(q.volume)*1.04e-3,*q.center_mass[1:]) for q in m]+[(5.0,396.5,397.5)]
M=sum(w[0] for w in W); cy=sum(w[0]*w[1] for w in W)/M-HY; cz=sum(w[0]*w[2] for w in W)/M-HZ
print('mass %.1f g, hangs at %.0f deg'%(M,math.degrees(math.atan2(-cy,-cz))))
for X in (0,2,4):
    print('toolhead passing in Y at X%g: angle by nozzle x'%X,[(nx,angle(X,nx)) for nx in range(100,226,3)])
