"""Pomeroy double-loaded parking shelter. USGS slopes and open flanks,
Amherst parcel carport entries. Timber truss details and screening designed.
Sources and interpretation in out/research/toa-15226.md.
"""
import math
from mesh import Mesh

NAME = 'pomeroy_parking'
IDS = ['toa-15226']


def build(b, lod, m, pieces):
    # Local X runs down the ridge towards the north.
    a = Mesh()
    box = a.box
    timber, trim, iron = '#877459', '#c9c4b3', '#494e4e'
    a.extrude([(-8.04,2.64),(0,6.02),(8.04,2.64),(8.04,2.51),
               (0,5.89),(-8.04,2.51)], -12.66,12.66,'roof_asphalt','#67635d')
    for s in (-1,1):
        y = s*7.18
        box(-12.37,12.37,y-.12,y+.12,2.29,2.77,'wood',timber)
        box(-12.7,12.7,s*8.04,s*8.11,2.43,2.65,'metal',trim)
        end = 12.32*s
        # Slatted gable infill and vent, open below the tie.
        a.extrude([(-7.91,2.48),(7.91,2.48),(0,5.87)],end-.06,end+.06,
                  'board_batten','#afa891')
        box(end-.09,end+.09,-7.89,7.89,2.28,2.5,'wood',trim)
        box(end+s*.06,end+s*.12,-1,1,3.55,4.52,'metal',iron)
        if not lod:
            for j in range(7):
                z=3.59+.133*j
                box(end+s*.12,end+s*.18,-.95,.95,z,z+.055,'metal',trim)
            a.extrude([(-8.05,2.65),(0,6.03),(8.05,2.65),(8.05,2.42),
                       (0,5.8),(-8.05,2.42)],12.65*s,12.75*s,'paint',trim)
            # Reflectors on the end uprights facing the circulation lane.
            for y in (-7.18,7.18):
                for z in (.69,.91):
                    box(12.21*s,12.23*s,y-.08,y+.08,z,z+.085,'paint','#d6aa58')
    for j in range(5):
        x = 6.05*(j-2)
        for y in (-7.18,0,7.18):
            box(x-.11,x+.11,y-.11,y+.11,-.45,2.29,'wood',timber)
            if not lod:
                box(x-.185,x+.185,y-.185,y+.185,-.62,.34,'concrete','#99988d')
                box(x-.134,x+.134,y-.134,y+.134,.34,.51,'metal',iron)
                for f in (-1,1):
                    if abs(x+f*.72)<12.4:
                        a.tube((x,y,1.76),(x+f*.72,y,2.36),.092,n=4,slot='wood',color=timber)
        box(x-.094,x+.094,-7.06,7.06,2.31,2.53,'wood','#76644e')
        if not lod:
            box(x-.085,x+.085,-.09,.09,2.53,5.91,'wood',timber)
            for f in (-1,1):
                a.tube((x,0,2.5),(x,f*4.95,3.83),.11,n=4,slot='wood',color=timber)
                a.tube((x,0,5.79),(x,f*7.78,2.56),.12,n=4,slot='wood',color=timber)
    if not lod:
        for x in (-9,-3,3,9):
            for y in (-3.9,3.9):
                box(x-.63,x+.63,y-.13,y+.13,4.01,4.33,'metal',iron)
                box(x-.55,x+.55,y-.11,y+.11,3.98,4.01,'lit_glass','#e9e8d8')
        for x in (-10.58,-7.56,-4.54,-1.51,1.51,4.54,7.56,10.58):
            for y in (-.87,.87):
                a.extrude([(y-.13,-.23),(y+.13,-.23),(y+.075,.21),(y-.075,.21)],
                          x-.83,x+.83,'concrete','#b9b6aa')
    m.add(a,(.09,0,0),math.radians(91.7))
