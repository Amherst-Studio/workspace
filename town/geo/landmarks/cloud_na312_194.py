"""House with a low link to a southwest gable in Sunderland.
MEASURED  MassGIS 111072_913125, USGS Western B24. Main ridges 8.52 and 9.03 m. Link near 4 m and southwest ridge 6.86 m.
FOUND  https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025/MapServer
INFERRED  The two north projections are retained from the mapped ring. MassGIS has a straighter eight-corner outline differing by 62.6 m². Lidar supports two raised areas and the low connector, but their edges differ by metres. The north dormer shape is approximate.
MADE UP  Wall colours, window and door layouts, joinery and hardware.
"""
NAME = 'na312_194'
IDS = ['na312-194']

from pathlib import Path
import numpy as np
from kit import module
from mesh import Mesh

joinery = module(str(Path(__file__).with_name('cloud_na312_189.py')))
frame, surfaces = joinery.frame, joinery.surfaces


def build(b, lod, m, pieces):
    p = frame(b, 15.6)
    body = Mesh()
    cuts = [(1,0,x) for x in (-5.5,1.5,4.4,6.55,8.7,12.9)]
    cuts += [(0,1,y) for y in (-10.77,-6.85,3.4,3.94,6.55,7.7)]
    def level(x,y):
        if y < -6.85:
            return lambda u,v: 6.86-.735*abs(v+10.77)
        if x < -5.5 or x > 12.9 or (1.5<x<4.4 and y>7.7):
            return lambda u,v: 4.14-.21*abs(u+5.5) if u < -3 else 3.89-.11*(v-6)
        if 4.4<x<8.7 and y>6.55:
            return lambda u,v: 7.91-.55*abs(u-6.55)
        if x < 4.4:
            if y > 6.55:
                return lambda u,v: 6.65-.26*(v-6.55)
            return lambda u,v: 8.52-.725*abs(v-3.94)
        return lambda u,v: 9.03-.725*abs(v-3.4)

    palette = ('roof_asphalt','#656363','clapboard',['#b7b5a9','#c2bfb2','#bcb9ab'],
               '#e5e1d5','#3f4f59','#596673')
    bays = {12:[(3.6,0.04,1,2.1,'entry')],9:[(4,-0.17,3.45,2.56,'bay'),(7.5,-0.09,1,2.1,'entry')],
            11:[(10.8,0.23,1,2.1,'entry')]}
    for edge,row in {1:[1.3,3.5],3:[1.3],5:[1.6,4.6,7.6],6:[2.2,5.5,10,13.7],
                     8:[2,6.4],9:[1],10:[2,6,10],11:[1.3,4,6.5,9,13.4,16.8],
                     12:[1.5,5.8],13:[2.8]}.items():
        bays.setdefault(edge,[]).extend((x,1.19,.96,1.3,'sash') for x in row)
    for edge,row in {1:[1.4,3.4],5:[1.6,4.6],11:[1.3,4,6.5,9,11,13.4,15.2]}.items():
        bays[edge].extend((x,3.78,.9,1.19,'sash') for x in row)
    surfaces(body,p,cuts,level,bays,lod,palette)
    m.add(body, yaw=np.radians(-15.6))
