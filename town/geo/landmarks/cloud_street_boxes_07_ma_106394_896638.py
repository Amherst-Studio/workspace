"""School Street house.
MEASURED 2024. Asymmetric main gable and two cross wings around a notch.
FOUND https://www.mass.gov/info-details/massgis-data-2023-aerial-imagery
shows pale shingles, twin front dormers and the small eastern porch.
INFERRED two floors. MADE UP elevations, palette and porch carpentry.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(__file__))
from old_campus_common import Mesh, face, wall, W, bx, q, bays, lamp, uv, turned

NAME='cloud_street_boxes_07_ma_106394_896638'
IDS=['ma-106394_896638']
TRIM='#e4dfcb'
WALL='#41726f'
ROOF='#99988e'
DOOR='#aa4927'


def roof(m,a,b,section,ends=(True,True),turn=False):
    """Extrude the two slopes with closed soffit and fascia.
    Section is given at wall lines. Extend the rake past each wall."""
    f=Mesh()
    left,peak,right=section
    def extend(p):
        t=.38/abs(p[0]-peak[0])
        return tuple(x+t*(x-y) for x,y in zip(p,peak))
    l,r=extend(left),extend(right)
    outline=[l,peak,r]
    lo,hi=a-.38,b+.38
    f.extrude(outline+[(y,z-.16) for y,z in outline[::-1]],lo,hi,"wood",TRIM)
    for i in (3,4):
        idx,_,_,smooth=f.f[i]
        f.f[i]=(idx,"roof_asphalt",ROOF,smooth)
    for x,sign,close in [(a,-1,ends[0]),(b,1,ends[1])]:
        if close:
            points=[(x,left[0],5.50),(x,right[0],5.50),(x,*right),(x,*peak),(x,*left)]
            f.poly(points[::sign],'clapboard',WALL)
    m.add(f,yaw=math.pi/2 if turn else 0)


def draw(m,b,lod,pieces):
    r=uv(b['ring'],draw.angle)
    def side(a,t,h,n,door=None):
        def facade(f,L):
            openings=[]
            for j,x in enumerate(bays(L,n) if n else ()):
                for floor in range(2):
                    if not floor and j==door:
                        openings.append(W(x,1.08,.12,2.25,door=True,leaf=DOOR,frame=TRIM))
                        if not lod:
                            lamp(f,x+.81,1.96)
                            for s in (-1,1):
                                bx(f,x+s*.49-.045,x+s*.49+.045,-.33,-.01,.12,2.3,TRIM,'wood','')
                            bx(f,x-.65,x+.65,0,.56,-.3,.12,'#9e9682','concrete','')
                    else:
                        z=.81+2.64*floor
                        w=1.04 if L/n>1.6 else .83
                        openings.append(W(x,w,z,z+1.42,bars=(1,1),frame=TRIM,
                                          depth=.16,head=None,glass=('#34484b','#394040')[j%2]))
            wall(f,L,-1.2,h,WALL,openings,lod,'clapboard')
            if not lod:
                for x in (() if door==0 and n==2 else (0,L-.13)):
                    q(f,x,x+.13,.1,h-.15,.009,TRIM,'wood')
                q(f,0,L,-1.2,.28,.012,'#877f6f','stone')
        face(m,a,t,facade)
    # The front porch is open. The main wall continues behind its posts.
    side(r[13],r[14],6.93,3)
    side(r[14],r[17],6.93,2,0)
    side(r[17],r[0],6.93,2)
    for i,n in [(0,3),(1,0),(2,2),(3,1),(4,0),(5,2),(6,2),
                (7,1),(8,2),(9,2),(10,2),(11,0),(12,3)]:
        side(r[i],r[i+1],5.5,n,0 if i==8 else None)
    roof(m,-8.42,7.38,[(-6.61,6.96),(-3.43,8.89),(1.82,5.56)],turn=True)
    roof(m,-7.69,.98,[(1.57,5.66),(3.58,7.22),(6.32,5.58)],(True,False))
    roof(m,-7.38,.98,[(-7.12,5.6),(-4.74,7.31),(-1.89,5.58)],(True,False))
    # Short north extension. The shed tucks into the north cross gable.
    m.extrude([(4.9,6.28),(8.7,5.52),(8.7,5.35),(4.9,6.11)],-6.54,-1.85,'roof_asphalt',ROOF)
    for x,sign in [(-6.18,-1),(-2.24,1)]:
        m.poly([(x,5,5.45),(x,8.34,5.45),(x,8.34,5.59),(x,5,6.26)][::sign],'clapboard',WALL)
    for y in (-3.16,2.69):
        roof(m,3.94,6.59,[(y-1.3,7.59),(y,8.68),(y+1.3,7.59)],(False,False))
        for v,sign in [(y-1.3,1),(y+1.3,-1)]:
            m.poly([(4,v,6.8),(6.59,v,6.8),(6.59,v,7.59),(4,v,7.59)][::sign],'wall_shingle',WALL)
        face(m,(6.59,y-1.3),(6.59,y+1.3),lambda f,L:wall(f,L,6.8,7.59,WALL,
             [W(1.3,1.1,7.02,7.53,bars=(2,0),head=None,sill=False,frame=TRIM)],lod,'wall_shingle'))
        m.poly([(6.59,y-1.3,7.59),(6.59,y+1.3,7.59),(6.59,y,8.68)],'wall_shingle',WALL)
    # Porch eave, shallow fall outward and a two-bay balustrade.
    porch=Mesh()
    porch.extrude([(-9.83,3.12),(-6.52,3.45),(-6.52,3.24),(-9.83,2.91)],-1.61,3.62,'roof_seam','#687875')
    m.add(porch,yaw=math.pi/2)
    m.box(6.61,9.45,-1.23,3.24,-.45,.115,'wood','#817362')
    for y in (-1.08,1,3.09):
        m.box(9.22,9.39,y-.11,y+.11,.11,3.12,'wood',TRIM)
        m.box(9.16,9.45,y-.14,y+.14,.12,.39,'wood','#b7af98')
    for y in (-1.11,3.1):
        m.box(6.61,9.29,y-.055,y+.055,.94,1.04,"wood",TRIM)
        if not lod:
            for x in bays(2.64,14):
                m.box(6.6+x,6.64+x,y-.02,y+.02,.115,.96,"wood",TRIM)
    m.box(9.23,9.38,1,3.1,.94,1.04,'wood',TRIM)
    if not lod:
        for y in bays(1.92,11):
            m.box(9.28,9.33,1.08+y,1.12+y,.115,.96,'wood',TRIM)


draw.angle=19.005
build=turned(draw)
