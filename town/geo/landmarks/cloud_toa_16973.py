"""Blue Hills bent plan. USGS ridges, Amherst card 5490 and Trulia
east view. North and west openings and service fittings inferred."""
from math import atan2
import numpy as np
from mesh import Mesh
from shapely.geometry import Polygon

from shapely import orient_polygons

NAME='cloud_toa_16973'
IDS=['toa-16973']


def build(b,lod,m,pieces):
    ring=np.array(b['ring'])
    wall,cream,roof,base='#b8b9b2','#f1eee1','#879084','#867b69'
    # Distances along the two wings and their transverse ridges.
    U=np.array([.76509,-.64392])
    V=np.array([.64392,.76509])
    E=np.array([.9993,-.0375])
    N=np.array([.0375,.9993])
    def plane(v,p,z):
        return np.r_[v,z-v@p]
    def slopes(v,p,z,k):
        return [plane(k*v,p,z),plane(-k*v,p,z)]
    south=slopes(V,ring[16]+3.84*V,4.8,.505)
    long=slopes(U,ring[16]+4.02*U,4.82,.505)+[south[0],plane(-.55*V,ring[16]+15.56*V,4.82)]
    north=slopes(E,ring[14]+4.65*E,5.23,.535)+[plane(.51*N,[2.4,2.47],5.23)]
    porch=slopes(N,[8.6,4.9],4.08,.53)+[plane(.52*E,[5,5],4.08)]
    groups=[south,long,north,porch]
    def height(p):
        q=np.r_[p,1.]
        return max(min(a@q for a in group) for group in groups)
    # Clip the actual gable planes at their valleys and the eave line.
    footprint=Polygon(ring).buffer(.24,join_style=2)
    used=Polygon()
    def clip(shape,coeff):
        v=coeff[:2]
        if np.linalg.norm(v)<1e-8:
            return shape if coeff[2]>=0 else Polygon()
        mid=-coeff[2]*v/(v@v)
        u=np.array([-v[1],v[0]])/np.linalg.norm(v)*100
        return shape.intersection(Polygon([mid-u,mid+u,mid+u+200*v/np.linalg.norm(v),mid-u+200*v/np.linalg.norm(v)]))
    import shapely as sh
    for group in groups:
        for a in group:
            part=footprint
            for c in group:
                part=clip(part,c-a)
            for other in groups:
                if other is group:continue
                higher=part
                for c in other:
                    higher=clip(higher,c-a)
                if not any(np.allclose(a,c) for c in other):
                    part=part.difference(higher)
            part=part.difference(used).buffer(0)
            used=used.union(part)
            for t in sh.constrained_delaunay_triangles(part).geoms:
                if t.area<1e-5:continue
                m.poly([(x,y,a@[x,y,1]) for x,y in orient_polygons(t).exterior.coords[:-1]],'roof_asphalt',roof)
    # Each trim segment ends at a plane boundary.
    def breaks(a,c):
        values=[0.,1.]
        planes=np.vstack(groups)
        for k,x in enumerate(planes):
            for y in planes[:k]:
                v=x-y
                d=v[:2]@(c-a)
                if abs(d)<1e-7:continue
                t=-(v@np.r_[a,1])/d
                if .0001<t<.9999 and abs(height(a+t*(c-a))-x@np.r_[a+t*(c-a),1])<.00001:
                    values.append(round(t,5))
        return sorted(set(values))
    P=np.array(orient_polygons(footprint).exterior.coords)
    for a,c in zip(P,P[1:]):
        t=breaks(a,c)
        for l,r in zip(t,t[1:]):
            u,v=a+l*(c-a),a+r*(c-a)
            m.poly([(*u,height(u)-.16),(*v,height(v)-.16),(*v,height(v)),(*u,height(u))],'wood',cream)

    # Edge 17 has the paired lights under the forward gable. Edge 1
    # steps back to the glazed leaf. Short clerestories lead to the bend.
    bays={17:[(1.85,1.67,.95,2.15),(5.27,1.71,.95,2.15)],
          1:[(.84,.98,-.054,2.16),(2.37,.55,1.14,2.09)],
          3:[(.65,.61,1.12,2.11),(2.41,2.28,1.02,2.13)],
          4:[(.88,.66,1.47,2.12)],7:[(.9,.71,1.15,2.11)],
          10:[(2.21,2.64,.94,2.16)],12:[(2.12,1.23,1,2.11)],
          13:[(1.86,1.58,.96,2.14),(5.06,1.12,1.2,2.09),(7.61,1.1,1.2,2.09)],
          14:[(2.35,2.38,.82,2.15),(6.96,1.51,.87,2.09)],
          15:[(2.12,1.75,.94,2.13),(5.71,.85,1.36,2.08),(9.2,2.24,.92,2.17)],
          16:[(1.82,1.6,1,2.12),(6.41,1.59,1,2.12)]}
    for i,(a,c) in enumerate(zip(ring,np.roll(ring,-1,axis=0))):
        g=Mesh()
        w=np.linalg.norm(c-a)
        floor=-.08 if i==1 else .16
        g.poly([(0,0,-1.28),(w,0,-1.28),(w,0,floor),(0,0,floor)],'concrete',base)
        def fill(l,r,z,t):
            if r>l and t>z:
                g.poly([(l,0,z),(r,0,z),(r,0,t),(l,0,t)],'clapboard',wall)
        top=min(2.39,height(a)-.09,height(c)-.09)
        last=0
        for center,width,sill,head in bays.get(i,[]):
            l,r=center-width/2,center+width/2
            fill(last,l,floor,top)
            fill(l,r,floor,sill)
            fill(l,r,head,top)
            d=0 if lod else .108
            g.poly([(l,d,sill),(r,d,sill),(r,d,head),(l,d,head)],'glass','#384544')
            if not lod:
                for u in (l,r):
                    g.box(u-.052,u+.052,-.046,.132,sill,head,'wood',cream)
                for v in (sill,head):
                    g.box(l-.058,r+.058,-.079,.12,v-.04,v+.04,'wood',cream)
                if sill<.1:
                    g.box(l+.04,r-.04,.025,.11,sill+.02,.86,'wood','#bdb8a6')
                    g.box(r-.13,r-.06,-.05,.13,.93,1.07,'metal','#796743')
                    g.box(r+.14,r+.29,-.14,0,1.72,2.01,'lit_glass','#ffe7ac')
                else:
                    n=4 if width>2 else 2 if width>1 else 1
                    for u in np.linspace(l,r,n+1)[1:-1]:
                        g.box(u-.03,u+.03,.009,.12,sill,head,'wood',cream)
            last=r
        fill(last,w,floor,top)
        t=breaks(a,c)
        for l,r in zip(t,t[1:]):
            g.poly([(l*w,0,top),(r*w,0,top),(r*w,0,height(a+r*(c-a))),(l*w,0,height(a+l*(c-a)))],
                   'wall_shingle' if i in (17,10,13,15) else 'clapboard','#907355' if i in (17,10,13,15) else wall)
        if not lod and i in (1,3,12,14,16):
            x=w-.115
            # Use the actual bend station and the lowest roof height
            # along it. The outlet stays below and inside the fascia.
            along=(c-a)/w
            outward=np.array([along[1],-along[0]])
            start=a+x*along
            tip=start+.17*outward
            low=min(height(start+t*(tip-start)) for t in breaks(start,tip))
            elbow=low-.335
            g.tube((x,-.074,-.18 if i!=16 else -.95),(x,-.074,elbow),.054,n=8,color=cream)
            g.tube((x,-.074,elbow),(x,-.17,low-.245),.054,n=8,color=cream)
        if i==1:
            if not lod:
                g.box(.416,1.265,-.055,.094,-.025,.689,'wood','#cbc9bf')
                g.tube((1.17,-.1,.87),(1.17,-.1,1.15),.022,n=8,color='#d1b47a')
                for z in (.87,1.15):
                    g.tube((1.17,-.1,z),(1.17,.12,z),.021,n=8,color='#bda471')
                g.box(1.43,1.62,-.17,.015,2.005,2.064,'metal','#574e45')
            g.box(.16,1.55,-.74,.14,-.38,-.06,'concrete','#b5afa1')
        if not lod and i in (10,17):
            x=w*.5
            g.box(x-.34,x+.34,-.086,.01,3.03,3.47,'wood',cream)
            for z in np.arange(3.09,3.45,.075):
                g.box(x-.28,x+.28,-.108,-.08,z,z+.047,'metal','#686055')
        m.add(g,(*a,0),atan2(*(c-a)[::-1]))
    for x,y in [(-3.88,-5.19),(1.65,2.52)]:
        m.box(x-.48,x+.48,y-.31,y+.31,3.54,5.89,'brick','#846652')
        m.box(x-.55,x+.55,y-.36,y+.36,5.89,6.04,'concrete',base)
