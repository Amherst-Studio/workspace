"""Sugarloaf Estates southeast row, also the masonry and hip details for this court.
MEASURED  Three ridge lines, end hips and north projection from USGS B24.
FOUND  https://www.apartments.com/sugarloaf-estates-sunderland-ma/phep4qv/
shows brick, white-framed windows, pale roofs and the relation to the playground.
INFERRED  North entries from parking. MADE UP  Sash counts, landings and hardware.
"""
from math import pi
from mesh import Mesh

NAME = 'cloud_na312_152'
IDS = ['na312-152']
BRICK = '#a1695c'
SILL = '#c7bfae'
FRAME = '#e2e1d8'
GLASS = '#344650'
SASH = '#353c40'
ROOF = '#aaa9a4'


def elevation(m,lod,x0,x1,y,top,bays,back=False,base=.02):
    """Work in the parking elevation, reversing the rear wall to face out.
    Each opening is cut through to a recessed pane. Width zero marks a stair."""
    w=Mesh()
    length=x1-x0
    def panel(a,b,bottom,high,col=BRICK,depth=0,slot='brick'):
        if b>a and high>bottom:
            w.poly([(a,depth,bottom),(b,depth,bottom),(b,depth,high),(a,depth,high)],slot,col)
    def bar(a,b,z,h,depth,col=FRAME,slot='paint'):
        w.box(a,b,depth,.145,z,h,slot,col,skip='bud' if b-a<.55 and h-z>.5 else 'b')
    panel(0,length,-.83,-.2,'#817c73',slot='concrete')
    left=0
    entry=iter(base) if isinstance(base,list) else None
    for j,(center,width) in enumerate(bays):
        door=width==0
        width=width or 1.72
        a=center-width/2
        b=center+width/2
        assert a>left and b<length
        panel(left,a,-.2,top,BRICK if j%3 else '#9d6558')
        left=b
        if entry and door:
            base=next(entry)
        openings=[(base,base+2.13),(3.31,5.37)] if door else [(.25,.98),(1.74,3.07),(4.51,5.84)]
        low=-.2
        for row,(z,h) in enumerate(openings):
            panel(a,b,low,z)
            low=h
            pane=GLASS if (row+j)%3 else '#42545b'
            panel(a,b,z,h,pane,0 if lod else .137,'glass')
            if lod:
                panel(a-.08,b+.08,z-.065,z+.025,SILL,-.02,'stone')
                continue
            for u in (a,b):
                bar(u-.048,u+.048,z,h,-.038)
            bar(a-.08,b+.08,z-.08,z,-.106,SILL,'stone')
            bar(a-.055,b+.055,h,h+.068,-.055)
            if door and not row:
                bar(a+.049,a+.42,z,h,.012,'#34404b','metal')
                bar(a+.42,a+.51,z,h,-.02,SASH)
                bar(b-.12,b-.048,z,h,-.02,SASH)
                bar(a+.46,b-.12,z+.01,z+.29,-.025,SASH)
                w.tube((b-.19,-.095,z+.84),(b-.19,-.095,z+1.23),.023,slot='metal',color=SILL)
                for t in (.84,1.23):
                    w.tube((b-.19,-.095,z+t),(b-.19,.14,z+t),.02,slot='metal',color=SILL)
                bar(a+.67,b-.16,h-.135,h-.058,-.075,SASH,'metal')
            else:
                bar(a,b,(z+h)/2-.027,(z+h)/2+.027,.05)
                if width>1.3:
                    bar(center-.047,center+.047,z,h,-.01)
                if row and width<1.3 and not back:
                    for u in (a-.28,b+.065):
                        w.box(u,u+.215,-.053,-.008,z,h,'wood','#39413e',skip='b')
        panel(a,b,low,top)
        if door:
            w.box(a-.31,b+.31,-1.03,.04,2.38,2.53,'metal',SASH)
            w.box(a-.29,b+.29,-.97,.02,base-.32,base-.018,'concrete',SILL)
            if not lod:
                for u in (a-.16,b+.16):
                    w.tube((u,-.05,1.98),(u,-.82,2.38),.032,slot='metal',color=SASH)
                w.box(b+.23,b+.46,-.12,.02,1.61,1.94,'metal',SASH)
                w.box(b+.26,b+.43,-.152,-.115,1.66,1.89,'glass','#e0cfaa')
                w.box(a-.36,a-.2,-.091,.01,1.16,1.44,'metal','#83827b')
    panel(left,length,-.2,top)
    w.box(0,length,-.18,.025,top-.14,top+.008,'metal',FRAME,skip='b')
    if not lod:
        for u in (.24,length-.24):
            w.tube((u,-.084,.28),(u,-.084,top-.09),.059,slot='metal',color=FRAME)
            w.tube((u,-.084,.28),(u,-.34,.12),.059,slot='metal',color=FRAME)
        if back:
            w.box(.53,.97,-.145,.01,.73,1.24,'metal','#777b79')
            w.tube((.75,-.055,-.12),(.75,-.055,.74),.03,slot='metal',color=SASH)
    m.add(w,(x1 if back else x0,y,0),pi if back else 0)


