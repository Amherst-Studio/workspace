"""Wanczyk eastern growing house. See out/research/ma-110661_899787.md.
Measured pointed, slightly bowed cross section and longitudinal fall.
White film and open north portal from the nursery About aerial.
End framing, fastenings and south closure inferred.
"""
from mesh import Mesh

NAME = 'wanczyk_east_gothic'
IDS = ['ma-110661_899787']


def build(b, lod, m, pieces):
    skin = '#f7f8f4'
    steel = '#afb3ac'
    base = '#626054'
    house = Mesh()
    # Measured transect. The ridge sits east of the footprint centre.
    arc = [(-4.89,1.60),(-4.0,2.17),(-3,2.81),(-1.5,3.67),
           (-.4,4.27),(.19,4.55),(.57,4.43),(1.6,3.92),
           (3,3.23),(4,2.69),(4.89,2.02)]
    def pt(x,y,z):
        return x,y,z-.009*y
    def run(a,c,slot,col):
        house.poly([pt(*p) for p in [(a[0],-22.13,a[1]),(c[0],-22.13,c[1]),
                                      (c[0],22.13,c[1]),(a[0],22.13,a[1])]],slot,col)
    for a,c in zip(arc,arc[1:]):
        run(a,c,'roof_membrane',skin)
    run((-4.89,-.48),arc[0],'paint','#fffcf7')
    run(arc[-1],(4.89,-.48),'paint','#f9f8f3')
    for side in (-1,1):
        x=4.89*side
        for z,r,col in [(-.26,.08,base),(.06,.052,steel),(1.4,.072,'#d1d3cb')]:
            house.tube(pt(x,-22.16,z),pt(x,22.16,z),r,n=8,slot='metal' if r==.052 else 'paint',color=col)
        if not lod:
            for j in range(25):
                y=-22.06+44.12*j/24
                house.box(x-.04,x+.04,y-.032,y+.032,-.60,1.4-.009*y,'metal',steel)
    for s in (-1,1):
        y=s*22.13
        # End curtain around a tall central opening
        path=[(-4.89,-.48),*arc,(4.89,-.48),(1.92,-.48),
              (1.92,3.05),(-1.92,3.05),(-1.92,-.48)]
        house.poly([pt(x,y,z) for x,z in path[::s]],'paint','#bdbfb7')
        # Wheel paths sampled at the outside lip. Carry the crossfall inside,
        # easing it over the long north recess. Both LODs use the same slab.
        levels=(-.409,-.399,-.380) if s>0 else (-.179,-.164,-.052)
        for x in (-1.92,1.92):
            house.box(x-.085,x+.085,y-.145,y+.145,-.59,3.13-.009*y,'wood',base)
        house.box(-2.01,2.01,y-.15,y+.15,3.04-.009*y,3.18-.009*y,'wood','#867c68')
        for k,x in enumerate((-1.86,0)):
            start=len(house.v)
            house.box(x,x+1.86,y-s*1.99 if s>0 else y+.22,y+s*.19,
                      -.63,0,'concrete','#868478',skip='r' if k==0 else 'l')
            for idx in range(start,len(house.v)):
                u,v,h=house.v[idx]
                if h==0:
                    h=levels[k+int(u>x)]+(.042 if s>0 and v<y else 0)
                    house.v[idx]=(u,v,h)
        if s>0:
            # shadowed drive-in recess with folded sides
            house.box(-1.92,1.92,y-2.2,y-1.98,-.56,3.08,'wood','#343831')
            for x in (-1.87,1.87):
                house.box(x-.05,x+.05,y-2.04,y-.11,-.57,2.9,'wood','#504f43')
            house.box(-1.89,1.89,y-2.04,y-.1,2.83,2.91,'wood',base)
        else:
            house.box(-1.91,1.91,y+.10,y+.18,-.3,3.25,'paint','#b6c2c1')
            for x in (-1.8,0,1.8):
                house.box(x-.036,x+.036,y+.035,y+.105,-.25,3.24,'metal',steel)
        if not lod:
            for a,c in zip(arc,arc[1:]):
                house.tube(pt(a[0],y,a[1]),pt(c[0],y,c[1]),.055,n=8,slot='paint',color='#c4c4b8')
            for x in (-3.2,3.2):
                house.box(x-.05,x+.05,y-.07,y+.07,-.55,2.58-.009*y,'wood','#88816f')
            for x in (-1.92,1.92):
                for z in (.54,1.86,2.69):
                    house.tube((x,y,z),(x,y+s*.17,z),.036,n=6,slot='metal',color=steel)
    # Map end corners to the surveyed quadrilateral
    def place(p):
        x,y,z=p
        u,v=x/9.78+.5,y/44.26+.5
        w=((1-u)*(1-v),u*(1-v),u*v,(1-u)*v)
        return (*[sum(a*r[i] for a,r in zip(w,b['ring'])) for i in (0,1)],z)
    house.v=list(map(place,house.v))
    m.add(house)
