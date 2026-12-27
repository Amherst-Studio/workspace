"""Stadium fourth range. Two south doors between safety posts."""
from math import atan2, dist
from numpy import interp
from mesh import Mesh

NAME = 'stadium_four'
IDS = ['ma-114569_902847']
POOL = '#008ab2'
LAGOON = '#298695'
DEEP = '#246790'
RED = '#9d2c4d'
PANEL = '#d1cbc6'
FASCIA = '#b2a797'
TIN = '#e1e2df'


def build(b,lod,m,pieces):
    r = b['ring']
    # Ridge lies slightly west of centre. Cross-strip scan peaks near 3.26.
    a,b0,c,d = [(*v,h) for v,h in zip(r,[3.09,3.07,3.025,3.045])]
    s = (-2.27,-20.65,3.245)
    n = (1.77,20.69,3.265)
    m.poly([b0,c,s],'metal_panel',PANEL)
    m.poly([d,a,n],'metal_panel',PANEL)
    for p,q,u,v in [(a,b0,s,n),(n,s,c,d)]:
        m.poly([p,q,u,v],'metal_panel',TIN)
        if not lod:
            for j in range(1,46):
                t = j/46
                west = [x+t*(y-x) for x,y in zip(p,q)]
                east = [x+t*(y-x) for x,y in zip(v,u)]
                m.tube(west,east,.017,n=6,slot='metal',color='#d9d6cf')
    m.tube((-2.26,-20.56,3.25),(1.76,20.6,3.27),.05,n=8,slot='metal',color=TIN)

    # Oblique west view reads five singles followed by double-width blue and red.
    west = [(1.04+j*1.52,1.12,POOL) for j in range(5)]
    for j,tint in enumerate([POOL,RED,POOL,POOL,DEEP,DEEP,RED,RED]):
        west.append((9.38+j*3.04,2.64,tint))
    west.extend((33.0+j*1.52,1.12,LAGOON) for j in range(6))
    south = [(3.38,2.65,'#0087ce'),(6.42,2.65,'#0087ce')]
    east = [(1.17+j*1.52,1.12,LAGOON) for j in range(4)]
    east.extend((8.0+3.04*j,2.57,LAGOON) for j in range(11))
    for side,bays,grade,z in [
        (0,west,[-3,0,1,2,2,1,0,0,-1,-3,-6,-9],3.08),
        (1,south,[-9,-10,-13,-14],3.04),
        (2,east,[-14,-11,-7,-3,0,2,3,4,4,3,1,-3],3.04),
        (3,[],[-3,3,2,-3],3.06)]:
        start,end = r[side],r[(side+1)%4]
        L = dist(start,end)
        f = Mesh('drive face')
        def face(x,y,h,k,gap,col):
            f.poly([(x,gap,h),(y,gap,h),(y,gap,k),(x,gap,k)],'metal_panel',col)
        face(0,L,2.435,z,0,PANEL)
        f.box(0,L,-.096,.08,z-.115,z+.055,'metal',FASCIA,skip='lr')
        f.box(0,L,.018,.2,-.30,-.155,'concrete','#9e958a',skip='lr')
        prev = 0
        for x,width,paint in bays:
            l,t = x-width/2,x+width/2
            sill = interp(x*(len(grade)-1)/L,range(len(grade)),grade)*.01+.052
            face(prev,l,-.19,2.435,0,PANEL)
            prev = t
            face(l,t,sill,2.435,.097,paint)
            f.box(l,t,-.09,.11,-.222,sill,'concrete','#bdb8b0',skip='lrbd')
            for j in (l,t):
                f.box(j-.03,j+.03,-.012,.112,sill,2.435,'metal','#595655',skip='bud')
            f.box(l,t,-.04,.107,2.39,2.45,'metal','#57514d',skip='lrb')
            if lod:
                continue
            for j in range(1,34):
                h = sill+j*(2.39-sill)/34
                face(l+.03,t-.03,h,h+.012,.093,'#752628' if paint==RED else '#164854')
            f.box(t-.19,t+.02,-.052,.1,sill+.91,sill+.992,'metal','#cecac1')
            f.box(t-.15,t-.082,-.068,-.04,sill+.85,sill+.965,'metal','#615e58')
            f.box(l+.04,t-.04,.05,.093,sill+.012,sill+.052,'metal','#434343')
            face(t-.054,t+.06,2.47,2.53,-.008,'#ede6d3')
        face(prev,L,-.19,2.435,0,PANEL)
        if not lod:
            for j in range(1,int(L/.305)):
                x = j*.305
                bottom = 2.46 if any(abs(x-pos)<w/2+.07 for pos,w,_ in bays) else -.19
                f.box(x,x+.026,-.024,.005,bottom,z-.116,'metal_panel','#b1a696',skip='bud')
            for x in [.055,L-.055]:
                f.box(x-.05,x+.05,-.05,.002,-.23,z-.12,'metal','#776c62',skip='lrb')
        if side==2 and not lod:
            f.box(0,L,-.11,.013,z-.09,z+.015,'metal','#764949',skip='b')
            f.box(.08,.19,-.14,-.025,-.22,z,'metal','#784e47')
        if side==1:
            if not lod:
                f.box(L/2-.46,L/2+.46,-.127,-.067,3.02,3.18,'metal','#ece6dc')
            for t in [.09,L-.09]:
                f.tube((t,-.14,-.26),(t,-.14,1.91),.074,n=10,color='#e84d26')
                if not lod:
                    for h in (1.55,1.78):
                        f.tube((t,-.14,h),(t,-.14,h+.042),.083,n=10,color='#f1b746',caps=False)
        m.add(f,(*start,0),atan2(end[1]-start[1],end[0]-start[0]))
