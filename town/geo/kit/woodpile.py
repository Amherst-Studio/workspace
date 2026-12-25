# Split firewood, 2.2 m long, four rows of logs 0.42 m deep on a pallet, under a small shed roof on two posts. The stack's back is against the wall at y=0; z=0 is the ground. the log ends are six-sided.
import math
NAME='woodpile';SIZE=(2.4,1.62);KIND='unit'
LOG=['#8a6a48','#7d5f3f','#977553','#6f5538']
PAL='#8c6d4c';POST='#6e5236';ROOF='#4b4f53';D=.42
def roof(m):
    m.extrude([(0,1.62),(-.6,1.46),(-.6,1.42),(0,1.58)],-1.2,1.2,'roof_asphalt',ROOF)
def posts(m):
    for s in(-1,1):m.box(s*1.06,s*1.12,-.58,-.52,0,1.45,'wood',POST,skip='b')
def lod0(m):
    m.box(-1.1,1.1,-D,0,0,.10,'wood',PAL,skip='b')                          # pallet
    m.box(-1.1,1.1,-D+.05,0,.105,1.09,'wood','#3b2d1f',skip='d')            # dark gaps behind the log ends
    w=2.2/10
    for r in range(4):
        cz=.105+r*.245+.123
        for i in range(10 if r%2==0 else 9):
            cx=-1.1+w*(i+.5+(r%2)*.5);k=(i*3+r*5)%7
            rx=w/2-.004-.006*(k%3);rz=.121-.005*(k%2);t0=.25*k
            P=[(cx+rx*math.cos(t0+j*math.pi/3),cz+rz*math.sin(t0+j*math.pi/3)) for j in range(6)]
            y=-D-.004*(k%4)                                                  # ends sit unevenly
            m.poly([(x,y,z) for x,z in P],'wood',LOG[(i+r*2)%4])
            for j in range(6):
                (x0,z0),(x1,z1)=P[j],P[(j+1)%6];m.poly([(x0,-D+.05,z0),(x1,-D+.05,z1),(x1,y,z1),(x0,y,z0)],'wood','#4a3724')
    roof(m);posts(m)
def lod1(m):
    m.box(-1.1,1.1,-D,0,0,.10,'wood',PAL,skip='b')
    m.box(-1.1,1.1,-D,0,.105,1.09,'wood','#735638',skip='b')
    roof(m);posts(m)
