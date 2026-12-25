# Outdoor hose bib: flange on the wall, brass tap with lever and nozzle, and a garden hose coiled in front of it, about 0.35 m across. Wall at y=0, z=0 at the foot of the flange.
import math
import numpy as np
NAME='hose_bib';SIZE=(.35,.35);KIND='trim'
BRASS='#b09a5e';HOSE='#2f5d3a';ZC=.18;R=.165
def quad(m,pts,ref,slot,col):
    """Planar quad whose normal points away from ref."""
    p=[np.array(q,float) for q in pts];n=np.cross(p[1]-p[0],p[2]-p[0])
    if n@(np.mean(p,0)-np.array(ref,float))<0:pts=list(reversed(pts))
    m.poly(pts,slot,col)
def lod0(m):
    m.box(-.035,.035,-.018,0,0,.11,'metal',BRASS,skip='b')           # flange
    m.box(-.02,.02,-.05,-.018,.04,.08,'metal',BRASS,skip='b')         # tap body
    m.box(-.012,.012,-.045,-.02,.085,.095,'metal',BRASS,skip='bd')    # lever
    m.tube((0,-.05,.06),(0,-.085,.06),.011,n=6,slot='metal',color=BRASS)   # nozzle
    # hose: two turns of a helix whose axis runs along -y, starting at the nozzle tip
    t0=-math.pi/2;turns=2;seg=12;pitch=.025
    pts=[(0,-.085,.06)]
    for k in range(turns*seg+1):
        t=t0+2*math.pi*turns*k/(turns*seg)
        pts.append((R*math.cos(t),-.095-pitch*(t-t0)/(2*math.pi),ZC+R*math.sin(t)))
    for a,b in zip(pts,pts[1:]):m.tube(a,b,.008,n=4,slot='paint',color=HOSE,caps=False)
def lod1(m):
    m.box(-.035,.035,-.018,0,0,.11,'metal',BRASS,skip='b')
    A=[(math.cos(i*math.pi/3),math.sin(i*math.pi/3)) for i in range(6)]
    for i in range(6):                                                               # the coil stays a ring far away
        (c,s),(d,t)=A[i],A[(i+1)%6];ri,ro=R-.014,R+.014
        quad(m,[(ri*c,-.095,ZC+ri*s),(ro*c,-.095,ZC+ro*s),(ro*d,-.095,ZC+ro*t),(ri*d,-.095,ZC+ri*t)],(0,0,ZC),'paint',HOSE)
