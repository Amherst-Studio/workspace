"""Sunderland middle hoop house.
MEASURED USGS 2024 upper returns, apex 4.48 m. Thin cover passes many pulses.
FOUND https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
Cool translucent longitudinal shell between two more hoop houses.
INFERRED yard end access and roll-up skirts. MADE UP framing cadence, grille and hardware.
"""
import os,sys,math
import numpy as np
from mesh import Mesh
sys.path.insert(0,os.path.dirname(__file__))
from cloud_na312_018 import elevation

NAME = 'cloud_na312_029'
IDS = ['na312-029']


def build(b,lod,m,pieces):
    angle = math.radians(32.3)
    c,s = math.cos(angle),math.sin(angle)
    r = np.array(b['ring']) @ [[c,-s],[s,c]]
    f = Mesh()
    profile = [(-4.37,2.36),(-3.85,2.75),(-3.2,3.12),(-2.52,3.43),(-1.9,3.81),
               (-1.25,4.17),(-.63,4.39),(0,4.48),(.65,4.39),(1.35,4.23),
               (2.05,4.06),(2.67,3.81),(3.25,3.47),(3.89,2.98),(4.37,2.37)]
    trim = '#b9beb6'
    steel = '#8d9593'
    for (x,z),(u,h) in zip(profile,profile[1:]):
        f.poly([(x,-16.57,z),(u,-16.57,h),(u,16.57,h),(x,16.57,z)],'glass','#99a7aa')
        for d in (-1,1):
            y = d*16.57
            panel = [(x,y,2.32),(u,y,2.32),(u,y,h),(x,y,z)]
            f.poly(panel[:: -d],'glass','#89999c')
        if not lod:
            for y in np.linspace(-16.55,16.55,18):
                f.tube((x,y,z),(u,y,h),.028,n=5,slot='metal',color=trim,caps=False)
    for edge in (0,2):
        elevation(f,r,edge,lod,2.32,'glass','#95a4a4',trim)
    for x in (-4.37,4.37):
        f.box(x-.073,x+.073,-16.61,16.61,.09,.32,'metal','#666e69')
        f.box(x-.072,x+.072,-16.62,16.62,2.24,2.38,'metal',steel)
        if not lod:
            for y in np.linspace(-16.55,16.55,18):
                f.box(x-.04,x+.04,y-.037,y+.037,.32,2.24,'metal',trim)
    elevation(f,r,1,lod,2.32,'glass','#809296',trim,[(4.37,2.76,.12,2.29,'bay')])
    elevation(f,r,3,lod,2.32,'glass','#819193',trim,[(4.37,1.06,.08,2.18,'entry')])
    for d in (-1,1):
        for x in (-1.49,1.49):
            f.box(x-.051,x+.051,d*16.53,d*16.65,0,3.98,'metal',steel)
        f.box(-.68,.68,d*16.55,d*16.68,2.65,3.76,'metal','#414d50')
        if not lod:
            for z in np.arange(2.71,3.75,.14):
                f.box(-.63,.63,d*16.67,d*16.75,z,z+.065,'metal',trim)
    m.add(f,yaw=angle)
