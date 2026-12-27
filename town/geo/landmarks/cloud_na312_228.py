"""Isolated field barn, Whately.
MEASURED  USGS 2024 ridge 8.06 m, pitches 0.595 south and 0.608 north.
FOUND  Bright folded roof. Access loop wraps both ends. Two light objects south are separate.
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


NAME = 'na312_228'
IDS = ['na312-228']


def build(b, lod, m, pieces):
    barn = Mesh()
    height = sheet(barn, 18.805, 5.565, 8.06, 0.0004, 0.595, 0.608)
    timber = ('#665046', '#725c50', '#513f37')
    posts = [0, 3.5, 6.8, 10.1, 13.35, 16.7, 20, 23.25, 26.6, 29.9, 33.2, 36.8]
    x, y = 18.4, 4.54
    low = height(-x,-y), height(x,-y)
    high = height(x,y), height(-x,y)
    barn.add(vent_wall(2*x, low, timber, posts, lod, 8), (-x,-y,0))
    barn.add(vent_wall(2*x, high, timber, posts, lod, None), (x,y,0), math.pi)
    east = low[1], height(x,0), high[0]
    west = high[1], height(-x,0), low[0]
    barn.add(sliding_end(y,east,1.78,4.14,timber,lod,[0]), (x,0,0), math.pi/2)
    barn.add(sliding_end(y,west,2.1,4.05,timber,lod,[0]), (-x,0,0), -math.pi/2)
    m.add(barn, yaw=0.041)
