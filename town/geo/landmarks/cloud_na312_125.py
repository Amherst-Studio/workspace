"""Stepped cross gables and two curved returns. Measured ridges and roof breaks.
Exterior openings and materials inferred from plan and drive approaches.
"""
NAME = 'whately_cross_gables'
IDS = ['na312-125']
from mesh import Mesh
import numpy as np
import shapely as s
from math import atan2


def facade(m, a, b, openings, lod, siding):
    wall = Mesh()
    length = np.linalg.norm(b-a)
    trim = '#e1dbca'
    def panel(u,v,z,h):
        if v-u>.01:
            wall.poly([(u,0,z),(v,0,z),(v,0,h),(u,0,h)],'clapboard',siding)
    wall.poly([(0,0,-1.2),(length,0,-1.2),(length,0,.08),(0,0,.08)],'concrete','#87837a')
    cursor = 0
    for x,width,kind in openings:
        left,right = x-width/2,x+width/2
        assert cursor <= left < right <= length
        door = kind != 'window'
        low = .15 if door else .84
        high = 2.26 if door else 2.13
        panel(cursor,left,.08,2.35)
        panel(left,right,.08,low)
        panel(left,right,high,2.35)
        cursor = right
        if kind == 'window':
            slot,color = 'glass','#364c55'
        else:
            slot,color = 'wood','#414d48' if kind=='entry' else '#b3afa0'
        if lod:
            wall.poly([(left,0,low),(right,0,low),(right,0,high),(left,0,high)],slot,color)
            continue
        wall.box(left,right,.115,.15,low,high,slot,color)
        for j in [left,right]:
            wall.box(j-.05,j+.05,-.055,.125,low-.04,high+.04,'wood',trim)
        wall.box(left-.07,right+.07,-.075,.13,high,high+.09,'wood',trim)
        wall.box(left-.09,right+.09,-.16,.14,low-.08,low,'stone',trim)
        if lod:
            continue
        if kind=='entry':
            wall.box(left+.14,right-.14,.065,.12,1.23,2.05,'glass','#415862')
            wall.box(right-.18,right-.13,-.04,.12,.96,1.15,'metal','#b19767')
            wall.box(left-.26,right+.26,-.89,-.01,-.24,.085,'concrete','#a7a296')
            wall.box(left-.4,left-.23,-.16,.01,1.61,1.92,'glass','#e9d8b5')
            wall.box(left-.42,left-.21,-.19,.02,1.92,1.99,'metal','#504c44')
        elif door:
            for j in range(1,5):
                z = .15+j*.415
                wall.box(left+.07,right-.07,.065,.12,z,z+.035,'metal','#635e53')
        else:
            wall.box(x-.024,x+.024,.04,.12,low,high,'wood',trim)
            wall.box(left,right,.025,.11,1.43,1.49,'wood',trim)
    panel(cursor,length,.08,2.35)
    m.add(wall,at=(*a,0),yaw=atan2(*(b-a)[::-1]))