def span(m,lod,x0,x1,front,rear,axis,peak,pitch,hip,face,yard,base=.02):
    """One measured pitch pair. Hip is -1 on left, +1 on right."""
    z0=peak-pitch*(axis-front)
    z1=peak-pitch*(rear-axis)
    elevation(m,lod,x0,x1,front,z0,face,base=base)
    elevation(m,lod,x0,x1,rear,z1,yard,True)
    ridge0=x0+(axis-front if hip==-1 else 0)
    ridge1=x1-(axis-front if hip==1 else 0)
    a,b=(x0,front,z0),(x1,front,z0)
    c,d=(x1,rear,z1),(x0,rear,z1)
    l,r=(ridge0,axis,peak),(ridge1,axis,peak)
    m.poly([a,b,r,l],'roof_asphalt',ROOF)
    m.poly([l,r,c,d],'roof_asphalt',ROOF)
    if not lod:
        m.tube(l,r,.056,caps=False,n=6,slot='roof_asphalt',color='#928f88')
    for sign,p,q,t in ((1,b,c,r),(-1,d,a,l)):
        if sign==hip:
            m.poly([p,q,t],'roof_asphalt',ROOF)
        else:
            m.poly([p,q,t],'brick',BRICK)
        if sign==hip or not hip:
            m.poly([(p[0],p[1],-.83),(q[0],q[1],-.83),q,p],'brick',BRICK)
        if sign==hip and not lod:
            for end in (p,q):
                m.tube(end,t,.045,caps=False,n=6,slot='roof_asphalt',color='#97968f')


def build(b,lod,m,pieces):
    s=Mesh()
    # East lawn, paired stair bays off the south lot, then the lower west end.
    span(s,lod,-40.65,-23.95,-4.4,6.45,1.05,9.36,.412,-1,
         [(2,1.62),(5.2,1),(8.3,0),(11.4,1),(14.7,1.62)],
         [(2,1),(5,1.7),(8.4,1.06),(11.7,1.7),(14.6,1)],.04)
    span(s,lod,-23.95,24.85,-6,6.45,.19,9.71,.413,0,
         [(2,1),(5.2,1.68),(8,0),(11.1,1.68),(14.2,1),(18.3,1),(21.4,1.68),
          (24.4,0),(27.5,1.68),(30.5,1),(34.6,1),(37.7,1.68),(40.7,0),(43.7,1.68),(46.9,1)],
         [(x,1.63 if j%3 else 1) for j,x in enumerate((2,5,8,11,14,18,21,24,27,30,34,37,40,43,46.6))],[-.11,-.07,-.08])
    span(s,lod,24.85,41.15,-4.15,6.45,1.04,9.35,.411,1,
         [(1.9,1.65),(5.1,1),(8.2,0),(11.2,1),(14.4,1.65)],
         [(2,1.6),(5,1),(8,1),(11,1),(14.2,1.6)],.06)
    m.add(s,(.46,1.07,0),pi-.216)
