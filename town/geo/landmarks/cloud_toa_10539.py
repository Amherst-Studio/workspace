"""Middlesex House, UMass.
MEASURED: 2024 USGS double falls, hatch, end canopies and stepped side walls.
FOUND: https://commons.wikimedia.org/wiki/File:Middlesex_House.jpg
South brick, east buff block, inset steel sash, stair, ramp and floodlights.
INFERRED: bay pitch beyond east return and sill heights.
MADE UP: west and north openings, rear landing and service details.
"""
import math
import numpy as np
from mesh import Mesh
from letters import sign
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient

NAME = 'cloud_toa_10539'
IDS = ['toa-10539']
RED = '#da9267'
BUFF = '#dfd2c5'
IRON = '#383335'
ZINC = '#d8d4cd'
CAST = '#aaa59b'
WHITE = '#e6e4df'


def build(b, lod, m, pieces):
    angle = -math.atan(.0998)
    c, s = math.cos(angle), math.sin(angle)
    r = np.array(b['ring']) @ [[c, -s], [s, c]]
    hall = Mesh()
    # The four-metre jog is the porch roof. The brick wall continues above it.
    outline = Polygon(r[[0, 1, 2, 3, 8, 9, 10, 11]])
    eave = outline.buffer(.26, join_style=2)
    falls = [(-8, 9.07), (-3.7, 8.91), (.45, 9.015), (4, 8.91), (8, 9.07)]
    for (x, h), (u, k) in zip(falls, falls[1:]):
        panel = orient(eave.intersection(box(x, -30, u, 30)))
        hall.poly([(a, y, h+(a-x)*(k-h)/(u-x)) for a, y in panel.exterior.coords[:-1]],
                  'roof_membrane', '#d2d3d1')
    edge = list(orient(eave).exterior.coords)
    hall.poly([(x,y,8.66) for x,y in edge[-1:0:-1]], 'metal', '#635f58')
    for a, d in zip(edge, edge[1:]):
        v = np.subtract(d,a)
        offset = .078*np.array([-v[1],v[0]])/np.linalg.norm(v)
        hall.poly([(*a,9.065),(*d,9.065),(*(d+offset),9.065),(*(a+offset),9.065)], 'metal', ZINC)
        hall.poly([(*(d+offset),8.89),(*(a+offset),8.89),(*(a+offset),9.065),(*(d+offset),9.065)], 'metal', ZINC)
        for z, top, col in [(8.66,8.76,IRON),(8.76,9.065,ZINC)]:
            hall.poly([(*a,z),(*d,z),(*d,top),(*a,top)], 'metal_panel', col)
    hall.box(-.62,1.68,-21.23,-19.25,8.88,9.22,'metal_panel','#737576')
    hall.box(-.21,1.3,-20.96,-19.52,9.2,9.46,'metal',WHITE)

    def wall(i, j, bays, end=False):
        a, d = r[i], r[j]
        length = np.linalg.norm(d-a)
        w = Mesh()
        def face(l, t, z, h, slot, col, y=0):
            w.poly([(l,y,z),(t,y,z),(t,y,h),(l,y,h)], slot, col)
        def metal(l,t,y,v,z,h,col=IRON):
            w.box(l,t,y,v,z,h,'metal',col,skip='b')
        base = .42 if i in (3,8,10) else .21
        face(0,length,-1.21,base,'concrete',CAST)
        prev = 0
        for n, centre in enumerate(bays):
            door = end and n == 0
            half = .49 if end else .51
            left, right = centre-half, centre+half
            slot = 'brick' if end or (i in (8,2) and n == 0) else 'block'
            color = RED if slot == 'brick' else [BUFF,'#dbcdbf','#e1d4c6'][n%3]
            stop = (centre+bays[n+1])/2 if n+1 < len(bays) else length
            if door:
                stop = length
            bottom = base
            for floor in range(3):
                entry = door and floor == 0
                l,t = (centre-1.04,centre+1.04) if entry else (left,right)
                z = (.64 if i == 3 else .29) if entry else 1.12+floor*2.66
                h = z+(2.29 if entry else 1.78)
                face(prev,stop,bottom,z,slot,color)
                face(prev,l,z,h,slot,color)
                face(t,stop,z,h,slot,color)
                bottom = h
                depth = .29 if entry else .145
                face(l,t,z,h,'glass',['#363d43','#4d5358','#3d454b'][(n+floor)%3],depth)
                corners = [(l,z),(t,z),(t,h),(l,h)]
                for (x,u),(y,v) in zip(corners,corners[1:]+corners[:1]):
                    w.poly([(x,0,u),(y,0,v),(y,depth,v),(x,depth,u)],slot,color)
                if lod:
                    continue
                for x in [l+.028,t-.028]:
                    metal(x-.027,x+.027,depth-.065,depth-.008,z+.01,h-.01)
                for u in [z+.032,h-.032,z+(2.06 if entry else .91)]:
                    metal(l+.061,t-.061,depth-.07,depth-.008,u-.032,u+.032)
                if entry:
                    metal(centre-.05,centre+.05,.18,.275,z+.01,h-.012)
                    for x in (centre-.14,centre+.14):
                        metal(x-.017,x+.017,.10,.19,z+.83,z+1.2,ZINC)
                    metal(l-.01,t+.01,-.06,.28,z-.04,z+.012,ZINC)
                else:
                    w.box(l-.03,t+.03,-.074,.125,z-.09,z+.01,'stone','#c9bfae')
                    if i==8 and ((floor==0 and n in (3,4,5)) or
                                 (floor==1 and n in (2,3,4,5)) or (floor==2 and n==5)):
                        v=z+.03 if floor==0 else z+.84
                        w.box(l+.08,t-.08,-.42,.11,v,v+.36,'paint',WHITE)
                        for q in range(5):
                            face(l+.16,t-.16,v+.06+.05*q,v+.082+.05*q,'metal',ZINC,-.43)
            face(prev,stop,bottom,8.67,slot,color)
            prev = stop
        if not bays:
            face(0,length,base,8.67,'block',BUFF)
        if not lod and i in (8,0,2,10):
            for x in ([4.1,15.2,24.7] if length>20 else [4,14]):
                w.tube((x,-.11,-1.09),(x,-.11,8.7),.079,slot='metal',color=ZINC)
                w.tube((x,-.11,-1.1),(x,-.11,.79),.097,slot='metal',color=IRON)
                for z in [1.7,4.4,7.6]:
                    metal(x-.1,x+.1,-.207,.02,z,z+.047,ZINC)
        hall.add(w, (*a,0), math.atan2(*(d-a)[::-1]))

    wall(3,8,[6.19],True)
    wall(8,9,[1.05,4,7.02,10.04,13.06,16.08,21.6,24.58])
    wall(9,10,[])
    wall(10,11,[1.8,4.84,7.88,10.92,13.96])
    wall(11,0,[6.15],True)
    wall(0,1,[1.3,4.28,7.26,10.24,13.22,16.2,21.7,24.68])
    wall(1,2,[])
    wall(2,3,[1.58,4.57,7.56,10.55,13.54,16.35])

    def porch(north):
        p = Mesh()
        floor = .29 if north else .64
        p.box(-2,2,-1.98,.06,3.18,3.36,'concrete','#79736d')
        p.box(-2.06,2.06,-2.04,.08,3.33,3.4,'metal',ZINC)
        p.box(-1.7,1.7,-1.85,.03,-.82,floor,'concrete',CAST)
        for x in [-1.52,1.52]:
            p.box(x-.145,x+.145,-1.79,-1.5,floor-.04,3.2,'brick',RED)
        if north:
            # The path rises to +.218 m here. Continue the slab to its edge.
            p.box(-1.24,1.24,-2.19,-1.85,-.75,floor,'concrete',CAST,skip='bd')
        else:
            # Divide the descent uniformly down to the +.05 m bottom tread.
            for k in range(4):
                p.box(-1.24,1.24,-2.19-.34*k,-1.85-.34*k,-.75,
                      floor-(floor-.05)*(k+1)/4,'concrete','#b5afa4',skip='bd')
            # Rise from the east path. Cross-section extruded along the wall.
            slope = Mesh()
            slope.extrude([(1.69,-.22),(6.95,-.22),(6.95,.16),(1.69,floor)],
                          .18,1.66,'concrete',CAST)
            p.add(slope,yaw=-math.pi/2)
        if not lod:
            def rail(a,b):
                x,y,z=a
                u,v,w=b
                for h in [.55,.92]:
                    p.tube((x,y,z+h),(u,v,w+h),.025,n=8,slot='metal',color=IRON)
                for t in np.linspace(0,1,1+math.ceil(math.dist(a,b)/1.25)):
                    a1,b1,h=np.array(a)*(1-t)+np.array(b)*t
                    p.tube((a1,b1,h-.24),(a1,b1,h+.92),.028,n=8,slot='metal',color=IRON)
            for x in [-1.14,1.14]:
                if north:
                    rail((x,-1.23,floor),(x,-2.12,floor))
                else:
                    rail((x,-1.84,floor),(x,-3.17,.05))
            if not north:
                for y in [-.25,-1.57]:
                    rail((1.7,y,floor),(6.85,y,.17))
            for x in [-.63,.63]:
                p.box(x-.14,x+.14,-.032,.01,floor+1.96,floor+2.04,'metal',ZINC)
            if not north:
                p.box(1.19,1.36,-.07,.02,1.52,1.78,'metal',IRON)
                p.box(1.22,1.33,-.082,-.068,1.66,1.74,'paint',ZINC)
                for x in [1.38,2.43]:
                    p.box(x-.027,x+.027,-2.17,-2.11,-.32,.96,'metal',IRON)
                p.box(1.29,2.52,-2.2,-2.09,.62,1.03,'paint','#772e30')
                sign(p,'MIDDLESEX HOUSE',1.905,-2.207,.82,.085,0,.012,'paint',WHITE,lod=lod)
            p.box(-.16,.16,-1.12,-.82,3.11,3.19,'lit_glass','#ffe5ae')
        hall.add(p,(-.38,22.28,0) if north else (.36,-21.61,0), math.pi if north else 0)
    if not lod:
        # High south light and the cantilevered fixture near the corner.
        hall.box(3.82,4.25,-21.78,-21.54,7.31,7.78,'paint',WHITE)
        hall.box(3.67,4.34,-22.14,-21.74,7.43,7.7,'metal',IRON)
        hall.box(3.7,4.3,-22.11,-21.78,7.39,7.44,'lit_glass',WHITE)
        hall.tube((6.3,-20.95,7.07),(7.18,-20.95,8.12),.048,slot='metal',color=ZINC)
        hall.box(6.92,7.53,-21.17,-20.72,8.06,8.28,'metal',IRON)
        hall.box(7,7.45,-21.13,-20.77,8,8.08,'paint',WHITE)
        # Mid-building block piers, service grilles and utility riser.
        for x,y in [(6.41,-3.5),(6.41,4.8),(-6.39,-3.95),(-6.39,3.86)]:
            hall.box(x-.11,x+.11,y-.35,y+.35,.08,8.67,'block','#ccb17f')
        for y in [3,8.2,14.6]:
            hall.box(-6.49,-6.32,y-.53,y+.53,-.46,.12,'metal',IRON)
            for z in range(5):
                hall.box(-6.53,-6.48,y-.5,y+.5,-.42+z*.1,-.386+z*.1,'metal',ZINC)
        hall.box(-6.61,-6.35,1.7,2.23,.3,1.03,'metal_panel','#787872')
        hall.tube((-6.46,2,.32),(-6.46,2,-1.21),.052,slot='metal',color=ZINC)
    porch(False)
    porch(True)
    m.add(hall,yaw=angle)