def build(b, lod, m, pieces):
    shell = Mesh()
    yaw = -.185
    ring = b['ring']@np.array([[np.cos(yaw),-np.sin(yaw)],[np.sin(yaw),np.cos(yaw)]])
    windows = {
        0: [(1.7,1.1,'window'),(5.8,1.1,'window')],
        1: [(2.3,1.2,'window'),(6.6,1,'entry')],
        2: [(2.8,1.6,'window')],
        4: [(2,1.3,'window'),(5.9,1.9,'window'),(10,1.2,'window'),(13,1.2,'window')],
        5: [(2,1.15,'window'),(5.6,1.55,'window'),(9,1.15,'window')],
        6: [(1.85,1.32,'window'),(5.1,1.32,'window'),(9.8,2.42,'window')],
        8: [(1.75,1.45,'window'),(4.8,1.12,'entry')],
        41: [(2.03,1.7,'window')],
        60: [(1.84,1.25,'window')],
        62: [(2.46,3.21,'garage'),(6.34,3.21,'garage')]}
    for i,(a,c) in enumerate(zip(ring,np.roll(ring,-1,axis=0))):
        if 10<=i<=39 or 43<=i<=58:
            # Keep the surveyed arc chords, with continuous curved sills.
            def band(z,h,mat,color):
                shell.poly([(*a,z),(*c,z),(*c,h),(*a,h)],mat,color)
            band(-1.2,.8,'clapboard','#bcb6a6')
            band(.8,2.09,'glass','#395362')
            band(2.09,2.35,'wood','#dfd9c9')
            if not lod and i%3==1:
                shell.tube((*a,.76),(*a,2.14),.043,n=6,slot='wood',color='#e2decc')
        else:
            facade(shell,a,c,windows.get(i,[]),lod,'#bcb6a6')

    # Clip each wing at the measured ridge and valley lines. Heights are in
    # the local frame with the west wing running along x.
    outline = s.Polygon(ring)
    def patch(mask, height, seams=()):
        parts = [outline.intersection(mask)]
        for u,v,w in seams:
            n = np.array([u,v])/np.hypot(u,v)
            p = n*(-w/np.hypot(u,v))
            span = np.array([-n[1],n[0]])*60
            cut = s.Polygon([p-span,p+span,p+span+60*n,p-span+60*n])
            parts = [r for geom in parts for r in (geom & cut,geom-cut) if r.area>.0001]
        for geom in parts:
            for poly in s.get_parts(s.orient_polygons(geom)):
                if poly.area<.0001:
                    continue
                pts = [(x,y,height(x,y)) for x,y in poly.exterior.coords]
                shell.poly(pts[:-1],'roof_asphalt','#686b67')
                for a,c in zip(pts,pts[1:]):
                    x,y = (np.array(a[:2])+c[:2])/2
                    if s.Point(x,y).distance(outline.boundary)<.001:
                        shell.poly([(*a[:2],2.35),(*c[:2],2.35),c,a],'clapboard','#bcb6a6')

    # Main gable and the two valleys at its intersection with the higher spine.
    west = lambda x,y: 5.41-.408*abs(y+2.96)
    spine = lambda x,y: 5.41-.474*abs(x-4)
    core = s.box(-20,-8.52,4,2.72)
    patch(core,lambda x,y:max(west(x,y),spine(x,y)),
          [(0,1,2.96),(.474,.408,-.474*4+.408*2.96),(.474,-.408,-.474*4-.408*2.96)])
    east = s.box(4,-8.52,12,2.72)
    patch(east,lambda x,y:max(3.04,spine(x,y),4.27-.49*abs(y+1)),
          [(0,1,1),(1,0,-9),(0,1,3.51),(.474,.49,-2.546),(.474,-.49,-3.526),(0,1,-1.5102)])
    # Short connector steps down before the steep garage gable.
    link = lambda x,y: 4.83-.44*abs(x-4.75)
    patch(s.box(-20,2.72,12,6.44),lambda x,y:max(3.04,link(x,y)),[(1,0,-4.75),(1,0,-.682),(1,0,-8.818)])
    garage = lambda x,y: 5.92-.61*abs(y-10.53)
    patch(s.box(0,6.44,16,18),garage,[(0,1,-10.53)])
    # Southern entrance roof and steep radial cap on the round bay.
    porch = lambda x,y: 4.05-.24*abs(x-1.95)
    patch(s.box(-5,-16,5.48,-8.52),porch,[(1,0,-1.95)])
    bay = outline & s.box(5.48,-16,14,-8.52)
    for a,c in zip(list(s.orient_polygons(bay).exterior.coords),list(s.orient_polygons(bay).exterior.coords)[1:]):
        shell.poly([(*a,3.18),(*c,3.18),(7.93,-10.04,4.88)],'roof_asphalt','#60635f')
        if s.Point(np.mean([a,c],axis=0)).distance(outline.boundary)<.001:
            shell.poly([(*a,2.35),(*c,2.35),(*c,3.18),(*a,3.18)],'wood','#bcb6a6')

    def junction(y, xs, south, north):
        # Split where one ridge overtakes another. The exposed return
        # faces north when the southern roof is the higher of the pair.
        line = outline.intersection(s.LineString([(-20,y),(20,y)]))
        for segment in s.get_parts(line):
            left,_,right,_ = segment.bounds
            stops = [left]+[x for x in xs if left<x<right]+[right]
            for x,t in zip(stops,stops[1:]):
                def delta(u):
                    return south(u,y)-north(u,y)
                d,e = delta(x),delta(t)
                cuts = [x,t]
                if d*e<0:
                    cuts.insert(1,x+(t-x)*d/(d-e))
                for u,v in zip(cuts,cuts[1:]):
                    if v-u<.001:
                        continue
                    pts = [(u,y,north(u,y)),(u,y,south(u,y)),
                           (v,y,south(v,y)),(v,y,north(v,y))]
                    if abs(delta(u))<.001:
                        pts.pop(0)
                    if abs(delta(v))<.001:
                        pts.pop()
                    if len(pts)>=3:
                        shell.poly(pts,'wood','#aca897')
    def core_height(x,y):
        return max(spine(x,y),west(x,y)) if x<4 else max(3.04,spine(x,y))
    def connector(x,y):
        return max(3.04,link(x,y))
    junction(2.72,[.682,4,4.75,8.818],core_height,connector)
    junction(6.44,[4.75,8.818],connector,garage)
    junction(-8.52,[1.95,4,5.48,9],
             lambda x,y:porch(x,y) if x<5.48 else 3.18,core_height)
    # Short return between the bay cap and porch.
    shell.poly([(5.48,-10.79,3.18),(5.48,-8.52,3.18),
                (5.48,-8.52,3.203),(5.48,-10.79,3.203)],'wood','#aca897')
    shell.box(-10.6,-9.9,-3.45,-2.61,4.91,5.88,'brick','#845e4d')
    shell.box(-10.67,-9.83,-3.52,-2.54,5.86,6,'stone','#ada597')
    m.add(shell,yaw=yaw)
