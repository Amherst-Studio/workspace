"""Thompson Hall, UMass Amherst, toa-10754: the ten-storey tower beside the Thompson low-rise.

READ (text only): a ten-storey high-rise of offices and classrooms joined to a low-rise. In 2019 the ground floor was changed: a new glass wall
 was moved out to the line of the floors above and the small entrance lobby was enlarged. No page read names the materials.
MEASURED (2015 public laser scan): the roof at 32.9 m with no raised edge; the low north part at 3.95 m; on the roof an open steel screen at
 37.2 m, about 1.1 m thick and see-through from above, with two cross lines each way; two solid plant rooms (37.3 m); small hatches (34 m).
MEASURED (record): the square plan with notched corners; the steps on the south side.
INFERRED: nine equal upper storeys of 3.2 m over a ground floor of 3.95 m; the ground floor glazed flush with the walls above (state after
 2019, the only change since the scan); the entrance at the recorded steps.
INVENTED: the wall design: concrete fins, brick bands between rows of windows, the window sizes and blinds, corner piers, colours (matched to
 the low-rise of an earlier batch), doors, canopy, lamps, vents, the blades of the roof screen, the low part's windows and service doors.
SEAT: the model keeps the heights of the scan; the ground file (raised 0) reads .49 m lower, so the seat is -.49.
"""
import os,sys,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_2 import *

NAME='cloud_umass_2_thompson';IDS=['toa-10754'];A=17.02;SEAT={'toa-10754':-.49}
G={0:[-0.83,-0.83],1:[-0.83,-0.84],2:[-0.84,-0.85,-0.52,-0.23,0.06],3:[0.06,0.06],4:[0.06,0.09],5:[0.09,0.14,0.18,0.06,0.06],6:[0.06,0.05],7:[0.05,0.05],8:[0.05,0.0],9:[0.0,-0.1],10:[-0.1,-0.23,-0.4,-0.66],11:[-0.66,-0.38],12:[-0.38,-0.41],13:[-0.41,-0.35],14:[-0.35,-0.37],15:[-0.37,-0.44,-0.74,-0.81,-0.83]}
BRICK='#96594a';BRICK2='#7f4a3e';CONC='#c9c4b7';CONC2='#b3aea1';FR='#3f4446';GL=('#2f434b','#38505a','#2a3d45');BL='#c4c2b8';STEEL='#8f9694'
Z0,ZT,H=3.95,32.88,3.214;NB=7

RING=[(-11,-12.6),(-10.35,-12.6),(-10.35,-13.32),(10.31,-13.32),(10.31,-12.6),(11,-12.6),(11,7.97),(10.31,7.97),(10.31,8.69),(8.37,8.69),(8.37,14.45),(-8.39,14.45),(-8.39,8.69),(-10.35,8.69),(-10.35,7.97),(-11,7.97)]   # the record's outline, squared to 1 cm

def screen(m,p0,p1,lod,z0=33.35,z1=37.2,w=1.15,full=True):
    """Open steel screen 1.15 m thick: blades outside, a second frame inside, rungs between their tops."""
    def fn(f,L):
        if lod:bx(f,.13,L-.13,-.1,0,z0,z1,STEEL,'metal_panel','');bx(f,w,L-w,-w,-.12,z1-.2,z1-.05,STEEL,'metal','bf');return
        n=max(1,round(L/2.5))
        for i in range(n+1):
            x=min(max(L*i/n,.07),L-.07);f.tube((x,.12,32.9),(x,.12,z1-.02),.055,n=5,slot='metal',color=DARK,caps=False);f.tube((x,w-.06,32.9),(x,w-.06,z1-.02),.055,n=5,slot='metal',color=DARK,caps=False)
        k=9
        for i in range(k):
            z=z0+(z1-z0-.12)*i/k;bx(f,.06,L-.06,-.05,0,z,z+.3,STEEL,'metal_panel','lr')
        bx(f,.13,L-.13,-.12,.03,z1-.1,z1,STEEL,'metal','');bx(f,(w if full else .13)+.02,L-(w if full else .13)-.02,-w,-w+.12,z1-.1,z1,STEEL,'metal','')
        e_=w+.05 if full else .2
        for x in [e_+t for t in bays(L-2*e_,max(1,round((L-2*e_)/.42)))]:bx(f,x-.16,x+.16,-w+.12,-.12,z1-.06,z1-.01,STEEL,'metal','fbd')
    face(m,p0,p1,fn)

