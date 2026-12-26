"""East Amherst Village, block C, Amherst, toa-9878 (builder: cloud_east_amherst_flats_common.py). Research: out/research/toa-9824.md.

MEASURED  (laser scan, this building) all roof planes: cross gable at the u- end 8.24 m, low section 6.39 m, high ridge 8.09 m, the lower section with its
          flat north half 5.58 m, low cross gable at the u+ end 5.67 m; 8:12 pitch. (record) outline, year 1971, two storeys. (ground file) ground.
          Trees hang close over the south side; the roof is clear.
FOUND     name of the complex: see the research file. (state aerial photos) grey shingle roofs, walks to the south side, patios north.
INFERRED  this is the same design as the other three blocks, the lower form; entrances and canopies south (the low porch roofs in the scan).
MADE UP   walls (no picture of any side was found): clapboard siding, colours, every window and door, canopies, lamps, mail boxes, meters, gutters,
          patios and screens (only low posts show in the scan), air conditioners, curtains, bins, bicycle, shrubs.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_east_amherst_flats_common import *

NAME='cloud_east_amherst_flats_c';IDS=['toa-9878']
P=dict(dict(BASE,wall='#a09987',gable='#a09987'),kind='s',angle=-0.25,seed=43.1,front='S',rear='N',floors=(.15,2.75),
    fit=[-15.69, 8.24, 0.66, 0.05, 6.39, 0.35, 0.9, -0.48, 8.09, 0.66, -0.14, 5.58, 0.62, 12.88, 5.67, 0.65],
    cut=(-12, -7, 3.2, 8.3, 12.4),
    G={0:[0.14, 0.09, 0.04, 0.0, -0.01, -0.06],1:[-0.06, -0.15],2:[-0.15, -0.33],3:[-0.33, -0.24],4:[-0.24, -0.28],5:[-0.28, -0.36],6:[-0.36, -0.35],7:[-0.35, -0.41],8:[-0.41, -0.3],9:[-0.3, -0.21],10:[-0.21, -0.12, -0.09, -0.02, 0.03, 0.11],11:[0.11, 0.14]},
    doors=(-9.3,-1.2,5.7,15.0),sliders=(-16.0,-4.6,.5,6.0),doorc=('#2f4858','#7a3b30','#d8d4c8','#2f4858'),
    patios=((-20.0,-12.0),(-12.0,-6.6),(-6.6,-2.0),(-2.0,2.6),(2.6,8.2)),ac=.22,patch=.25,meterx=.7,vents=[(-4.0,.8,1),(-1.0,-1.8,1),(1.6,.6,0),(-13.8,1.2,1),(5.4,1.4,1)],
    things=[(-12.4,-5.9,'bin','#3d5a45'),(2.6,-5.8,'bike','#35506b'),(-17.6,-5.9,'shrub','#4f6138'),(-16.4,-6.0,'shrub','#5a6b3c'),(-5.8,-5.8,'shrub','#4a5c34'),(-4.7,-5.9,'shrub','#566a3a'),
      (10.4,-7.5,'shrub','#5d6f40'),(-13.6,6.2,'grill',''),(-3.4,5.8,'chair','#8b3f35'),(1.4,5.6,'pot',''),(10.6,9.0,'ac','')],)
build=flats(P)
