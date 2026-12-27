"""Hadley Crossing, the northern office building of the three (ma-108722_899323): one and a half to two storeys of sage clapboard under a long
north-south gable with roof windows, a white glazed cross gable and two porches towards Bay Road.

FOUND (the office park's own site, hadleycrossing.com, pictures looked at only: a photograph of the west front, two aerial views from the west, a
 first floor plan and pictures of the neighbouring buildings; taken about 2014): sage-beige clapboard with white trim, dark green window frames,
 pale grey-green shingles, the white cross gable with a pointed wall of glass over a second glazed panel and a name board beside it, porches with
 lean-to roofs, white posts and rails on both sides, downpipes that run over the porch roofs, a white gabled box on the roof behind the cross
 gable, white north end. The plan: entrance bay standing out 2.5 m, doors at its sides, an emergency exit at the north-west, a back door on the east.
MEASURED (public laser scan): ridge 10.33 m, both slopes .466, eaves 6.6 and 6.7 m; porches 3.6 to 4.4 m; cross gable ridge 8.3 m; roof box 10.3 m;
 low ends north and south 3.7 to 4.7 m; north gable 8.25 m. Roof windows: places from the state aerial of 2021.
INFERRED: floor heights, window sizes and places on the west front, ground floor door beside the glass.
INVENTED: the east side and most of the south and north ends (windows, doors, meters, machines), lamps, steps, bench. The name board carries only the
 name of the office park, the tenants' plates are blank.
SEAT: 0, the ground beside the walls is .0 to .2 m under the model's floor.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_route9_west_common import *

NAME='cloud_hadley_route9_west_offices';IDS=['ma-108722_899323'];A=2.76;SEAT={'ma-108722_899323':0.}
SID='#c3c2ad';TR='#e8e7df';WHI='#dddcd3';RF='#8d8a76';RL='#9d9a86';FR='#4a6b5e';STN='#77726a';DECK='#8b867b'
GL=('#2e3b41','#46545a','#303a3c','#29333a','#6d7168')
WU,EU,VS,VN=-5.8,9.2,-14.4,14.0                 # walls of the long body
CU,CS,CN=-8.7,-4.45,2.15;CC=(CS+CN)/2           # the entrance bay under the cross gable
K=.466;EW=6.6;EE=6.7;RU=1.8;RZ=10.33
PU=-8.0;DZ=.42                                  # front of the porches, their floor

def draw(m,b,lod,pieces):
    R=[(u+1.2,v) for u,v in uv(b['ring'],A)];g=ground(IDS[0],R,0.)
    H=dict(slot='roof_asphalt',color=RF,trim=TR,thick=.22)
    main=Body((-6.2,9.6,-14.8,14.4),[W_(-6.2,EW,K),E_(9.6,EE,K)],**H)
    cross=Body((-9.02,RU,CC-3.6,CC+3.6),[S_(CC-3.6,6.57,.48),N_(CC+3.6,6.57,.48)],**H)
    mon=Body((-4.3,2.0,CC-1.62,CC+1.62),[S_(CC-1.6,9.55,.48),N_(CC+1.6,9.55,.48)],**H);mon.cheek=('clapboard',TR)
    ng=Body((-5.3,2.7,13.9,17.15),[W_(-5.3,6.4,.46),E_(2.7,6.4,.46)],**H)
    nsh=Body((2.12,9.55,13.9,17.95),[N_(17.95,3.7,.25)],**H)
    ssh=Body((-2.3,9.65,-18.45,-14.3),[S_(-18.45,3.7,.25),E_(9.65,3.7,.38)],slot='roof_asphalt',color=RL,trim=TR,thick=.2)
    P=dict(slot='roof_asphalt',color=RF,trim=TR,thick=.16)
    pn=Body((-8.2,WU,CN,13.85),[W_(-8.2,3.6,.34)],**P);ps=Body((-8.2,WU,VS-.15,CS),[W_(-8.2,3.6,.34)],**P)
    Z=[('mon',(-4.0,1.2,CC-1.4,CC+1.4),0,dict(bodies=[mon,main,cross])),('cross',(CU,WU,CS,CN),0,dict(bodies=[cross,main])),
       ('main',(WU,EU,VS,VN),0,dict(bodies=[main,cross])),('ng',(-4.9,2.2,VN,16.85),0,dict(bodies=[ng])),('nsh',(2.2,EU,VN,17.65),0,dict(bodies=[nsh])),
       ('ssh',(-2.0,EU,-18.2,VS),0,dict(bodies=[ssh])),('pn',(-8.0,WU,CN,13.7),0,dict(open=True,bodies=[pn])),('ps',(-8.0,WU,VS,CS),0,dict(open=True,bodies=[ps]))]
    ring=[(PU,VS),(-2.0,VS),(-2.0,-18.2),(EU,-18.2),(EU,17.65),(2.2,17.65),(2.2,16.85),(-4.9,16.85),(-4.9,VN),(WU,VN),(WU,13.7),(PU,13.7),(PU,CN),(CU,CN),(CU,CS),(PU,CS)]
    ZZ=tile(ring,Z,('rest',0,dict(open=True,bodies=[main])))

    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];o=[]
        lo=min(p0[1],p1[1]) if s in 'EW' else min(p0[0],p1[0]);hi=lo+L
        def win(t,w,z0,z1,v=1,h=0,**kw):
            x=X(t)
            if x-w/2>.18 and x+w/2<L-.18:o.append(shop(x,w,z0,z1,v,h,FR,glass=GL[int(abs(t*3+z0))%5],sill=False,depth=.13,**kw))
        def dr(t,z0,w=1.0,glass=True,**kw):
            x=X(t)
            if x-w/2>.1 and x+w/2<L-.1:o.append(door(x,z0,w,2.15,FR if glass else '#6e6f66',TR,glass,**kw))
        col,base=SID,(.3,'concrete','#8f8b82')
        if n=='main':
            if s=='W' and L>2:
                for t,w,v in ((12.7,1.0,0),(10.4,1.9,1),(7.2,1.9,1),(4.1,1.1,0),(-5.8,1.0,0),(-8.4,1.9,1),(-11.3,1.9,1),(-13.6,1.0,0)):
                    win(t,w,4.72,6.12,v)
                    if t in(4.1,-5.8):dr(t-.2 if t>0 else t-.1,DZ,nostep=True)
                    else:win(t,w,1.15,2.85,v)
            elif s=='E':
                for t in (-12.4,-8.9,-5.4,-1.9,1.6,5.1,8.6,11.9):
                    win(t,1.8,4.72,6.12)
                    if t==-12.4:dr(t,.04,glass=False)
                    elif t!=1.6:win(t,1.8,1.0,2.5)
                    else:dr(t,.04)
            elif s=='S':
                col=WHI
                for t in (-3.8,.3,4.4,7.6):win(t,1.5,4.9,6.3)
                win(1.9,1.2,7.55,8.75);win(-4.0,1.5,1.1,2.7)
            elif s=='N':
                col=WHI
                win(5.9,1.6,4.95,6.25);win(3.6,1.0,7.2,8.3);win(-5.35,.5,4.9,6.1,0)
        elif n=='cross':
            col=WHI
            if s=='W':
                win(CC,4.9,3.95,6.45,5,1)
                win(CC-.75,2.5,.16,3.3,1,3)
            elif s in 'NS' and L>1.5:
                win(-7.0,.9,4.75,6.0,0);dr(-7.0,DZ,nostep=True)
        elif n=='mon':
            col=TR;base=None
        elif n=='ng':
            col=WHI
            if s=='N':
                win(-1.3,2.0,4.75,6.1);win(-1.3,2.0,1.1,2.7);win(-1.3,.7,6.75,7.35,0)
            elif s=='W' and L>1.5:
                dr(15.3,.04,glass=False);win(15.4,1.2,4.75,6.0,0)
            elif s=='E':win(15.4,1.2,4.9,5.9,0)
        elif n=='nsh':
            col=WHI
            if s=='N':
                for t in (3.9,7.2):win(t,1.7,1.1,2.7)
            elif s=='E':win(15.8,1.4,1.1,2.6)
        elif n=='ssh':
            if s=='S':
                for t in (-.4,2.3,5.0,7.7):win(t,2.0,1.0,2.75,1,0)
            elif s in 'EW' and L>2:win(-16.4,2.0,1.0,2.75)
        def dress(f,L,o):
            if L<.5:return
            if lod:return
            for w in o:
                if w['z0']==3.95:continue                      # the glass wall has its own frame
                if w.get('door'):casing(f,w,TR,.09,.035)
                else:casing(f,w,TR,.11 if w['x1']-w['x0']<4 else .14,.035)
            top=min(at(f.top,.06),at(f.top,L-.06,False))
            if n=='mon':
                if s=='W':louvre(f,L/2,1.1,8.6,9.35)
                for t in (.0,L-.14):bx(f,t+.002,t+.138,0,.035,max(at(f.low,.07),at(f.low,L-.07))+.02,top-.03,TR,'wood','bu')
                return
            gr=nb is None or nb['o'].get('open')
            x0,x1=None if f.seam[0] else .19,None if f.seam[1] else L-.19   # bands stop at corner boards
            if gr:splash(f,o,col,'clapboard',.22)
            corner_boards(f,0 if gr else at(f.low,L/2),top-.05,TR,.18,.035)
            if n=='main' and s in 'EW':
                band(f,o,6.5,6.74,TR,.04,'wood',x0=x0,x1=x1)
                if gr:band(f,o,3.55,3.72,TR,.035,'wood',x0=x0,x1=x1)
            if n=='main' and s in 'NS':
                band(f,o,6.5,6.68,TR,.04,'wood',x0=x0,x1=x1);band(f,o,3.62,3.8,TR,.035,'wood',x0=x0,x1=x1)
            if n=='main' and s=='E':
                for x in (.3,L*.36,L*.68,L-.3):spout(f,x,6.35,TR)
                for t in (-10.6,-.2,6.8):streaks(f,X(t)-.5,X(t)+.5,3.5,col,'clapboard',int(t+20),2)
                meter(f,X(-14.0),n=4);gas(f,X(-13.2))
                for t in (-3.6,3.4,10.3):
                    x=X(t);zz=f.g(x,.7);bx(f,x-.55,x+.55,.25,1.15,zz-.4,zz+.08,'#9d9a92','concrete','b');bx(f,x-.45,x+.45,.3,1.1,zz+.081,zz+.9,'#a9aca8','metal_panel','d')
                    f.tube((x,-.7,zz+.9),(x,-.7,zz+.96),.3,n=10,slot='metal',color='#5f6362')
                lamp(f,X(1.6)+.95,2.3);lamp(f,X(-12.4)+.95,2.3);hood(f,X(-7.2),2.9);hood(f,X(6.9),2.9)
            if n=='ssh' and s=='S':
                for x in (.3,L-.3):spout(f,x,3.4,TR)
            if n=='ng' and s=='W' and L>1.5:pack(f,X(14.4),2.5)
            if n=='cross' and s in 'NS' and L>1.5:lamp(f,X(-7.0)+(.75 if s=='S' else -.75),2.45)
            if n=='cross' and s=='W':
                mid=X(CC)
                # the pointed top of the glass wall
                P3=[(mid-2.45,6.6),(mid+2.45,6.6),(mid,7.82)]
                f.poly([(x,-.02,zz) for x,zz in P3],'glass','#3a4a52')
                zt=lambda x:7.82-1.22*abs(x-mid)/2.45
                for a,c in ((P3[0],P3[2]),(P3[2],P3[1])):
                    f.poly([(a[0],-.05,a[1]),(c[0],-.05,c[1]),(c[0],-.05,c[1]+.1),(a[0],-.05,a[1]+.1)],'wood',FR)
                    f.poly([(a[0],-.07,a[1]+.1),(c[0],-.07,c[1]+.1),(c[0],-.07,c[1]+.26),(a[0],-.07,a[1]+.26)],'wood',TR)
                for k in range(-2,3):
                    x=mid+k*.82;bx(f,x-.035,x+.035,0,.055,6.45,zt(x),FR,'wood','b')
                for a,c in ((mid-2.62,mid-2.451),(mid+2.451,mid+2.62)):bx(f,a,c,0,.06,3.87,6.6,TR,'wood','b')
                bx(f,mid-2.66,mid+2.66,0,.09,3.82,3.949,TR,'wood','b')
                bx(f,.19,L-.19,0,.05,3.45,3.66,TR,'wood','b')
                # name board north of the lower glass
                bc=X(.95);bx(f,bc-.72,bc+.72,0,.07,1.35,3.2,FR,'wood','b');q(f,bc-.65,bc+.65,1.42,3.13,.078,'#e6e4da','paint')
                for k in range(5):bx(f,bc-.55,bc+.55,.078,.088,1.5+k*.22,1.66+k*.22,'#d3d1c4','metal','b')
                lamp(f,X(-3.95),2.6)
        return dict(color=col,slot='clapboard',ops=o,base=base,extra=dress)
    B=stand(m,ZZ,lod,-1.0,look,cope=TR,g=g)
    # the name on the board (on the west face of the entrance bay)
    if not lod:
        letters(m,'HADLEY',CU-.081,.95,2.94,.16,-math.pi/2,.004,'paint','#31463e','serif',lod)
        letters(m,'CROSSING',CU-.081,.95,2.73,.16,-math.pi/2,.004,'paint','#31463e','serif',lod)
    # ---- porches
    for v0,v1,posts,gap in ((CN,13.7,(5.75,9.7,13.55),(CN+.15,CN+1.75)),(VS,CS,(-14.45,-11.2,-8.0),(CS-1.75,CS-.15))):
        m.box(PU,WU-.002,v0+.004,v1-.004,DZ-.12,DZ,'wood',DECK,'r')
        m.box(PU+.06,PU+.3,v0+.03,v1-.03,-.6,DZ-.12,'stone',STN,'du')
        for t in (v0+.05,v1-.29):m.box(PU+.3,WU-.02,t,t+.24,-.6,DZ-.121,'stone',STN,'du')
        ga,gb=gap;pv=list(posts)+[gb if ga<v0+.5 else ga]
        for v in pv:
            m.box(-7.99,-7.77,v-.11,v+.11,DZ,3.3,'wood',TR,'du')
            if not lod:
                for z0,z1 in ((DZ,DZ+.22),(3.0,3.099)):m.box(-8.02,-7.74,v-.14,v+.14,z0+.001,z1,'wood',TR,'d')
        m.box(-7.98,-7.78,v0+.01,v1-.01,3.1,3.4,'wood',TR,'')
        if lod:continue
        ends=[v0+.1,v1-.1]
        run=(gb+.14,v1-.1) if ga<v0+.5 else (v0+.1,ga-.14)
        rail(m,(-7.88,run[0]),(-7.88,run[1]),DZ,.95,TR,.2,2.0,(0,1),'wood')
        far=v1-.08 if ga<v0+.5 else v0+.08
        rail(m,(-7.78,far),(WU-.05,far),DZ,.95,TR,.2,2.5,(0,0),'wood')
        # steps down to the walk beside the entrance bay
        for k in range(2):
            x1=PU-.02-.32*k;m.box(x1-.32,x1,ga+.02,gb-.02,-.6,DZ-.14*(k+1),'wood',DECK,'d')
        for v in (ga+.07,gb-.07):
            m.tube((PU-.62,v,-.3),(PU-.62,v,1.05),.04,n=6,slot='wood',color=TR);m.tube((PU-.02,v,DZ),(PU-.02,v,DZ+.95),.04,n=6,slot='wood',color=TR)
            m.tube((PU-.62,v,1.03),(PU,v,DZ+.93),.035,n=6,slot='wood',color=TR)
        # downpipes from the main eave over the porch roof to the posts
        for v in posts[:2] if ga<v0+.5 else posts[1:]:
            pts=[(-6.12,v+.16,6.42),(-5.86,v+.16,6.15),(-5.86,v+.16,4.56),(-8.24,v+.16,3.74),(-8.24,v+.16,3.42),(-8.03,v+.16,3.1),(-8.03,v+.16,.12)]
            for a,c in zip(pts,pts[1:]):m.tube(a,c,.05,n=6,slot='metal',color=TR,caps=False)
        # seams of the porch roof
        for v in posts:
            if v0+.5<v<v1-.5:m.poly([(-8.2,v-.04,3.615),(-8.2,v+.04,3.615),(WU,v+.04,4.431),(WU,v-.04,4.431)],'metal','#c9c9c0')
    if not lod:
        # walk and threshold at the glass, a bench on each porch
        m.box(CU-.9,CU-.001,CC-2.1,CC+.6,-.5,.04,'concrete','#a29a8c','d')
        for v in (8.8,-9.8):
            m.box(-6.35,-5.9,v-.8,v+.8,DZ+.42,DZ+.48,'wood','#6b4e35','');m.box(-5.96,-5.9,v-.8,v+.8,DZ+.55,DZ+.95,'wood','#6b4e35','')
            for t in (-.7,.7):m.box(-6.3,-5.95,v+t-.04,v+t+.04,DZ,DZ+.42,'metal',IRON,'du')
    if not lod:
        # a planter box on each side of the glass, a parking sign at the head of the walk, porch ceiling lamps, door mats
        for v in (CN-.45,CS+.45):
            m.box(CU-.62,CU-.12,v-.28,v+.28,-.3,.42,'wood',TR,'d');m.box(CU-.57,CU-.17,v-.23,v+.23,.421,.47,'paint','#4c4034','d')
            m.tube((CU-.37,v,.47),(CU-.37,v,.86),.27,.17,8,'paint','#566b46')
        m.tube((-10.9,5.2,g(-9,5.2)-.3),(-10.9,5.2,1.59),.035,n=6,slot='metal',color='#8b9092')
        m.box(-10.94,-10.86,5.04,5.36,1.6,2.05,'metal','#2f5f9e','');m.box(-10.962,-10.941,5.12,5.28,1.72,1.94,'paint','#e8e7df','r')
        for v,sg in ((CN,1),(CS,-1)):
            m.box(-7.35,-6.65,v+sg*.05,v+sg*.55,DZ+.001,DZ+.02,'paint','#4a473f','d');m.box(-7.14,-6.86,v+sg*.6,v+sg*.88,3.28,3.4,'lit_glass','#e8dcae','')
    # ---- roofs: windows, pipes, gutters
    if lod:return
    zw=lambda u,v:EW+K*(u+6.2);ze=lambda u,v:EE+K*(9.6-u)
    for v in (12.4,8.7,-7.6,-11.3):skylight(m,-1.8,v,1.15,.75,zw,'#4f5d58')
    for v in (12.45,8.75,5.15,2.0,-4.0,-5.4,-7.7,-11.2):
        if v!=-4.0:skylight(m,5.9,v,1.15,.75,ze,'#4f5d58')
    for u,v,h in ((2.5,1.6,.55),(2.5,2.4,.4),(4.2,-6.3,.35)):vents(m,B,[(u,v)],h,.09,'#d2d2cc')
    for u,v0,v1,z in ((-6.25,CN+1.6,14.39,EW),(-6.25,-14.8,CS-1.6,EW),(9.65,-14.8,14.39,EE)):
        m.box(u-.07,u+.07,v0,v1,z-.2,z-.06,'metal',TR,'')
    # ridge caps
    m.box(RU-.09,RU+.09,CC+1.7,14.4,RZ-.02,RZ+.045,'roof_asphalt',shade(RF,.9),'d');m.box(RU-.09,RU+.09,-14.8,CC-1.7,RZ-.02,RZ+.045,'roof_asphalt',shade(RF,.9),'d')

draw.angle=A
build=turned(draw)
