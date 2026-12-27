"""MEASURED unequal main slopes, separate low gable and covered link in 3DEP.
FOUND pale roofing and two solar arrays in MassGIS 2025, URL in research.
INFERRED open breezeway and garage. MADE UP siding, sash, posts and service details.
"""
import math
import os
import shapely as sh
from kit import module
from mesh import Mesh

joinery = module(os.path.join(os.path.dirname(__file__), "cloud_na312_066.py"))
gable, valley, half = joinery.gable, joinery.valley, joinery.half

NAME = "leverett_solar_link"
IDS = ["na312-040"]


def build(b, lod, m, pieces):
    shift = (-.255,-.889)
    p, mat = joinery.frame(b,-5.55,shift)
    v = list(p.exterior.coords)
    north = p.intersection(half(0,1,-2.65))
    south = sh.Polygon([v[0],v[1],(.553,-6.95),v[10],v[11]])
    bridge = sh.Polygon([v[1],(3.997,-1.47),v[9],(.553,-6.95)])
    porch = sh.Polygon([v[9],(3.997,-1.47),*v[2:9]]).difference(north)
    main = gable(north,(.737,.021,9.08),(-.347,-.032,5.76))
    garage = gable(south,(.738,.018,2.38),(-.537,-.03,6.85))
    shed = gable(porch,(0,.239,3.01))
    cover = gable(bridge,(.56,0,2.21),(-.42,0,4.18))
    joinery.roof(m,main+garage+shed+cover,mat,shift,'roof_seam','#afbbc1','clapboard','#a3a99d',2.32)
    def pair(*xs):
        return [(x,1.5,.73,1.34,'pair') for x in xs]
    bays = {0:pair(1.13,3.2), 2:[(1.45,1,0,2.1,'door')],3:pair(2.9,6.3,9.8),
            4:pair(2.1,7.3),5:pair(2.45,5.3,8.15,11),7:pair(1.7),
            8:[(1.36,1.02,0,2.1,'door')]+pair(3.85,6.38),10:pair(2,5.9),11:pair(4.3)}
    for i in (0,2,3,4,5,6,7,8,10,11):
        joinery.elevation(m,b,i,lod,'clapboard','#a3a99d','#e2e1cf','#526760',bays.get(i,[]),2.32)
    def section(a,c,bays):
        joinery.elevation(m,{'ring':[a,c]},0,lod,'clapboard','#a3a99d','#e2e1cf','#526760',bays,2.32)
    # End walls under the roofs, keeping the crossing clear.
    def point(x,y):
        return ((x-shift[0])*mat[0,0]+(y-shift[1])*mat[0,1],
                (x-shift[0])*mat[1,0]+(y-shift[1])*mat[1,1])
    section(point(.56,-1.47),point(3.98,-1.47),[(1.72,1,0,2.1,'door')])
    section(point(3.995,-6.95),point(.553,-6.95),[])
    section(point(3.98,-1.47),b['ring'][2],pair(2.2))
    section(point(.553,-6.95),b['ring'][10],[(2.1,3.05,0,2.1,'double'),(5.9,3.05,0,2.1,'double')])
    detail = Mesh()
    detail.box(.81,4.24,-6.06,-.59,2.25,2.315,'wood','#928678')
    for x in (.96,4.08):
        for y in (-5.91,-.79):
            detail.box(x-.074,x+.074,y-.074,y+.074,-.42,2.245,'wood','#e0dece')
    # In-plane photovoltaic rows. Keep the panels just above the metal.
    for plane,xa,xb,ya,yb,n in [((-.347,-.032,5.76),-2.75,-.52,5,12.66,5),
                                ((.738,.018,2.38),1.05,3.03,-15.8,-7.73,5),
                                ((-.537,-.03,6.85),4.18,8.37,-15.8,-7.73,5)]:
        for j in range(n):
            y0 = ya+(yb-ya)*j/n
            y1 = ya+(yb-ya)*(j+1)/n-.055
            for i in range(2):
                l = xa+(xb-xa)*i/2
                r = l+(xb-xa)/2-.055
                detail.poly([(x-shift[0],y-shift[1],plane[0]*x+plane[1]*y+plane[2]+.071)
                             for x,y in ((l,y0),(r,y0),(r,y1),(l,y1))],'glass','#28394b')
    m.add(detail,yaw=math.radians(-5.55))
