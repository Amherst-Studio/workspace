"""South barn at the stacked yard, Whately.
MEASURED  USGS 2024 ridge 8.51 m, pitches 0.653 south and 0.661 north.
FOUND  Bright folded roof. Storage rows north and a field lane to the east.
https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/orthos2023/MapServer
INFERRED  Agricultural curing or storage use, timber framing.
MADE UP  Siding colours, shutter divisions, end doors and hardware.
"""
import math
import os
import sys
from mesh import Mesh

sys.path.insert(0, os.path.dirname(__file__))
from cloud_na312_193 import sheet, sliding_end, vent_wall


NAME = 'na312_241'
IDS = ['na312-241']


def build(b, lod, m, pieces):
    barn = Mesh()
    height = sheet(barn, 20.02, 5.155, 8.51, 0.0021, 0.653, 0.661)
    timber = ('#735143', '#836153', '#533e34')
    posts = [0, 3.9, 7.8, 11.7, 15.6, 19.6, 23.5, 27.4, 31.3, 35.2, 39.2]
    x, y = 19.6, 4.48
    low = height(-x,-y), height(x,-y)
    high = height(x,y), height(-x,y)
    barn.add(vent_wall(2*x, low, timber, posts, lod, None), (-x,-y,0))
    barn.add(vent_wall(2*x, high, timber, posts, lod, 5, step=.04), (x,y,0), math.pi)
    east = low[1], height(x,0), high[0]
    west = high[1], height(-x,0), low[0]
    barn.add(sliding_end(y,east,2.26,4.32,timber,lod,[-1.2, 0, 1.2]), (x,0,0), math.pi/2)
    barn.add(sliding_end(y,west,1.96,4.05,timber,lod,[0],sill=-.27), (-x,0,0), -math.pi/2)
    m.add(barn, yaw=0.1161)
