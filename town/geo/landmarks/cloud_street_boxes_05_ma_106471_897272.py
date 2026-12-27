"""Bedford Terrace corner.
MEASURED 2024 three ridge directions, low porch and projecting east bay.
FOUND https://www.openstreetmap.org/way/112436623 and Esri aerial.
INFERRED three residential floors. MADE UP clapboarding, sash pattern and doors.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from cloud_street_boxes_05_ma_106410_897109 import (
    Mesh, roof, slope, flat, wall, np, math, CREAM, INK, sign, width)

NAME = 'cloud_street_boxes_05_ma_106471_897272'
IDS = ['ma-106471_897272']


TRIM = '#eddcbb'
SIDING = '#788d80'
ROOF = '#686561'


def build(b,lod,m,pieces):
    r=np.array(b['ring'])
    eave=8.78
    for j,n in enumerate([4,4,1,3,2,2,0,5,2,1,3,1,2,1,1,1,0,2,0,3]):
        low=j in (9,10,11)
        h=4.89 if low else eave
        rows=[(.63,3.36)] if low else [(.65,2.85),(3.94,6.04),(6.88,8.53)]
        wall(m,lod,r[j],r[(j+1)%20],h,n,rows,'clapboard',SIDING if j%3 else '#73857c',
             TRIM,'#e8d9b9',{10:1,3:1,19:0}.get(j,-1),entry='#863c2d',span=.44,panes=2)
    wall(m,lod,r[9],r[12],eave,3,[(5.77,8.22)],'clapboard',SIDING,TRIM,INK)
    roof(m,r[9:13],[flat(5.11)],4.89,TRIM,'#686666','roof_membrane',.32)
    # Junction along the west edge at the root of the ell.
    joint=r[7]+.23*(r[8]-r[7])
    front=[r[8],r[9],r[12],r[13],r[14],r[15],r[2],r[3],joint]
    roof(m,front,[np.array([.489,-.705,10.59]),np.array([-.509,.732,21.14]),np.array([-.69,-.46,21.78])],
         eave,TRIM,ROOF,over=.35)
    roof(m,[r[7]+.65*(r[8]-r[7]),r[3]+[3.85,-5.72],*r[3:8]],[np.array([.707,.484,19.19]),np.array([-.729,-.496,7.68]),slope(r[4],r[5],9.46,.97),flat(13.47)],
         eave+.02,TRIM,ROOF,over=.34)
    roof(m,[r[15],r[16],r[19],r[0],r[1],r[2],[1.64,-4.85],[5.65,-4.87]],[np.array([-.895,-.098,22.64]),np.array([.898,.122,8.64]),
         slope(r[0],r[1],9.27,.93),flat(15.63)],eave+.05,TRIM,ROOF,over=.37)
    roof(m,r[16:20],[slope(r[16],r[17],10.42,.97),slope(r[18],r[19],10.42,.97)],eave+.03,TRIM,ROOF,over=.34)
    # West-facing attic gable interrupting the north hip.
    roof(m,[[.17,7.2],[5.4,7.77],[5.08,11.09],[-.21,10.56]],
         [np.array([-.09,.84,6.31]),np.array([.09,-.84,20.95])],10.3,TRIM,ROOF,over=.22)
    # Gabled dormers on the two street elevations.
    for angle,x,y,w,z in [(34,-8.42,-10.49,1.5,14.51),(34,-3,-12.20,2.15,14.92),
                          (34,2.15,-11.44,1.63,14.58),(96,1.04,-13.16,1.64,14.48),
                          (186,-9.22,-12.08,1.43,13.59),(96,9.55,-12.72,1.45,13.72)]:
        f=Mesh()
        floor=10.65
        f.box(-w,w,0,4.1,8.72+.004*x,z-w,'wall_shingle',SIDING,skip='f')
        wall(f,lod,(-w,0),(w,0),z-w,1,[(floor+.13,z-w-.14)],'wall_shingle',SIDING,TRIM,TRIM,span=.42)
        # The dormer wall begins at its cheek, above the main eave.
        f.f=[face for face in f.f if max(f.v[k][2] for k in face[0])>.1]
        f.v=[(u,v,max(h,8.72+.004*x)) for u,v,h in f.v]
        roof(f,[(-w,0),(w,0),(w,4.1),(-w,4.1)],[np.array([s*.87,0,z]) for s in (-1,1)],z-w,TRIM,ROOF,over=.16)
        a=math.radians(angle)
        m.add(f,(x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a),0),a)
    # Shallow rear roof between the two ells and its cross gable.
    valley=Mesh()
    roof(valley,[(-6,-5.75),(4.6,-5.75),(4.6,-1.78),(-6,-1.78)],
         [np.array([0,-.36,12.99])],11.9,TRIM,ROOF)
    for x,front,w,peak in [(-3.16,-1.71,1.74,14.9),(3.85,-.7,1.41,14.16)]:
        roof(valley,[(x-w,-5.4),(x+w,-5.4),(x+w,front),(x-w,front)],
             [np.array([s,0,peak-s*x]) for s in (-.86,.86)],10.62,TRIM,ROOF)
    m.add(valley,yaw=math.radians(34))
    # The flat crown of the lower ell widens at the valley.
    apron=Mesh()
    roof(apron,[(-9.35,-1.94),(-3.44,-1.94),(-3.44,.54),(-9.35,.54)],
         [np.array([0,.023,13.44])],10.98,TRIM,ROOF)
    m.add(apron,yaw=math.radians(34))
    # Shingled gables and narrow bargeboards on the exposed roof edges.
    faces=m.f
    m.f=[]
    for indices,slot,col,smooth in faces:
        pts=np.array([m.v[k] for k in indices])
        if slot=='paint' and col==TRIM and len(pts)==4 and np.ptp(pts[:,2])>.32 and pts[:,2].min()>8.7 and pts[0,2]==pts[1,2] and min(pts[2:,2])-pts[0,2]>.13:
            a,c,d,e=pts
            lip=np.array([0,0,.12])
            m.poly([a,c,d-lip,e-lip],'wall_shingle',SIDING)
            m.poly([e-lip,d-lip,d,e],'paint',TRIM)
        else:
            m.f.append((indices,slot,col,smooth))
    m.box(4.14,4.98,2.26,2.84,12.9,16.74,'brick','#925945',skip='d')
    m.box(4.08,5.04,2.2,2.9,16.74,16.91,'stone','#aa9986',skip='d')
