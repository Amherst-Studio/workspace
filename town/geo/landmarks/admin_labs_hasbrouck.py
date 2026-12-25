"""Hasbrouck Laboratory Addition, UMass Amherst (toa-10800): physics. South laboratory bar, fan lecture hall, round
lecture drum and slanted north wing, joined by a low link.

KNOWN (measured: record ring and USGS QL1 lidar of 2015): bar 22 x 59 m, main roof 15.5 m above the east ground, ends
 stepping to 15.9 and 12.4 m, two penthouses to 18.5; link 4.7 m; fan-shaped hall with a curved west wall, roof 8.7 m;
 north wing 8.7 m; a round drum about 13.5 m across with a shallow pointed roof to 13.5 m; ground 3.5 m lower west of
 the bar and about 1 m lower by the north parts.
READ (search summaries of YouMass pages): laboratory 1947-50 in brick; addition 1961-64 by Desmond & Lord.
INFERRED: brick with concrete trim for the addition; the fan and the drum are lecture halls; four storeys in the bar
 over an exposed basement on the west.
INVENTED: all windows, piers, doors, canopies, colours, louvres, railings, roof kit. No photograph was seen.
ART PASS, all invented: the limestone front door bay on the east face, window shades and air conditioners, the south-end
 windows and door, sun fins on the north wing, rain pipes, drum door and slit windows, benches, racks and lamps."""
import math,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from admin_labs_common import *

NAME='admin_labs_hasbrouck'
IDS=['toa-10800']
TH=math.radians(7.61)
BR='#8d5040';BR2='#84493b';BRD='#6f3f35';CON='#b7b0a0';LITE='#c5beae';SHADE='#8c8678';GL='#29353b';GL2='#35434a';FR='#3f4140'
ROOF='#716d66';PAVE='#9b978c';STEEL='#8b8e8f';SEAM='#6f7a76';BASE=-4.2
DRUM=(-11.8,39.2,6.75)

def labwall(f,L,lod,z0,floors,h,bay=3.6,dead=(),base=True,nopier=()):
    """Brick piers standing proud of recessed window bays: stone sill, concrete spandrel band at each floor."""
    top=z0+floors*h
    n=max(1,round(L/bay));w=L/n
    if lod:
        q(f,0,L,BASE,top,0,BR,'brick')
        for k in range(floors):
            for i in range(n):
                if i not in dead:q(f,i*w+.55,(i+1)*w-.55,z0+k*h+1.0,z0+k*h+3.1,.02,GL,'glass')
        return
    if base:q(f,0,L,BASE,z0+.6,0,SHADE);bx(f,0,L,0,.12,z0+.45,z0+.62,CON,skip='blr')
    zz=z0+.6 if base else BASE
    for k in range(floors):
        a,b=z0+k*h+1.05,z0+k*h+3.15
        holes=[(i*w+.62,(i+1)*w-.62,a,b) for i in range(n) if i not in dead]
        end=z0+(k+1)*h
        pierced(f,0,L,zz,end,holes,BR if k%2==0 else BR,'brick',0);zz=end
        for h0,h1,_,_ in holes:
            opening(f,h0,h1,a,b,.3,GL if int(h0*7+k)%5 else GL2,(LITE,BRD),'brick',0)
            bx(f,h0-.1,h1+.1,0,.1,a-.16,a,LITE)
            bx(f,h0-.1,h1+.1,0,.06,b,b+.22,CON)
            x=(h0+h1)/2;bx(f,x-.03,x+.03,-.3,-.24,a,b,FR,'metal','bud')
            sd=int(h0*3)+k*5;blind(f,h0,x,a,b,.3,sd);blind(f,x,h1,a,b,.3,sd+8)
            if sd%13==4:bx(f,h0+.12,x-.14,-.28,.3,a+.01,a+.46,'#b9b8ae','metal')      # window air conditioner
            if sd%4==1:q(f,h0+.2,h1-.35,a-.75,a-.17,.006,BRD,'brick')
            bx(f,h0,x-.03,-.3,-.26,a+.62,a+.68,FR,'metal','blr');bx(f,x+.03,h1,-.3,-.26,a+.62,a+.68,FR,'metal','blr')
        if k<floors-1:bx(f,0,L,0,.05,end-.16,end+.12,CON,skip='blr')
    for i in range(n+1):                                                   # piers run from the plinth to the coping
        if i in nopier:continue
        x=min(max(i*w,.3),L-.3)
        bx(f,x-.28,x+.28,0,.24,z0+.63,top-.5,BR2,'brick','bud')
    bx(f,0,L,0,.32,top-.5,top,LITE)
    if floors==4:bx(f,0,L,.02,.3,z0+3*h+.72,z0+3*h+.98,LITE,skip='blr')        # sill course under the top floor

