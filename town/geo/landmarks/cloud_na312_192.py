"""Long house with projecting south gable in Sunderland.
MEASURED  MassGIS 111169_913174, USGS Western B24. Long 9.60 m ridge and steep east return. South projection centred near x = −8 m.
FOUND  https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025/MapServer
INFERRED  Shingled roof with a drive entrance to the south.
MADE UP  Wall colours, window and door layouts, joinery and hardware.
"""
NAME = 'na312_192'
IDS = ['na312-192']

from pathlib import Path
import numpy as np
from kit import module
from mesh import Mesh

joinery = module(str(Path(__file__).with_name('cloud_na312_189.py')))
frame, surfaces = joinery.frame, joinery.surfaces


def build(b, lod, m, pieces):
    p = frame(b, 15)
    body = Mesh()
    cuts = [(0,1,-1.08),(1,0,11.92),(1,0,-7.95),(1,0,-10.2),(1,0,-5.7),
            (0,1,-3.45), (1,0,11.12)]
    def level(x,y):
        if x > 11.92:
            return lambda u,v: 18.1-.826*u
        if x > 11.12:
            return lambda u,v: 8.25+.81*(u-11.92)
        if -10.2 < x < -5.7 and y < -3.45:
            return lambda u,v: 8.87-.91*abs(u+7.95)
        return lambda u,v: 9.61-.737*abs(v+1.08)

    palette = ('roof_asphalt','#605d56','clapboard',['#cdc5ae','#d6cfba','#cbc3ab'],
               '#eee6d5','#6b3932','#844d40')
    bays = {1:[(4.3,0.1,1.05,2.1,'entry'),(5,6.8,.8,1.03,'sash')],
            0:[(14,-0.23,1,2.1,'entry')],4:[(4.1,0.18,1.05,2.1,'entry')]}
    for edge,row,upper in [(0,[1.8,4.4,8,10.4,16.8,20.4,23.6,27,30.7],[7.7,10.5,14,17,20.5,23.5,27,30.6]),
                           (1,[1.6,6.9],[1.6,4.3,6.9]),(2,[2.1],[2.1]),
                           (4,[1.6,6.7,9,12,13.6],[4.1]),
                           (6,[2,4,7.1,10,11.6],[1.7,4.5,7.2]),
                           (7,[1.6,4.8],[])]:
        bays.setdefault(edge,[]).extend((x,1.24,.98,1.48,'sash') for x in row)
        bays[edge].extend((x,3.86,.94,1.17,'sash') for x in upper)
    surfaces(body,p,cuts,level,bays,lod,palette)
    m.add(body, yaw=np.radians(-15))
