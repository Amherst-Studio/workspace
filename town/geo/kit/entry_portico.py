# Pedimented entrance portico, 4.8 wide and 5.2 tall: four Tuscan columns on a granite platform, two pilasters, full entablature. Wall at y=0.
import numpy as np
NAME='entry_portico';SIZE=(4.8,5.2);KIND='porch'
GR='#9d9a93';ROOF='#474a4e'
CX=(-1.98,-.82,.82,1.98);CY=-1.6;FL=.16
ZA,ZF,ZC=3.72,3.9,4.2        # architrave, frieze, cornice bottoms
ZE=4.36;APEX=5.2;HW=2.4;YF=-2.1
def column(m,x):
    m.box(x-.25,x+.25,CY-.25,CY+.25,FL,FL+.1,'paint','trim',skip='d')
    m.lathe([(.23,FL+.1),(.245,FL+.15),(.2,FL+.21),(.2,1.4),(.165,3.47),(.185,3.5),(.165,3.53),(.17,3.57),(.23,3.63)],n=12,center=(x,CY))
    m.box(x-.245,x+.245,CY-.245,CY+.245,3.63,ZA,'paint','trim')
def band(m,hw,yf,z0,z1,skip='b'):m.box(-hw,hw,yf,0,z0,z1,'paint','trim',skip=skip)
def pediment(m,full=True):
    ye=YF+.14
    # tympanum, set back behind the raking cornice
    m.poly([(-HW+.2,ye+.06,ZE),(HW-.2,ye+.06,ZE),(0,ye+.06,APEX-.2)],'paint','trim')
    t=.17
    for s in(-1,1):
        o0,o1=(s*HW,ZE),(0,APEX);i0,i1=(s*HW,ZE-.001),(0,APEX-t)
        lo=(s*(HW-t*HW/(APEX-ZE)),ZE)
        q=[lo,o0,o1,i1] if s>0 else [o0,lo,i1,o1]
        m.poly([(x,YF,z) for x,z in q],'paint','trim')                                     # raking fascia
        a,b=(i1,lo) if s>0 else (lo,i1)                                                    # its underside
        m.poly([(a[0],ye+.06,a[1]),(a[0],YF,a[1]),(b[0],YF,b[1]),(b[0],ye+.06,b[1])],'paint','trim')
        r=[(s*HW,YF,ZE),(s*HW,0,ZE),(0,0,APEX),(0,YF,APEX)]
        m.poly(r if s>0 else r[::-1],'roof_asphalt',ROOF)
def lod0(m):
    m.box(-2.36,2.36,-1.96,0,0,FL,'stone',GR,skip='bd')
    for x in CX:column(m,x)
    for x in(CX[0],CX[3]):                                                                  # pilasters on the wall
        m.box(x-.17,x+.17,-.09,0,FL,3.63,'paint','trim',skip='bdu')
        m.box(x-.22,x+.22,-.12,0,3.63,ZA,'paint','trim',skip='bu')
        m.box(x-.21,x+.21,-.12,0,FL,FL+.2,'paint','trim',skip='bd')
    yf=CY-.19
    # entablature as a hollow beam round a recessed ceiling
    for s in(-1,1):m.box(s*1.82,s*2.17,yf+.35,0,ZA,ZF,'paint','trim',skip='fbu')
    m.box(-2.17,2.17,yf,yf+.35,ZA,ZF,'paint','trim',skip='u')
    m.poly([(-1.82,0,ZA+.12),(1.82,0,ZA+.12),(1.82,yf+.35,ZA+.12),(-1.82,yf+.35,ZA+.12)],'paint','trim')
    band(m,2.2,yf-.03,ZF,ZF+.05,'bu')                                                        # taenia
    band(m,2.17,yf,ZF+.05,ZC,'bud')                                                          # frieze
    band(m,2.26,yf-.09,ZC,ZC+.07,'bu')                                                       # bed mould
    band(m,HW,YF,ZC+.07,ZE)                                                                  # corona
    pediment(m)
def lod1(m):
    m.box(-2.36,2.36,-1.96,0,0,FL,'stone',GR,skip='bd')
    for x in CX:
        m.lathe([(.2,FL),(.165,ZA)],n=5,center=(x,CY),smooth=True)
    band(m,2.17,CY-.19,ZA,ZC,'bu')
    band(m,HW,YF,ZC,ZE,'b')
    m.poly([(-HW,YF,ZE),(HW,YF,ZE),(0,YF,APEX)],'paint','trim')
    for s in(-1,1):
        r=[(s*HW,YF,ZE),(s*HW,0,ZE),(0,0,APEX),(0,YF,APEX)]
        m.poly(r if s>0 else r[::-1],'roof_asphalt',ROOF)
