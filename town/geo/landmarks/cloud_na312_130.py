"""MEASURED Intersecting 0.664 and -0.672 slopes on the short west barn.
FOUND Almost white roof and yard at east in MassGIS imagery.
INFERRED Machinery access from yard. MADE UP Pale boards, vent spacing,
end loft vents, glazing and hardware. See out/research/na312-130.md.
"""
import math
import os
import sys
import numpy as np
from mesh import Mesh
sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import bx, q, W, wall, louvre, lamp

NAME = 'white_yard_barn'
IDS = ['na312-130']


def build(b, lod, m, pieces):
    a = math.radians(-6.5)
    c, s = math.cos(a), math.sin(a)
    ring = np.array(b['ring']) @ [[c,-s],[s,c]]
    barn = Mesh()
    zinc, casing, grey = '#ced1ce', '#e3ddd0', '#92918a'
    dark, leaf = '#434945', '#737b70'

    def height(p):
        x,y = p
        return min(8.144+.007*x+.664*y,8.191-.002*x-.672*y)

    def peak(p,q):
        def difference(t):
            return .009*t[0]+1.336*t[1]-.047
        return p+(q-p)*difference(p)/(difference(p)-difference(q))

    west, east = peak(*ring[1:3]), peak(ring[3],ring[0])
    for i,r,t in [(0,west,east),(2,east,west)]:
        p,q1 = ring[i:i+2]
        barn.poly([(*u,height(u)) for u in (p,q1,r,t)],'roof_seam',zinc)
        if not lod:
            for j in range(1,42):
                start = p+(q1-p)*j/42
                end = t+(r-t)*j/42
                barn.tube((*start,height(start)),(*end,height(end)),.024,n=5,
                          slot='metal',color='#a0a6a3')
    barn.tube((west[0]-.1,west[1],height(west)),(east[0]+.1,east[1],height(east)),
              .088,n=8,slot='metal',color='#acb2b3')

    for i,p in enumerate(ring):
        end = ring[(i+1)%4]
        d = end-p
        length = np.linalg.norm(d)
        f = Mesh()
        line = [end,p]
        if i%2:
            line.insert(1, peak(p,end))
        openings = []
        if i == 3:
            openings.append(W(1.27,1.09,.22,2.32,door=True,leaf=dark,depth=.19))
        if i == 0:
            openings.append(W(2.22,1.08,.19,2.29,door=True,leaf=leaf,depth=.16))
        wall(f,length,-1.2,4.25,grey,openings,lod,'board_batten')
        f.poly([(0,0,4.25),(length,0,4.25)] +
               [(math.dist(u,p),0,height(u)) for u in line],'board_batten',grey)
        if not lod:
            bx(f,.01,length-.01,0,.035,-1.18,.165,'#7f7d74','concrete')
            for u,v in zip(line,line[1:]):
                f.tube((math.dist(p,u),-.05,height(u)-.082),
                       (math.dist(p,v),-.05,height(v)-.082),.105,
                       n=4,slot='wood',color=casing)
            for x in (.12,length-.12):
                bx(f,x-.08,x+.08,0,.074,.17,4.5,casing,'wood')
            for op in openings:
                x = op['x0']+.54
                bx(f,x-.71,x+.71,0,.58,-.03,op['z0']-.01,'#999587','stone')
                bx(f,x-.7,x+.7,0,.135,2.33,2.47,casing,'wood')
                lamp(f,x+.77,2.11)
        if i%2:
            # Yard end is wider. Field end has a narrow equipment opening.
            x = length/2
            r = 2.52 if i==3 else 1.82
            z = .2 if i==3 else .045
            bx(f,x-r,x+r,0,.08,z,z+3.94,dark,'metal')
            for k in (-1,1):
                u = x+k*r/2
                bx(f,u-r/2+.025,u+r/2-.025,.08,.115,z+.04,z+3.88,leaf,'wood')
                if not lod:
                    for h in (.11,2.45,3.68):
                        bx(f,u-r/2+.04,u+r/2-.04,.12,.155,z+h,z+h+.114,casing,'wood')
                    for j in (-1,0,1):
                        v = u+j*r*.28
                        bx(f,v-r*.127,v+r*.127,.12,.14,z+2.71,z+3.36,casing,'wood')
                        q(f,v-r*.127+.05,v+r*.127-.05,z+2.77,z+3.3,.152,'#34454d','glass')
                    bx(f,x+k*.17-.028,x+k*.17+.028,.118,.22,z+.91,z+1.27,dark,'metal')
            bx(f,x-r-1.5,x+r+1.5,0,.21,z+3.99,z+4.11,dark,'metal')
            if not lod:
                louvre(f,x,1.41,5.59,6.73)
                for v in (x-r-.11,x+r+.11):
                    bx(f,v-.073,v+.073,0,.163,z,z+3.96,casing,'wood')
        else:
            for j in range(12):
                if i==0 and j==0:
                    continue
                x = length*(j+.5)/12
                q(f,x-1.24,x+1.24,3.08,4.06,.046,dark,'wood')
                if not lod:
                    for h in range(5):
                        bx(f,x-1.22,x+1.22,.05,.105,3.11+.19*h,3.21+.19*h,grey,'wood')
                    for v in (x-1.29,x+1.29):
                        bx(f,v-.046,v+.046,.01,.083,.21,4.5,casing,'wood')
                    bx(f,x-1.41,x+1.41,.01,.147,4.1,4.22,casing,'wood')
        barn.add(f,(*p,0),math.atan2(d[1],d[0]))
    m.add(barn,yaw=a)
