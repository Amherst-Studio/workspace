"""University Health Center, UMass Amherst (toa-10766).

READ (UMass pages, text only): the health service moved here from an older infirmary; it stands by Infirmary Way. No
 date, architect or description of the outside was found.
MEASURED (2015 public laser scan): a 10.6 m flat-roofed block running east-west with two wings on the east, one of them
 turned about 11 degrees; a wide 3.75 m block on the west; a 2.95 m link in the south corner; a stair head at 11.6 m, a
 plant room at 13.5 m, two more at 12.3 m, and a 14.6 m cooling tower standing on the roof.
MEASURED (record): the outline, a landing and two outside stairs on the south wing, a stair by the south wall and one in
 the north court. MEASURED (terrain): the hill rises about 11 m from the west wall to the east wall.
INFERRED: floors at 0, 3.5 and 7 m, with the lowest storey open on the west and only the top storey clear of the ground
 on the east; the main door is in the part that stands forward on the south side.
INVENTED: brick, concrete and panel colours, all windows, doors, bands, canopies, rails and small roof vents.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_common import *

NAME='cloud_health_center';IDS=['toa-10766'];A=15
SEAT={'toa-10766':1.97}        # the model keeps the heights of the scan; the game ground here is that much higher
FOOT=-5.0
BRICK='#a0654f';PIER='#985d48';SLAB='#bdb8aa';ALU='#b6bab9';DK='#50575a';PAN='#7f9199';MET='#9a9e9c'
G0={0:[1.14,1.92],1:[1.92,1.28],2:[1.28,1.62,1.35,1.23],3:[1.23,1.41],4:[1.41,1.47],5:[1.47,1.32],6:[1.32,1.33],7:[1.33,1.10,.97],
 8:[.97,1.71,3.21,5.09],9:[5.09,5.76,6.78,7.14,7.39,8.19],10:[8.19,8.19],11:[8.19,8.29,8.30,8.60,9.18,9.21],12:[9.21,8.08,6.86,5.29],
 13:[5.29,4.79,4.09,3.21,2.88],14:[2.88,2.07],15:[2.07,2.54,2.53,2.30],16:[2.30,2.00,1.86],17:[1.86,1.69,1.32,.84,.22],
 18:[.22,.03,-.21,-.54,-1.35,-2.28,-1.68,-1.40,-1.12],19:[-1.12,-.61,.01,1.14]}

def rails(f,P,z=.95):
    """Iron rail through wall-frame points (x, distance out, height)."""
    for a,b in zip(P,P[1:]):f.tube((a[0],-a[1],a[2]+z),(b[0],-b[1],b[2]+z),.03,n=5,slot='metal',color=IRON,caps=False)
    for x,d,h in P:f.tube((x,-d,h-.1),(x,-d,h+z),.026,n=5,slot='metal',color=IRON,caps=False)

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,1.97)
    Z=tile(R,[('pent',(14.3,20.9,-6.4,4.5),13.4,dict(top=.2)),('pent2',(11,14.3,-6.9,-4.2),12.2,dict(top=.15)),('pent3',(12.3,16.2,-14,-10.4),12.2,dict(top=.15)),
        ('cap',(-16.1,-11.6,-8.4,3.2),11.55,dict(top=.15)),('mid',(-11.6,11.7,-10.4,6),10.6,{}),
        ('east',[(11.7,-10.4),(12.35,-10.4),(13.9,-18.5),(16.7,-34),(40,-34),(40,30),(11.7,30)],10.6,{}),
        ('link',(7.1,14.5,-18.6,-10.4),2.95,dict(top=.25))],('low',3.75,dict(top=.3)))
    def look(z,nb,L,s,p0,p1,low):
        n=z['name'];o=[];ex=[];out=nb is None;c=BRICK;zz=z['top']
        X=lambda u=None,v=None:abs((u-p0[0]) if u is not None else (v-p0[1]))      # place along a square wall
        def grid(floors,unit=3.6,edge=.6,gap=1.0,doors=()):
            k=max(1,round((L-2*edge)/unit));w=(L-2*edge)/k
            for i,x in enumerate(bays(L,k,edge)):
                for z0,z1,h in floors:
                    if not any(z0<d[2] and z1>d[1] and abs(x-d[0])<w/2+d[3] for d in doors):o.append(W(x,w-gap,z0,z1,bars=(max(1,round((w-gap)/1.3)-1),h),head=None,frame=ALU,depth=.2))
            return k,w,edge
        def bands(levels):
            def fn(f,L):
                for z0,z1 in levels:
                    if z0>low+.3 and L>.6:bx(f,f.ends[0]+.01,f.ends[1]-.01,0,.09,z0,z1,SLAB,'concrete')
            ex.append(fn)
        if n in('pent','pent2','pent3','cap'):
            c='#957060' if n=='cap' else MET
            if L>2.4 and n!='cap':ex.append(lambda f,L:None if lod else [louvre(f,x,min(2.0,L-.8),zz-1.75,zz-.55) for x in bays(L,max(1,round(L/3.6)),.2)])
            if n=='cap' and L>3 and s in'WN':o+=[W(x,1.1,z0,z0+1.9,bars=(1,1),head=None,frame=ALU) for x in bays(L,2 if L<6 else 3,.4) for z0 in (4.7,7.8)]
            return dict(color=c,slot='brick' if n=='cap' else 'metal_panel',ops=o,extra=lambda f,L:[e(f,L) for e in ex])
        if n in('mid','east') and L>1.5:
            top3=[(1.0,2.75,1),(4.5,6.25,1),(8.0,9.75,1)];dd=[]
            if out and n=='east' and L>10:
                if abs(p0[0]-R[8][0])<.1:dd=[(4.4,0,3,1.2),(10.6,3.4,6.4,1.2)]
                elif s=='W' and p0[1]>20:dd=[(2.5,3.4,6.4,1.2)]
            k,w,e=grid(top3,doors=dd)
            def piers(f,L):
                if lod or low>4:return
                for i in range(k+1):
                    x=e+w*i
                    if .25<x<L-.25 and not any(abs(x-d[0])<d[3]+.3 for d in dd):bx(f,x-.22,x+.22,0,.16,.62 if low<.5 else low+.05,10.5,PIER,'brick','bd')
                for z0 in (3.75,7.25):                     # coloured panels under the windows
                    for x in bays(L,k,e):
                        if z0>low+.1 and (not out or g(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L)<z0-.1) and not any(abs(x-d[0])<w/2+d[3] for d in dd):q(f,x-(w-1)/2,x+(w-1)/2,z0,z0+.6,.03,PAN,'metal_panel')
            ex.append(piers);bands([(.35,.62)] if out else [])
            for x,z0,_,_ in dd:
                fl=round(z0) if z0<1 else 3.5
                o.append(W(x,1.9 if z0<1 else 1.1,fl,fl+2.3,door=True,frame=ALU,leaf=DK))
                gz=g(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L)
                def porch(f,L,x=x,fl=fl,gz=gz):
                    bx(f,x-1.3,x+1.3,0,1.3,fl+2.5,fl+2.68,SLAB,'concrete','b')
                    if lod:return
                    lamp(f,x+1.15,fl+1.9)
                    if fl==0:                               # landing and stair on the record's outline
                        bx(f,x-1.8,x+1.8,0,2.4,-1.6,-.015,SLAB,'concrete','bd');rails(f,[(x-1.7,.1,0),(x-1.7,2.3,0)]);rails(f,[(x+1.7,.1,0),(x+1.7,2.3,0)]);stair(f,x,2.0,-.02,gz-.35,2.4,False,SLAB)
                    elif s=='W':stair(f,x,2.0,fl,gz-.05,0,True,SLAB)
                    else:bx(f,x-.9,x+.9,0,.7,gz-.6,fl-.012,SLAB,'concrete','bd');stair(f,x,1.8,fl-.02,gz-.1,.7,True,SLAB,tread=.25)
                ex.append(porch)
            if out and L>12 and not lod:ex.append(lambda f,L:(downpipe(f,.3,10.4) if s!='S' else None))
        elif n=='link':
            if out and L>2:
                if s=='S':o+=[W(L/2,1.8,-.4+.4,2.3,door=True,frame=ALU,leaf=DK)] if L>3 and L<3.95 else grid([(.95,2.3,0)]) and []
                else:grid([(.95,2.3,0)],gap=.8)
        elif n=='low' and L>1.5:
            low3=[(-2.55,-1.05,0),(.95,2.8,1)];dd=[]
            if out and s=='S' and abs(p0[1]-R[2][1])<.1 and L>12:                 # main entrance, glazed between slim piers
                k=5;w=(L-.8)/k
                for i,x in enumerate(bays(L,k,.4)):
                    o.append(W(x,w-.5,.0,2.85,door=True,frame=ALU,leaf=DK,depth=.55) if i==2 else W(x,w-.5,.55 if i in(0,4) else .12,2.85,bars=(1,1),head=None,frame=ALU,glass=GLASS2,depth=.3))
                def entry(f,L):
                    for i in range(k+1):bx(f,max(0,.4+w*i-.2),min(L,.4+w*i+.2),0,.22,-1.2,3.1,SLAB,'concrete','bd')
                    bx(f,L/2-4.6,L/2+4.6,.22,3.4,3.12,3.42,SLAB,'concrete','')
                    if lod:return
                    for t in (-1,1):
                        f.tube((L/2+t*4.2,-3.1,-1.3),(L/2+t*4.2,-3.1,3.12),.1,n=8,slot='metal',color=DK)
                        bench(f,L/2+t*3.1,1.4,-.05);lamp(f,L/2+t*1.55,2.2)
                    bx(f,L/2-4.6,L/2+4.6,0,3.5,-1.4,-.03,SLAB,'concrete','bd');stair(f,L/2,5.0,-.04,-.72,3.5,True,SLAB)
                    bin_(f,L/2+4.0,2.0,-.05);bikes(f,L/2+5.6,4,4.4,-.5)
                ex.append(entry)
            else:
                if out and s=='S' and p0[0]<-20:dd=[(X(u=-13.2),0,3,1.1)]
                if out and s=='W' and L>20:dd=[(X(v=-12.6),-3.5,-1,1.6)]
                if out and s=='N' and L>15:dd=[(X(u=-13.0),0,3,1.1)]
                if out:grid(low3,doors=dd,unit=4.2,gap=1.1,edge=.7)
                for x,z0,_,_ in dd:
                    if s=='W':
                        o.append(W(x,2.0,-3.3,-.95,door=True,frame=ALU,leaf=DK))
                        ex.append(lambda f,L,x=x:(bx(f,x-1.8,x+1.8,0,1.8,-.75,-.55,SLAB,'concrete','b'),None if lod else (bx(f,x-1.5,x+1.5,0,1.8,-4.4,-3.31,SLAB,'concrete','bd'),lamp(f,x+1.5,-1.6))))
                    elif s=='S':
                        o.append(W(x,1.1,0,2.3,door=True,frame=ALU,leaf=DK));gz=-.95
                        def st(f,L,x=x):                    # landing at the door, then a flight along the wall
                            bx(f,x-1.2,x+1.2,0,1.2,2.55,2.72,SLAB,'concrete','b')
                            if lod:return
                            bx(f,x-.8,x+.9,0,3.2,-1.7,-.015,SLAB,'concrete','bd');lamp(f,x+.95,1.9)
                            for i in range(6):bx(f,x-.8-(i+1)*.32,x-.8-i*.32,1.7,3.2,-1.9,-.17*(i+1),SLAB if i%2 else shade(SLAB,.94),'concrete','d')
                            rails(f,[(x+.82,.1,0),(x+.82,3.1,0),(x-.8,3.1,0),(x-2.6,3.1,-1.0)]);rails(f,[(x-.72,.1,0),(x-.72,1.7,0),(x-2.6,1.75,-1.0)])
                        ex.append(st)
                    else:
                        o.append(W(x,1.7,0,2.3,door=True,frame=ALU,leaf=DK))
                        ex.append(lambda f,L,x=x:(bx(f,x-1.4,x+1.4,0,1.4,2.55,2.73,SLAB,'concrete','b'),None if lod else (stair(f,x,2.4,0,-.45,0,False,SLAB),lamp(f,x+1.3,1.9))))
                bands([(.35,.62)] if out and not dd else [])
                if dd:
                    def cut(f,L):
                        a=f.ends[0]
                        for g0,g1 in sorted((w['x0'],w['x1']) for w in o if w['z0']<.6 and w['z1']>.35)+[(f.ends[1],L)]:
                            if g0-a>.05:bx(f,a,g0,0,.09,.35,.62,SLAB,'concrete')
                            a=max(a,g1)
                    ex.append(cut)
        if out:o[:]=clear(o,p0,p1,g)
        return dict(color=c,ops=o,extra=lambda f,L:[e(f,L) for e in ex])
    mass(m,Z,lod,FOOT,look,cope=SLAB,back='#8a5745')
    # cooling tower on the middle roof
    m.box(-8.3,-3.7,-4.2,0,10.6,14.4,'metal_panel','#8f9796','d')
    if not lod:
        for p0,p1 in (((-8.3,-4.2),(-3.7,-4.2)),((-3.7,0),(-8.3,0))):face(m,p0,p1,lambda f,L:[louvre(f,x,2.0,11.2,13.6) for x in (1.2,3.4)])
        for v in (-3.15,-1.05):m.tube((-6,v,14.4),(-6,v,14.75),.9,.85,n=14,slot='metal',color='#7c8382')
        m.tube((-3.7,-2,11),(1.5,-2,11),.12,n=6,slot='metal',color=METAL);m.tube((1.5,-2,11),(1.5,-2,10.6),.12,n=6,slot='metal',color=METAL)
        plant(m,5,0,10.6,2.0,1.5,.6);plant(m,-24,2,3.75,2.0,1.5,.6);plant(m,20,16,10.6,2.0,1.5,.6)
        for u,v,z in ((-26,-10,3.75),(-20,14,3.75),(-5,15,3.75),(-20,-13,3.75),(0,-15,3.75),(24,20,10.6),(16,22,10.6),(24,-8,10.6),(20,-22,10.6),(25,-26,10.6),(7,-7,10.6)):
            m.tube((u,v,z-.05),(u,v,z+.5),.2,n=8,slot='metal',color=METAL)
draw.angle=A
build=turned(draw)
