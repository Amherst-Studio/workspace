"""McGuirk Alumni Stadium, Amherst: the west stand with the press box (field on its east side).
READ (public pages): opened 1965, designed by Gordon Bunshaft of Skidmore, Owings & Merrill; precast concrete; all seats are aluminium
 benches without backs; stalls under the stands. The old press box was taken down and a new two-level box for press and suites was
 built on top of this stand in 2014, 40 to 70 feet above the ground. (The training building of 2014 at the north end of the field is a
 separate record, ma-114682_903584, and is not part of this model.)
MEASURED (2015 laser scan, so with the new press box): the arc of the rows (radius about 406 m); 30 levels 0.711 m deep from 2.77 m to
 12.74 m; ten aisles; the walkway along the front with a solid rail; five straight stairs; two sloped roofs in front of the walkway; the
 back rail; the end walls, with the south one running on 9 m towards the field; the ramp in two flights at the south end and the gap in
 the end wall where it meets the walkway; press box: plan, roof 20.45 m, its front edge that follows the rows, the solid bands at 15.6 to
 17.0 m and 18.6 to 20.4 m, how far it reaches over the road side, the stair tower down to the ground and its raised roof at 22.4 m;
 two light masts; the ground.
INFERRED: glass where the front of the press box gave no laser returns (12.5 to 15.6 m and 17.0 to 18.6 m); the columns on the road side (a
 few returns there); no way through the rows; seat boards; open space below; team benches under the sloped roofs.
CHANGED: the south mast stands 1.2 m north of its scanned place and has a narrower bank of lamps, to stay within 6 m of the plan.
INVENTED: beams, columns and spacing under the rows, stalls and toilets below, window bars, windows and doors of the press box on the road
 side, cladding, pipe rails, joints, lamps on the masts and all colours. No team marks or names."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_stadium_common import *

NAME,IDS,A='cloud_stadium_west',['toa-9862'],-4.01
SEAT={'toa-9862':0.0}
LEVELS=[3.13,3.43,3.73,4.02,4.31,4.59,4.89,5.18,5.49,5.78,6.10,6.42,6.79,7.13,7.44,7.78,8.14,8.46,8.76,9.10,9.47,9.82,10.19,10.56,10.92,11.28,11.68,12.06,12.39,12.74]
AISLES=[-64.4,-50.2,-36.0,-21.9,-7.6,6.8,20.8,35.2,49.2,63.6]
PAN='#8d9396';PAN2='#5c6266';GL='#39464f'
BOX=[-30.1,-22.6,-15.0,-7.5,0.,7.5,14.6,22.0,29.4]                # places along the front of the press box
BACK=[-18.15,-18.65,-19.25,-19.8,-20.25,-20.7,-21.1,-20.95,-20.5]  # u of its back edge there

def press_box(s,g):
    Rb=[-u+s.u0 for u in BACK];near=s.lod==0;top=20.45;f0=11.75;f1=12.35
    seg=list(zip(BOX,BOX[1:],Rb,Rb[1:]))
    def quad(p0,p1,z0,z1,c,sl,out,d=0.):
        """Upright face between plan points (r,a); out -1 field, +1 road."""
        (r0,a0),(r1,a1)=p0,p1;P=[(r0+d*out,s.y(a0),z0),(r1+d*out,s.y(a1),z0),(r1+d*out,s.y(a1),z1),(r0+d*out,s.y(a0),z1)]
        s.m.poly(P if (out>0)==(s.side>0) else P[::-1],sl,c)
    def flat(P,c,sl,up):
        a=sum(P[i][0]*s.y(P[(i+1)%len(P)][1])-P[(i+1)%len(P)][0]*s.y(P[i][1]) for i in range(len(P)))
        s.m.poly([(r,s.y(a_),z) for r,a_,z in (P if (a>0)==up else P[::-1])],sl,c)
    for k,(a,b,p,q) in enumerate(seg):
        # field side: glass, solid band, glass, solid band
        quad((f1,a),(f1,b),11.2,12.6,PAN,'metal_panel',-1);quad((f1,a),(f1,b),12.6,15.6,GL,'glass',-1)
        flat([(f0,a,15.6),(f0,b,15.6),(f1,b,15.6),(f1,a,15.6)],PAN2,'metal_panel',False);quad((f0,a),(f0,b),15.6,17.0,PAN,'metal_panel',-1)
        flat([(f0,a,17.0),(f0,b,17.0),(f0+.2,b,17.0),(f0+.2,a,17.0)],PAN,'metal_panel',True);quad((f0+.2,a),(f0+.2,b),17.0,18.6,GL,'glass',-1)
        flat([(f0,a,18.6),(f0,b,18.6),(f0+.2,b,18.6),(f0+.2,a,18.6)],PAN2,'metal_panel',False);quad((f0,a),(f0,b),18.6,top,PAN,'metal_panel',-1)
        # roof, underside, road side
        flat([(f0,a,top),(f0,b,top),(q,b,top),(p,a,top)],'#8c8c88','roof_membrane',True);flat([(14.4,a,11.85),(14.4,b,11.85),(q,b,11.85),(p,a,11.85)],PAN2,'metal_panel',False)
        quad((p,a),(q,b),11.85,top,PAN,'metal_panel',1)
        if near:
            n=5;at=lambda r0,r1,t:(r0+(r1-r0)*t,a+(b-a)*t)
            for j in range(n+(k==len(seg)-1)):
                t=j/n;x=a+(b-a)*t;x=min(max(x,BOX[0]+.05),BOX[-1]-.05);h=(b-a)/2/s.LEN
                for r,z0,z1 in((f1,12.6,15.6),(f0+.2,17.0,18.6)):r=s.on(r,x,a,b);s.box(r-.07,r+.02,x-.04,x+.04,z0,z1,'#40464a','metal','bdu',split=False)
            quad((f1,a),(f1,b),14.7,14.76,'#40464a','metal',-1,.05);quad((f0,a),(f0,b),16.27,16.31,PAN2,'metal',-1,.008);quad((f0,a),(f0,b),20.2,20.24,PAN2,'metal',-1,.008)
            tower=10.<(a+b)/2<22.
            for z in(12.35,16.25,18.95):quad((p,a),(q,b),z,z+.05,PAN2,'metal',1,.008)
            for z0,z1 in((13.15,14.95),(17.15,18.75)):
                for j in range(3):
                    t0,t1=(j+.17)/3,(j+.83)/3
                    if tower and j!=1:continue
                    e0,e1=at(p,q,t0),at(p,q,t1);quad(e0,e1,z0-.09,z1+.09,'#40464a','metal',1,.02);quad(at(p,q,t0+.012),at(p,q,t1-.012),z0,z1,GL,'glass',1,.045)
                    for h in(1/3,2/3):t=t0+(t1-t0)*h;quad(at(p,q,t-.004),at(p,q,t+.004),z0,z1,'#40464a','metal',1,.07)
            for j in range(1,4):t=j/4;quad(at(p,q,t-.003),at(p,q,t+.003),11.9,12.35,PAN2,'metal',1,.008)
    for a,r,o in((BOX[0],Rb[0],-1),(BOX[-1],Rb[-1],1)):               # ends
        s.side_face(a,o,[(f1,11.2),(14.4,11.85),(r,11.85),(r,top),(f0,top),(f0,18.6),(f0+.2,18.6),(f0+.2,17.0),(f0,17.0),(f0,15.6),(f1,15.6)],PAN,'metal_panel')
        if near:
            for z in(16.25,18.95):s.side_face(a+o*.008,o,[(f0+.25,z),(r-.05,z),(r-.05,z+.05),(f0+.25,z+.05)],PAN2,'metal')
            for z0,z1 in((13.15,14.95),(17.15,18.75)):
                for x in(13.3,15.9):
                    s.side_face(a+o*.02,o,[(x-.09,z0-.09),(x+1.79,z0-.09),(x+1.79,z1+.09),(x-.09,z1+.09)],'#40464a','metal');s.side_face(a+o*.045,o,[(x,z0),(x+1.7,z0),(x+1.7,z1),(x,z1)],GL,'glass')
                    s.side_face(a+o*.07,o,[(x+.82,z0),(x+.88,z0),(x+.88,z1),(x+.82,z1)],'#40464a','metal')
    if near:                                                       # edge of the roof
        for a,b,p,q in seg:
            for r0,r1,o in((f0,f0,-1),(p,q,1)):quad((r0,a),(r1,b),top-.02,top+.14,PAN2,'metal',o,.03);quad((r0-o*.12,a),(r1-o*.12,b),top,top+.14,PAN2,'metal',-o,0);flat([(r0+o*.03,a,top+.14),(r1+o*.03,b,top+.14),(r1-o*.12,b,top+.14),(r0-o*.12,a,top+.14)],PAN2,'metal',True)
    # stair and lift tower on the road side
    r0,r1=15.75,21.45;a0,a1=10.2,21.9;z=min(g(r1,a0),g(r1,a1))
    s.box(r0,r1,a0,a1,z-.8,11.85+.02,CON,'concrete','u',split=False);s.box(17.6,21.1,10.3,15.2,top-.05,22.4,PAN,'metal_panel','d',split=False)
    for a in(-26.5,-19.5,-12.5,-5.5,1.5,26.3):
        r=float(np.interp(a,BOX,Rb))-1.0;s.box(r-.3,r+.3,a-.3,a+.3,-1.2,11.9,CON2,skip='du',split=False)
        if near:s.box(r-.5,r+.5,a-.5,a+.5,-1.2,g(r,a)+.16,CON3,skip='d',split=False)
        s.box(14.6,r+.75,a-.2,a+.2,11.25,11.9,CON2,skip='u',split=False)
    if near:
        m1=(a0+a1)/2;at=lambda x:(s.R+r1)*math.cos((a1-a0)/2/s.LEN)/math.cos((x-m1)/s.LEN)-s.R
        for z0 in(3.6,7.4):s.face(at(m1)+.012,1,a0+.02,a1-.02,z0,z0+.05,JNT)
        for x in(13.1,16.05,19.0):s.face(at(x)+.012,1,x-.025,x+.025,z+.1,11.8,JNT)
        G=g(r1,m1)
        for x,w in((12.,1.9),(20.4,1.0)):
            r=at(x);s.box(r-.05,r+.06,x-w/2-.08,x+w/2+.08,G-.3,G+2.3,'#40464a','metal','f',split=False)
            for j in range(round(w)):
                c=x-w/2+w/round(w)*(j+.5);s.face(r+.068,1,c-w/round(w)/2+.05,c+w/round(w)/2-.05,G+.04,G+2.2,GL if w>1.5 else '#5d6b70','glass' if w>1.5 else 'metal')
        s.box(r1-.05,r1+1.1,10.8,13.2,G+2.65,G+2.83,PAN2,'metal','f',split=False)
        for z0 in(4.6,8.4):
            for x in(14.55,17.5):
                r=at(x);s.box(r-.05,r+.05,x-.62,x+.62,z0-.08,z0+1.68,'#40464a','metal','f',split=False);s.face(r+.075,1,x-.54,x+.54,z0,z0+1.6,GL,'glass');s.face(r+.095,1,x-.025,x+.025,z0,z0+1.6,'#40464a','metal')
        for a,o in((a0,-1),(a1,1)):
            for z0 in(3.6,7.4):s.side_face(a+o*.008,o,[(r0,z0),(r1-.02,z0),(r1-.02,z0+.05),(r0,z0+.05)],JNT)
            s.side_face(a+o*.02,o,[(17.7,4.5),(19.3,4.5),(19.3,6.2),(17.7,6.2)],'#40464a','metal');s.side_face(a+o*.045,o,[(17.78,4.58),(19.22,4.58),(19.22,6.12),(17.78,6.12)],GL,'glass')
        for x,h in((-22,.75),(-9,.95),(25,.7)):s.box(15.,16.9,x-1.1,x+1.1,top-.02,top+h,'#a3a6a5','metal','d',split=False);s.box(14.96,14.99,x-.8,x+.8,top+.15,top+h-.12,'#6d7274','metal',split=False)
        s.box(21.1-.02,21.13,11.2,12.2,top+.1,22.3,'#5d6b70','metal','f',split=False)

def ramp(s,g):
    """Two flights beside the south end wall: from the ground behind the front stairs back to a landing, and up to the walkway."""
    G=lambda r,a:g(r,a);i0,i1=-74.1,-71.72;o0,o1=-76.05,-74.3;near=s.lod==0
    s.sweep([(-9.7,-1.2),(-9.7,2.77),(-6.2,2.77),(13.6,1.32),(15.7,1.32),(15.7,-1.2)],i0,i1,[CON2,CON,CON,CON,CON2,None],caps='sn',split=False)
    s.sweep([(-3.2,-1.2),(-3.2,.02),(13.6,1.32),(15.7,1.32),(15.7,-1.2)],o0,o1,[CON2,CON,CON,CON2,None],caps='sn',split=False)
    s.box(13.6,15.7,o1,i0,-1.2,1.32,CON,skip='dsn',split=False)
    if not near:return
    def rail(P,a):
        for (r0,z0),(r1,z1) in zip(P,P[1:]):
            s.bar((r0,a,z0+1.02),(r1,a,z1+1.02),.06);s.bar((r0,a,z0+.55),(r1,a,z1+.55),.04);n=max(1,round((r1-r0)/2.2))
            for k in range(n+(r1==P[-1][0])):t=k/n;s.post(r0+(r1-r0)*t,a,z0+(z1-z0)*t-.02,z0+(z1-z0)*t+1.02,.05)
    rail([(-9.62,2.77),(-6.2,2.77),(13.5,1.32)],i0+.08);rail([(-3.1,.02),(13.6,1.32),(15.6,1.32)],o0+.08)
    for r in(-9.62,15.62):
        a,b,z=(i0,i1,2.77) if r<0 else (o0,i1,1.32)
        s.bar((r,a+.08,z+1.02),(r,b-.05,z+1.02),.06);s.bar((r,a+.08,z+.55),(r,b-.05,z+.55),.04)
        for k in range(1,3):s.post(r,a+(b-a)*k/3,z-.02,z+1.02,.05)
    for a in(i0,):
        for k in range(1,8):r=-9.7+25.4*k/8;zt=float(np.interp(r,[-9.7,-6.2,13.6,15.7],[2.77,2.77,1.32,1.32]));zb=float(np.interp(r,[-3.2,13.6],[.02,1.32])) if r>-3.2 else G(r,a);s.side_face(a-.006,-1,[(r-.02,zb+.04),(r+.02,zb+.04),(r+.02,zt-.03),(r-.02,zt-.03)],JNT) if zt-zb>.2 else None

def build(b,lod,m,pieces):
    c,d=math.cos(math.radians(A)),math.sin(math.radians(A));g0=ground(b['id'],b['ring'],0.)
    s=Stand(lod,A,-1,405.5,.39,.52,2.77,-6.55,.7105,LEVELS,AISLES,(-71.4,70.6),-9.5,15.05)
    def g(r,a):
        t=a/s.LEN;u=(s.R+s.u0)-(s.R+r)*math.cos(t);v=s.v0+(s.R+r)*math.sin(t);return g0(u*c-v*d,u*d+v*c)
    hid=lambda a,k:(-29<a<28 or (lod and a>=-30.2 and a<29.6)) and s.ris[k]>11.9
    s.seating(hid)
    ST=[-55.2,-27.6,0.,27.5,55.2]
    s.parapet(-9.7,-9.5,2.27,3.5,[(x-1.02,x+1.02) for x in ST],low_in=2.77)
    s.parapet(15.05,15.38,12.3,14.5,[(BOX[0]-.02,BOX[-1]+.02)],low_in=12.74)
    s.face(15.05,1,BOX[0],BOX[-1],11.9,12.74,CON2,split=True)
    for x in ST:s.stair(x,-15.7,-9.5,.1,2.77)
    for x in((-43.,-30.2),(29.,42.)):s.shelter(*x,-9.7,3.42,-11.05,2.38,g)
    TOP=[(-19.3,5.15),(-15,5.8),(-10,6.5),(-5,7.6),(0,9.0),(5,10.45),(10,12.15),(14,14.0),(15.38,14.52)];N=[(-10.0,6.5)]+TOP[3:]
    W=[(3.2,6.4,-.1,2.7)];Ws=[(-9.45,-7.85,2.77,None)]
    s.wing(-1,-71.4,.32,TOP,-1.2,Ws);s.wing_dress(-1,-71.4,.32,TOP,lambda r,a:1.35,Ws,lamps=((-13.5,3.2),(1.,4.9),(8.,4.4)),levels=(3.45,6.6,9.75),pipe=14.6)
    s.wing(1,70.6,.36,N,-1.2,W);s.wing_dress(1,70.6,.36,N,g,W,door=10.1,lamps=((4.8,2.95),(10.1,2.95),(-4,2.95)),pipe=14.3)
    ramp(s,g);X=sorted(AISLES+[(p+q)/2 for p,q in zip(AISLES,AISLES[1:])])
    for x in (X if lod==0 else X[1::2]):s.frame(x,(-7.6,-.6,6.2,13.4),g)
    if lod==0:
        for p,q in zip(AISLES,AISLES[1:]):s.box(13.05,13.75,p+.25,q-.25,10.6,11.2,CON2,split=True)
    for a0,a1,k in((-55.6,-43.2,'stall'),(-41.4,-31.0,'wc'),(-19.6,-9.0,'stall'),(-5.,5.4,'stall'),(29.8,41.2,'wc'),(43.4,55.8,'stall')):s.room(7.2,12.4,a0,a1,3.1,g,1,kind=k)
    press_box(s,g)
    s.pole(-2.7,-76.55,-.05,L=.62,n_=2,tiers=6);s.pole(-2.95,76.4,.1)
    s.out(m)
