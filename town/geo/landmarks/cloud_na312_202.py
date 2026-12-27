"""Hipped west block with a long lower rear range in Sunderland.
MEASURED  MassGIS 111217_913315, USGS Western B24. Peaked west intersection near 9.35 m, steep cross slopes, 8.26 m centre ridge, 5.81 m east ridge.
FOUND  https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025/MapServer
INFERRED  Shingles and a low street-side entry strip. The short hips and valleys are simplified.
MADE UP  Wall colours, window and door layouts, joinery and hardware.
"""
NAME = 'na312_202'
IDS = ['na312-202']

from pathlib import Path
import numpy as np
from kit import module
from mesh import Mesh

joinery = module(str(Path(__file__).with_name('cloud_na312_189.py')))
frame, surfaces = joinery.frame, joinery.surfaces


def build(b, lod, m, pieces):
    p = frame(b, 16)
    body = Mesh()
    # A short hipped cap falls back to the two side pitches.
    cuts = [(1,0,x) for x in (-14.45,-10.65,-7,-5.7,3.56)]
    cuts += [(0,1,y) for y in (-7.1,-4.1,.35,1.26,3.25)]
    cuts += [(.46*a,-.45*b,-4.6*a-.9*b) for a in (1,) for b in (-1,1)]
    def level(x,y):
        if x < -14.45:
            return lambda u,v: 3.93+.25*(u+15)
        if x < -5.7:
            if x > -10.65 and (y > .35 or y < -4.1):
                return lambda u,v: 8.08-.37*abs(u+7)
            if x < -10.65 and -4.1 < y < .35:
                return lambda u,v: 13.34+.46*u
            if y < -7.1 or y > 3.25:
                return lambda u,v: 7.22+.09*(v+7.1) if v < 0 else 6.9
            if .46*abs(x+10) > .45*abs(y+2):
                return lambda u,v: 9.28-.46*abs(u+10)
            return lambda u,v: 9.28-.45*abs(v+2)
        if x < 3.56:
            return lambda u,v: 8.26-.59*abs(v-1.26)
        return lambda u,v: 5.81-.605*abs(v-1.26)

    palette = ('roof_asphalt','#676665','clapboard',['#a4ada7','#adb6ae','#b3b9ae'],
               '#e4e1d4','#704139','#804e45')
    bays = {2:[(6.1,0.27,1,2.1,'entry')],5:[(3.8,-0.02,1.05,2.1,'entry'),(17,-0.22,3.1,2.37,'bay')],
            6:[(3.8,-0.18,1,2.1,'entry')],9:[(9.5,-0.08,1,2.1,'entry')]}
    for edge,row in {1:[1.7,4.4],2:[1.8,3.4,8.6,10.3],3:[3,5.4,8],
                     4:[1.6,4.5],5:[1.4,6,8,11.8,13.4,20.9],6:[1.7,6.4],
                     7:[1.65,4.3],9:[2,4.6,7.2,12.5,15.5,18.3]}.items():
        bays.setdefault(edge,[]).extend((x,1.08,.97,1.23,'sash') for x in row)
    for edge,row in {3:[3,5.4,8],4:[1.6,4.5],5:[1.5,4.5,7.5],9:[9,12.3,15.5,18.3]}.items():
        bays[edge].extend((x,3.87,.9,1.19,'sash') for x in row)
    surfaces(body,p,cuts,level,bays,lod,palette)
    m.add(body, yaw=np.radians(-16))