def blindwall(f,L,lod,z0,top,slits=0,fins=0,band=1.1,color=BR):
    if lod:q(f,0,L,BASE,top-band,0,color,'brick');q(f,0,L,top-band,top,0,LITE);return
    q(f,0,L,BASE,z0+.6,0,SHADE)
    if slits:
        holes=[((i+.5)*L/slits-.3,(i+.5)*L/slits+.3,z0+1.6,top-band-.8) for i in range(slits)]
        pierced(f,0,L,z0+.6,top-band,holes,color,'brick',0)
        for h0,h1,a,b in holes:
            opening(f,h0,h1,a,b,.3,GL,(LITE,BRD),'brick',0)
            z=a+1.4
            while z<b-.3:bx(f,h0,h1,-.3,-.04,z,z+.1,CON,skip='blr');z+=1.4
    else:q(f,0,L,z0+.6,top-band,0,color,'brick')
    if fins:
        for i in range(1,fins):
            x=i*L/fins;bx(f,x-.2,x+.2,0,.35,z0+.6,top-band,CON,skip='bud')
    bx(f,0,L,0,.2,top-band,top,LITE,skip='blr')
    bx(f,0,L,.2,.3,top-.22,top,CON,skip='blr')

def louvre(f,x0,x1,z0,z1,d=.02):
    q(f,x0,x1,z0,z1,d,'#565650','metal_panel');z=z0+.1
    while z<z1-.12:bx(f,x0+.06,x1-.06,d,d+.07,z,z+.07,STEEL,'metal','blr');z+=.27

def block(t,lod,u0,u1,v0,v1,z,fn=None,skip=(),roofz=None,color=CON):
    """A box of walls seen from outside; fn(side,f,L) draws each of s e n w."""
    c=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
    for i,side in enumerate('senw'):
        if side in skip:continue
        face(t,c[i],c[(i+1)%4],lambda f,L,side=side:fn(side,f,L))
    t.poly([(u0,v0,roofz or z-.3),(u1,v0,roofz or z-.3),(u1,v1,roofz or z-.3),(u0,v1,roofz or z-.3)],'roof_membrane',ROOF)

def inside(t,u0,u1,v0,v1,z0,z1,sides='senw'):
    """Inner faces of a parapet (seen from towers and hills)."""
    c=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
    for i,side in enumerate('senw'):
        if side in sides:
            face(t,c[i],c[(i+1)%4],lambda f,L:f.poly([(L,.3,z0),(0,.3,z0),(0,.3,z1),(L,.3,z1)],'concrete',SHADE))

def parapet(t,P,z0,z1,skip=()):
    """Inner face of a low parapet round a polygon roof, so that the far side never shows as a bare line."""
    for i,a in enumerate(P):
        if i in skip:continue
        face(t,a,P[(i+1)%len(P)],lambda f,L:(f.poly([(L-.2,.22,z0),(.2,.22,z0),(.2,.22,z1),(L-.2,.22,z1)],'concrete',SHADE),
            f.poly([(0,0,z1),(L,0,z1),(L-.2,.22,z1),(.2,.22,z1)],'concrete',LITE)) if L>.8 else None)

