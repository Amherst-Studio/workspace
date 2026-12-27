"""Dakin House, Hampshire College (record toa-407).

MEASURED (record ring and 2015 scan): the plan, a chain of wings at right angles round two courts; flat decks 11.4 m
 (south and west wings) and 8.7 m (east and north-east wings), parapets .5 m over them; five stair towers, each with a
 low front at 1.2 m over the deck, a single slope rising to a flat back at 3.1 m over it, and which way each falls;
 duct runs on the east wing roof to 10.9 m; ground from 0 on the west to 3.8 m lower on the east.
FOUND (photos, looked at only; sources in out/research/toa-407.md): red-brown brick, four floors, a tall light concrete
 band at the top, on some walls concrete strips over the windows; wide dark-framed windows with pale curtains, a concrete sill and a dark grille in the wall below;
 towers with recessed balconies over an entrance under a concrete slab, a window band under the roof, a concrete panel
 and a pale grey-green standing-seam metal slope.
INFERRED: that the four floors are 2.85 m apart, so the lower east wings have their floors one storey down; that every
 tower is fronted like the one in the photo; doors on both faces of a tower (the plan steps out on both sides there).
MADE UP: the number and place of windows on each wall, the wing ends, the side and back doors, lamps, downpipes,
 vents, steps, what the roof ducts look like.
No sign: none is seen in any photo.
The seat of 2.5 m puts the model's z=0 where the scan has it (the ground along the west side).
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_common import *

NAME='cloud_hampshire_college_dakin';IDS=['toa-407'];A=1.0;SEAT={'toa-407':2.5}

BRK='#9c5e4a';BRK2='#945846';CON='#c2bcac';CON2='#b3ae9f';DK='#332f2c';WIN='#4c5d66';CURT='#bbb6a6';CURT2='#2c3a41'
ROOF='#77766f';METAL_R='#909d95';SEAM='#7b8881';DOORC='#38444a';GRILLE='#2e2b29';RAIL='#3a302a'
FH=2.85                      # floor to floor
Z11,Z9=11.4,8.7

# ground along the walls, metres in the model (scan/ground-hampshire-college.txt, seat 2.5): edge of the record ring -> points
GROUND={0:(-2.08,-1.67),1:(-1.67,-1.96),2:(-1.96,-1.63),3:(-1.63,-1.47),4:(-1.47,-1.04),5:(-1.04,-.01,-.46,-.49,.04),
 6:(.04,-.41),7:(-.41,-.30),8:(-.30,.20),9:(.20,-.01),10:(-.01,-.41),11:(-.41,-.51),12:(-.51,.03),13:(.03,-.14,-.35,-.47),
 14:(-.47,-.56),15:(-.56,-.44),16:(-.44,-.09,-.04),17:(-.04,-.03),18:(-.03,-.02),19:(-.02,-.02),20:(-.02,.03),21:(.03,.04),
 22:(.04,.06),23:(.06,.03),24:(.03,.02,-.04,-.06),25:(-.06,-.05),26:(-.05,0),27:(0,-.01,.03),28:(.03,.01),29:(.01,.01),
 30:(.01,.03),31:(.03,.03),32:(.03,.01),33:(.01,.02),34:(.02,.06),35:(.06,.04,-.02,.02),36:(.02,.02),37:(.02,.02),
 38:(.02,.02),39:(.02,.02),40:(.02,.06),41:(.06,.01),42:(.01,0),43:(0,-.02),44:(-.02,-.01),45:(-.01,.09,-.06),
 46:(-.06,-.04),47:(-.04,-.08),48:(-.08,-.10),49:(-.10,-.10),50:(-.10,-.08),51:(-.08,-.08),52:(-.08,-.09),
 53:(-.09,.02,.03,.07,.10),54:(.10,-.03),55:(-.03,.05),56:(.05,.01),57:(.01,-.01),58:(-.01,.01),59:(.01,.02),
 60:(.02,.07,-.03),61:(-.03,-.02),62:(-.02,-.02),63:(-.02,-.03),64:(-.03,-.03),65:(-.03,-.03),66:(-.03,-.03),
 67:(-.03,-.03),68:(-.03,-.03,-.04,-.11,-.29),69:(-.29,-2.66),70:(-2.66,-2.31),71:(-2.31,-2.77),72:(-2.77,-3.16),
 73:(-3.16,-3.13),74:(-3.13,-2.98),75:(-2.98,-2.96,-2.87),76:(-2.87,-2.74),77:(-2.74,-2.81),78:(-2.81,-3.05),
 79:(-3.05,-3.16),80:(-3.16,-2.96),81:(-2.96,-2.94),82:(-2.94,-3.08),83:(-3.08,-3.01,-2.91),84:(-2.91,-3.41),
 85:(-3.41,-3.54),86:(-3.54,-3.54,-3.58,-3.72),87:(-3.72,-3.62),88:(-3.62,-3.66),89:(-3.66,-3.81),90:(-3.81,-3.85),
 91:(-3.85,-3.18),92:(-3.18,-2.92),93:(-2.92,-2.89),94:(-2.89,-2.65,-2.21),95:(-2.21,-2.08)}

# stair towers: box, outer face, deck under them, where (from the outer face) the slope starts and ends
TOWERS={'T1':dict(box=(-4.6,-.4,-25.95,-20.2),out='S',deck=Z11,a=1.6,b=3.9),
        'T2':dict(box=(-36.84,-31.1,-4.25,-1.24),out='W',deck=Z11,a=1.6,b=3.9),
        'T3':dict(box=(-31.2,-24.6,16.55,19.6),out='E',deck=Z11,a=1.6,b=4.0),
        'T4':dict(box=(14.8,21.16,7.46,10.37),out='E',deck=Z9,a=2.0,b=4.3),
        'T5':dict(box=(45.3,48.78,20.94,28.0),out='S',deck=Z9,a=2.0,b=4.0)}

def draw(m,b,lod,pieces):
    ring=square(uv(b['ring'],A));g=slope(ring,GROUND)
    specs=[(n,t['box'],t['deck']+1.15,dict(top=.05,roof=False,tower=n)) for n,t in TOWERS.items()]
    specs.append(('east',(9.0,60.0,-15.95,60.0),Z9,dict(top=.5)))
    zones=tile(ring,specs,('west',Z11,dict(top=.5)))
    seq=[0]
    R=mass(m,zones,lod,0,lambda *a:None,deckcol=ROOF,cope=CON,thick=.35,back=BRK2)

    def at(p0,p1,t):return (p0[0]+(p1[0]-p0[0])*t,p0[1]+(p1[1]-p0[1])*t)
    def gspan(p0,p1,x0,x1):
        L=math.dist(p0,p1)
        h=[g(*at(p0,p1,(x0+(x1-x0)*i/4)/L)) for i in range(5)]
        return min(h),max(h)

    def window(f,x,w,fl,low,ops,dy,key,grille=True):
        """One room window with its grille, if it clears the ground or roof below."""
        z0,z1=fl+.92,fl+2.32
        if z0<low+.12:return
        ops.append(W(x,w,z0,z1,frame=DK,glass=(WIN,CURT2,WIN,CURT2,CURT2)[key%5],sill=False,head=None,
                     bars=(2 if w>1.8 else 1 if w>1.0 else 0,0),depth=.2))
        if lod:return
        bx(f,x-w/2-.06,x+w/2+.06,0,.07,z0-.11,z0,CON,'concrete','b')
        if lintel[0] and fl<deck_[0]-FH-.1:q(f,x-w/2-.1,x+w/2+.1,z1,z1+.2,.012,CON,'concrete')
        if grille and fl+.3>low+.08 and w>1.2:q(f,x-.55,x+.55,fl+.3,fl+.62,.014,GRILLE,'metal')
        third=(w-.18)/3;xl=x-w/2+.09                              # curtains, drawn differently in each room
        for n in ((0,),(2,),(0,2),(),(0,1,2),(1,),())[(key*3+int(fl*2))%7]:
            q(f,xl+third*n+.05,xl+third*(n+1)-.05,z0+.13,z1-.12,-.155,CURT if key%3 else '#a9a48f','glass')

    lintel=[False];deck_=[0]
    def facade(z,nb,p0,p1,idx):
        L=math.dist(p0,p1);deck=z['deck'];ground=nb is None;sd=side(p0,p1)
        lowest=None if ground else nb['deck']-.06
        top=z['top'];band=deck-.38;lintel[0]=idx%5==1;deck_[0]=deck
        def fn(f,L):
            if lod:
                # one quad down to the ground at each end, then a strip of glass a floor
                za=(g(*p0)-.3) if ground else lowest;zb=(g(*p1)-.3) if ground else lowest
                f.poly([(0,0,za),(L,0,zb),(L,0,band),(0,0,band)],'brick',BRK)
                q(f,0,L,band,top,0,CON,'concrete')
                if L>3 and not 8.4<L<11.5:
                    for k in range(1,5):
                        fl=deck-FH*k
                        base=max(gspan(p0,p1,0,L)) if ground else lowest
                        if fl+.95>base+.1:q(f,.7,L-.7,fl+.95,fl+2.3,.03,'#59666c','glass')
                return
            n=max(1,round(L/3.25)) if L>=2.3 else 1
            end=L>8.4 and L<11.5                               # the blank-shouldered end of a wing
            for i in range(n):
                x0,x1=L*i/n,L*(i+1)/n;w=x1-x0
                if ground:
                    lo,hi=gspan(p0,p1,x0,x1);bottom=lo-.3
                else:lo=hi=bottom=lowest
                ops=[];g_=Mesh()
                for k in range(1,5):
                    fl=deck-FH*k;key=idx*3+i*7+k*(2 if i%2 else 3)
                    if L<1.9:continue
                    if end:
                        if i==1:window(g_,w/2,1.25,fl,hi,ops,0,key,False)
                    else:
                        ww=min(2.15,w-.7) if w>2.3 else .9
                        window(g_,w/2,ww,fl,hi,ops,0,key)
                # a basement-height back door where the ground is low on the north and east, clear of windows
                if ground and i==n//2 and idx in (4,75,94,27,53):
                    zg=g(*at(p0,p1,(x0+w/2)/L))
                    ops=[o for o in ops if o['z0']>zg+2.6]
                    ops.append(W(w/2,1.1,zg+.04,zg+2.2,door=True,frame=DK,leaf=DOORC,depth=.22))
                    bx(g_,w/2-.8,w/2+.8,0,.75,zg+2.3,zg+2.45,CON,'concrete','b')
                    lamp(g_,w/2+.95,zg+1.9)
                gwall(g_,w,bottom,band,BRK if (idx+i)%3 else BRK2,ops,bottom+.3)
                if ground:                                     # dark soldier course at the foot
                    za=g(*at(p0,p1,x0/L));zb=g(*at(p0,p1,x1/L))
                    if not ops or min(o['z0'] for o in ops)>max(za,zb)+.5:
                        g_.poly([(0,-.025,za-.1),(w,-.025,zb-.1),(w,-.025,zb+.32),(0,-.025,za+.32)],'concrete',CON2)
                        g_.poly([(0,-.025,za+.32),(w,-.025,zb+.32),(w,0,zb+.32),(0,0,za+.32)],'concrete',CON2)
                f.add(g_,at=(x0,0,0))
            # the tall concrete band at the top, with its joints
            a_,b_=getattr(f,'ends',(0,L))
            seq[0]+=1;j=(seq[0]%4)*.0035                      # bands that cross must not share a face
            bx(f,0,L,-.02,.09+j,band-j,top+.012+j,CON,'concrete','b')
            for i in range(1,max(1,round(L/3.25))):
                x=L*i/round(L/3.25);q(f,x-.012,x+.012,band+.02,top-.02,.095+j,CON2,'concrete')
            if ground and L>12:                                # downpipe to the ground
                zg=g(*at(p0,p1,.35/L))
                f.tube((.35,-.12,zg-.05),(.35,-.12,band-.1),.06,n=6,slot='metal',color=DK,caps=False)
                bx(f,.19,.51,0,.24,band-.12,band+.14,DK,'metal','b')
            if ground and L>9 and idx%3==0:                    # a meter box and a wall vent at the foot
                for x,w_,h0,h1 in ((L-.6,.4,.5,1.25),(.75,.35,.15,.5)):
                    zg=g(*at(p0,p1,x/L))
                    bx(f,x-w_/2,x+w_/2,0,.14,zg+h0,zg+h1,'#8d9190','metal','b')
        face(m,p0,p1,fn)

    for idx,(z,nb,p0,p1) in enumerate(R):
        if z['o'].get('tower'):continue
        if nb is not None and z['deck']<nb['deck']+.12:continue
        if nb is not None and nb['o'].get('tower'):continue
        L=math.dist(p0,p1)
        if L<.05:continue
        # match the ring edge, for the back doors
        mid=at(p0,p1,.5)
        e=min(range(len(ring)),key=lambda i:Point(mid).distance(S.LineString([ring[i],ring[(i+1)%len(ring)]])))
        facade(z,nb,p0,p1,e)

    towers(m,zones,R,lod,g,ring,seq)

    face(m,(-20.0,-15.79),(-8.0,-15.79),lambda f,L:bikes(f,1.0,5,.9,0))   # bike hoops and a bench on the courtyard side

    # ---- roof ducts on the east wing (scan) and small vents ----------------------------------------------------
    for v0,v1,top in ((-15.6,-13.0,10.9),(-12.2,-8.8,9.8),(-8.4,-7.4,10.9),(-6.4,1.6,10.95),(3.4,6.4,10.85)):
        m.box(14.7,15.95,v0,v1,Z9,top,'metal_panel','#9aa09f','d')
        if not lod:m.box(14.65,16.0,v0+.1,v1-.1,top,top+.07,'metal','#7e8384','d')
    if not lod:
        for u,v,z in ((-31,-20,Z11),(-31,7,Z11),(-14,-19,Z11),(10,-20,Z11),(-32,-12,Z11),(17.5,-4,Z9),(13,22,Z9),(33,27,Z9),(-33,-24,Z11),(16,30,Z9)):
            m.tube((u,v,z),(u,v,z+.45),.2,n=8,slot='metal',color='#8d9190')
            m.tube((u,v,z+.45),(u,v,z+.55),.3,n=8,slot='metal',color='#6f7374')

def towers(m,zones,R,lod,g,ring,seq):
    """The five stair and entrance towers: walls, balconies, entrances and the single-slope metal roof."""
    for name,t in TOWERS.items():
        u0,u1,v0,v1=t['box'];out=t['out'];deck=t['deck'];a,b=t['a'],t['b']
        low,high=deck+1.2,deck+3.1;band=deck-.38
        mine=[z for z in zones if z['o'].get('tower')==name]
        # walls up to the low roof
        for z,nb,p0,p1 in R:
            if z not in mine:continue
            if nb is not None and (nb['o'].get('tower')==name or z['deck']<nb['deck']+.12):continue
            L=math.dist(p0,p1)
            if L<.05:continue
            sd=side(p0,p1);ground=nb is None;opposite=dict(E='W',W='E',N='S',S='N')[out]
            def fn(f,L,p0=p0,p1=p1,nb=nb,sd=sd,ground=ground):
                at=lambda x:(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L)
                hs=[g(*at(L*i/4)) for i in range(5)] if ground else [nb['deck']-.06]*5
                lo,hi=min(hs),max(hs);bottom=lo-.3 if ground else lo
                front=ground and L>2.4 and sd in (out,dict(E='W',W='E',N='S',S='N')[out])
                ops=[];main=front and sd==out
                if front:
                    zg=g(*at(L/2))+.04
                    floors=[deck-FH*k for k in (4,3,2,1)]
                    floors=[fl for fl in floors if fl>zg-.5]
                    cx=L/2;wd=min(L-.9,3.1)
                    # entrance
                    ops.append(W(cx,min(2.2,wd),zg,zg+2.35,door=True,frame=DK,leaf=DOORC,depth=.35))
                    for fl in floors[:-1]:
                        if fl<zg+2.3:continue
                        if main:ops.append(dict(x0=cx-wd/2,x1=cx+wd/2,z0=fl+.02,z1=fl+2.35,balc=True))
                        else:ops.append(W(cx,1.6,fl+.9,fl+2.3,frame=DK,glass=WIN,sill=True,head=None,bars=(1,0),depth=.2))
                    ops.append(W(cx,wd,floors[-1]+.85,floors[-1]+2.3,frame=DK,glass=WIN,sill=True,head=None,bars=(4,0),depth=.22))
                elif ground and L>3.0:
                    for k in (1,2,3,4):                        # narrow stair windows on the flanks
                        fl=deck-FH*k
                        if fl+1.0>hi+.2:ops.append(W(L/2,.6,fl+1.0,fl+2.3,frame=DK,glass=CURT2,sill=True,head=None,bars=(0,0),depth=.2))
                balc=[o for o in ops if o.get('balc')];real=[o for o in ops if not o.get('balc')]
                top=low
                if lod:
                    za=(g(*p0)-.3) if ground else bottom;zb=(g(*p1)-.3) if ground else bottom
                    f.poly([(0,0,za),(L,0,zb),(L,0,band),(0,0,band)],'brick',BRK)
                    q(f,0,L,band,top,0,CON,'concrete')
                    for o in ops:q(f,o['x0'],o['x1'],o['z0'],o['z1'],.03,'#3c454a','glass')
                    return
                # wall with all the holes; a balcony is a hole that is then lined
                holes=[dict(x0=o['x0'],x1=o['x1'],z0=o['z0'],z1=o['z1']) for o in balc]
                cut_wall(f,L,bottom,band,real,holes,bottom+.3)
                for o in balc:
                    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];D=1.1
                    f.poly([(x0,0,z0),(x1,0,z0),(x1,D,z0),(x0,D,z0)],'concrete',CON2)
                    f.poly([(x0,D,z1),(x1,D,z1),(x1,0,z1),(x0,0,z1)],'concrete',CON)
                    f.poly([(x0,D,z0),(x0,D,z1),(x0,0,z1),(x0,0,z0)],'brick',BRK2)
                    f.poly([(x1,0,z0),(x1,0,z1),(x1,D,z1),(x1,D,z0)],'brick',BRK2)
                    q(f,x0,x1,z0,z1,-D,'#2c3438','glass')
                    for x in (x0+.05,(x0+x1)/2,x1-.05):q(f,x-.04,x+.04,z0,z1,-D+.02,'#6d665c','wood')
                    q(f,x0,x1,z1-.5,z1-.43,-D+.03,'#6d665c','wood')
                    bx(f,x0-.04,x1+.04,-.05,.16,z0-.28,z0+.03,CON,'concrete','')
                    bx(f,x0,x1,.04,.11,z0+1.0,z0+1.1,RAIL,'wood','')
                    bx(f,x0,x1,.05,.09,z0+.14,z0+.2,RAIL,'wood','')
                    nbar=int((x1-x0)/.22)
                    for i in range(nbar+1):
                        x=x0+.04+(x1-x0-.08)*i/nbar;q(f,x-.028,x+.028,z0+.2,z0+1.0,-.07+.001,RAIL,'wood')
                if front:
                    zg=g(*at(L/2))+.04;cx=L/2;D=1.25 if main else .9
                    bx(f,max(.02,cx-1.8),min(L-.02,cx+1.8),0,D,zg+2.45,zg+2.78,CON,'concrete','b')
                    bx(f,cx-1.3,cx+1.3,0,.9,g(*at(cx))-.35,zg-.012,CON2,'concrete','bd')
                    lamp(f,cx+min(1.35,L/2-.2),zg+1.7)
                    if main:                                   # a mat at the doors
                        bx(f,cx-.8,cx+.8,.05,.75,zg-.012,zg+.004,'#46433f','metal','d')
                    q(f,cx-min(1.45,L/2-.12),cx-min(1.45,L/2-.12)+.22,zg+1.35,zg+1.75,.02,CON,'metal')
                    for x in (cx-.5,cx+.5):
                        f.tube((x,.33,zg+.95),(x,.33,zg+1.3),.02,n=5,slot='metal',color='#b9bcbc')
                seq[0]+=1;j=(seq[0]%4)*.0035
                if front:                                      # brick piers standing proud, the concrete between them
                    for x0,x1,x in ((.014,.36,.18),(L-.36,L-.014,L-.18)):
                        zg=g(*at(x))
                        bx(f,x0,x1,0,.17,zg-.3,top+.09,BRK,'brick','b')
                        bx(f,x0-.01,x1+.01,0,.19,top+.09,top+.16,CON,'concrete','b')
                    bx(f,.36,L-.36,-.02,.09+j,band-j,top+.012+j,CON,'concrete','b')
                else:bx(f,0,L,-.02,.09+j,band-j,top+.012+j,CON,'concrete','b')
            face(m,p0,p1,fn)
        for z in mine:flat(m,z['poly'],low-.04,'roof_membrane',ROOF)
        # ---- the slope and the flat back above it, in a frame whose x runs across the front, y back from it
        f=Mesh()
        if out=='S':w,d,o,yaw=u1-u0,v1-v0,(u0,v0),0
        elif out=='N':w,d,o,yaw=u1-u0,v1-v0,(u1,v1),math.pi
        elif out=='E':w,d,o,yaw=v1-v0,u1-u0,(u1,v0),math.pi/2
        else:w,d,o,yaw=v1-v0,u1-u0,(u0,v1),-math.pi/2
        base=low+.01
        f.poly([(.12,a,low),(w-.12,a,low),(w-.12,b,high),(.12,b,high)],'roof_seam',METAL_R)
        f.poly([(.12,b,high),(w-.12,b,high),(w-.12,d,high),(.12,d,high)],'roof_seam',METAL_R)
        for x0,x1 in ((0,.12),(w-.12,w)):                          # brick cheeks with a concrete cap
            f.poly([(x0,a,low+.12),(x1,a,low+.12),(x1,b,high+.12),(x0,b,high+.12)],'concrete',CON)
            f.poly([(x0,b,high+.12),(x1,b,high+.12),(x1,d,high+.12),(x0,d,high+.12)],'concrete',CON)
        for x,s in ((0,1),(.12,-1),(w-.12,1),(w,-1)):
            P=[(x,a,base),(x,d,base),(x,d,high+.12),(x,b,high+.12),(x,a,low+.12)]
            f.poly(P if s<0 else P[::-1],'brick',BRK)
        for x0,x1 in ((0,.12),(w-.12,w)):
            f.poly([(x0,a,base),(x1,a,base),(x1,a,low+.12),(x0,a,low+.12)],'brick',BRK)
        f.poly([(w,d,base),(0,d,base),(0,d,high+.12),(w,d,high+.12)],'brick',BRK)
        f.poly([(.12,a,base),(w-.12,a,base),(w-.12,a,low),(.12,a,low)],'brick',BRK)
        if not lod:
            n=int((w-.24)/.45)
            for i in range(1,n):
                x=.12+(w-.24)*i/n
                f.poly([(x-.02,a,low+.05),(x+.02,a,low+.05),(x+.02,b,high+.05),(x-.02,b,high+.05)],'metal',SEAM)
                f.poly([(x-.02,b,high+.05),(x+.02,b,high+.05),(x+.02,d-.05,high+.05),(x-.02,d-.05,high+.05)],'metal',SEAM)
            f.box(.12,w-.12,a-.06,a+.02,low-.02,low+.08,'metal',SEAM,'')
        c,s=math.cos(yaw),math.sin(yaw)
        m.add(f,at=(o[0],o[1],0),yaw=yaw)

def gwall(f,L,z0,z1,color,ops,ground):
    """wall() measured from the ground beside it: it darkens the lowest .55 m above z=0, here moved to `ground`."""
    s=Mesh();wall(s,L,z0-ground,z1-ground,color,[dict(o,z0=o['z0']-ground,z1=o['z1']-ground) for o in ops],0,'brick')
    f.add(s,at=(0,0,ground))

def cut_wall(f,L,z0,z1,real,holes,ground):
    """A wall with extra plain holes (the balconies): it is split round them."""
    if not holes:
        gwall(f,L,z0,z1,BRK,real,ground);return
    a,b=holes[0]['x0'],holes[0]['x1']
    for x0,x1 in ((0,a),(b,L)):
        s=Mesh();gwall(s,x1-x0,z0,z1,BRK,[],ground);f.add(s,at=(x0,0,0))
    z=z0
    for h in sorted(holes,key=lambda h:h['z0'])+[dict(z0=z1,z1=z1)]:
        if h['z0']>z+.01:
            inside=[dict(o,x0=o['x0']-a,x1=o['x1']-a) for o in real if o['z0']>=z-.01 and o['z1']<=h['z0']+.01]
            s=Mesh();gwall(s,b-a,z,h['z0'],BRK,inside,ground);f.add(s,at=(a,0,0))
        z=max(z,h['z1'])

draw.angle=A
build=turned(draw)
