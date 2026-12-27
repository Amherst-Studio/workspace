"""North barn at the stacked yard, Whately.
MEASURED  USGS 2024 ridge 8.48 m, pitches 0.621 south and 0.625 north.
FOUND  Bright folded roof. Yard to the south, lighter materials north, eastern headland beside trees.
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


NAME = 'na312_242'
IDS = ['na312-242']


def build(b, lod, m, pieces):
    barn = Mesh()
    height = sheet(barn, 19.905, 5.535, 8.48, -0.0004, 0.621, 0.625)
    timber = ('#675249', '#766358', '#544139')
    posts = [0, 3.35, 6.59, 9.86, 13.1, 16.32, 19.6, 22.9, 26.14, 29.4, 32.62, 35.9, 39.1]
    x, y = 19.55, 4.69
    low = height(-x,-y), height(x,-y)
    high = height(x,y), height(-x,y)
    barn.add(vent_wall(2*x, low, timber, posts, lod, 4), (-x,-y,0))
    barn.add(vent_wall(2*x, high, timber, posts, lod, None), (x,y,0), math.pi)
    east = low[1], height(x,0), high[0]
    west = high[1], height(-x,0), low[0]
    barn.add(sliding_end(y,east,2.08,4.32,timber,lod,[-0.64, 0.64]), (x,0,0), math.pi/2)
    barn.add(sliding_end(y,west,2.16,4.05,timber,lod,[0]), (-x,0,0), -math.pi/2)
    m.add(barn, yaw=0.0676)
