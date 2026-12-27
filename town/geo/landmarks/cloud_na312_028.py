"""Sunderland long white-roofed barn.
MEASURED Spring 2024 USGS, off-centre 8.35 m ridge and lower north eave.
FOUND https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
Very pale metal-like roof. INFERRED equipment access at the two yard ends.
MADE UP oxblood boarding, ventilation leaves, rail hardware and louvres.
"""
import os,sys,math
import numpy as np
from mesh import Mesh
sys.path.insert(0,os.path.dirname(__file__))
from cloud_na312_018 import fold, elevation

NAME = 'cloud_na312_028'
IDS = ['na312-028']


def build(b,lod,m,pieces):
    angle = math.radians(33)
    c,s = math.cos(angle),math.sin(angle)
    r = np.array(b['ring']) @ [[c,-s],[s,c]]
    f = Mesh()
    trim = '#ac9880'
    fold(f,r,1,[(-5.6,5.12),(-.65,8.35),(5.6,4.17)],'roof_seam','#e4e2d6','board_batten','#84463b',4.08)
    for i,z in [(0,.76),(2,.03)]:
        center = 4.75 if i==0 else 5.89
        elevation(f,r,i,lod,4.08,'board_batten','#894a3e',trim,[(center,4.36,z,z+3.31,'bay')])
        end = Mesh()
        end.box(center-1,center+1,-.083,.01,5.38,6.64,'wood','#412d28')
        if not lod:
            for h in np.arange(5.42,6.64,.16):
                end.box(center-.91,center+.91,-.16,-.08,h,h+.08,'wood','#935446')
            end.box(center-3.8,center+3.8,-.21,-.08,z+3.48,z+3.58,'metal','#423d38')
            for x in (center-2,center-.3,center+.3,center+2):
                end.box(x-.053,x+.053,-.23,-.13,z+3.03,z+3.52,'metal','#4a4943')
        f.add(end,(*r[i],0),angle_to(r,i))
    for i in (1,3):
        openings = [(4.1,1.02,.73,2.83,'entry')] if i==1 else [(23.65,3.9,.19,3.69,'bay')]
        elevation(f,r,i,lod,4.08,'board_batten','#7d4135',trim,openings,True)
        side = Mesh()
        if i == 1:
            side.box(3.37,4.83,-.86,-.01,-.25,.51,"concrete","#827e76")
        for j in range(13):
            x = 1.73+j*3.075
            if (i==1 and j==1) or (i==3 and j in (7,8)):
                continue
            foot = .76-.05*j if i==1 else .15+.05*j
            side.box(x-.66,x+.66,-.051,.01,foot+.46,3.97,'wood','#502f27')
            if not lod:
                for u in (x-.307,x+.307):
                    side.box(u-.29,u+.29,-.11,-.05,foot+.51,3.93,'board_batten','#934f3c' if j%3 else '#874638')
                for h in (foot+.74,3.61):
                    side.box(x-.59,x+.59,-.16,-.1,h,h+.095,'wood','#714336')
        f.add(side,(*r[i],0),angle_to(r,i))
    m.add(f,yaw=angle)


def angle_to(r,i):
    x,y = r[(i+1)%4]-r[i]
    return math.atan2(y,x)
