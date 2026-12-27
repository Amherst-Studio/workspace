"""Sunderland field barn with weathered east pitch.
MEASURED USGS 2024 crown drifts from x=-.65 to -.09 along 53.48 m.
FOUND https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
Silver west and upper east, rusty brown southeast. INFERRED curing shed.
MADE UP plank colours, ventilating battens, loft doors and hinge layout.
"""
import os,sys,math
import numpy as np
from mesh import Mesh
sys.path.insert(0,os.path.dirname(__file__))
from cloud_na312_018 import elevation

NAME = 'cloud_na312_041'
IDS = ['na312-041']


def build(b,lod,m,pieces):
    angle = math.radians(25)
    c,s = math.cos(angle),math.sin(angle)
    r = np.array(b['ring']) @ [[c,-s],[s,c]]
    f = Mesh()
    trim = '#938673'
    bark = '#665749'
    # Each pitch follows the slightly skewed ridge as a plane.
    def roof(x,y):
        ridge = -.37+.0105*y
        return (x,y,7.34+.002*y-.635*abs(x-ridge))
    south,north = roof(-.651,-26.74),roof(-.089,26.74)
    se,ne,nw,sw = [roof(*q) for q in r]
    def split(a,b,y):
        return roof(a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]),y)
    u,v = split(south,north,5.5),split(se,ne,5.5)
    f.poly([sw,south,north,nw],'roof_seam','#bec4bf')
    f.poly([south,se,v,u],'roof_seam','#976e52')
    f.poly([u,v,ne,north],'roof_seam','#acb1ab')
    border = [se,ne,north,nw,sw,south]
    for a,b in zip(border,border[1:]+border[:1]):
        A,B = [(*p[:2],p[2]-.15) for p in (a,b)]
        f.poly([A,B,b,a],'metal','#74736a')
        f.poly([(*a[:2],3.72),(*b[:2],3.72),B,A],'board_batten',bark)
    for edge in (1,3):
        x = 4.74 if edge==1 else 3.98
        sill = .26 if edge==1 else .025
        elevation(f,r,edge,lod,3.72,'board_batten',bark,trim,[(x,3.94,sill,sill+3.39,'bay')])
        end = Mesh()
        end.box(x-.89,x+.89,-.09,.01,4.39,5.93,'wood','#493c32')
        if not lod:
            for z in (4.45,5.76):
                end.box(x-.89,x+.89,-.13,-.08,z,z+.12,'wood',trim)
            end.box(x-.04,x+.04,-.14,-.06,4.43,5.9,'wood',trim)
            for y in (x-1.87,x+1.87):
                for z in (.62,1.9,3.25):
                    end.box(y-.34,y+.34,-.145,-.05,z,z+.08,'metal','#343532')
        f.add(end,(*r[edge],0),math.pi if edge==1 else 0)
    for i in (0,2):
        doors = [(13.9,4.4,.02,3.55,'bay'),(36.48,1.02,.1,2.2,'entry')] if i==2 else []
        elevation(f,r,i,lod,3.72,'board_batten','#6f6051',trim,doors)
        side = Mesh()
        for j in range(19):
            x = 1.47+j*2.81
            if i==2 and j in (4,5,12,13):
                continue
            shade = ['#514538','#635344','#5c4c41'][j%3]
            side.box(x-.42,x+.42,-.067,.01,.46,3.58,'board_batten',shade)
            if not lod:
                for u in (x-.41,x+.41):
                    side.box(u-.035,u+.035,-.104,-.061,.45,3.62,'wood',trim)
                for z in (.59,3.32):
                    side.box(x-.38,x+.38,-.124,-.064,z,z+.095,'wood','#827060')
        delta = r[i+1]-r[i]
        f.add(side,(*r[i],0),math.atan2(delta[1],delta[0]))
    m.add(f,yaw=angle)
