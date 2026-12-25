# Rectangular gable louver vent: a trim frame round a dark recess with nine downward-angled louvers. Wall at y=0, z=0 at the foot.
NAME='gable_louver';SIZE=(.6,.75);KIND='trim'
W,H=SIZE;F=.05;T=.03
import numpy as np
def quad(m,pts,ref,slot,col):
    """Planar quad whose normal points away from ref (the inside of the vent)."""
    p=[np.array(q,float) for q in pts];n=np.cross(p[1]-p[0],p[2]-p[0])
    if n@(np.mean(p,0)-np.array(ref,float))<0:pts=list(reversed(pts))
    m.poly(pts,slot,col)
def slat(m,x0,x1,zb):
    m.extrude([(0,zb),(-.022,zb-.014),(-.022,zb-.007),(0,zb+.007)],x0,x1,'paint','trim')
def lod0(m):
    w=W/2
    m.box(-w,w,-T,0,H-F,H,'paint','trim',skip='b')
    m.box(-w,w,-T,0,0,F,'paint','trim',skip='b')
    m.box(-w,-w+F,-T,0,F,H-F,'paint','trim',skip='b')
    m.box(w-F,w,-T,0,F,H-F,'paint','trim',skip='b')
    m.box(-w+F,w-F,-.006,0,F,H-F,'paint','#2a2d30',skip='b')
    for i in range(9):slat(m,-w+F,w-F,.095+.07*i)
def lod1(m):
    w=W/2
    m.box(-w,w,-T,0,0,H,'paint','trim',skip='b')
    quad(m,[(-w+F,-T-.005,F),(w-F,-T-.005,F),(w-F,-T-.005,H-F),(-w+F,-T-.005,H-F)],(0,0,H/2),'paint','#3a3e42')
    for z in(.17,.33,.49):quad(m,[(-w+F,-T-.01,z),(w-F,-T-.01,z),(w-F,-T-.01,z+.06),(-w+F,-T-.01,z+.06)],(0,0,z),'paint','trim')
