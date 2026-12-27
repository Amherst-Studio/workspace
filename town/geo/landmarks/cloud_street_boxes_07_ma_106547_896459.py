"""Fort Hill corner, Northampton.
MEASURED 2024 flat roof with a shallow fall to the middle, raised flues.
FOUND https://www.mass.gov/info-details/massgis-data-2023-aerial-imagery
confirms charcoal roof, curb cut and front walk on South Street.
INFERRED four floors. MADE UP all elevations and material choices.
"""
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from old_campus_common import face, wall, W, bx, bays, offset, lamp, uv, turned, q

NAME='cloud_street_boxes_07_ma_106547_896459'
IDS=['ma-106547_896459']
STONE='#c9b99c'
GREEN='#244540'


def draw(m,b,lod,pieces):
    r=uv(b['ring'],draw.angle)
    deck=12.83
    m.poly([(*p,deck) for p in r],'roof_membrane','#484949')
    for i,a in enumerate(r):
        t=r[(i+1)%len(r)]
        def elevation(f,L):
            n=[1,1,4,1,1,2,1,1,7,3][i]
            openings=[]
            for j,x in enumerate(bays(L,n)):
                for k in range(4):
                    if k==0 and (i,j) in ((8,4),(2,2)):
                        openings.append(W(x,1.29,.11,2.76,door=True,leaf=GREEN,frame=STONE))
                        bx(f,x-1.15,x+1.15,0,1.16,2.88,3.07,GREEN,'metal','')
                        if not lod:
                            bx(f,x-1.02,x+1.02,0,1.32,-.32,.11,STONE,'stone','')
                            for s in [-1,1]:
                                lamp(f,x+s*.94,2.07)
                                f.tube((x+s*.95,0,3.46),(x+s*.95,-1,3.04),.026,
                                       n=6,slot='metal',color=GREEN)
                                bx(f,x+s*.59-.05,x+s*.59+.05,-.34,-.025,.11,2.76,STONE)
                            bx(f,x-.41,x-.11,-.31,-.24,2.06,2.13,'#ac985a','metal','')
                        continue
                    z=.77+3.02*k
                    openings.append(W(x,1.46 if i in (0,4,7,9) else 1.07,z,z+1.85,
                                      bars=(1,2) if i!=2 else (0,1),frame='#e1d4ba',
                                      glass=('#30414a','#39484a')[(j+k)%2]))
            wall(f,L,-1.2,deck,('#8e4833','#904e39','#85442f')[i%3],openings,lod)
            if not lod:
                for z,d,h,col in [(3.13,.075,.12,STONE),(12.07,.11,.15,STONE),
                                  (12.29,.19,.34,GREEN),(12.64,.29,.18,STONE)]:
                    edge=offset(r,d)
                    c,e=edge[i],edge[(i+1)%len(r)]
                    slot='stone' if col==STONE else 'metal'
                    m.poly([(*c,z),(*e,z),(*e,z+h),(*c,z+h)],slot,col)
                    m.poly([(*c,z+h),(*e,z+h),(*t,z+h),(*a,z+h)],slot,col)
                    m.poly([(*a,z),(*t,z),(*e,z),(*c,z)],slot,col)
                for x in bays(L,round(L/.54),.27):
                    bx(f,x-.08,x+.08,.18,.245,12.36,12.61,'#637465','metal')
                if i==2:
                    for k in range(3):
                        x=.21+k*.29
                        q(f,x-.12,x+.12,.5,1.17,.012,'#717676','metal')
                        for j in range(6):
                            q(f,x-.1,x+.1,.56+.09*j,.59+.09*j,.025,'#383939','metal')
        face(m,a,t,elevation)
    for x,y in [(2.55,3.45),(-.83,-1.65),(6.27,-1.54)]:
        m.box(x-.44,x+.44,y-.3,y+.3,12.76,14.45,'brick','#80432f')
        m.box(x-.53,x+.53,y-.38,y+.38,14.45,14.62,'stone',STONE)
    for x in (-3.3,1.1,5.3):
        m.box(x-.67,x+.67,.22,1.52,12.78,13.12,'metal',GREEN)
        m.box(x-.59,x+.59,.3,1.44,13.12,13.19,'glass','#647579')


draw.angle=71.418
build=turned(draw)
