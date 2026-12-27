"""Shingle ranch. Front gable, paired casements, pipe and outer stack from
town photo. Side-drive entry recess and north fenestration inferred. PV from
2025 orthophoto. The two east-facing gables die into the long ridge slope.
"""
from math import radians
from mesh import Mesh

NAME='cloud_toa_16868'
IDS=['toa-16868']
TRIM='#eeeae3'
SHAKE='#bdbbc0'
ROOF='#5b6277'


def build(b,lod,m,pieces):
    h=Mesh()
    def box(a,b,c,d,z,Z,col=TRIM,mat='paint'):
        h.box(a,b,c,d,z,Z,mat,col)
    def section(coords,y,Y,c,mat):
        f=Mesh()
        f.extrude([(-x,z) for x,z in coords],y,Y,mat,c)
        h.add(f,yaw=radians(90))
    def gable(x):
        return 5.34-.585*abs(x+1.91)
    for x,X in [(-6.32,-1.91),(-1.91,2.24)]:
        a,bz=gable(x),gable(X)
        section([(x,a),(X,bz),(X,bz-.135),(x,a-.135)],-7.23,6.46,ROOF,'roof_asphalt')
        for y in [-7.288,6.46]:
            section([(x,a),(X,bz),(X,bz-.18),(x,a-.18)],y,y+.058,TRIM,'paint')
    section([(-6.025,.31),(-6.025,gable(-6.025)-.13),(-1.91,5.21),(1.95,gable(1.95)-.13),(1.95,.31)],-6.955,6.17,SHAKE,'wall_shingle')
    box(-6.025,1.95,-6.955,6.17,-1.6,.31,'#807c76','block')
    for lo,hi,end,peak in [(-6.955,-1.38,5.19,4.66),(.81,6.17,7.60,4.65)]:
        cy=(lo+hi)/2
        box(1.95,end,lo,hi,-1,.31,'#807c76','block')
        h.extrude([(lo,.31),(hi,.31),(hi,2.96),(cy,peak-.13),(lo,2.96)],1.95,end,'wall_shingle',SHAKE)
        # Fill the triangular cheeks between the two crossing roofs.
        def valley(z):return (5.34-z)/.585-1.91
        for y in (lo-.26,hi+.26):
            p=[(valley(2.94),y,2.94),(end+.28,y,2.94),(end+.28,cy,peak),(valley(peak),cy,peak)]
            if y>cy:p.reverse()
            h.poly(p,'roof_asphalt',ROOF)
            q=[(x,y,z-.135) for x,y,z in p]
            h.poly(q[::-1],'paint',TRIM)
            for j in range(4):
                k=(j+1)%4
                h.poly([p[j],q[j],q[k],p[k]],'paint',TRIM)
        h.extrude([(lo+.006,2.51),(hi-.006,2.51),(hi-.006,2.96),(cy,peak-.13),(lo+.006,2.96)],valley(peak)-.05,1.936,'wall_shingle',SHAKE)
    # Solar modules float above rails on the west pitch.
    for j in range(3):
        for k in range(1 if lod else 5):
            x=-5.76+1.12*j
            y=-.47+1.13*k
            for inset,d,c in [(0,.082,'#979c9d'),(.037,.112,'#262f3a')]:
                a=x+inset
                f=x+1.095-inset
                section([(a,gable(a)+d-.033),(f,gable(f)+d-.033),(f,gable(f)+d),(a,gable(a)+d)],y+inset,y+(5.62 if lod else 1.10)-inset,c,'metal')
    for y in (-.38,2.21,5.06):
        section([(-5.77,gable(-5.77)-.02),(-2.38,gable(-2.38)-.02),(-2.38,gable(-2.38)+.055),(-5.77,gable(-5.77)+.055)],y,y+.06,'#767778','metal')
    box(5.11,5.82,-2.86,-2.18,-.85,5.18,'#777473','block')
    box(5.05,5.89,-2.93,-2.11,5.18,5.31,'#979490','concrete')
    h.tube((.81,-4.35,3.46),(.81,-4.35,5.35),.088,n=8,slot='metal',color='#898b8c')
    box(.69,.93,-4.47,-4.23,5.31,5.39,'#666767','metal')

    def opening(x,y,A,w,z,Z,door=False):
        t=Mesh()
        r=w/2
        def bit(a,b,c,d,e,f,C=TRIM,S='paint'):
            t.box(a,b,c,d,e,f,S,C)
        bit(-r,r,-.033,.02,z,Z,'#543829' if door else '#354043','wood' if door else 'glass')
        for a in [-r-.075,r]:
            bit(a,a+.075,-.137,.012,z,Z+.083)
        bit(-r,r,-.134,.009,Z,Z+.083)
        bit(-r-.09,r+.09,-.16,.009,z-.064,z)
        if door:
            bit(-.35,.35,-.069,-.025,z+1.06,Z-.17,'#a59d88','glass')
            bit(.33,.38,-.133,-.026,z+.84,z+1.02,'#977857','metal')
        elif not lod:
            bit(-.022,.022,-.104,-.024,z,Z)
            for a in [-r+.028,.037]:
                for e in [z+.03,Z-.057]:
                    bit(a,a+r-.063,-.074,-.032,e,e+.027)
        h.add(t,(x,y,0),radians(A))
    for x in (-3.91,.06):
        opening(x,-6.955,0,.81,1.05,2.58)
    opening(-1.92,-6.955,0,.96,.43,2.53,True)
    opening(3.18,-6.955,0,1.26,1.13,2.63)
    opening(5.19,-4.31,90,.945,.36,2.46,True)
    box(5.18,5.37,-5.14,-5.01,1.97,2.2,'#383937','metal')
    for y in (2.19,4.71):
        opening(7.6,y,90,1.27,1.04,2.51)
    for x in (-4.3,-1.75,.57,3.58,6.1):
        opening(x,6.17,180,1.08,1.2,2.54)
    for y in (-5.21,-2.02,1.49,4.35):
        opening(-6.025,y,-90,.99,1.29,2.6)
    for x in (-6.02,5.19):
        box(x-.05,x+.045,-7.02,-6.934,.295,2.78)
    box(-2.13,-1.69,-7.04,-6.95,4.03,4.64,'#494841','metal')
    if not lod:
        for i in range(7):
            box(-2.16,-1.66,-7.095,-7.036,4.05+.084*i,4.08+.084*i)
        for y in (-6.82,6.02):
            box(-6.15,-6.02,y,y+.104,-1.52,2.69)
            box(-6.33,-6.02,y,y+.104,2.69,2.77)
    for j in range(3):
        box(-2.65,-1.19,-8.24-.31*j,-6.955 if not j else -7.93-.31*j,-.62,.37-.16*j,'#948e83','concrete')
    for j in range(1):
        box(5.19 if not j else 6.43,6.49+.31*j,-5.05,-3.57,-.42,.30-.16*j,'#948e83','concrete')
    m.add(h,yaw=radians(28.36))
