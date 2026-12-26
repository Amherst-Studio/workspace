"""East Amherst Village, block A, Amherst, toa-9824 (builder: cloud_east_amherst_flats_common.py). Research: out/research/toa-9824.md.

MEASURED  (laser scan, this building) all roof planes: west cross gable 6.89 m, low section 6.92 m with its flat south half, the two high ridges
          10.05 and 9.26 m (the second with a steeper south side), east cross gable 9.53 m; 8:12 pitch. (record) outline, 3 decks and steps on the south.
          (ground file) ground along the walls.
FOUND     name of the complex, two storeys, about 1971: see the research file. (state aerial photos) grey shingle roofs, walks to the north side.
INFERRED  this is the same design as the other three blocks; entrances north, decks south.
MADE UP   walls (no picture of any side was found): clapboard siding, colours, every window and door, canopies, lamps, mail boxes, meters, gutters,
          rail posts, air conditioners, curtains, bins, bicycle, bench, shrubs, the chairs and grill on the decks.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_east_amherst_flats_common import *

NAME='cloud_east_amherst_flats_a';IDS=['toa-9824']
P=dict(BASE,kind='n',angle=-17.71,seed=11.3,front='N',rear='S',floors=(.75,3.6),
    fit=[-12.91, 6.89, 0.65, 2.3, 6.92, 0.48, 0.79, 1.2, 10.05, 0.66, 0.55, 9.26, 1.12, 0.65, 14.89, 9.53, 0.67],
    cut=(-13, -8.6, -3.9, 6.2, 12.4, 14.8),
    G={0:[0.05, 0.07, 0.02, 0.1, 0.18],1:[0.18, 0.07],2:[0.07, 0.09],3:[0.09, -0.01, -0.1],4:[-0.1, -0.16],5:[-0.16, -0.33],6:[-0.33, -0.79],7:[-0.79, -0.65],8:[-0.65, -0.72, -0.72, -0.76],9:[-0.76, -0.83],10:[-0.83, -0.58],11:[-0.58, -0.01, -0.01],12:[-0.01, 0.01, 0.01],13:[0.01, 0.05]},
    decks=[[[1.17, -5.6], [7.31, -7.66], [7.6, -6.78], [1.47, -4.73]], [[-18.04, -3.52], [-18.39, -4.53], [-15.83, -5.42], [-15.46, -4.38]], [[-8.11, -2.49], [-2.9, -4.24], [-2.61, -3.36], [-7.82, -1.62]]],
    stairs=[[[8.04, -10.1], [9.18, -10.49], [9.56, -9.37], [8.41, -8.99]], [[2.33, -7.35], [5.47, -8.4], [5.88, -7.18], [2.74, -6.13]], [[-18.81, -5.73], [-17.74, -6.1], [-17.32, -4.9], [-18.39, -4.53]], [[-6.94, -4.24], [-4.37, -5.1], [-3.96, -3.88], [-6.54, -3.02]]],
    doors=(-10.6,-1.4,8.9,16.2),sliders=(6.06,-14.76,-4.22,15.6),doorc=('#6e2f2a','#2f4858','#6e2f2a','#3f4f3a'),
    ac=.3,patch=.35,vents=[(-3.0,3.2,1),(1.8,-.6,0),(4.2,2.8,1),(9.4,2.4,1),(-10.2,.6,1)],
    things=[(-12.6,7.4,'bin','#3d5a45'),(-11.9,7.3,'bin','#3b4a63'),(3.2,7.5,'bike','#7a2f2a'),(12.6,6.6,'shrub','#4f6138'),(13.9,6.7,'shrub','#5a6b3c'),(17.8,6.6,'shrub','#4a5c34'),
      (-6.0,7.2,'shrub','#566a3a'),(-4.9,7.3,'shrub','#4c6036'),(4.6,7.2,'shrub','#5d6f40'),(8.4,-4.6,'chair','#8b3f35'),(-3.0,-4.55,'grill',''),(-5.6,-4.5,'chair','#35506b'),(14.6,-6.5,'ac','')],)
build=flats(P)
