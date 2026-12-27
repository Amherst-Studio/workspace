"""Shingled 1965 duplex.
MEASURED unequal pitches, rear extension and offset garage.
FOUND asphalt roof, wood shingles, garage and open porches (Amherst card 7126).
INFERRED second entry at the southern drive. MADE UP clerestory, picture
window divisions, timber canopy and deck rail.
"""
from math import radians
from pathlib import Path
import sys
from mesh import Mesh

sys.path.insert(0, str(Path(__file__).parent))
from cloud_toa_16236 import face, plane

NAME = 'cloud_toa_16221'
IDS = ['toa-16221']


def build(b,lod,m,pieces):
    h = Mesh()
    cedar = '#887965'
    frost = '#d8d8c7'
    tar = '#4b4f4e'
    liquorice = '#41423b'
    def wall(*args,**options):
        face(h,lod,*args,cedar,frost,material='wall_shingle',grid=(1,2),**options)
    def slope(a,c,s,n,e,z):
        plane(h,[(a,s,e),(c,s,z),(c,n,z),(a,n,e)],tar,frost,'roof_asphalt')
    # Street eave and long east shed with broad high windows. Step the
    # east eave in for the two ends of the upstairs range.
    slope(-6.13,-1.58,-11.61,1.86,2.68,6.78)
    slope(-1.58,3.68,-11.61,-9.42,6.78,5.72)
    slope(-1.58,5.86,-9.42,.97,6.78,5.5)
    slope(-1.58,3.09,.97,1.86,6.78,5.84)
    # End walls split above the low west eave at the ridge.
    def end(y,c,z,side,bays):
        wall(side,y,-5.77,c,2.98,bays)
        poly=[(-5.77,y,2.98),(c,y,2.98),(c,y,z),(-1.58,y,6.71)]
        h.poly(poly if side=='S' else poly[::-1],'wall_shingle',cedar)
        f=Mesh()
        for x in ((-1.53,-.24,1.05) if side=='S' else (2.35,)):
            f.box(x-.51,x+.51,-.065,.02,4.13,5.5,'wood',frost,'b')
            f.box(x-.43,x+.43,-.082,-.064,4.22,5.41,'glass','#37464b','b')
            if not lod:f.box(x-.43,x+.43,-.113,-.08,4.76,4.82,'wood',frost,'b')
        h.add(f,(0,y,0),yaw=0 if side=='S' else radians(180))
    end(-11.3,3.38,5.69,'S',[(-3.85,1.05,2.16,1.38,(2,1)),(-1.18,.46,1,2.06,'#375958'),(1.38,1.03,1.8,1.41,(2,2))])
    end(1.52,2.8,5.81,'N',[(-4.48,1.21,1.18,1.09)])
    wall('E',3.38,-11.3,-9.43,5.71,[(-10.34,4.11,.91,1.16)])
    wall('S',-9.43,3.38,5.53,5.58,[(4.46,1.17,1.11,1.18),(4.46,3.86,1.11,1.27)])
    wall('N',.62,2.8,5.53,5.58,[(4.24,3.86,1.26,1.26)])
    wall('E',5.53,-9.43,.62,5.52,
         [(-7.71,1.08,1.68,1.37,(2,1)),(-5.28,.52,1.04,2.06,'#98462b'),(-2.27,.61,3.07,2.01,(3,1))]
         +[(y,3.87,1.86,1.23,(2,1)) for y in (-7.72,-4.52,-1.43)])
    wall('W',-5.77,-11.31,1.52,2.98,
         [(-9.03,1,2.52,1.52,(3,1)),(-5.65,.5,1.03,2.11,'#994d32'),
          (-2.67,1.01,1.36,1.5),(-.91,1.01,1.36,1.5)])
    # Flat entry cover on two boxed uprights and contrasting slatted
    # windbreak at the north edge.
    h.box(-7.64,-5.73,-6.98,-4.32,2.87,3.06,'wood',liquorice,'r')
    h.box(-7.71,-5.71,-7.05,-4.25,3.06,3.14,'metal',frost,'r')
    h.box(-7.45,-5.75,-6.74,-4.56,-.77,.48,'concrete','#a6a095','rd')
    for y in (-6.6,-4.7):
        h.box(-7.33,-7.17,y-.08,y+.08,.48,2.87,'wood',frost,'du')
    if not lod:
        for j in range(10):
            x=-7.09+j*.121
            h.box(x,x+.058,-4.77,-4.68,.49,2.87,'wood','#715036','du')
    for j in range(2):
        h.box(-7.78-j*.33,-7.45-j*.33,-6.42,-4.88,-.67,.32-j*.16,'concrete','#999688','rd')
    for j in range(3):
        h.box(-2.08,-.28,-12.13-j*.31,-11.29 if not j else -11.82-j*.31,-.68,.45-j*.15,'stone','#867f72','bd')
    h.box(5.51,7,-9.36,.44,.22,.5,'wood','#856047','l')
    for j in range(6):
        y=-9.26+j*1.91
        h.box(6.8,6.94,y-.068,y+.068,-.86,1.46,'wood',liquorice)
    h.box(6.76,6.98,-9.34,.39,1.46,1.54,'wood',frost)
    if not lod:
        for j in range(5):
            h.box(6.83,6.92,-9.29,.31,.62+j*.17,.674+j*.17,'wood',liquorice)
    for j in range(3):
        h.box(5.65,6.94,-9.69-j*.33,-9.36-j*.33,-.74,.33-j*.16,'wood','#896b4d','bd')
    # Narrow breezeway widens to the deep garage.
    slope(-3.61,.8,5.43,13.46,2.81,6.37)
    slope(.8,5.39,5.43,13.46,6.37,2.65)
    slope(-3.61,-.07,1.35,5.92,2.7,5.43)
    slope(-.07,3.16,1.35,5.92,5.43,2.59)
    h.poly([(-3.33,5.74,2.89),(5.09,5.74,2.89),(.8,5.74,6.29)],'wall_shingle',cedar)
    wall('W',-3.33,1.52,13.13,2.94,[(3.49,.33,1,2.07,'#375958'),(9.39,.05,5.38,2.34,'#a4a796')])
    wall('N',13.13,-3.33,5.09,2.93,[(x,1.37,1.39,.9,(2,1)) for x in (-1.79,2.77)],peak=(.8,6.29))
    wall('E',5.09,5.74,13.13,2.89,[(7.67,1.33,1.57,1.05,(2,1)),(10.42,1.33,1.57,1.05,(2,1))])
    wall('E',2.8,.62,1.52,5.81,[])
    wall('E',2.8,1.52,5.74,2.9,[(3.65,1.21,1.31,1.2)])
    wall('S',5.74,2.8,5.09,2.89,[(4.12,.29,.94,2.04,liquorice)])
    for y in (1.64,5.61):
        h.box(2.85,3.01,y-.08,y+.08,-.63,2.69,'wood',frost,'du')
    h.box(2.81,3.08,1.52,5.74,2.68,2.87,'wood',liquorice,'u')
    for x,y in ((-3.98,3.49),(4.12,5.16)):
        h.box(x-.68,x+.68,y-.66,y+.66,-.8,.268,'concrete','#afa696','d')
    m.add(h,yaw=radians(-4.85))