def draw(m,b,lod,pieces):
    ring=RING;g=slope(uv(b['ring'],A),G,-.49);R=random.Random(10754)
    Z=tile(ring,[('low',(-9,9,8.69,15),3.93,dict(top=.05))],('t',ZT,dict(top=.03)))
    def look(z,nb,L,s,p0,p1,low):
        ga=along(g,p0,p1);o=[];ex=[]
        if z['name']=='low':                                    # low north part: brick with strip windows and service doors
            if L>8:
                zg=ga(L*.22)+.05;o=[W(L*.22,1.9,zg,zg+2.4,door=True,head=None,frame=FR,leaf='#38474d'),W(L*.84,2.4,ga(L*.84)+.05,ga(L*.84)+2.7,door=True,head=None,frame=FR,leaf='#5b5f60')]
                o+=[W(x,2.6,1.15,2.75,head=None,frame=FR,glass=GL[k%3],bars=(2,0)) for k,x in enumerate((L*.42,L*.62))]
                ex.append(lambda f,L:(bx(f,L*.22-1.5,L*.22+1.5,0,1.3,zg+2.6,zg+2.8,CONC,'concrete','b'),lamp(f,L*.84-1.6,2.4)))
            elif L>2:o=[W(L/2,2.6,1.15,2.75,head=None,frame=FR,glass=GL[0],bars=(2,0))]
            def e(f,L):
                belt(f,L,o,3.4,3.86,.08,CONC,'concrete')
                for k in ex:k(f,L)
            return dict(color=BRICK,ops=o,extra=e if not lod else None)
        if L<2 or (s=='N' and L<3):                              # notched corners and the short returns
            def e(f,L):
                for k in range(9):bx(f,*f.ends,0,.03,Z0+H*k-.02,Z0+H*k+.22,CONC2,'concrete','blr')
            return dict(color=BRICK2,extra=e if not lod else None)
        # ---- a full side of the tower (the north one stands on the low part)
        W_=max(L,20.6);a0=-p0[0] and 0
        full=L if s!='N' else 20.66;x0=0 if s!='N' else (10.31-p0[0]);X=[x-x0 for x in bays(full,NB,.55)];pw=(full-1.1)/NB;ww=pw-.62
        inn=lambda x:x-ww/2>.02 and x+ww/2<L-.02
        for fl in range(9):
            zb=Z0+H*fl
            for x in X:
                if inn(x):o.append(W(x,ww,zb+1.02,zb+2.78,head=None,sill=False,frame=FR,glass=GL[R.randrange(3)],bars=(2,0),depth=.24))
        ups=list(o);gnd=nb is None and s!='N'
        if gnd:
            for k,x in enumerate(X):                             # glass ground floor, one bay of it brick for the stair
                zg=ga(x)+.06
                if s=='S' and k==2:o.append(W(x,ww,zg,3.3,door=True,head=None,frame=FR,leaf='#38474d',depth=.3))
                elif s=='W' and k in (1,):o.append(W(x,1.1,zg,zg+2.35,door=True,head=None,frame=FR,leaf='#5b5f60'))
                else:o.append(W(x,ww,max(zg+.12,.3),3.3,head=None,sill=False,frame=FR,glass=GL[k%3],bars=(2,1),depth=.1))
        def e(f,L):
            for k in range(-1,NB):                              # concrete fins between the bays, full height
                x=X[k]+pw/2 if k>=0 else X[0]-pw/2
                if .16<x<L-.16:bx(f,x-.15,x+.15,0,.3,Z0+.05 if gnd or s=='N' else Z0+.05,ZT-.55,CONC,'concrete','bd')
            for fl in range(9):
                if lod:break
                zb=Z0+H*fl;xs=[X[0]-pw/2+.15]+[x+pw/2-.15 for x in X]
                for i,x in enumerate(X):
                    if inn(x):bx(f,x-pw/2+.15,x+pw/2-.15,0,.09,zb+.92,zb+1.02,CONC2,'concrete','blr')
            belt(f,L,[],ZT-.55,ZT-.02,.34,CONC,'concrete')
            if gnd:belt(f,L,[],3.42,3.95,.12,CONC,'concrete')
            if lod:return
            for w in ups:                                       # blinds, some half down
                t=R.random()
                if t<.42:
                    h=(w['z1']-w['z0'])*(.3 if t<.2 else .55 if t<.34 else .9);q(f,w['x0']+.07,w['x1']-.07,w['z1']-h,w['z1']-.06,-.205,BL,'paint')
            if gnd and s=='S':
                x=X[2];zg=ga(x)+.04;landing(f,x,ww+.5,zg,zg-.2,1.35,CONC2);bx(f,x-1.7,x+1.7,.12,1.6,3.3,3.5,FR,'metal','b')
                for t in (-1.55,1.55):f.tube((x+t,-1.5,zg-.3),(x+t,-1.5,3.3),.05,n=6,slot='metal',color=FR,caps=False)
                lamp(f,x-1.4,2.2);lamp(f,x+1.4,2.2)
            if gnd and s=='W':louvre(f,X[4],1.6,.9,2.6) if 0 else None;lamp(f,X[1]-.9,2.5)
        return dict(color=BRICK,ops=o,extra=e)
    mass(m,Z,lod,-1.0,look,deckcol='#93928c',cope=CONC2,copeslot='concrete',back=CONC2)
    # ---- roof
    for u0,u1,v0,v1,z in ((-1.55,5.2,-5.35,.55,37.25),(-7.35,-3.75,-5.1,.2,37.12)):
        m.box(u0,u1,v0,v1,32.9,z-.12,'metal_panel','#a4a8a3','d');m.box(u0-.08,u1+.08,v0-.08,v1+.08,z-.12,z,'metal',STEEL,'')
    for u,v in ((-8.1,-10.5),(8,-10.5),(8,5.9),(-8.1,5.9)):m.box(u-.5,u+.5,v-.5,v+.5,37.08,37.16,'metal',STEEL,'')   # corner plates of the screen
    m.box(-1.55,-.1,-8.3,-5.35,32.9,37.13,'metal_panel','#a4a8a3','db');m.box(-1.63,-.02,-8.38,-5.43,37.13,37.24,'metal',STEEL,'')
    m.box(-.5,.7,1.6,4.6,32.9,34.2,'metal_panel',STEEL,'d');m.box(5.3,6.6,-1.35,.45,32.9,35.0,'metal_panel','#b3b6b2','d');m.box(5.3,6.3,-2.5,-1.45,32.9,34.0,'metal_panel','#b3b6b2','d')
    m.box(-.05,2.55,-7.3,-5.42,32.9,34.2,'metal_panel','#b3b6b2','d')
    C=[(-8.8,-11.15),(8.65,-11.15),(8.65,6.5),(-8.8,6.5)]
    for i in range(4):screen(m,C[i],C[(i+1)%4],lod)
    screen(m,(-1.62,-5.3),(-1.62,.2),lod,z1=37.0,w=2.05,full=False)
    for a,c in (((-2.75,-10.0),(-2.75,-6.15)),((-2.95,1.5),(-2.95,5.35)),((3.95,-10.0),(3.95,-5.45)),((3.8,.65),(3.8,5.35)),((-7.6,.28),(-1.65,.28)),((5.3,.6),(7.5,.6)),((-7.55,-6.3),(-1.75,-6.3)),((5.3,-6.2),(7.5,-6.2))):screen(m,a,c,lod,z1=37.1,full=False)
    if lod:return
    for u in (.2,1.9,3.6):
        m.tube((u,-2.4,37.25),(u,-2.4,37.65),.55,n=12,slot='metal',color=METAL);m.tube((u,-2.4,37.65),(u,-2.4,37.67),.4,n=10,slot='metal',color='#33393a')
    for x in (-6.4,-4.8):louv=m.box(x-.55,x+.55,.21,.25,33.9,36.3,'metal',DARK,'fd')
    for u,v in ((-10,-8),(9.8,3),(9.7,-9),(-10,5),(4,7.4)):m.tube((u,v,32.9),(u,v,33.5),.09,n=6,slot='metal',color=METAL)
    m.tube((1.8,-4.4,37.25),(1.8,-4.4,41.0),.04,n=5,slot='metal',color=IRON)
draw.angle=A
build=turned(draw)
