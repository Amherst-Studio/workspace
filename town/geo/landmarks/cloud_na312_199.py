"""Farmhouse with an angled low west range in Sunderland.
MEASURED  MassGIS 111090_913179, USGS Western B24. The western ridge runs obliquely to the main 7.1 m ridge. The south projection has a ridge near 4.65 m.
FOUND  https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025/MapServer
INFERRED  Mixed grey roofing and gable entrance toward the road.
MADE UP  Wall colours, window and door layouts, joinery and hardware.
"""
NAME = 'na312_199'
IDS = ['na312-199']

from pathlib import Path
import numpy as np
from kit import module
from mesh import Mesh

joinery = module(str(Path(__file__).with_name('cloud_na312_189.py')))
frame, surfaces = joinery.frame, joinery.surfaces


def build(b, lod, m, pieces):
    p = frame(b, 17.6)
    body = Mesh()
    cuts = [(1,0,x) for x in (-5.21,-2.65,.29,4.72,7.94,10.35)]
    cuts += [(-.082,1,3.12),(0,1,2.27),(0,1,-1.45),(0,1,.43)]
    def level(x,y):
        if x < -5.21:
            return lambda u,v: 5.07-.605*abs(v-.082*u-3.12)
        if y < -1.45 and 4.72 < x < 10.35:
            return lambda u,v: 4.64-.408*abs(u-7.94)-.024*v
        if x < .29 and y < 2.27:
            return lambda u,v: 7.04-.39*abs(u+2.65)
        if y < .43 and x < 4.72:
            return lambda u,v: 4.19+.28*v
        return lambda u,v: 6.98+.014*u-.575*abs(v-2.27)

    palette = ('roof_asphalt','#767979','clapboard',['#c5c1b6','#cfc9b7','#c9c4b6'],
               '#dfd9c8','#483733','#69524b')
    bays = {12:[(4.1,-0.17,1.05,2.1,'entry'),(4.1,4.33,.85,1.25,'sash')],
            2:[(3.4,0.08,3.16,2.45,'bay')],9:[(2.72,0.02,1.04,2.1,'entry')],
            0:[(13.1,-0.09,1,2.1,'entry')]}
    for edge,row in {0:[1.6,3.1,6,9.2,10.7,15.5],1:[2.8,7,10],3:[2.1,6.9],
                     5:[3.6,6],7:[1.8],8:[2],9:[1.05,4.33],10:[1.4,4.3],
                     11:[1.65],12:[1.7,6.8]}.items():
        bays.setdefault(edge,[]).extend((x,1.09,.96,1.27,'sash') for x in row)
    surfaces(body,p,cuts,level,bays,lod,palette)
    m.add(body, yaw=np.radians(-17.6))
