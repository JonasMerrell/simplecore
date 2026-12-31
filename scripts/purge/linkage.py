#!/usr/bin/env python3
"""Simulates the purge station's drop tray: how far the toolhead lifts it, the gap under the nozzle at each X, and
clearance over the whole swing. Usage: linkage.py <folder with the world-position STLs bucket, mount, holder, arm, tray, wiper, strip>.
Slices the real shapes across x (the hinge axis), so it needs trimesh and shapely."""
import sys,math,trimesh,shapely
from shapely.geometry import Polygon,box
from shapely.affinity import rotate
from shapely.ops import unary_union
D=sys.argv[1]
HY,HZ,NZ,NY0,PLATE,PX,FX0,FX1=427.5,419.5,401.76,402.0,25.0,182.8,17.6,58.5     # see mk.py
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
A,T,B,C=(slices(n,XS) for n in ('arm','tray','bucket','mount'))
W_=[slices(n,XS) for n in ('wiper','strip')]
for x in XS: C[x]=unary_union([C[x]]+[w[x] for w in W_])   # the wiper is fixed to the mount
rot=lambda g,a: rotate(g,a,origin=(HY,HZ))
print('swing (0 = tray level, up to 55): smallest clearance to bucket and mount')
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
m=[(trimesh.load(f'{D}/{n}.stl')) for n in ('arm','tray')]; W=[(abs(q.volume)*1.04e-3,*q.center_mass[1:]) for q in m]+[(5.0,396.8,386.0)]
M=sum(w[0] for w in W); cy=sum(w[0]*w[1] for w in W)/M-HY; cz=sum(w[0]*w[2] for w in W)/M-HZ
print('mass %.1f g, hangs at %.0f deg'%(M,math.degrees(math.atan2(-cy,-cz))))
for X in (0,2,4):
    print('toolhead passing in Y at X%g: angle by nozzle x'%X,[(nx,angle(X,nx)) for nx in range(100,226,3)])
# taking the bucket out: lift 3, then pull toward the bed, with the tray hanging and the brush holder at its lowest
XB=[97.9+0.8*i for i in range(157)]
A2,T2,B2,M2,H2,W2,S2=(slices(n,XB) for n in ('arm','tray','bucket','mount','holder','wiper','strip'))
best=(99,)
for x in XB:
    st=unary_union([M2[x],W2[x],S2[x],shapely.affinity.translate(H2[x],0,-4.5)]+[rot(q[x],a) for q in (A2,T2) for a in (43,47,51)])
    if st.is_empty or B2[x].is_empty: continue
    for dz,dy in [(k*.5,0) for k in range(7)]+[(3,-k) for k in range(1,75)]:
        g=shapely.affinity.translate(B2[x],dy,dz); hit=g.intersection(st).area
        if hit>0.02: print('  bucket HITS at x %.1f, lifted %.1f, pulled %d: %.2f mm2'%(x,dz,-dy,hit)); break
        if dy<=-8 or 110<x<211: best=min(best,(round(g.distance(st),2),round(x,1),dz,-dy))
print('bucket removal: smallest gap (mm, x, lifted, pulled)',best)
# the two M5 screws from the bed side with everything fitted: free radius round each screw's axis, all the way in
KX,ZS,YH=(155.0,229.5),411.0,446.0
for kx in KX:
    xs=[round(kx-9+.05+.1*i,2) for i in range(180)]; q={n:slices(n,xs) for n in ('arm','tray','bucket','mount','holder','wiper','strip')}
    for a in (0,37,43):
        free=99
        for x in xs:
            if abs(x-kx)>=free: continue
            g=unary_union([q[n][x] for n in ('bucket','mount','wiper','strip')]+[rot(q[n][x],a) for n in ('arm','tray')]+[shapely.affinity.translate(q['holder'][x],0,1.2)])
            d=g.distance(shapely.LineString([(300,ZS),(YH,ZS)])) if not g.is_empty else 99
            free=min(free,math.hypot(x-kx,d))
        print('screw at x %.1f, tray at %d deg: free radius %.2f (cap head 4.25, button head 4.75)'%(kx,a,free))