def frontispiece(f,L,lod):
    """The front door of the 1947 bar: a limestone frame with a tall stair window above it."""
    w=L/12;x=6*w;h=w-.3
    if lod:q(f,x-h,x+h,.45,14.6,.3,LITE);q(f,x-1.6,x+1.6,.45,3.0,.32,GL,'glass');q(f,x-1.6,x+1.6,4.7,13.6,.32,GL,'glass');return
    for x0,x1 in ((x-h,x-2.0),(x+2.0,x+h)):bx(f,x0,x1,0,.5,-.6,14.6,LITE,skip='bd')
    bx(f,x-h-.15,x+h+.15,0,.6,14.6,15.0,LITE)
    bx(f,x-2.0,x+2.0,0,.42,3.55,4.7,LITE,skip='blr');bx(f,x-2.0,x+2.0,0,.42,13.6,14.6,LITE,skip='blr')
    q(f,x-2.0,x+2.0,4.7,13.6,.07,GL2,'glass')
    for e in (-2.0,-.72,.62,1.9):bx(f,x+e,x+e+.1,.07,.3,4.7,13.6,CON,skip='bud')
    for z in (5.9,7.9,9.0,11.0,12.1):bx(f,x-2.0,x+2.0,.07,.2,z,z+(.55 if z in (7.9,11.0) else .08),CON if z in (7.9,11.0) else FR,skip='blr')
    q(f,x-2.0,x+2.0,.45,3.55,.02,'#3a302a','paint');doors(f,x,.45,3,0,d=.05)
    bx(f,x-2.6,x+2.6,0,1.7,3.45,3.75,LITE)
    for j,z in enumerate((.45,.3,.15)):
        bx(f,x-2.8-j*.2,x+2.8+j*.2,0 if j==0 else 1.5+(j-1)*.35,1.5+j*.35,-.6,z,CON,skip='bd')
    for e in (-3.0,3.0):
        bx(f,x+e-.3,x+e+.3,0,2.3,-.6,.85,LITE,skip='bd')
        f.tube((x+e,-2.0,.85),(x+e,-2.0,1.7),.05,n=6,slot='metal',color=FR,caps=False)
        bx(f,x+e-.16,x+e+.16,1.84,2.16,1.7,2.1,'#e3ddc6','metal',skip='')
    bench(f,x-6.4,x-4.6,.7);rack(f,x+4.4,5,.6)

