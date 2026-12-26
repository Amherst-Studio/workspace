"""East Amherst Village, block D, Amherst, toa-9894 (builder: cloud_east_amherst_flats_common.py). Research: out/research/toa-9824.md.

MEASURED  (laser scan, this building) all roof planes: cross gable at the u- end 8.52 m, low section 7.71 m, high ridge 8.82 m, the lower section with its
          flat north half 6.18 m, low cross gable at the u+ end 6.29 m; 8:12 pitch. (record) outline, year 1971, two storeys. (ground file) ground.
          Trees cover the u- end and much of the edges: the roof planes are fitted to the roof returns only; eaves under the trees,
          chimneys and vents there could not be measured.
FOUND     name of the complex: see the research file. (state aerial photos) grey shingle roofs, walks to the south side, patios north.
INFERRED  this is the same design as the other three blocks, the lower form; entrances and canopies south (the low porch roofs in the scan).
MADE UP   walls (no picture of any side was found): clapboard siding, colours, every window and door, canopies, lamps, mail boxes, meters, gutters,
          patios and screens, air conditioners, curtains, bins, bicycles, bench, shrubs.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_east_amherst_flats_common import *

NAME='cloud_east_amherst_flats_d';IDS=['toa-9894']
P=dict(dict(BASE,wall='#969082',gable='#969082'),kind='s',angle=-7.8,seed=58.6,front='S',rear='N',floors=(.15,2.75),
    fit=[-15.37, 8.52, 0.6, -0.5, 7.71, 0.65, 0.92, -0.8, 8.82, 0.67, -0.45, 6.18, 0.63, 12.49, 6.29, 0.67],
    cut=(-12, -6.7, 3.2, 8.3, 12.4),
    G={0:[-0.02, -0.04],1:[-0.04, -0.12],2:[-0.12, -0.03],3:[-0.03, -0.11],4:[-0.11, -0.52],5:[-0.52, -0.46],6:[-0.46, -0.5],7:[-0.5, -0.24],8:[-0.24, -0.03],9:[-0.03, 0.03, 0.23, 0.06],10:[0.06, 0.0],11:[0.0, -0.12],12:[-0.12, -0.01, -0.1],13:[-0.1, -0.1, -0.17, -0.15, -0.01, -0.02]},
    doors=(-9.0,-1.6,5.6,15.2),sliders=(-15.2,-4.2,1.0,12.6),doorc=('#3f4f3a','#3f4f3a','#6e2f2a','#4a4c52'),
    patios=((-19.5,-11.0),(-11.0,-6.0),(-6.0,-1.2),(-1.2,3.8),(3.8,8.0)),ac=.38,patch=.7,hood=1.05,vents=[(-3.0,.6,1),(.4,-2.2,0),(2.0,1.0,1),(-9.0,-1.8,1),(13.6,1.6,1)],
    things=[(9.2,-6.9,'bin','#3b4a63'),(9.9,-7.0,'bin','#3d5a45'),(-13.0,-6.2,'bike','#a5a7a4'),(1.6,-6.0,'bench','#6a5138'),(-18.4,-6.2,'shrub','#4a5c34'),(-6.2,-6.1,'shrub','#566a3a'),
      (3.4,-6.2,'shrub','#4f6138'),(17.4,-4.4,'shrub','#5a6b3c'),(-8.0,5.6,'chair','#35506b'),(-.2,5.8,'grill',''),(11.0,9.4,'pot','')],)
build=flats(P)
