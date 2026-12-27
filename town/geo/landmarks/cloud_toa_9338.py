"""South-facing split-level ranch. USGS spring 2024 planes, Amherst card 279
and south-west exterior photo. West garage set-out and unseen returns inferred.
See out/research/toa-9338.md for evidence and grade checks.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import turned, face, wall, W, bx, q

NAME = 'cloud_toa_9338'
IDS = ['toa-9338']
IVORY, WHITE, SHALE = '#dfded6', '#dedbd1', '#bfb596'
BASE = '#918b80'


def draw(m, b, lod, pieces):
    # Two parallel ridges share the long north plane. The western one
    # rises 43 cm above the other. Clip the returning cheek at the valley.
    north = lambda x,y: 4.78-.49*y
    south = lambda x,y: 5.32+.49*y
    west = lambda x,y: 6.22+.49*y
    shed = lambda x,y: 4.50-.28*y
    rear = lambda x,y: 5.05-.5*abs(x-6.9)
    front = lambda x,y: 4.55-.51*abs(x-1)
    def sheet(path,z):
        top = [(x,y,z(x,y)) for x,y in path]
        bot = [(x,y,h-.14) for x,y,h in top]
        m.poly(top,'roof_asphalt',SHALE)
        m.poly(bot[::-1],'wood',IVORY)
        for i in range(len(top)):
            a,c = path[i-1],path[i]
            if (a[0]==c[0] and a[0] in (-10.53,-6.15,-4.21,-.45,3.06,10.2)
                    or a[1]==c[1] and a[1] in (-6.02,-4.2,3.26,5.22,5.72)):
                m.poly([bot[i-1],bot[i],top[i],top[i-1]],'wood',WHITE)
    rw,rm=-1.46939,-.55102
    valley=lambda x:(4.78-rear(x,0))/.49
    va,vb,vc=map(valley,[3.06,6.9,10.2])
    # East ridge just touches the main ridge. Keep its apex on the junction.
    vc0=max(rm,vb)
    vs=.28/.21
    sheet([(-10.53,-6.02),(-6.15,-6.02),(-6.15,rw),(-10.53,rw)],west)
    sheet([(-10.53,rw),(-6.15,rw),(-6.15,rm),(6.9,rm),
           (3.06,va),(3.06,3.26),(-.45,3.26),(-.45,vs),(-4.21,vs),
           (-4.21,3.26),(-10.53,3.26)],north)
    sheet([(6.9,rm),(10.2,rm),(10.2,vc)],north)
    sheet([(3.06,va),(6.9,vc0),(6.9,5.72),(3.06,5.72)],rear)
    sheet([(6.9,vc0),(10.2,vc),(10.2,5.72),(6.9,5.72)],rear)
    sheet([(-4.21,vs),(-.45,vs),(-.45,5.22),(-4.21,5.22)],shed)
    # Small pediment over the picture window.
    u=(4.55-south(0,-4.2))/.51
    j=(4.55-5.32)/.49
    sheet([(-6.15,-4.2),(1-u,-4.2),(1,j),(1+u,-4.2),
           (10.2,-4.2),(10.2,rm),(-6.15,rm)],south)
    sheet([(1-u,-4.2),(1,-4.2),(1,j)],front)
    sheet([(1,-4.2),(1+u,-4.2),(1,j)],front)
    # Upper cheek faces east between the two roof pitches.
    cheek=[(-6.17,-4.2,south(0,-4.2)-.14),(-6.17,rm,north(0,rm)-.14),
           (-6.17,rw,north(0,rw)),(-6.17,-4.2,west(0,-4.2))]
    # Return beneath the overhanging west rake and close the shed cheeks.
    m.poly([(-6.17,-4.2,3.12),(-5.89,-4.2,3.12),(-5.89,-4.2,4.02),(-6.17,-4.2,4.02)],'wood',WHITE)
    for x in [-4.15,-.51]:
        edge=[(x,vs,north(x,vs)-.14),(x,3.26,north(x,3.26)-.14),(x,3.26,shed(x,3.26)-.14)]
        m.poly(edge if x> -1 else edge[::-1],'wood',IVORY)
    m.poly(cheek,'clapboard',IVORY)

    def win(x,w=1,n=1,sill=1.61,head=2.85):
        return W(x,w,sill,head,bars=(n-1,0),frame=WHITE,depth=.13,head=None,sill=False)
    def side(a,c,profile,ops=(),base=.63,extra=None):
        def panels(f,L):
            low=min(z for _,z in profile)-.14
            q(f,0,L,-1.49,base,0,BASE,'concrete')
            wall(f,L,base,low,IVORY,ops,lod,'clapboard')
            for (l,z),(r,h) in zip(profile,profile[1:]):
                if max(z,h)>.141+low:
                    pts=[(l,0,low),(r,0,low)]
                    if h>low+.141:pts.append((r,0,h-.14))
                    if z>low+.141:pts.append((l,0,z-.14))
                    f.poly(pts,'clapboard',IVORY)
            for o in ops:
                l,r,z,h=[o[k] for k in ('x0','x1','z0','z1')]
                if lod:
                    q(f,l,r,z,h,.041,'#4c514d' if o.get('door') else '#36434a','glass')
                    continue
                for x in [l-.04,r+.04]:
                    bx(f,x-.04,x+.04,0,.055,z,h+.08,WHITE,'wood')
                bx(f,l,r,0,.055,h,h+.08,WHITE,'wood')
                if not o.get('door'):
                    bx(f,l-.09,r+.09,0,.105,z-.06,z,WHITE,'wood')
            if extra:extra(f)
        face(m,a,c,panels)

    def stoop(f):
        # Threshold at x=-1.80. Wide landing and one intermediate tread.
        f.box(3.30,4.88,-1.48,.15,-.1,.631,'concrete','#b2aa9f')
        # Slight crossfall on the toe follows the grade beneath each end.
        first=len(f.v)
        f.extrude([(-1.78,-.09),(-1.48,-.09),(-1.48,.47),(-1.78,.47)],
                  3.48,4.70,'concrete','#a69d91')
        for i,(x,y,z) in enumerate(f.v[first:],first):
            if z==.47 and -1.78<=y<=-1.48:
                f.v[i]=(x,y,z+.045*(x-4.09))
        if lod:return
        bx(f,3.55,4.63,-.165,.07,.635,.68,WHITE,'metal')
        bx(f,3.69,4.49,-.12,-.09,.74,1.61,'#b2ab99','wood')
        for z in (.82,1.21):
            bx(f,3.78,4.40,-.09,-.064,z,z+.31,'#c4bfad','wood')
        bx(f,3.00,3.33,0,.13,1.58,1.8,'#41413a','metal')
        bx(f,2.96,3.37,0,.16,1.8,1.84,'#282723','metal')
        bx(f,3.10,3.24,0,.09,2.1,2.44,'#48423b','metal')
        f.lathe([(.04,2.06),(.079,2.16),(.071,2.38),(.025,2.48)],8,(3.17,-.15),'lit_glass','#eadcb5')
        for x in (6.44,7.34):
            bx(f,x-.05,x+.05,-.12,-.04,1.48,2.82,WHITE,'wood')
    side((-5.89,-3.89),(9.9,-3.89),
         [(x+5.89,max(south(x,-3.89),front(x,0))) for x in (-5.89,-1.30,1,3.30,9.9)],
         [win(1.64,.87),W(4.09,1.02,.64,2.75,door=True,frame=WHITE,leaf='#ada998',depth=.16),
          win(6.89,2.9,3,1.48),win(10.97,.97,1,1.74),win(15,.94,1,1.74)],extra=stoop)
    side((-10.23,-5.72),(-5.89,-5.72),[(0,3.42),(4.34,3.42)],[win(2.14,1.64,2)],.54)
    side((-5.89,-5.72),(-5.89,-3.89),[(0,3.42),(1.83,4.32)],base=.54)
    def garage(f):
        # West-facing lower bay. The apron falls north as well as outward.
        bx(f,1.46,4.54,-.16,.012,-1.14,1.04,'#ada99d','metal_panel')
        for a,b,h,k in [(1.39,3,-1.384,-1.357),(3,4.61,-1.357,-1.325)]:
            f.poly([(a,0,-1.14),(a,-1.8,h),(b,-1.8,k)],'concrete',BASE)
            f.poly([(a,0,-1.14),(b,-1.8,k),(b,0,-1.14)],'concrete',BASE)
        if not lod:
            for i in range(4):
                for j in range(5):
                    x=1.52+i*.75;z=-1.08+j*.42
                    bx(f,x,x+.7,.01,.035,z,z+.36,'#c5c1b7','metal_panel')
    side((-10.23,2.96),(-10.23,-5.72),[(0,north(0,2.96)),(2.96-rw,5.5),(8.68,3.42)],
         [win(2.98,2.45,3),win(7.22,1.48,2)],-1.14,garage)
    side((9.9,-3.89),(9.9,5.42),[(0,3.41),(3.89+rm,5.05),(3.89+valley(9.9),3.58),(9.31,3.58)],base=.94)
    # North returns. Only the roof outline is established here.
    side((9.9,5.42),(3.36,5.42),[(0,3.58),(3,5.08),(6.54,3.31)],base=.94)
    side((3.36,5.42),(3.36,2.96),[(0,3.31),(2.46,3.33)])
    side((3.36,2.96),(-.75,2.96),[(0,3.33),(4.11,3.33)])
    for x,y,t in [(-.75,2.96,4.92),(-3.91,4.92,2.96)]:
        side((x,y),(x,t),[(0,shed(x,y)),(1.96,shed(x,t))])
    side((-.75,4.92),(-3.91,4.92),[(0,3.12),(3.16,3.12)])
    side((-3.91,2.96),(-10.23,2.96),[(0,3.33),(6.32,3.33)])
    # Rainwater returns inferred from the eave breaks.
    if not lod:
        for x,y,bottom in [(-9.9,3.02,-1.21),(-3.73,4.98,.18),(9.73,-3.95,.84),(-5.63,-3.95,.04)]:
            m.box(x-.05,x+.05,y-.055,y+.055,bottom,2.94,'metal',WHITE)
            m.tube((x,y,2.91),(x,y+(.21 if y>0 else -.21),3.06),.063,n=6,slot='metal',color=WHITE)
    m.box(-1.34,-.42,-1.84,-.95,4.29,5.57,'brick','#815841')
    m.box(-1.40,-.36,-1.90,-.89,5.57,5.66,'concrete','#a29788')


draw.angle=11.25
build=turned(draw)
