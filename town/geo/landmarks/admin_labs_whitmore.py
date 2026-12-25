"""Whitmore Administration Building, UMass Amherst (toa-10559). The record names it Whitmore Hall.

KNOWN (measured: record ring and USGS QL1 lidar of 2015): a bar about 53 x 84 m turned 17.9 degrees; two courtyards;
 the section along both long sides steps in: a 2.5 m ledge at 4.3 m, then 4 m more at 8.2 m, main roof 9.5 m with a
 rim at 10.8 m; two narrow stair towers at diagonally opposite ends, 12.2 m; a roof plant house 13.5 m on the east side
 and a lower one 11.9 m by the north court; north court floor 1.5 m above grade with a 5.5 m flat roof at its far end;
 traces of a walled ramp on the north side.
READ (UMass Brut page; search summaries of YouMass and Perry Dean): 1965-67, Campbell & Aldrich (another source says
 Durell Stone), exposed concrete, three storeys, central courtyard, a large ramp at the northernmost entrance.
INFERRED: that the steps are set-back storeys with terraces; the raised entry floor; the colonnade under the ledge.
INVENTED: every window, fin, mullion, pier spacing, door, canopy, rail, vent, colour. No photograph was seen.
ART PASS, all invented: the two-bay projecting window boxes, the service shafts, the deep east canopy and its bollards,
 planters, benches, racks, rain pipes, window shades, roof walk pads, ducts and skylights, the 14 m north ramp."""
import math,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from admin_labs_common import *
from shapely.ops import unary_union

NAME='admin_labs_whitmore'
IDS=['toa-10559']
TH=math.radians(17.95)
CON='#b2ab99';CON2='#9d9786';LITE='#c9c2b0';SHADE='#878275';STAIN='#948e7b';DARK='#8b8577';GL='#2b363b';GL2='#344147';FR='#4a4a47'
ROOF='#77736a';PAVE='#9c988d';STEEL='#8b8e8f';BASE=-1.5

def plan():
    c,s=math.cos(TH),math.sin(TH)
    ring=Polygon([(u,v) for u,v in [(-13.24,-43.13),(-13.25,-45.28),(-10.6,-46.41),(-10.6,-39.87),(10.76,-39.87),(10.76,-43.23),
        (26.52,-43.23),(26.52,40.72),(13.56,40.72),(13.57,42.79),(10.67,43.72),(10.67,37.27),(-10.56,37.27),(-10.56,40.63),
        (-26.6,40.63),(-26.6,-43.13)]])
    towers=[Polygon([(-13.25,-36),(-13.25,-45.28),(-10.6,-46.41),(-10.6,-36)]),Polygon([(10.67,34),(13.57,34),(13.57,42.79),(10.67,43.72)])]
    court_s=rect(-10.5,10.45,-26.75,-4.5).difference(rect(6.4,10.46,-24.1,-16.75))
    court_n=rect(-10.5,10.5,5.9,17.1)
    return ring,towers,court_s,court_n

def hood(f,x0,x1,z0,z1,lod):
    """A heavy precast box standing 1.3 m out, two bays wide, with one deep window: breaks the long rhythm."""
    bx(f,x0,x1,0,1.3,z0+.3,z0+.8,LITE);bx(f,x0,x1,0,1.3,z1-.65,z1-.12,LITE)
    for x in (x0,x1-.3):bx(f,x,x+.3,0,1.297,z0+.8,z1-.65,CON,skip='bud')
    q(f,x0+.3,x1-.3,z0+.8,z1-.65,.45,GL2,'glass')
    if not lod:
        for k in (1,2,3):
            x=x0+.3+k*(x1-x0-.6)/4;bx(f,x-.035,x+.035,.45,.53,z0+.8,z1-.65,FR,'metal','bud')
        q(f,x0+.4,x1-.4,z0+.02,z0+.3,.006,STAIN)