def bar(t,lod):
    U0,U1=-5.5,16.5
    def main(side,f,L):
        if side=='s':                                  # the end of the main roof, standing over the lower end terraces
            q(f,0,5.5,12.1,15.5,0,BR,'brick');q(f,16.5,L,12.1,15.5,0,BR,'brick')
            if not lod:bx(f,0,5.5,0,.25,15.0,15.5,LITE,skip='b');bx(f,16.5,L,0,.25,15.0,15.5,LITE,skip='b')
        elif side=='e':
            labwall(f,L,lod,0,4,3.875,3.6,dead=(0,5,6,11),nopier=(6,));frontispiece(f,L,lod)
            if not lod:pipe(f,L/12*.5,0,14.6);pipe(f,L-L/12*.5,0,14.6)
        elif side=='w':labwall(f,L,lod,0,4,3.875,3.6,dead=(5,))
        else:                                          # north end over the link
            q(f,0,L,15.0,15.5,0,LITE)
            zz=BASE
            for z,end in ((6.0,9.0),(9.9,15.0)):
                h=[] if lod else [(x-.9,x+.9,z,z+2.1) for x in (4,11,18)]
                pierced(f,0,L,zz,end,h,BR,'brick',lod);zz=end
                for h0,h1,a,b in h:
                    opening(f,h0,h1,a,b,.3,GL,(LITE,BRD),'brick',0);bx(f,h0-.1,h1+.1,0,.1,a-.14,a,LITE);bx(f,h0-.1,h1+.1,0,.06,b,b+.22,CON)
                    bx(f,(h0+h1)/2-.03,(h0+h1)/2+.03,-.3,-.24,a,b,FR,'metal','bud')
            if not lod:pipe(f,1.2,4.6,14.6);pipe(f,L-1.2,4.6,14.6)
    block(t,lod,U0,U1,-48,-5,15.5,main,roofz=15.15)
    if not lod:inside(t,U0,U1,-48,-5,15.15,15.5,'senw')
    # south end: stair core up to 15.9 between two lower wings at 12.4
    def core(side,f,L):
        q(f,0,L,12.1,15.9,0,BR,'brick')
        if lod:return
        bx(f,0,L,0,.2,15.45,15.9,LITE,skip='blr')
        if side=='s':
            for x in (2.2,5.5,8.8):q(f,x-.35,x+.35,12.9,15.1,.012,GL,'glass');bx(f,x-.45,x+.45,.012,.14,12.76,12.9,LITE)
    block(t,lod,0,11,-60,-48,15.9,core,skip='n',roofz=15.6)
    face(t,(11,-48),(0,-48),lambda f,L:q(f,0,L,15.15,15.9,0,BR2,'brick'))
    def low(side,f,L):
        if side=='s':
            labwall(f,L,lod,0,3,3.875,3.6,dead=(0,5))
            q(f,0,L,11.625,12.4,0,CON)
            if not lod:
                doors(f,L/12,.0,1,0,d=.3);bx(f,L/12-1.0,L/12+1.0,0,1.0,2.8,3.0,LITE)
                pipe(f,L/6,0,11.4);pipe(f,L-L/6,0,11.4)
                louvre(f,L-2.7,L-.9,4.6,6.4,.012)
        elif side in 'ew':
            labwall(f,L,lod,0,3,3.875,3.9,dead=(0,3) if side=='w' else (0,))
            q(f,0,L,11.625,12.4,0,CON)
        else:q(f,0,L,BASE,12.4,0,BR,'brick')
    ring_u0,ring_u1=-4.85,16.5
    block(t,lod,ring_u0,ring_u1,-63.7,-60,12.4,low,skip='n',roofz=12.1)
    for a,b,side in ((ring_u0,0,'w'),(11,ring_u1,'e')):
        p0,p1=((b,-60),(b,-48)) if side=='e' else ((a,-48),(a,-60))
        face(t,p0,p1,lambda f,L,side=side:low(side,f,L))
        if side=='e':
            def stoop(f,L):
                doors(f,2.0,.1,2,lod,d=.05);bx(f,.5,3.5,0,1.5,2.95,3.2,LITE)
                if not lod:
                    bx(f,.4,3.6,0,1.4,-.8,.08,CON)
                    for j in range(3):bx(f,.4,3.6,1.4+.3*j,1.7+.3*j,-.8,-.07-.15*j,LITE,skip='bd')
                    for x in (.45,3.55):f.tube((x,-1.35,0),(x,-1.35,1.05),.03,n=5,slot='metal',color=FR,caps=False)
            face(t,(b,-60),(b,-48),stoop)
        t.poly([(a,-60,12.1),(b,-60,12.1),(b,-48,12.1),(a,-48,12.1)],'roof_membrane',ROOF)
    # close the main block south face below the wings' roofs where the wings are narrower than the bar
    face(t,(U0,-48),(ring_u0,-48),lambda f,L:q(f,0,L,BASE,12.1,0,BR,'brick'))
    # penthouses with louvres
    def pent(z0,z1):
        def fn(side,f,L):
            q(f,0,L,z0,z1,0,BR2,'brick')
            if lod:return
            bx(f,0,L,0,.16,z1-.3,z1,LITE,skip='blr')
            n=max(1,int(L//4.5))
            for i in range(n):louvre(f,(i+.5)*L/n-1.3,(i+.5)*L/n+1.3,z0+.7,z1-.7,.012)
        return fn
    block(t,lod,0,9.5,-31,-7,18.5,pent(15.15,18.5),roofz=18.4)
    block(t,lod,1.5,8.5,-55,-49,18.6,pent(15.6,18.6),roofz=18.55)
    # flues, antennas and the fume hood stacks a physics lab carries
    for u,v,z,r in ((3,-29,20.1,.22),(5.5,-28,19.8,.3),(7.4,-30,20.1,.22),(4,-33,19.4,.1)):
        t.tube((u,v,15.1),(u,v,z),r,n=5 if lod else 8,slot='metal',color=STEEL)
    for k in range(6):
        v=-45+k*2.6;t.tube((12.6,v,15.15),(12.6,v,17.0),.24,n=5 if lod else 8,slot='metal',color='#6e7071')
        if not lod:t.tube((12.6,v,17.0),(12.6,v,17.25),.34,.3,n=8,slot='metal',color=FR)
    for u0,u1,v0,v1,z in ((-3.6,-1,-22,-15,16.6),(-3.6,-1,-40,-34,16.4),(11,14.6,-20,-15,16.8)):
        t.box(u0,u1,v0,v1,15.15,z,'metal_panel',STEEL,'d')
    # west: the basement shows where the ground falls, with a concrete terrace and service doors
    a,b=-7.1,U0
    t.poly([(a,-58.16,1.0),(b,-58.16,1.0),(b,-5,1.0),(a,-5,1.0)],'concrete',PAVE)
    def area(f,L):
        if lod:q(f,0,L,BASE,1.0,0,CON);return
        holes=[(x,x+2.2,-2.7,-.6) for x in (3,9,15,33,39,45)]
        pierced(f,0,L,BASE,1.0,holes,CON,'concrete',0)
        for h0,h1,z0,z1 in holes:
            opening(f,h0,h1,z0,z1,.3,GL,(LITE,SHADE),'concrete',0);x=(h0+h1)/2;bx(f,x-.03,x+.03,-.3,-.24,z0,z1,FR,'metal','bud')
        doors(f,24,-3.5,2,0);bx(f,21.8,26.2,0,1.4,-.75,-.5,LITE)
        louvre(f,27.5,30.5,-2.8,-.8);bx(f,0,L,0,.12,.82,1.0,LITE,skip='blr')
    face(t,(a,-5),(a,-58.16),area)
    face(t,(a,-58.16),(b,-58.16),lambda f,L:q(f,0,L,BASE,1.0,0,CON))
    if not lod:
        for i in range(14):
            v=-57.9+i*4.05
            t.tube((-6.95,v,1.0),(-6.95,v,2.05),.03,n=5,slot='metal',color=FR,caps=False)
        t.box(-6.98,-6.92,-57.9,-5.25,2.02,2.08,'metal',FR)

def link(t,lod):
    u0,u1,v0,v1=-1.0,12.1,-5.0,18.5
    def front(f,L):
        if lod:q(f,0,L,BASE,.3,0,SHADE);q(f,0,L,.3,3.5,0,GL,'glass');q(f,0,L,3.5,4.7,0,LITE);return
        q(f,0,L,BASE,.12,0,SHADE);q(f,0,L,3.5,4.7,0,LITE);bx(f,0,L,0,.12,4.5,4.7,CON,skip='blr')
        q(f,0,L,.12,3.5,-.35,GL,'glass')
        f.poly([(0,0,.12),(L,0,.12),(L,.35,.12),(0,.35,.12)],'concrete',PAVE)
        f.poly([(0,.35,3.5),(L,.35,3.5),(L,0,3.5),(0,0,3.5)],'concrete',SHADE)
        n=max(1,round(L/1.5))
        for i in range(n+1):
            x=min(max(i*L/n,.21),L-.21)
            if i%4==0:bx(f,x-.2,x+.2,-.35,.08,.12,3.5,BR,'brick','bud')
            else:bx(f,x-.035,x+.035,-.35,-.28,.12,3.5,FR,'metal','bud')
    face(t,(u1,v0),(u1,v1),front)
    t.poly([(u0,v0,4.55),(u1,v0,4.55),(u1,v1,4.55),(u0,v1,4.55)],'roof_membrane',ROOF)
    face(t,(u1,v1),(u0,v1),lambda f,L:q(f,0,L,BASE,4.7,0,BR,'brick'))
    # the front door: a deep canopy on two round posts
    def entry(f,L):
        x=L*.36
        doors(f,x,.05,4,lod,d=.05)
        bx(f,x-3.4,x+3.4,0,2.8,3.15,3.55,LITE)
        if not lod:
            for e in (-3.0,3.0):f.tube((x+e,-2.45,-.3),(x+e,-2.45,3.15),.14,n=8,slot='concrete',color=CON,caps=False)
            bx(f,x-3.6,x+3.6,0,3.1,-.6,.04,PAVE)
            for e in (-1.5,1.5):bx(f,x+e-.2,x+e+.2,1.2,1.6,3.11,3.15,'#e3ddc6','metal',skip='u')
    face(t,(u1,v0),(u1,v1),entry)
    if not lod:
        for u,v in ((3,1),(7,9),(4,13)):t.box(u,u+2.4,v,v+1.6,4.55,5.5,'metal_panel',STEEL,'d')

def hall(t,lod):
    """Fan-shaped lecture hall: blind brick with concrete ribs under a deep concrete band."""
    P=[(-1.0,17.1),(-4.6,15.76),(-14.27,21.32),(-16.96,14.95),(-18.22,8.31),(-18.0,3.9),(-16.93,-.58),(-14.26,-7.8),(-7.09,-3.64),(-5.5,-5.0),(-1.0,-5.0)]
    for i in range(len(P)-2):
        a,b=P[i],P[i+1];L=math.dist(a,b)
        def fn(f,L,i=i):
            blindwall(f,L,lod,-1.0,8.7,fins=max(1,round(L/2.2)) if L>3 else 0,band=1.5)
            if lod or L<3:return
            bx(f,0,L,0,.14,-1.0,-.35,CON,skip='bd')
            if i in (3,8):pipe(f,L-.3,-1.0,7.0,d=.42)
            if i==4:bench(f,.8,2.8,.55,-1.0)
            if i in (1,6):doors(f,L/2,-1.0,2,0,d=.04);bx(f,L/2-1.8,L/2+1.8,0,1.6,1.95,2.2,LITE)
            else:
                n=max(1,round(L/2.2))
                for k in range(n):q(f,k*L/n+.35,(k+1)*L/n-.35,6.0,7.0,.012,GL,'glass')
        face(t,a,b,fn)
    t.poly([(u,v,8.45) for u,v in P],'roof_membrane',ROOF)
    def over(f,L):                                                     # its back wall shows above the link
        q(f,0,L,4.5,7.2,0,BR,'brick');q(f,0,L,7.2,8.7,0,LITE)
        if not lod:
            for k in range(6):x=(k+.5)*L/6;q(f,x-.9,x+.9,5.3,6.6,.012,GL,'glass')
    face(t,(-1.0,-5.0),(-1.0,17.1),over)
    if not lod:parapet(t,P,8.45,8.7,skip=(len(P)-2,))
    t.box(-4.2,-.6,2.0,11.0,8.45,11.2,'metal_panel','#8f9190','d')
    if not lod:
        face(t,(-4.2,11.0),(-4.2,2.0),lambda f,L:louvre(f,1,L-1,9.0,10.7,.01))
        for u,v in ((-12,0),(-9,13),(-14,8)):t.box(u,u+1.4,v,v+1.4,8.45,9.2,'metal_panel',STEEL,'d')

def drum(t,lod):
    u,v,r=DRUM;n=12 if lod else 28
    a=[(u+r*math.cos(2*math.pi*i/n),v+r*math.sin(2*math.pi*i/n)) for i in range(n)]
    for i in range(n):
        p,s=a[i],a[(i+1)%n]
        def fn(f,L,i=i):
            if lod:q(f,0,L,BASE,11,0,BR,'brick');return
            q(f,0,L,BASE,-.4,0,SHADE);q(f,0,L,-.4,9.6,0,BR,'brick');q(f,0,L,9.6,10.4,-.12,GL,'glass')
            f.poly([(0,0,9.6),(L,0,9.6),(L,.12,9.6),(0,.12,9.6)],'concrete',LITE)
            q(f,0,L,10.4,11,0,BR2,'brick')
            bx(f,0,L,0,.18,-.4,.5,CON,skip='blr')
            if i%4==1:
                for z in (2.4,5.6):q(f,L/2-.22,L/2+.22,z,z+1.8,.012,GL,'glass');bx(f,L/2-.3,L/2+.3,.012,.1,z-.12,z,LITE)
            if i==15:doors(f,L/2,-.4,1,0,d=.2);bx(f,L/2-.85,L/2+.85,0,1.2,2.4,2.6,LITE)
            if i%2==0:bx(f,-.14,.14,-.12,.4,-.4,11,CON,skip='bud')
        face(t,p,s,fn)
    t.lathe([(r,11.0),(r+.55,11.05),(r+.55,11.75),(r+.15,11.75)],n,(u,v),'concrete',LITE,False)
    t.lathe([(r+.15,11.75),(r*.55,12.95),(.5,13.5),(0,13.5)],n,(u,v),'roof_seam',SEAM,False)
    if not lod:t.tube((u,v,13.4),(u,v,14.3),.3,n=8,slot='metal',color=STEEL)

def wing(t,lod):
    """Slanted two-storey wing with ribbon windows between concrete bands, on a brick base."""
    P=[(-8.43,32.88),(-.6,18.3),(12.1,18.5),(12.32,20.1),(15.49,21.58),(-7.84,71.43),(-23.12,64.25),(-14.4,45.95)]
    for i in range(len(P)):
        a,b=P[i],P[(i+1)%len(P)];L=math.dist(a,b)
        if L<4:face(t,a,b,lambda f,L:q(f,0,L,BASE,8.7,0,BR,'brick'));continue
        def fn(f,L,i=i):
            if i==5:return
            if i==7:q(f,0,L,BASE,8.7,0,BR,'brick');return       # inside the drum
            if lod:
                q(f,0,L,BASE,8.7,0,BR,'brick')
                for z in (1.0,5.2):q(f,1.5,L-1.5,z,z+2.0,.02,GL,'glass')
                q(f,0,L,7.9,8.7,.04,LITE);return
            e=1.5 if L>10 else .7
            q(f,0,L,BASE,-.3,0,SHADE);q(f,0,L,-.3,1.0,0,BR,'brick')
            for z0,z1 in ((1.0,3.3),(5.2,7.5)):
                q(f,0,e,z0,z1,0,BR,'brick');q(f,L-e,L,z0,z1,0,BR,'brick')
                opening(f,e,L-e,z0,z1,.3,GL,(LITE,SHADE),'concrete',0)
                bx(f,e-.1,L-e+.1,0,.14,z0-.14,z0,LITE)
                m=max(1,round((L-2*e)/1.4))
                for k in range(1,m):
                    x=e+k*(L-2*e)/m
                    if k%4==0:bx(f,x-.18,x+.18,-.3,.0,z0,z1,BR2,'brick','bud')
                    else:bx(f,x-.03,x+.03,-.3,-.23,z0,z1,FR,'metal','bud')
                for k in range(m):
                    x=e+k*(L-2*e)/m
                    if k%4==1 or k%7==3:blind(f,x,x+(L-2*e)/m,z0,z1,.3,k*3+int(z0))
            m=max(1,round((L-2*e)/2.8))
            for k in range(m+1):
                x=e+k*(L-2*e)/m;bx(f,x-.07,x+.07,0,.55,.83,7.69,LITE,skip='b')
            pipe(f,.35,-.3,7.9,d=.3)
            q(f,0,L,3.3,3.9,0,CON);q(f,0,L,3.9,5.2,0,BR,'brick');q(f,0,L,7.5,8.7,0,CON)
            bx(f,0,L,0,.3,3.55,3.9,LITE,skip='blr')
            bx(f,0,L,0,.4,8.15,8.7,LITE)
        face(t,a,b,fn)
    t.poly([(u,v,8.45) for u,v in P],'roof_membrane',ROOF)
    if not lod:parapet(t,P,8.45,8.7,skip=(0,1,2,7))
    # north end: three doors under a canopy between two ribbon windows
    def north(f,L):
        q(f,0,L,BASE,-.3,0,SHADE)
        if lod:q(f,0,L,-.3,8.7,0,BR,'brick');q(f,L/2-1.8,L/2+1.8,-.3,2.4,.02,GL,'glass');q(f,0,L,7.9,8.7,.04,LITE);return
        q(f,0,L,-.3,5.2,0,BR,'brick')
        opening(f,1.5,L-1.5,5.2,7.5,.3,GL,(LITE,SHADE),'concrete',0);bx(f,1.4,L-1.4,0,.14,5.06,5.2,LITE)
        for k in range(1,9):x=1.5+k*(L-3)/9;bx(f,x-.03,x+.03,-.3,-.23,5.2,7.5,FR,'metal','bud')
        q(f,0,1.5,5.2,7.5,0,BR,'brick');q(f,L-1.5,L,5.2,7.5,0,BR,'brick');q(f,0,L,7.5,8.7,0,CON)
        bx(f,0,L,0,.3,3.55,3.9,LITE,skip='blr');bx(f,0,L,0,.4,8.15,8.7,LITE)
        doors(f,L/2,-.3,3,0,d=.06);bx(f,L/2-2.6,L/2+2.6,0,2.0,2.55,2.9,LITE);bx(f,L/2-2.6,L/2+2.6,0,2.2,-.8,-.26,PAVE)
    face(t,P[5],P[6],north)
    # raised roof over the middle of the wing, and roof plant
    Q=[(-7.2,35.5),(.2,34.0),(1.0,46.5),(-5.8,50.2)]
    for i in range(4):
        face(t,Q[i],Q[(i+1)%4],lambda f,L:(q(f,0,L,8.45,10.7,0,CON),None if lod else bx(f,0,L,0,.1,10.45,10.7,LITE,skip='blr')))
    t.poly([(u,v,10.7) for u,v in Q],'roof_membrane',ROOF)
    for u,v,w,d in ((-14,60,3,2),(-11,54,2,2),(2,28,3,2),(6,24,2,1.6),(-3,57,2.4,1.8)):
        t.box(u,u+w,v,v+d,8.45,9.6,'metal_panel',STEEL,'d')

def build(b,lod,m,pieces):
    t=Mesh()
    bar(t,lod);link(t,lod);hall(t,lod);drum(t,lod);wing(t,lod)
    m.add(t,yaw=TH)
    if lod:return
    c,s=math.cos(TH),math.sin(TH)
    def put(name,u,v,z,yaw=0):pieces.append((name,u*c-v*s,u*s+v*c,z,TH+yaw,1,1))
    for u,v in ((13.5,-10),(-3,-44),(14.3,-27),(-3,-10)):put('rtu_small',u,v,15.15,math.pi/2)
    for k in range(10):put('roof_vent' if k%2 else 'vent_stack',-4+(k*5)%19,-46+k*4.2,15.15) if not 0<=-4+(k*5)%19<=9.5 else None
    for v in (0.2,6.8):put('sconce',12.16,v,2.0,math.pi/2)
