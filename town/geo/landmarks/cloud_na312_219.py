"""Recessed courtyard house, Whately.
MEASURED  Ridge 5.45 m in the east, 5.14 m north and 4.96 m southwest. Link ridge 4.18 m.
FOUND  Dark cross roofs, northwest pad beyond the building, driveway from the east.
https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025/MapServer
INFERRED  East entrance and vehicle approach. Small south opening follows ground returns.
MADE UP  Sash positions, individual doors, finishes, gutters and foundation details.
"""
import math
import os
import sys
import numpy as np
from mesh import Mesh

sys.path.insert(0,os.path.dirname(__file__))
from cloud_na312_213 import planar_shell

NAME='na312_219'
IDS=['na312-219']


def build(b,lod,m,pieces):
    a=.044
    ring=np.array(b['ring'])@np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]])
    cuts=[((-18,y),(18,y)) for y in (-8.8,-7.21,-3.94,4.73)]
    cuts+=[((x,-18),(x,18)) for x in (-2.85,.57,4.45,5.34)]
    def plane(x,y):
        if y< -3.94 and x<.57:
            if x< -2.85:
                s=.49 if y< -8.8 else -.45
                return 0,s,4.96+8.8*s,'roof_asphalt','#57544f'
            s=.46 if y< -7.21 else -.416
            return 0,s,4.18+7.21*s,'roof_asphalt','#625f59'
        if y>4.73:
            if x<.57:
                return .129,0,3.32,'roof_membrane','#817d74'
            s=.345 if x<4.45 else -.54
            return s,0,5.14-4.45*s,'roof_asphalt','#504f4c'
        if x<.57 and y> -3.94:
            return .128,0,3.32,'roof_membrane','#817d74'
        s=.475 if x<5.34 else -.466
        return s,0,5.45-5.34*s,'roof_asphalt','#4c4b4a'

    def lights(*xs):
        return [(x,1.19,.85,2.1,'window') for x in xs]
    openings={0:[(2.55,2.3,.82,2.23,'window')]+lights(6.7,10.2),
              1:[(3.6,1.63,.17,2.27,'door')]+lights(7.1,9.5),
              2:lights(1.7),3:lights(2.6),
              4:lights(2,5.6,9),5:lights(2.1,5.8),
              6:[(2.4,1.8,.82,2.2,'window')]+lights(5.8,7.6),
              8:[(1.6,1,.12,2.22,'door')],
              10:lights(1.8,4,7.6,9.1),
              11:lights(2.1,4.1,7.1)+[(9.5,1.12,.16,2.26,'door'),(13.9,2.66,.86,2.2,'window')],
              13:[(3.85,4.74,.05,2.36,'bay')]}
    body=Mesh()
    planar_shell(body,ring,cuts,plane,[('clapboard','#acaa96'),('clapboard','#a7a692')],
                 openings,'#e4dec9',lod)
    body.box(6.7,7.4,1.29,2.08,4.08,6.22,'brick','#855949',skip='d')
    body.box(6.62,7.48,1.21,2.16,6.2,6.34,'concrete','#85817a')
    if not lod:
        body.box(11,11.96,-4.51,-2.1,2.48,2.64,'metal','#55554d')
        for y in (-4.4,-2.21):
            body.tube((11.08,y,1.81),(11.8,y,2.49),.06,n=4,slot='wood',color='#ded9c4')
        for x,y in [(-11.89,-4.31),(-5.23,12.51),(11.19,-12.45),(.66,-10.16)]:
            body.tube((x,y,.15),(x,y,2.62),.052,n=6,slot='metal',color='#c3c0b4')
    m.add(body,yaw=a)