def fins(f,L,lod,z0,z1,bay,depth,head,hoods=()):
    """Level 2: deep precast fins, a concrete panel and two narrow windows in each bay."""
    if lod:
        q(f,0,L,z0,z1,0,CON,'concrete')
        n=max(1,round(L/bay));w=L/n
        for i in range(n):
            if i not in hoods and i-1 not in hoods:q(f,i*w+.55*w,i*w+.9*w,z0+.55,z1-head,.02,GL,'glass')
        for i in hoods:hood(f,i*w+.1,(i+2)*w-.1,z0,z1,1)
        if L>60:
            for i in (8,19):bx(f,i*w+.25,i*w+w-.25,0,1.0,z0+.02,9.25,CON2,skip='bd')
        return
    n=max(1,round(L/bay));w=L/n;a,b=z0+.55,z1-head;holes=[]
    for i in range(n):
        x=i*w
        if L>60 and i in (8,19) or i in hoods or i-1 in hoods:continue
        holes+=[(x+w*.44,x+w*.44+.56,a,b),(x+w-.78,x+w-.22,a,b)]
    pierced(f,0,L,z0,z1,holes,CON,'concrete',0)
    for k,(h0,h1,_,_) in enumerate(holes):
        opening(f,h0,h1,a,b,.32,GL if (k*5)%7 else GL2,(LITE,SHADE),'concrete',0)
        bx(f,h0-.06,h1+.06,0,.14,a-.13,a,LITE,skip='b')
        if (k*3)%5<2:q(f,h0+.1,h1-.16,z0+.04,a-.16,.006,STAIN)
        blind(f,h0,h1,a,b,.32,k)
    for i in range(n+1):                                                   # fins stand proud, one on each bay line
        if i-1 in hoods:continue
        x=min(max(i*w,.116),L-.116)
        bx(f,x-.11,x+.11,0,depth,z0+.02,z1-.02,LITE,skip='bud')
    for i in range(n):
        if L>60 and i in (8,19):                                            # blank stair-core bays
            bx(f,i*w+.25,i*w+w-.25,0,1.0,z0+.02,9.25,CON2,skip='bd')       # service shaft, proud and above the fascia
            for x in (.65,1.2,1.75):bx(f,i*w+x,i*w+x+.14,1.0,1.08,z0+.4,8.9,CON,skip='bd')
        elif i in hoods or i-1 in hoods:continue
        else:bx(f,i*w+w*.44+.66,i*w+w-.88,0,.07,a,b,CON2)                    # shallow panel between the two slits

    for i in hoods:hood(f,i*w+.1,(i+2)*w-.1,z0,z1,0)

def ribbon(f,L,lod,z0,sill,top):
    """Level 3: a low concrete kerb, deep recessed glass, and the heavy cantilevered fascia over it."""
    fas=9.6
    if lod:
        q(f,0,L,z0,sill,0,CON);q(f,0,L,sill,fas,0,GL,'glass');return
    q(f,0,L,z0,sill,.0,CON)
    f.poly([(0,0,sill),(L,0,sill),(L,.55,sill),(0,.55,sill)],'concrete',LITE)
    q(f,0,L,sill,fas,-.55,GL,'glass')
    n=max(1,round(L/1.45))
    for i in range(n+1):
        x=min(max(i*L/n,.05),L-.05)
        if i%3==0:bx(f,x-.16,x+.16,-.55,.0,sill,fas,CON2,skip='bud')
        else:bx(f,x-.035,x+.035,-.55,-.48,sill,fas,FR,'metal','bud')
