"""Triangle Street bank and offices.
MEASURED B24 membrane fall and drive canopy, stepped plan and rooftop units.
FOUND Amherst assessor oblique gis.amherstma.gov/images/cards/248.pdf.
INFERRED group sizes in shade. MADE UP rear counter, lights and door detailing.
"""
import math
import numpy as np
from mesh import Mesh

NAME='cloud_toa_10168'
IDS=['toa-10168']
BRICK='#e7d7c8'
FRAME='#dfded7'
GLASS='#283639'
CAP='#444745'
RUBBER='#383c40'


def build(b,lod,m,pieces):
    a=math.radians(-43.85)
    c,s=math.cos(a),math.sin(a)
    p=np.array(b['ring'])@[[c,-s],[s,c]]
    q=Mesh()
    # Keep the drive canopy separate from the conditioned footprint.
    p[1]=[-18.8,8.92]
    plan=np.delete(p,2,0)
    def z(y):return 3.515-.014*y
    q.poly([(x,y,z(y)) for x,y in plan],'roof_membrane',RUBBER)
    for i in (0,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17):
        l,r=p[i],p[(i+1)%len(p)]
        if i==3:l=p[1]
        dx,dy=r-l
        L=math.hypot(dx,dy)
        w=Mesh()
        def sheet(u,v,lo,hi,d,slot,col):
            w.poly([(u,d,lo),(v,d,lo),(v,d,hi),(u,d,hi)],slot,col)
        street=4<=i<=10
        sheet(0,L,-.55,.11,0,'concrete','#99958a')
        sheet(0,L,.11,2.92,0,'brick',BRICK if i%3 else '#e2d0c0')
        w.poly([(0,0,2.92),(L,0,2.92),(L,0,z(r[1])),(0,0,z(l[1]))],'metal_panel',CAP)
        w.box(-.065 if street else 0,L+.065 if street else L,-.41 if street else -.12,.08,2.81,3.13,'paint',FRAME)
        if not lod:
            w.box(-.068 if street else 0,L+.068 if street else L,-.444 if street else -.14,.05,3.12,3.19,'metal',CAP)
        def opening(u,width,count,door=False,level=-.085):
            left,right=u-width/2,u+width/2
            bottom=level if door else .60
            head=2.36
            sheet(left,right,bottom,head,-.023,'glass',GLASS)
            w.box(left-.07,right+.07,-.19,.015,head,head+.114,'paint',FRAME)
            if door:
                w.box(left-.12,right+.12,-.36,.03,level-.41,level,'concrete','#bcb5a8')
            else:
                w.box(left-.105,right+.105,-.23,.011,bottom-.096,bottom,'stone',FRAME)
            for j in range(count+1):
                x=left+j*width/count
                w.box(x-.047,x+.047,-.164,.024,bottom-.03,head+.045,'paint',FRAME)
            if lod:return
            if door:
                w.box(left,right,-.139,-.014,level+2.06,level+2.15,'paint',FRAME)
                w.box(left,right,-.15,-.012,level+.01,level+.21,'metal_panel',FRAME)
                for x in ([u-.13,u+.13] if count==2 else [right-.19]):
                    w.box(x-.023,x+.023,-.24,-.018,.75,1.19,'metal','#c4bba4')
                w.box(left+.07,left+.46,-.181,-.013,level+1.97,level+2.05,'metal',CAP)
                w.box(left-.28,left-.12,-.09,-.009,.85,1.1,'metal',CAP)
            else:
                for h in (1.45,2.04):
                    w.box(left,right,-.115,-.009,h,h+.057,'paint',FRAME)
                for j in range(count):
                    x=left+(j+.5)*width/count
                    w.box(x-.019,x+.019,-.093,-.006,bottom,head,'paint',FRAME)
        if i==4:
            opening(1.54,1.96,2,True,-.09)
            opening(4.66,2.97,3)
        elif i in (5,7,9):
            opening(L*.49,L-.79,3)
        elif i==6:
            opening(1.38,1.92,2,True,.044)
            opening(4.31,2.36,2)
        elif i==8:
            opening(2.84,4.18,4)
        elif i==10:
            opening(3.06,4.31,5)
            opening(6.87,1.97,2,True,-.065)
            opening(8.75,.75,1)
        elif i==11:
            w.box(.57,4.43,-.085,.03,.43,2.54,'paint',FRAME)
            for x in [5.92,8.1,10.39]:opening(x,1.26,1)
        elif i==3:
            opening(2.03,2.38,2)
            opening(10.41,2.69,2)
        elif i in (12,14,16):
            opening(2.1,2.8,3)
            opening(L-1.91,1.72,2,True,{12:-.046,14:.061,16:-.027}[i])
        elif i==0:
            opening(2.35,2.99,3)
            opening(7.24,1.84,2,True,-.121)
        if not lod and i in [4,6,10,12,14,16,0]:
            x=.21
            w.box(x-.09,x+.09,-.17,.025,2.26,2.55,'metal',CAP)
            w.box(x-.068,x+.068,-.188,-.10,2.24,2.43,'lit_glass','#f7e7b9')
        q.add(w,(*l,0),math.atan2(dy,dx))
    # High end of the canopy meets the brick return. Keep the drive clear across its full depth.
    q.box(-25.94,-18.74,5.01,8.93,2.78,3.09,'metal_panel','#777874')
    for y in (5.4,8.49):
        q.box(-25.68,-25.32,y-.18,y+.18,-.52,2.86,'concrete','#c5bfb0')
        q.box(-25.74,-25.26,y-.24,y+.24,-.54,.41,'block',BRICK)
    q.box(-26,-25.12,5.09,8.81,-.44,.025,'concrete','#aaa69a')
    if not lod:
        for y in (5.44,8.5):
            q.box(-25.34,-18.79,y-.068,y+.068,2.68,2.82,'metal_panel',FRAME)
        q.box(-18.97,-18.79,5.39,8.45,.49,.65,'metal',CAP)
    # Three condenser groups and the smaller service boxes along the north edge.
    for x,y,w,d,h in [(-15.8,3.15,1.8,1.37,4.83),(-15.29,-.67,.82,.77,4.73),
                       (-8.31,2.75,2.93,3.81,4.48),(-6.59,6.81,.86,.72,4.77),
                       (11.33,-1.54,2.14,1.45,4.94),(10.35,1.14,2.15,1.41,4.81)]:
        u,v=x-w/2,x+w/2
        l,r=y-d/2,y+d/2
        q.box(u,v,l,r,z(y)-.07,h-.07,'metal_panel','#bab9ae' if w<2.8 else CAP)
        q.box(u-.04,v+.04,l-.04,r+.04,h-.08,h,'metal','#d4d2c7' if w<2.8 else RUBBER)
        if not lod:
            q.tube((x,y,h-.01),(x,y,h+.045),min(.45,d*.4),n=14,slot='metal',color=CAP)
            for j in range(6):
                q.box(u+.09,v-.09,l-.035,l+.02,h-.64+.085*j,h-.602+.085*j,'metal',CAP)
    if not lod:
        for x,y in [(-11.1,3.45),(-12,-2.6),(3.1,4.28),(17.4,3.4)]:
            q.tube((x,y,z(y)-.06),(x,y,z(y)+.36),.081,slot='metal',color=FRAME)
    m.add(q,yaw=a)
