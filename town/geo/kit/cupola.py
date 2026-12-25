# Square louvred cupola with a seamed pyramidal cap and an arrow vane. Centred on x=y=0; z=0 is the ridge it sits on.
import math,sys
from mesh import Mesh
NAME='cupola';SIZE=(1.1,3.2);KIND='dormer'
SEAM='#64877a';DARK='#1c211f';IRON='#2a2b2d';GILT='#b08d45'
def sq(h,z):return[(-h,-h,z),(h,-h,z),(h,h,z),(-h,h,z)]
def band(m,h0,z0,h1,z1,slot,color):
    A,B=sq(h0,z0),sq(h1,z1)
    for i in range(4):
        j=(i+1)%4;m.poly([A[i],A[j],B[j],B[i]],slot,color)
def side(detail):
    """One louvred face (facing -Y)."""
    s=Mesh()
    if detail:
        s.poly([(-.32,-.37,.62),(.32,-.37,.62),(.32,-.37,1.42),(-.32,-.37,1.42)],'paint',DARK)
        for i in range(7):
            z=.63+i*.116
            s.poly([(-.32,-.455,z),(.32,-.455,z),(.32,-.375,z+.075),(-.32,-.375,z+.075)],'paint','trim')     # weather face
            s.poly([(-.32,-.455,z-.022),(.32,-.455,z-.022),(.32,-.455,z),(-.32,-.455,z)],'paint','trim')     # nose
        s.box(-.32,.32,-.465,-.38,1.41,1.52,'paint','trim',skip='blr')
        s.box(-.32,.32,-.465,-.38,.55,.625,'paint','trim',skip='blr')
    else:
        s.poly([(-.32,-.45,.55),(.32,-.45,.55),(.32,-.45,1.52),(-.32,-.45,1.52)],'paint','#cfd2ce')
        s.poly([(-.32,-.456,.92),(.32,-.456,.92),(.32,-.456,1.14),(-.32,-.456,1.14)],'paint','#8f938f')
    return s
def body(m,detail):
    m.box(-.55,.55,-.55,.55,-.6,.42,'clapboard','trim',skip='du')
    band(m,.60,.42,.60,.50,'paint','trim');band(m,.55,.42,.60,.42,'paint','trim');band(m,.60,.50,.47,.55,'paint','trim')
    for i in range(4):m.add(side(detail),yaw=i*math.pi/2)
    for x in(-1,1):
        for y in(-1,1):m.box(x*.32,x*.47,y*.32,y*.47,.55,1.52,'paint','trim',skip='du')
    band(m,.47,1.52,.62,1.52,'paint','trim');band(m,.62,1.52,.66,1.66,'paint','trim')     # cornice
    m.poly(sq(.66,1.66),'roof_seam',SEAM)
    A=sq(.63,1.67);apex=(0,0,2.40)
    for i in range(4):m.poly([A[i],A[(i+1)%4],apex],'roof_seam',SEAM)
def lod0(m):
    body(m,True)
    for i in range(4):
        r=Mesh()
        r.tube((-.63,-.63,1.675),(0,0,2.41),.02,n=4,slot='roof_seam',color=SEAM,caps=False)
        for t in(-.30,0,.30):     # standing seams running up the face
            f=1-abs(t)/.63;r.tube((t,-.632,1.675),(t,-.632*(1-f),1.67+.73*f),.011,n=3,slot='roof_seam',color=SEAM,caps=False)
        m.add(r,yaw=i*math.pi/2)
    m.tube((0,0,2.36),(0,0,3.14),.014,n=6,slot='metal',color=IRON)
    m.lathe([(0,2.42),(.07,2.47),(.075,2.51),(.05,2.55),(0,2.57)],n=8,slot='metal',color=GILT)
    for a,b in(((-.22,0),(.22,0)),((0,-.22),(0,.22))):m.tube((*a,2.72),(*b,2.72),.009,n=4,slot='metal',color=IRON)
    m.tube((-.36,0,2.98),(.30,0,2.98),.013,n=4,slot='metal',color=GILT)
    for y,flip in((-.008,False),(.008,True)):     # head and tail plates, both sides
        for p in([(.30,2.90),(.46,2.98),(.30,3.06)],[(-.44,2.88),(-.24,2.95),(-.24,3.01),(-.44,3.08),(-.37,2.98)]):
            q=[(x,y,z) for x,z in p];m.poly(q[::-1] if flip else q,'metal',GILT)
def lod1(m):
    body(m,False)
    m.tube((0,0,2.36),(0,0,3.14),.02,n=3,slot='metal',color=IRON,caps=False)
    q=[(-.42,0,2.94),(.45,0,2.94),(.45,0,3.02),(-.42,0,3.02)]
    m.poly(q,'metal',GILT);m.poly(q[::-1],'metal',GILT)
