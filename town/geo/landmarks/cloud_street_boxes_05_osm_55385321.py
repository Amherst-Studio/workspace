"""Edwards Church UCC.
MEASURED 2024 steep nave, west transept, east flat wings, south spire.
FOUND https://www.openstreetmap.org/way/55385321 and Esri World Imagery.
INFERRED south gable is public front. MADE UP masonry, stained lights and entries.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from cloud_street_boxes_05_ma_106410_897109 import (
    Mesh, roof, slope, flat, wall, np, math, CREAM, INK, sign, width)

NAME = 'cloud_street_boxes_05_osm_55385321'
IDS = ['osm-55385321']

import shapely as sh

BRICK = '#985946'
COPPER = '#52746f'


def build(b,lod,m,pieces):
    r = np.array(b['ring'])
    for j,(a,c) in enumerate(zip(r,np.roll(r,-1,axis=0))):
        count = {0:3,2:7,3:3,5:5,7:1,8:3,9:4,11:5,12:2,13:2,14:4,18:2,20:1}.get(j,0)
        door = {0:1,3:1,8:1,14:1}.get(j,-1)
        wall(m,lod,a,c,3.8,count,[(.58,3.12)],'brick',BRICK,CREAM,'#513732',door,
             canopy=COPPER if j==8 else None,span=.41 if j in (2,3) else .62,panes=3)
    roof(m,r,[np.array([-.005,-.002,4.041])],3.8,'#bebbad','#d0cec7','roof_membrane')
    # Rotation into the nave frame puts the ridge at u = -7.35.
    a=math.radians(4)
    frame=np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]])
    outline=sh.Polygon(r@frame)
    church=Mesh()
    def gable(bounds,planes):
        part=outline.buffer(-.025,join_style='mitre').intersection(sh.box(*bounds))
        roof(church,list(part.exterior.coords)[:-1],planes,3.89,BRICK,'#77746e','roof_slate')
    gable((-14.27,-18,-.37,13.98),[np.array([1.707,0,28.52]),np.array([-1.709,0,3.44])])
    gable((-18,2.4,-7.15,13.5),[np.array([0,-1.51,24.43]),np.array([0,1.505,.64])])
    # Inset lancets in the broad end of the nave. Subdivide its two gable faces.
    end=[]
    for face in church.f:
        pts=np.array([church.v[k] for k in face[0]])
        if face[1]=='paint' and max(pts[:,1]) < -17:
            end.append(face)
    for face in end:
        church.f.remove(face)
        p,q,t,u=[np.array(church.v[k]) for k in face[0]]
        for k in range(12):
            def at(s,z):
                point=p+(q-p)*s
                point[2]=z
                return point
            left,right=k/12,(k+1)/12
            z0,z1=[u[2]+(t[2]-u[2])*s for s in (left,right)]
            height=min(z0,z1)-1.1
            if height<6:
                church.poly([at(left,3.89),at(right,3.89),at(right,z1),at(left,z0)],'brick',BRICK)
                continue
            church.poly([at(left,3.89),at(right,3.89),at(right,4.9),at(left,4.9)],'brick',BRICK)
            church.poly([at(left,height),at(right,height),at(right,z1),at(left,z0)],'brick',BRICK)
            glass=[at(left,4.9),at(right,4.9),at(right,height),at(left,height)]
            deep=np.array(glass)+[0,.16,0]
            church.poly(deep,'glass',['#435770','#937754','#536967'][k%3])
            for j in range(4):
                church.poly([glass[j-1],glass[j],deep[j],deep[j-1]],'stone',CREAM)
            if not lod:
                church.tube(glass[0]+[0,.06,0],glass[-1]+[0,.06,0],.054,n=6,slot='metal',color=INK)
    m.add(church,yaw=a)
    # Taper of the spire follows the narrowing returns above the ridge.
    x,y=-6.3,-13.2
    for low,high,r0,r1,col in [(13.4,18.9,1.29,.94,CREAM),(18.9,20.1,.94,.76,COPPER),
                                (20.1,25,.76,.38,CREAM),(25,31.84,.38,0,COPPER)]:
        m.tube((x,y,low),(x,y,high),r0,r1,8,'metal',col,caps=False)
    for x,y in [(2,10),(7,14)]:
        m.box(x-1,x+1,y-.7,y+.7,3.83,5.2,'metal_panel','#9d9c93',skip='d')
        if not lod:
            for j in range(6):
                m.box(x-.8,x+.8,y-.75,y-.69,4.22+j*.14,4.28+j*.14,'metal',INK)
