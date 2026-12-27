"""Brown hip with recessed east entrance. Plan and slopes measured, fenestration inferred."""
NAME = 'whately_hip'
IDS = ['na312-154']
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
    yaw = 1.4492
    ring = b['ring']@np.array([[np.cos(yaw),-np.sin(yaw)],[np.sin(yaw),np.cos(yaw)]])
    # Intersect each of four measured slopes with the other three.
    planes = [(0,.405,4.98),(0,-.405,5.47),(.39,0,9.09),(-.40,0,8.85)]
    windows = {
        0: [(3,1,'entry'),(7,1.32,'window'),(10,1.3,'window')],
        1: [(2,1.5,'window'),(5,1.5,'window'),(8.6,.84,'window')],
        3: [(2.7,1.7,'window'),(7,1,'window'),(12,1.6,'window'),(16.6,1.6,'window')],
        4: [(3,1.22,'window'),(8.2,1.22,'window')],
        5: [(2.25,1.9,'window'),(5.3,1.2,'window')],
        7: [(2,1.45,'window'),(5.9,1.08,'entry'),(9.6,1.65,'window')],
        9: [(2.1,1.1,'window'),(5.25,2.3,'window'),(8.4,1.1,'window')]}
    for i,(a,c) in enumerate(zip(ring,np.roll(ring,-1,axis=0))):
        facade(shell,a,c,windows.get(i,[]),lod,'#c1b297')
        if not lod and i in (0,2,4,5,9):
            x,y = a+.18*(c-a)/np.linalg.norm(c-a)
            shell.tube((x,y,.12),(x,y,2.47),.067,slot='metal',color='#ddd6bf')
    for plane in planes:
        patch = s.Polygon(ring)
        for other in planes:
            if plane==other:
                continue
            dx,dy,z = np.subtract(plane,other)
            normal = np.array([dx,dy])/np.hypot(dx,dy)
            base = -normal*z/np.hypot(dx,dy)
            span = np.array([-normal[1],normal[0]])*60
            patch &= s.Polygon([base-span,base+span,base+span-80*normal,base-span-80*normal])
        u,v,w = plane
        for part in s.get_parts(s.orient_polygons(patch)):
            pts = list(part.exterior.coords)
            top = [(x,y,u*x+v*y+w) for x,y in pts]
            shell.poly(top[:-1],'roof_asphalt','#74564c')
            for p,q in zip(top,top[1:]):
                if s.Point((p[0]+q[0])/2,(p[1]+q[1])/2).distance(s.Polygon(ring).boundary)<.001:
                    shell.poly([(*p[:2],2.35),(*q[:2],2.35),q,p],'wood','#d7cdb7')
    shell.box(.45,1.28,1.05,1.81,4.04,5.73,'brick','#835849')
    shell.box(.38,1.35,.98,1.88,5.72,5.84,'stone','#b9b2a7')
    m.add(shell,yaw=yaw)