def ground(f,L,lod,z1,doors_at=()):
    """Level 1 wall under the ledge: concrete piers and tall windows with a solid plinth."""
    n=max(1,round(L/3.0));w=L/n
    if lod:
        q(f,0,L,BASE,z1,0,CON2)
        if L>3:q(f,.4,L-.4,.95,3.1,.02,GL,'glass')
        return
    a,b=.95,3.15;holes=[];door={min(n-1,max(0,int(s*n))) for s in doors_at}
    for i in range(n):
        if i in door or (i%5==4 and n>5) or (n>20 and any(abs(i-d)==1 for d in door)):continue
        holes.append((i*w+.45,(i+1)*w-.45,a,b))
    pierced(f,0,L,BASE,z1,holes,CON2,'concrete',0)
    for h0,h1,_,_ in holes:
        opening(f,h0,h1,a,b,.24,GL,(LITE,SHADE),'concrete',0)
        x=(h0+h1)/2;bx(f,x-.03,x+.03,-.24,-.18,a,b,FR,'metal','bud')
        bx(f,h0,x-.03,-.24,-.19,2.55,2.62,FR,'metal','blr');bx(f,x+.03,h1,-.24,-.19,2.55,2.62,FR,'metal','blr')
        blind(f,h0,x,a,b,.24,int(h0*3));blind(f,x,h1,a,b,.24,int(h0*5)+4)
    for i in range(n):
        if i%5==4 and n>5 and i not in door:                               # blind bay: vent grille
            x=i*w+w/2
            q(f,x-.6,x+.6,.5,1.5,.012,'#5f5d55','metal_panel')
            for j in range(4):bx(f,x-.55,x+.55,.012,.07,.62+j*.22,.68+j*.22,STEEL,'metal','blr')
    if n>20:                                                               # planters, benches, racks under the ledge
        for i,(h0,h1,_,_) in enumerate(holes):
            if any(abs((h0+h1)/2-(d+.5)*w)<6 for d in door):continue
            if i%4==1:
                bx(f,h0,h1,.02,.62,-.3,.55,CON,skip='bd');q(f,h0+.1,h1-.1,.55,.8,.34,'#4f5a34','paint')
                f.poly([(h0+.1,-.1,.55),(h1-.1,-.1,.55),(h1-.1,-.34,.8),(h0+.1,-.34,.8)],'paint','#59653a')
                f.poly([(h0+.1,-.34,.8),(h1-.1,-.34,.8),(h1-.1,-.58,.55),(h0+.1,-.58,.55)],'paint','#47512f')
            elif i%8==3:bench(f,h0,h1,.15)
            elif i%8==7:rack(f,h0+.2,4,.25)
        for i in range(2,n,5):pipe(f,i*w,0,3.55,d=.12)
    for i in door:
        x=i*w+w/2
        if n<=20:doors(f,x,0,2,0,d=.02);bx(f,x-1.6,x+1.6,0,1.1,2.95,3.2,LITE);bx(f,x-1.4,x+1.4,0,1.5,-.4,.03,PAVE);continue
        doors(f,x,0,4,0,d=.02,wide=1.05)                                    # the east front entrance
        bx(f,x-5.6,x+5.6,0,4.4,3.05,3.75,LITE,skip='b')                      # deep board-formed canopy
        for e in (-5.2,4.6):bx(f,x+e,x+e+.6,0,4.0,-.4,3.05,CON,skip='bud')
        for k in range(1,9):q(f,x-5.6+k*1.245,x-5.55+k*1.245,3.1,3.7,4.406,SHADE)
        bx(f,x-5.0,x+5.0,0,4.3,-.4,.04,PAVE);bx(f,x-4.6,x+4.6,4.3,4.65,-.4,-.02,PAVE)
        for e in (-3.6,-1.8,1.8,3.6):
            f.tube((x+e,-4.9,-.3),(x+e,-4.9,.9),.11,n=6,slot='concrete',color=CON2)
        bench(f,x-4.3,x-2.5,.3);rack(f,x+2.6,3,.4)
        for e in (-.9,.9):bx(f,x+e-.25,x+e+.25,1.4,1.9,3.01,3.05,'#e3ddc6','metal',skip='u')
        for e in (-2.9,2.9):q(f,x+e-.45,x+e+.45,.4,2.75,.012,GL,'glass')

