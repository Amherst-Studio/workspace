"""Masonic Street telephone exchange.
MEASURED 2024 roof deck, stair and mechanical banks.
FOUND https://www.co-buildings.com/ma/413/ photographs 3–5, west entry and south mural.
INFERRED retained sign. MADE UP north and east openings and abstract mural.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from cloud_street_boxes_05_ma_106410_897109 import (
    Mesh, roof, slope, flat, wall, np, math, CREAM, INK, sign, width)

NAME = 'cloud_street_boxes_05_ma_106620_897084'
IDS = ['ma-106620_897084']

BRICK = '#bc8f69'
STONE = '#d6cab6'


def build(b,lod,m,pieces):
    r = np.array(b['ring'])
    roof(m,r,[flat(10.68)],10.45,BRICK,'#918678','roof_membrane')
    for j,(a,c) in enumerate(zip(r,np.roll(r,-1,axis=0))):
        dx,dy=c-a
        length=math.hypot(dx,dy)
        f=Mesh()
        def face(x,X,z,Z,slot,col,y=0):
            f.poly([(x,y,z),(X,y,z),(X,y,Z),(x,y,Z)],slot,col)
        def bay(x,X,levels,n=1,door=-1):
            wall(f,lod,(x,0),(X,0),9.28,n,levels,'brick',BRICK,STONE,'#958e79',door,entry=STONE,span=.32,panes=4)
        if j==2:
            # Street elevation, offset portal and three groups of steel sash.
            bay(0,5.55,[(.1,3.21),(6.61,8.56)],door=0)
            bay(5.55,9.15,[],0)
            bay(9.15,14.65,[(1.86,4.01),(6.61,8.56)])
            bay(14.65,17.5,[],0)
            bay(17.5,23.05,[(1.86,4.01),(6.61,8.56)])
            bay(23.05,length,[],0)
            # Recess the field behind the applied stone surrounds.
            for idx,slot,_,_ in f.f:
                if slot=='brick':
                    for k in idx:
                        x,y,z=f.v[k]
                        f.v[k]=(x,.045,z)
            for x in (2.775,11.9,20.275):
                for z in ([8.56] if x<3 else [4.01,8.56]):
                    f.poly([(x-.96,0,z),(x+.96,0,z),(x+1.16,0,z+.32),(x-1.16,0,z+.32)],'stone',STONE)
            for x,sgn in [(0,1),(length,-1)]:
                f.poly([(x,0,.085),(x,.045,.085),(x,.045,9.28),(x,0,9.28)][::sgn],'brick',BRICK)
            for z,sgn in [(.085,1),(9.28,-1)]:
                f.poly([(0,0,z),(length,0,z),(length,.045,z),(0,.045,z)][::sgn],'brick',BRICK)
            if not lod:
                for x in (2.07,2.85):
                    face(x,x+.63,.55,2.09,'metal_panel',CREAM,.022)
                f.box(2.90,2.95,.004,.03,.88,1.38,'metal',INK)
            # Cut out the stonework and sign panel in the masonry.
            f.f=[face for face in f.f if not (face[1]=='brick' and
                 max(f.v[k][0] for k in face[0])<=5.56 and min(f.v[k][2] for k in face[0])==3.21)]
            face(0,5.55,3.21,6.61,'brick',BRICK,.045)
            for x in (1.29,3.93):
                f.box(x,x+.33,0,.13,.09,3.22,'stone',STONE,skip='b')
            f.poly([(1.29,0,3.22),(4.26,0,3.22),(4.26,0,3.83),(2.775,0,4.46),(1.29,0,3.83)],'stone',STONE)
            f.box(1.26,4.29,.031,.045,4.65,6.35,'metal_panel',INK,skip='b')
            sign(f,'VERIZON',2.775,.031,5.19,.46,depth=.014,color=CREAM,lod=lod)
        elif j==3:
            face(0,length,-1.2,2.65,'concrete','#b1ada4')
            # Abstract valley panorama in the painted wall's palette.
            path=[(0,7.4),(6,7.8),(11,7.3),(19,7.55),(28,6.9),(35,7.4),(length,7.15)]
            for (x,z),(X,Z) in zip(path,path[1:]):
                for low,high,col in [((2.65,2.65),(z-2,Z-2),'#ac907b'),((z-2,Z-2),(z-.6,Z-.6),'#758376'),((z-.6,Z-.6),(z,Z),'#496e70'),((z,Z),(9.28,9.28),'#799dac')]:
                    f.poly([(x,0,low[0]),(X,0,low[1]),(X,0,high[1]),(x,0,high[0])],'paint',col)
        else:
            n={6:3,9:3,12:1,14:1}.get(j,0)
            bay(0,length,[(1.1,3.42),(6.6,8.36)],n,1 if j==6 else -1)
        face(0,length,9.28,9.55,'stone',STONE)
        face(0,length,9.55,10.45,'brick',BRICK)
        if length>.55:
            f.box(.08,length-.08,.015,.21,10.66,11.03,'metal','#928e81',skip='d')
        m.add(f,(*a,0),math.atan2(dy,dx))
    m.box(-15.6,-8.25,4.45,11.26,10.65,13.98,'brick',BRICK,skip='d')
    for x,y,w,d in [(-18.2,t,2.3,3.48) for t in (-6.8,-2.65,1.6)]+[(-14.49,-6.8,2.5,3.3),(-3,0,4.5,2.2),(-5.4,6.55,2.9,2.9)]:
        m.box(x-w/2,x+w/2,y-d/2,y+d/2,10.6,12.02,'metal_panel','#bdbcb2',skip='d')
        if not lod:
            for k in (-1,1):
                Y=y+k*.24*d
                m.tube((x,Y,12),(x,Y,12.11),min(.59,d*.205),n=16,slot='metal',color=INK)
                m.tube((x,Y,12.09),(x,Y,12.16),.18,n=8,slot='metal',color=STONE)
