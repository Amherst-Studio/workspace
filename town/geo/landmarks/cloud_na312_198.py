"""Pale double range and low connecting roof in Sunderland.
MEASURED  MassGIS 111205_913225, USGS Western B24. West cross ridge 9.7 m, middle ridge 9.8 m, link 5.14 m and eastern ridge 9.73 m.
FOUND  https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025/MapServer
INFERRED  Pale metal covering and a narrow circulation link. Whether the link is open below is unverified.
MADE UP  Wall colours, window and door layouts, joinery and hardware.
"""
NAME = 'na312_198'
IDS = ['na312-198']

from pathlib import Path
import numpy as np
from kit import module
from mesh import Mesh

joinery = module(str(Path(__file__).with_name('cloud_na312_189.py')))
frame, surfaces = joinery.frame, joinery.surfaces


def build(b, lod, m, pieces):
    p = frame(b, 18.8)
    body = Mesh()
    cuts = [(1,0,x) for x in (-20.95,-15.4,-12.87,-.75,3.35,20.7)]
    cuts += [(0,1,y) for y in (-1.27,2.99)]
    def level(x,y):
        if x < -20.95:
            return lambda u,v: 4.17+.27*(u+21)
        if x < -12.87:
            return lambda u,v: 9.73-.608*abs(u+15.4)
        if x < -.75:
            return lambda u,v: 9.78-.56*abs(v+1.27)
        if x < 3.35 and y < 2.99:
            return lambda u,v: 5.14-.5*abs(v+1.27)
        if x < 20.7:
            return lambda u,v: 9.73-.745*abs(v-2.99)
        return lambda u,v: 14.85-.489*u

    palette = ('roof_seam','#dfded3','clapboard',['#d5c9ac','#cdbf9e','#d1c3a5'],
               '#eee5d3','#574a3a','#72604c')
    bays = {0:[(5.9,0.0,1.07,2.1,'entry')],3:[(5.1,0.13,1.05,2.1,'entry')],
            5:[(3.3,-0.03,1,2.1,'entry')],7:[(4.3,-0.32,3.45,3.42,'bay'),(9,-0.35,3.45,3.42,'bay')],
            8:[(2,-0.12,1,2.1,'entry')],11:[(5,0.08,1,2.1,'entry')]}
    for edge,row in {0:[1.6,3.4,8.3,10.6],1:[2.6,4.8,7],2:[2.2],3:[1.5,3,7.2,8.7],
                     5:[1.4,5.6],7:[1.3,13,15,17],8:[4.8,7.2,9.6],
                     9:[4.6,8.2,12,15.6,19,20.8],10:[2.5],11:[2.1,7.7,10.6,13.5,17,20]}.items():
        bays.setdefault(edge,[]).extend((x,1.18,1.04,1.31,'sash') for x in row)
    for edge,row in {1:[2.6,4.8,7],2:[2.2],3:[1.5,3,5.1,7.2,8.7],
                     7:[2,4.3,9,13,16],9:[4.6,8.2,12,15.6,18.2],11:[2.1,5,7.7,10.6,13.5,17,20]}.items():
        bays[edge].extend((x,3.95,.94,1.09,'sash') for x in row)
    surfaces(body,p,cuts,level,bays,lod,palette)
    m.add(body, yaw=np.radians(-18.8))
