"""Three descending ranges with a low west strip in Sunderland.
MEASURED  MassGIS 111168_913205, USGS Western B24. West strip at 3.9 m, high ridge 9.34 m, middle ridge 7.58 m, east ridge 5.12 m.
FOUND  https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025/MapServer
INFERRED  Pale standing seams and a service bay off the south apron.
MADE UP  Wall colours, window and door layouts, joinery and hardware.
"""
NAME = 'na312_196'
IDS = ['na312-196']

from pathlib import Path
import numpy as np
from kit import module
from mesh import Mesh

joinery = module(str(Path(__file__).with_name('cloud_na312_189.py')))
frame, surfaces = joinery.frame, joinery.surfaces


def build(b, lod, m, pieces):
    p = frame(b, 17)
    body = Mesh()
    cuts = [(1,0,x) for x in (-12.96,-1.05,7.05)] + [(0,1,y) for y in (-6.46,-2.4,-1.24,.77)]
    def level(x,y):
        if x < -12.96 or y < -6.46:
            return lambda u,v: 4.05-.012*u+.035*v
        if x < -1.05:
            return lambda u,v: 9.34-.706*abs(v+2.4)
        if x < 7.05:
            return lambda u,v: 7.58-.51*abs(v+1.24)
        return lambda u,v: 5.12-.634*abs(v-.77)

    palette = ('roof_seam','#afb1ab','clapboard',['#babeb5','#c0c4bb','#b5b9b1'],
               '#e1e1d7','#394754','#465561')
    bays = {0:[(4.5,0.14,1,2.1,'entry')],3:[(6,0.03,1,2.1,'entry')],
            5:[(4.7,-0.05,2.8,2.4,'bay')],6:[(3,0.01,1,2.1,'entry')]}
    for edge,row in {0:[1.4,2.75,6.75,8.1],1:[1.5,4,7.8,10.3],2:[1.4],3:[1.7,3.2,8],
                     5:[1.8,8.5],6:[1.2,4.9],7:[2,5,7.4],9:[1.4,4.5,8,12,14,17,20]}.items():
        bays.setdefault(edge,[]).extend((x,1.07,1,1.22,'sash') for x in row)
    for edge,row in {3:[1.7,4.9,8],9:[1.5,4.4,8.9,12.1,15.2,18.1]}.items():
        bays[edge].extend((x,3.83,.92,1.26,'sash') for x in row)
    surfaces(body,p,cuts,level,bays,lod,palette)
    m.add(body, yaw=np.radians(-17))
