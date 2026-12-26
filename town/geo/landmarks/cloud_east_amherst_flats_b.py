"""East Amherst Village, block B, Amherst, toa-9807 (builder: cloud_east_amherst_flats_common.py). Research: out/research/toa-9824.md.

MEASURED  (laser scan, this building) all roof planes: west cross gable 6.65 m, low section 6.53 m with its flat south half, the two high ridges
          9.8 and 9.06 m (the second with a steeper south side), east cross gable 9.27 m; 8:12 pitch. (record) outline, 4 decks and steps on the south.
          (ground file) ground along the walls.
FOUND     name of the complex, two storeys, about 1971: see the research file. (state aerial photos) grey shingle roofs, walks to the north side.
INFERRED  this is the same design as the other three blocks; entrances north, decks south.
MADE UP   walls (no picture of any side was found): clapboard siding, colours, every window and door, canopies, lamps, mail boxes, meters, gutters,
          rail posts, air conditioners, curtains, bins, bicycles, bench, shrubs, pots and chairs.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_east_amherst_flats_common import *

NAME='cloud_east_amherst_flats_b';IDS=['toa-9807']
P=dict(dict(BASE,wall='#979183',gable='#979183'),kind='n',angle=-8.98,seed=27.9,front='N',rear='S',floors=(.75,3.6),
    fit=[-12.56, 6.65, 0.65, 2.29, 6.53, 0.41, 0.78, 1.35, 9.8, 0.66, 1.0, 9.06, 1.1, 0.67, 15.17, 9.27, 0.67],
    cut=(-13, -8.6, -3.9, 6.2, 12.4, 14.8),
    G={0:[0.14, 0.05, 0.13],1:[0.13, 0.08],2:[0.08, 0.1],3:[0.1, -0.08],4:[-0.08, -0.22],5:[-0.22, -0.32],6:[-0.32, -0.68],7:[-0.68, -0.67],8:[-0.67, -0.7],9:[-0.7, -0.7],10:[-0.7, -0.74],11:[-0.74, -0.65],12:[-0.65, -0.68, -0.65, -0.72, -0.74, -0.68],13:[-0.68, -0.34, -0.11],14:[-0.11, -0.02],15:[-0.02, -0.13],16:[-0.13, -0.04],17:[-0.04, 0.1],18:[0.1, 0.15],19:[0.15, 0.14]},
    decks=[[[-16.02, -7.84], [-14.54, -8.07], [-14.37, -6.98], [-15.86, -6.75]], [[10.25, -7.2], [12.88, -7.6], [13.04, -6.58], [10.4, -6.18]], [[2.31, -5.6], [8.02, -6.46], [8.18, -5.35], [2.48, -4.49]], [[-7.5, -4.11], [-0.99, -5.1], [-0.82, -3.99], [-7.33, -3.0]]],
    stairs=[[[-15.93, -9.39], [-15.02, -9.53], [-14.79, -8.03], [-15.7, -7.89]], [[10.04, -8.57], [11.07, -8.72], [11.28, -7.36], [10.25, -7.2]], [[3.73, -7.1], [6.43, -7.51], [6.62, -6.25], [3.92, -5.84]], [[-6.09, -5.61], [-2.74, -6.12], [-2.55, -4.86], [-5.9, -4.36]]],
    recess=((-11.6,-12.,-9.5,-9.15),),doors=(-10.2,-1.0,8.7,15.8),sliders=(5.9,-13.85,-3.5,12.58),doorc=('#40515c','#40515c','#8a6a3f','#5e3a34'),
    ac=.45,patch=.55,hood=1.05,meterx=.62,vents=[(-2.2,-.8,1),(.6,3.4,1),(3.9,.1,0),(10.8,2.6,0),(-9.8,1.0,1),(16.8,-2.0,1)],
    things=[(1.6,8.0,'bench','#6a5138'),(12.9,7.4,'bin','#3b4a63'),(13.6,7.4,'bin','#3b4a63'),(-5.2,7.5,'bike','#2f5a6b'),(-4.6,7.6,'bike','#a5a7a4'),(17.4,7.3,'shrub','#4a5c34'),
      (4.0,7.8,'pot',''),(-14.0,6.7,'shrub','#566a3a'),(-7.6,7.4,'shrub','#4c6036'),(-5.4,-4.6,'chair','#d8d4c8'),(-1.6,-4.6,'pot',''),(4.3,-4.6,'chair','#3d4a45'),(12.0,-4.8,'grill',''),(-.6,-6.0,'ac','')],)
build=flats(P)
