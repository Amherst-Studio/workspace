"""Memorial Hall, UMass Amherst, toa-10693.

READ (text only, campus and local history pages): built 1920 to 1921 for the dead of the First World War, architect James H. Ritchie, Italian
 Renaissance in manner; two storeys with two low wings; brick walls with sandstone trim; flat roof; heavily decorated, bracketed cornices and
 eaves; hood mouldings over the windows; three recessed windows with balustrades, echoed on the roofline; tall arched windows over a
 central French door; an entrance with Ionic columns (second-hand); an inscription over the door. Closed since 2020 for repair; still standing.
MEASURED (2015 public laser scan): the middle block with its roof deck at 11.0 m, parapet at 11.8 m and a cornice at 10.9 m that stands .65 m
 proud; the wings at 5.1 m with their edge at 5.35 m; the west vestibule at 4.5 m; the raised brickwork by the north parapet (12.4 m) and
 a roof unit; the ground, .9 m higher on the west side than on the east.
MEASURED (record): the wings, the vestibule, two landings on the east side, two flights on the west side, the south steps, the cellar stair.
INFERRED: the east side as the show front (three arched windows and the French door in its middle, a door at each landing); the west doors
 at the recorded steps; both floors' heights.
INVENTED: window sizes and places away from the middle, glazing bars, the size and spacing of brackets and balusters, the columns' place, door
 leaves, lamps, cellar windows, rails, wall panels, colours. The inscription is drawn as a plain stone tablet. No photograph was seen.
SEAT: the model keeps the heights of the scan; the ground file (raised 0) reads .56 m lower, so the seat is -.56.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_2 import *

NAME='cloud_umass_2_memorial';IDS=['toa-10693'];A=19.06;SEAT={'toa-10693':-.56}
G={0:[-0.96,-0.99,-0.66,-0.64,-0.6,-0.66],1:[-0.66,-0.63],2:[-0.63,-0.92],3:[-0.92,-0.98,-1.1,-0.55],4:[-0.55,-0.5,-0.2,0.25],5:[0.25,0.29],6:[0.29,0.29],7:[0.29,0.29],8:[0.29,0.35],9:[0.35,0.12,-0.26,-0.32],10:[-0.32,-1.04,-0.84,-0.96]}
BRICK='#91513f';BRICK2='#7c4435';SAND='#cabda1';SAND2='#baae93';FR='#e6e0d0';GL=('#2f3f47','#374a53','#2a3840');LEAF='#4a3a2c'
U0,U1,V0,V1=-9.62,9.5,-10.85,11.35;WU=9.1;WS,WN=-18.4,18.6;PX=-12.25
C=[(U0,V0),(U1,V0),(U1,V1),(U0,V1)]
R=[(U0,V0),(-WU,V0),(-WU,WS),(WU,WS),(WU,V0),(U1,V0),(U1,V1),(WU,V1),(WU,WN),(-WU,WN),(-WU,V1),(U0,V1),(U0,1.25),(PX,1.25),(PX,-1.4),(U0,-1.4)]
XC=(V1-V0)/2

def draw(m,b,lod,pieces):
    g=slope(uv(b['ring'],A),G,-.56)
    Z=tile(R,[('c',(U0,U1,V0,V1),11.02,dict(top=.8)),('n',(-WU,WU,V1,WN),5.12,dict(top=.23)),('s',(-WU,WU,WS,V0),5.12,dict(top=.23))],('p',4.38,dict(top=.14)))
    big=lambda x,w,z0,z1,k=0,**o:W(x,w,z0,z1,bars=(1,3) if w<1.6 else (2,3),head=None,frame=FR,glass=GL[k%3],**o)
    def look(z,nb,L,s,p0,p1,low):
        n=z['name'];ga=along(g,p0,p1);o=[];ex=[];hoods=[];show=False;c=-99
        def add(*w):o.extend(w);hoods.extend(w)
        over=n=='c' and nb is not None and nb['name']=='p'       # the piece of the west front above the vestibule
        if n=='c' and (L>8 or over) and s in 'EW':
            # the west front is cut in two by the vestibule: x runs from its own start, c is the middle of the front
            c=(XC-(p0[1]-V0)) if s=='E' else (p0[1]-V0)-XC;show=s=='E'
            for k in (-1,0,1):
                x=c+k*3.05
                if .9<x<L-.9:o.append(W(x,1.9,5.95,9.3,arch=True,stonearch=True,depth=.5,bars=(2,2),frame=FR,glass=GL[k+1]))
            for e in (-1,1):
                for k,t in enumerate((6.25,9.2)):
                    x=c+e*t
                    if not .6<x<L-.6:continue
                    add(big(x,1.25,6.1,8.55,k))
                    if show or k==0:continue
                    add(big(x,1.25,1.55,3.95,k+1))
                if not show and .7<c+e*3.05<L-.7 and not over:add(big(c+e*3.05,1.25,1.55,3.95,2))
                x=c+e*(8.12 if show else 6.3)
                if show:
                    z0=.46;o.append(W(c+e*5.75,.95,1.55,3.95,bars=(1,3),head=None,frame=FR,glass=GL[0]));hoods.append(o[-1])
                else:z0=1.12
                if 1<x<L-1:
                    o.append(W(x,1.35,z0,z0+2.9,door=True,head=None,frame=FR,leaf=LEAF));hoods.append(o[-1]);zg=ga(x)
                    ex.append(lambda f,L,x=x,z0=z0,zg=zg:(landing(f,x,1.9,z0-.02,zg,1.75 if show else .3,SAND2,show),lamp(f,x-1.02,z0+1.75),lamp(f,x+1.02,z0+1.75)))
            if show:
                o.append(W(c,2.1,.28,3.5,door=True,head=None,frame=FR,leaf=LEAF,depth=.45))
                for e in (-1,1):o.append(W(c+e*3.05,1.55,1.15,3.75,bars=(2,3),head=None,frame=FR,glass=GL[1]));hoods.append(o[-1])
                def portal(f,L):
                    zg=ga(c);bx(f,c-2.3,c+2.3,0,1.35,zg-.5,.26,SAND2,'concrete','bd');stair(f,c,4.6,.26,zg,1.35,False,SAND2)
                    for e in (-1,1):ionic(f,c+e*1.62,.72,.26,3.95,.23,SAND);bx(f,c+e*1.62-.24,c+e*1.62+.24,0,.12,.26,3.95,SAND,'stone','b')
                    bx(f,c-2.05,c+2.05,0,1.1,3.95,4.45,SAND,'stone','b');bx(f,c-2.2,c+2.2,0,1.26,4.45,4.6,SAND,'stone','b')
                    bx(f,c-1.45,c+1.45,1.1,1.13,4.05,4.35,SAND2,'stone','b')                                                     # plain tablet for the inscription
                    balustrade(f,c-2.05,c+2.05,1.08,4.6,.62,SAND,piers=(c-1.98,c+1.98))
                    for e in (-1,1):bx(f,c+e*1.98-.08,c+e*1.98+.08,0,.98,4.6,5.12,SAND,'stone','bd')
                    lamp(f,c-1.28,2.3);lamp(f,c+1.28,2.3)
                ex.append(portal)
            def middle(f,L):
                x0,x1=max(.05,c-4.75),min(L-.05,c+4.75)
                for k in (-1,0,1):
                    x=c+k*3.05
                    if .9<x<L-.9:
                        balustrade(f,x-.93,x+.93,-.14,5.97,.72,SAND,step=.27,w=.14);bx(f,x-1.15,x+1.15,0,.22,5.76,5.92,SAND,'stone','b')
                for k in (-1.5,-.5,.5,1.5):                       # flat piers between the arches
                    x=c+k*3.05
                    if .3<x<L-.3:bx(f,x-.2,x+.2,0,.1,5.5,9.6,SAND,'stone','b');bx(f,x-.27,x+.27,0,.16,9.6,9.85,SAND,'stone','b')
                # balustrade on the roofline, over the middle bays
                q(f,x0,x1,10.98,11.62,.012,'#6d6353','stone')
                nb_=max(1,round((x1-x0)/.3))
                for t in bays(x1-x0,nb_):bx(f,x0+t-.06,x0+t+.06,.012,.09,10.98,11.62,SAND,'stone','bdu')
                for k in (-1.5,-.5,.5,1.5):
                    x=c+k*3.05
                    if .3<x<L-.3:bx(f,x-.24,x+.24,0,.13,10.96,11.8,SAND,'stone','b')
                for e in (-1,1):                                # brick panels each side of it
                    a,d=c+e*4.95,c+e*10.7;a,d=max(.4,min(a,d)),min(L-.4,max(a,d))
                    if d-a>.8:
                        for z0,z1,x_,y_ in ((11.08,11.14,a,d),(11.5,11.56,a,d),(11.14,11.5,a,a+.06),(11.14,11.5,d-.06,d)):bx(f,x_,y_,0,.03,z0,z1,SAND2,'stone','b')
            ex.append(middle)
        elif n=='c' and s in 'NS':                                             # over the wings
            if L>8:
                for k,x in enumerate(bays(L,5,.6)):add(big(x,1.25,6.25,8.55,k))
        elif n=='p':
            z0=1.0
            if s=='W':
                o.append(W(L/2,1.7,z0,z0+2.75,door=True,head=None,frame=FR,leaf=LEAF,depth=.3))
                ex.append(lambda f,L:(landing(f,L/2,2.3,z0-.02,ga(L/2),.5,SAND2),lamp(f,.27,2.9),lamp(f,L-.27,2.9)))
            else:o.append(big(L/2,.85,1.9,3.5))
        else:
            k_=5 if L>10 else 2;X=bays(L,k_,.45);east=s=='E'
            for k,x in enumerate(X):
                if s=='S' and k==2:continue
                add(big(x,1.3,1.35,3.75,k))
            if s=='S':
                xd=.15+WU;z0=.55;o.append(W(xd,1.5,z0,z0+2.75,door=True,head=None,frame=FR,leaf=LEAF));hoods.append(o[-1])
                ex.append(lambda f,L:(landing(f,xd,2.3,z0-.02,ga(xd),1.1,SAND2,True),lamp(f,xd-1.1,2.4),lamp(f,xd+1.1,2.4)))
            if s=='W' and p0[1]>0:                                # cellar stair along the north-west wall
                def well(f,L):
                    zg=ga(L/2);bx(f,.6,6.6,1.55,1.75,zg-.5,zg+.22,'#a9a497','concrete','bd');bx(f,6.4,6.6,.02,1.55,zg-.5,zg+.22,'#a9a497','concrete','bd')
                    for a,d in (((.7,1.65),(6.5,1.65)),((6.5,1.65),(6.5,.1))):
                        for h in (.55,1.1):f.tube((a[0],-a[1],zg+h),(d[0],-d[1],zg+h),.025,n=5,slot='metal',color=IRON,caps=False)
                    for x in (.7,2.15,3.6,5.05,6.5):f.tube((x,-1.65,zg+.2),(x,-1.65,zg+1.1),.028,n=5,slot='metal',color=IRON,caps=False)
                ex.append(well)
            baserow(o,X,ga,.62,frame=FR)
        if n=='c' and L>8 and s in 'EW':baserow(o,[c+t for t in (-9.7,-5.75,-3.05,3.05,5.75,9.7) if .6<c+t<L-.6],ga,.62,frame=FR) if show else None
        def e(f,L):
            a,d=f.ends
            if nb is None:
                belt(f,L,o,.72,.9,.07,SAND,'stone')              # water table
            if n=='c':
                if nb is None or over:belt(f,L,o+[dict(x0=c-2.25,x1=c+2.25,z0=3,z1=5.3)] if show and L>8 else o,5.12,5.42,.12,SAND,'stone')
                belt(f,L,o,9.9,10.12,.08,SAND,'stone')
                if nb is None and L>3:
                    for x in (.3,L-.3):
                        if (p0 in C and x<1) or (p1 in C and x>1):
                            for z0,z1 in ((1.0,5.05),(5.5,9.6)):bx(f,x-.3,x+.3,0,.07,z0,z1,BRICK2,'brick','b')
                            bx(f,x-.3,x+.3,0,.12,9.6,9.88,SAND,'stone','b')
            for w in hoods:hoodmould(f,w,SAND)
            for k in ex:k(f,L)
        return dict(color=BRICK,ops=o if n=='p' or n=='c' else clear(o,p0,p1,g,.1),extra=e if not lod else None)
    mass(m,Z,lod,-1.4,look,deckcol='#8a8a86',cope=SAND,copeslot='stone',back=BRICK2)
    # ---- cornices
    cornice(m,C,10.62,10.93,.62,SAND);W1=[(-WU,V1),(WU,V1),(WU,WN),(-WU,WN)];W2=[(-WU,WS),(WU,WS),(WU,V0),(-WU,V0)]
    cornice(m,W1,5.0,5.2,.3,SAND,skip=(0,));cornice(m,W2,5.0,5.2,.3,SAND,skip=(2,))
    PV=[(PX,-1.4),(U0,-1.4),(U0,1.25),(PX,1.25)];cornice(m,PV,4.18,4.36,.2,SAND,skip=(1,))
    if not lod:
        cornice(m,C,10.3,10.42,.14,SAND);modillions(m,C,10.42,10.62,.5,SAND,.74,.2)
        for w,k in ((W1,(0,)),(W2,(2,))):cornice(m,w,4.72,4.82,.1,SAND,skip=k);modillions(m,w,4.84,5.0,.24,SAND,.62,.16,skip=k)
    # ---- on the roof
    m.box(-5.75,-1.15,10.05,V1-.32,11.02,12.3,'brick',BRICK2,'d');m.box(-5.85,-1.05,9.95,V1-.22,12.3,12.45,'stone',SAND,'')
    m.box(1.6,3.0,5.2,6.6,11.02,11.95,'metal_panel','#9da2a1','d')
    if not lod:
        for u in (-4.9,-3.45,-2.0):m.tube((u,10.6,12.45),(u,10.6,12.85),.17,n=8,slot='brick',color='#a8674f')
        m.box(1.5,3.1,5.1,6.7,11.02,11.1,'metal',DARK,'d');m.tube((2.3,5.9,11.95),(2.3,5.9,12.05),.45,n=10,slot='metal',color=METAL)
        for u,v in ((-6,-5),(5,-6),(6,7),(-7,4)):m.tube((u,v,11.02),(u,v,11.4),.09,n=6,slot='metal',color=METAL)
        for u,v in ((-3,15),(4,15.5),(-4,-14),(5,-15)):m.tube((u,v,5.12),(u,v,5.5),.09,n=6,slot='metal',color=METAL)
        m.box(-6.5,-5.3,-2,-.8,11.02,11.3,'metal_panel','#b3b6b2','d')
draw.angle=A
build=turned(draw)