def build(b,lod,m,pieces):
    ring,towers,court_s,court_n=plan();t=Mesh();T=unary_union(towers)
    courts=unary_union([court_s,court_n])
    lv1=ring.difference(T)
    lv2=ring.intersection(rect(-24.1,24.1,-60,60)).difference(T)
    lv3=ring.intersection(rect(-20,20,-60,60)).difference(T)
    long=lambda p,r,U:abs(p[0]-r[0])<.05 and abs(abs(p[0])-U)<.3
    # ---- level 1: flush at the ends, set back behind square piers on the long sides
    g1=ring.intersection(rect(-24.9,24.9,-60,60)).difference(T)
    for p,r in rings(g1):
        L=math.dist(p,r)
        if abs(p[1]-37.27)<.1 and abs(r[1]-37.27)<.1:                      # north entrance wall, floor at 1.5 m
            def fn(f,L):
                q(f,0,L,BASE,4.3,0,CON2);mid=L/2
                for s in (-6.6,-3.3,3.3,6.6):
                    q(f,mid+s-1.3,mid+s+1.3,2.4,3.9,.012,GL,'glass')
                    if not lod:
                        for x in (-.45,.45):bx(f,mid+s+x-.03,mid+s+x+.03,.012,.07,2.4,3.9,FR,'metal')
                doors(f,mid,1.5,4,lod,d=.03)
                bx(f,mid-3,mid+3,0,2.2,3.95,4.25,LITE)
            face(t,p,r,fn)
        else:
            side=long(p,r,24.9)
            face(t,p,r,lambda f,L,side=side,p=p:ground(f,L,lod,3.85 if side else 4.3,(.535,) if side and L>60 and p[0]>0 else (.5,) if side and L>60 else ((.6,) if L>12 and p[1]<-40 else ())))
    for s in (-1,1):
        e=26.52 if s>0 else 26.6;v0,v1=(-43.23,40.72) if s>0 else (-43.13,40.63)
        a,c=sorted((s*24.9,s*e))
        t.box(a,c,v0,v1,3.8,4.3,'concrete',LITE,'du')                       # ledge slab
        t.poly([(a,v0,3.8),(a,v1,3.8),(c,v1,3.8),(c,v0,3.8)],'concrete',SHADE)   # soffit
        t.poly([(a,v0,4.3),(c,v0,4.3),(c,v1,4.3),(a,v1,4.3)],'concrete',PAVE)
        a2,c2=sorted((s*24.1,s*24.9));t.poly([(a2,v0,4.3),(c2,v0,4.3),(c2,v1,4.3),(a2,v1,4.3)],'concrete',PAVE)
        u0,u1=sorted((s*(e-.28),s*(e-.02)));t.box(u0,u1,v0+.02,v1-.02,4.3,4.62,'concrete',LITE,'d')
        for k in range(15):
            v=v0+.35+k*(v1-v0-.7)/14;u=s*(e-.42)
            t.box(u-.3,u+.3,v-.3,v+.3,BASE,3.8,'concrete',CON,'ud' if lod==0 else 'udfb' if k%2 else 'ud')
    # ---- level 2
    for p,r in rings(lv2):
        L=math.dist(p,r)
        if L<1.2:face(t,p,r,lambda f,L:q(f,0,L,4.3,8.2,0,CON));continue
        h=((3,13,23) if p[0]>0 else (5,15)) if L>60 else ()
        face(t,p,r,lambda f,L,h=h:fins(f,L,lod,4.3,8.2,3.0,.5,.75,h))
    for s in (-1,1):
        v0,v1=(-43.23,40.72) if s>0 else (-43.13,40.63)
        a,c=sorted((s*23.7,s*24.55))
        t.box(a,c,v0-.02,v1+.02,7.65,8.62,'concrete',LITE,'')                # fascia over level 2
        a,c=sorted((s*20,s*23.7));t.poly([(a,v0,8.2),(c,v0,8.2),(c,v1,8.2),(a,v1,8.2)],'roof_membrane',ROOF)
    # ---- level 3, set back, under the cantilevered fascia
    for p,r in rings(lv3):
        L=math.dist(p,r)
        side=long(p,r,20)
        def fn(f,L,side=side):
            if not side and not lod:bx(f,0,L,0,.55,7.75,8.3,LITE,skip='blr')
            ribbon(f,L,lod,8.2,8.75,10.8)
        face(t,p,r,fn)
    # ---- top roof inside the parapet rim
    roof=rect(-20,20,-46.41,43.72).intersection(lv3).difference(courts).difference(T)
    deck(t,roof,9.5,ROOF)
    # the heavy fascia over the top storey, one mitred ring so that corners close
    out=lv3.buffer(.45,join_style=2);inn=lv3.buffer(-.55,join_style=2);band=out.difference(inn)
    deck(t,band,10.8,LITE,'concrete')
    if not lod:
        for u0,u1,v0,v1 in cells(band,*cuts(band)):
            t.poly([(u0,v1,9.6),(u1,v1,9.6),(u1,v0,9.6),(u0,v0,9.6)],'concrete',SHADE)
    for p,r in rings(out):
        def fn(f,L):
            q(f,0,L,9.6,10.8,0,LITE)
            if not lod:
                k=max(1,round(L/4.4))
                for i in range(1,k):q(f,i*L/k-.025,i*L/k+.025,9.66,10.74,.006,SHADE)
                for i in range(k):
                    x=(i+.12+((i*7)%9)*.08)*L/k
                    q(f,x,x+.05+(i%3)*.03,9.62,9.85+((i*5)%7)*.1,.006,'#ada691')
        face(t,p,r,fn)
    for p,r in rings(inn):face(t,r,p,lambda f,L:q(f,0,L,9.5,10.8,0,SHADE))
    # ---- courtyards: walls face inward, three storeys of windows
    for reg,z0 in ((court_s,0.),(court_n,1.5)):
        for p,r in rings(reg):
            def fn(f,L,z0=z0,p=p,r=r):
                far=z0>1 and abs(p[1]-17.1)<.1 and abs(r[1]-17.1)<.1
                x0,x1=L,0                                                   # inward face: right to left
                def wall(f2):
                    base=5.5 if far else z0
                    if lod:
                        q(f2,0,L,base,9.8,0,CON)
                        if L>4:
                            for a in ((1.0,) if base>5 else (1.0,4.6)):q(f2,.6,L-.6,base+a,base+a+1.8,.02,GL,'glass')
                            q(f2,.6,L-.6,8.4,9.3,.02,GL,'glass')
                        return
                    n=max(1,round(L/2.6));w=L/n;z=base
                    for top in (4.3,7.6,9.8):
                        if top-z<2.2:q(f2,0,L,z,top,0,CON);z=top;continue
                        h=[(i*w+.55,(i+1)*w-.55,z+.9,top-.55) for i in range(n)] if L>2.6 else []
                        pierced(f2,0,L,z,top,h,CON,'concrete',0)
                        for h0,h1,a,c in h:opening(f2,h0,h1,a,c,.25,GL,(LITE,SHADE),'concrete',0)
                        if top<9:bx(f2,0,L,0,.16,top-.18,top,LITE,skip='blr')
                        z=top
                wall(f)
            face(t,r,p,fn)
    # courtyard kerbs
    if not lod:
        for reg in (court_s,court_n):
            g=reg.buffer(.3,join_style=2).difference(reg)
            deck(t,g,9.82,LITE,'concrete')
    deck(t,court_s,.03,PAVE,'concrete')
    deck(t,rect(-10.5,10.5,5.9,12.9),1.5,PAVE,'concrete')
    t.poly([(-10.5,12.9,5.5),(10.5,12.9,5.5),(10.5,17.1,5.5),(-10.5,17.1,5.5)],'roof_membrane',ROOF)
    face(t,(-10.5,12.9),(10.5,12.9),lambda f,L:(q(f,0,L,5.0,5.5,0,LITE),q(f,0,L,1.5,5.0,-.5,GL,'glass'),
         [bx(f,x-.2,x+.2,-.4,0,1.5,5.0,CON) for x in (.2,4.2,8.4,12.6,16.8,L-.2)] if not lod else None))
    if not lod:                                                            # planters and a bench slab in the south court
        for u,v,w,d in ((-7,-21,4,4),(-3,-9,6,2.4),(2,-19,2.4,5)):
            t.box(u,u+w,v,v+d,0,.55,'concrete',CON2,'d');t.box(u+.25,u+w-.25,v+.25,v+d-.25,.55,.75,'paint','#4f5a34','d')
    # ---- stair towers
    for k,tw in enumerate(towers):
        for p,r in rings(tw):
            def fn(f,L,p=p,r=r):
                if lod:q(f,0,L,BASE,12.2,0,LITE);return
                if L>4:
                    h=[(L/2-.22,L/2+.22,1.2,11.0)]
                    pierced(f,0,L,BASE,12.2,h,LITE,'concrete',0);opening(f,*h[0],.35,GL,(CON,SHADE),'concrete',0)
                    for j in range(1,6):bx(f,L/2-.22,L/2+.22,-.35,-.02,1.2+j*1.63,1.34+j*1.63,CON,skip='blr')
                    for j in range(1,4):q(f,.05,L-.05,j*3.3-.03,j*3.3+.03,.005,SHADE)
                    for x in (.45,.9,L-1.04,L-.59):bx(f,x,x+.14,0,.07,.02,11.9,CON,skip='bud')
                else:
                    q(f,0,L,BASE,12.2,0,LITE)
                    for j in range(1,4):q(f,.05,L-.05,j*3.3-.03,j*3.3+.03,.005,SHADE)
            face(t,p,r,fn)
        c=list(tw.exterior.coords)[:-1]
        if not tw.exterior.is_ccw:c=c[::-1]
        t.poly([(u,v,12.2) for u,v in c],'roof_membrane',ROOF)
    # ---- roof plant houses
    for u0,u1,v0,v1,z1,z0 in ((6.36,19.42,-24.14,-16.71,13.5,9.5),(-10.3,-3.0,13.0,19.2,11.9,5.5)):
        for p,r in rings(rect(u0,u1,v0,v1)):
            def fn(f,L,z0=z0,z1=z1):
                q(f,0,L,z0,z1,0,CON2)
                if lod:return
                bx(f,0,L,0,.12,z1-.28,z1,LITE,skip='blr')
                n=int(L//3.4)
                for i in range(n):
                    x=(i+.5)*L/n
                    q(f,x-1.0,x+1.0,z1-1.9,z1-.6,.012,'#66655e','metal_panel')
                    for j in range(4):bx(f,x-.95,x+.95,.012,.08,z1-1.78+j*.3,z1-1.7+j*.3,STEEL,'metal','blr')
            face(t,p,r,fn)
        t.poly([(u0,v0,z1),(u1,v0,z1),(u1,v1,z1),(u0,v1,z1)],'roof_membrane',ROOF)
    for u0,u1,v0,v1,z in ((-1.2,1.2,-5,-2.7,10.6),(-4.8,-2.4,.2,4.2,10.3),(2.2,4.6,.2,4.2,10.5),(13,17,-2.6,-.8,10.5),(13.5,15.5,-10.4,-7.6,10.6)):
        t.box(u0,u1,v0,v1,9.5,z,'metal_panel',STEEL,'d')
    for u,v in ((8,-20.5),(12,-20.5)):t.tube((u,v,13.5),(u,v,14.5),.35,n=6 if lod else 10,slot='metal',color='#6c6e6e')
    if not lod:                                                            # roof: walk pads, repairs, ducts, skylights
        flat=lambda u0,u1,v0,v1,z,c,sl='roof_membrane':t.poly([(u0,v0,z),(u1,v0,z),(u1,v1,z),(u0,v1,z)],sl,c)
        for k in range(30):flat(-13.6,-12.8,-37+k*2.4,-35.3+k*2.4,9.53,'#98948a','concrete')
        for k in range(12):flat(13.2+k*0,14.0,-13+k*2.4,-11.3+k*2.4,9.53,'#98948a','concrete')
        for u0,u1,v0,v1,c in ((-19,-14.5,-39,-27,'#69665e'),(-9,3,-37,-30,'#858177'),(14,19,18,33,'#69665e'),(-19,-15,26,36,'#858177'),(-8,9,-2.2,-.4,'#69665e'),(-6,8,22,34,'#817d73')):
            flat(u0,u1,v0,v1,9.512,c)
        for u,v0,v1 in ((-17.6,-24,-6),(17.4,-6,14)):
            t.box(u,u+.9,v0,v1,9.75,10.3,'metal_panel',STEEL,'')
            for k in range(5):t.box(u+.15,u+.75,v0+.5+k*(v1-v0-1.4)/4,v0+.9+k*(v1-v0-1.4)/4,9.5,9.75,'metal',FR,'du')
        for k in range(5):
            v=3+k*4.3
            t.box(-18.4,-15.4,v,v+2.4,9.5,9.95,'concrete',CON2,'du')
            t.poly([(-18.4,v,9.95),(-15.4,v,9.95),(-15.4,v+1.2,10.45),(-18.4,v+1.2,10.45)],'glass','#4a5a62')
            t.poly([(-18.4,v+1.2,10.45),(-15.4,v+1.2,10.45),(-15.4,v+2.4,9.95),(-18.4,v+2.4,9.95)],'glass','#3b484f')
            t.poly([(-18.4,v,9.95),(-18.4,v+1.2,10.45),(-18.4,v+2.4,9.95)],'metal',FR)
            t.poly([(-15.4,v,9.95),(-15.4,v+2.4,9.95),(-15.4,v+1.2,10.45)],'metal',FR)
    # ---- north entrance: raised deck, steps and the long ramp with its walls
    t.box(-10.56,10.67,37.27,40.63,BASE,1.5,'concrete',CON2,'uf')
    t.poly([(-10.56,37.27,1.5),(10.67,37.27,1.5),(10.67,40.63,1.5),(-10.56,40.63,1.5)],'concrete',PAVE)
    n=1 if lod else 8
    for i in range(n):                                                      # eight risers down to the north
        z=1.5*(n-i)/(n+1);t.box(-2.4,6.4,40.63+i*.32*8/n,40.63+(i+1)*.32*8/n,BASE,z,'concrete',LITE,'df')
    va,vb=40.63,54.6
    t.poly([(-9.6,va,1.5),(-5.0,va,1.5),(-5.0,vb,.02),(-9.6,vb,.02)],'concrete',PAVE)
    for u0,u1 in ((-10.05,-9.6),(-5.0,-4.55)):
        a,c,d,e=(va,2.5),(vb,1.0),(vb,BASE),(va,BASE)
        t.poly([(u1,*e),(u1,*d),(u1,*c),(u1,*a)],'concrete',CON)
        t.poly([(u0,*d),(u0,*e),(u0,*a),(u0,*c)],'concrete',CON)
        t.poly([(u0,va,2.5),(u1,va,2.5),(u1,vb,1.0),(u0,vb,1.0)][::1],'concrete',LITE)
        t.poly([(u1,vb,BASE),(u0,vb,BASE),(u0,vb,1.0),(u1,vb,1.0)],'concrete',CON)
    if not lod:
        for u0 in (-10.3,6.5,-2.7):                                         # deck rails beside the ramp and steps
            u1={-10.3:-10.0,6.5:10.5,-2.7:-4.5}[u0]
            a,c=sorted((u0,u1)) if u0!=-10.3 else (-10.5,-10.08)
            for u in (a,(a+c)/2,c):t.tube((u,40.55,1.5),(u,40.55,2.55),.03,n=5,slot='metal',color=FR,caps=False)
            t.box(a,c,40.52,40.58,2.52,2.58,'metal',FR)
        for u in (-2.4,2.0,6.4):
            t.tube((u,40.7,1.3),(u,40.7,2.35),.03,n=5,slot='metal',color=FR,caps=False)
            t.tube((u,43.1,.2),(u,43.1,1.2),.03,n=5,slot='metal',color=FR,caps=False)
            t.tube((u,40.7,2.35),(u,43.1,1.2),.04,n=6,slot='metal',color=FR)
        for u in (-9.82,-4.77):                                              # hand rails along the ramp walls
            for i in range(6):
                v=va+.2+i*(vb-va-.4)/5;z=2.5-1.5*(v-va)/(vb-va)
                t.tube((u,v,z-.05),(u,v,z+.45),.025,n=4,slot='metal',color=FR,caps=False)
            t.tube((u,va+.2,2.93),(u,vb-.2,1.47),.035,n=5,slot='metal',color=FR)
    m.add(t,yaw=TH)
    if lod:return
    c,s=math.cos(TH),math.sin(TH)
    def put(name,u,v,z,yaw=0,sc=1):pieces.append((name,u*c-v*s,u*s+v*c,z,TH+yaw,sc,sc))
    for u,v in ((-14,-30),(-15,-12),(-14,28),(13,8),(14,26),(2,30)):put('rtu_large',u,v,9.5,math.pi/2)
    for u,v in ((-6,26),(8,31),(-16,6),(15,-34),(-3,-33),(6,-32),(1,22)):put('rtu_small',u,v,9.5)
    taken=unary_union([court_s,court_n,rect(6.3,19.5,-24.2,-16.6),rect(-10.4,-2.9,12.9,19.3)]).buffer(.6)
    for k in range(16):
        u,v=-17+(k*7)%34,-37+k*4.6 if not -5<-37+k*4.6<18 else 24+k
        if not taken.intersects(Point(u,v)):put('roof_vent' if k%2 else 'vent_stack',u,v,9.5)
    for u in (-3.2,3.2):put('sconce',u,37.3,3.0,math.pi)
