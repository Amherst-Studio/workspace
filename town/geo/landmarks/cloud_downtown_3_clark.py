"""Clark House, Amherst College (toa-9187): a wooden house of about 1868 with low bracketed roofs, a porch to the street, one to the east,
and two lower wings behind each other at the back.

READ (the college's building list and the record): offices of the college; about 1868, changed about 1900. No page describes the outside.
MEASURED (2015 public laser scan): the main part, eaves 8.4 m and ridge 10.2 m, its gable to the street; the west part, eaves 7.8 to 8.0 m
 and ridge 9.45 m; the two back wings, ridges 8.6 and 7.25 m; one-storey parts of 4.1 to 5.0 m; the porch roofs, 4.6 and 5.0 m; chimneys of
 12.0, 11.1, 10.4 and 10.3 m.
MEASURED (record): the outline, the steps at the street porch and the small porch at the north-east.
INFERRED: Italianate, because of the date and the low roofs with wide eaves: brackets, tall windows with caps, double front door. The south and
 east strips are open porches, since both have a thin flat roof of porch height.
INVENTED: colours, window sizes and panes, brackets, porch posts and rails, doors, lamps, meters, vents, downspouts and equipment.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_3_common import *

NAME='cloud_downtown_3_clark';IDS=['toa-9187'];A=-.2
SEAT={'toa-9187':-.39}   # the model keeps the heights of the scan; the game ground here is that much lower
WL='#c9c7a8';TR='#eeeadb';RF='#59585a';DR='#5b2f2a';BRK='#8f5746';BS='#99948a';FL='#8a8b86'
G0={0:[.01,.0],1:[.0,-.08],2:[-.08,-.16],3:[-.16,-.09],4:[-.09,-.13],5:[-.13,-.04],6:[-.04,-.19],7:[-.19,-.19],8:[-.19,-.05],9:[-.05,-.1,-.25],10:[-.25,-.04],11:[-.04,.08],12:[.08,.06],13:[.06,.05],14:[.05,-.15],15:[-.15,-.17],16:[-.17,-.6],17:[-.6,-.69],18:[-.69,.01]}
F0=.74;CD=4.75

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,-.39)
    H=dict(slot='roof_slate',color=RF,trim=TR,thick=.22)
    main=Body((-3.1,7.5,-9.0,3.85),[W_(-2.62,8.38,.39),E_(7.0,8.3,.4)],**H)
    west=Body((-12.9,1.6,-8.25,1.65),[S_(-7.79,7.95,.355),N_(1.2,7.78,.355)],**H)
    n1=Body((-.5,7.6,3.0,10.25),[W_(-.1,7.12,.392),E_(7.16,7.2,.4)],**H)
    n2=Body((.4,7.55,9.5,15.0),[W_(.81,5.98,.39),E_(7.16,6.0,.39)],**H)
    low=Body((-8.2,-2.3,1.0,3.7),[N_(3.42,4.7,.13)],**H);strip=Body((-1.7,.2,3.2,10.1),[W_(-1.42,4.1,.2)],**H)
    sp=Body((-2.4,6.58,-11.05,-8.3),[S_(-10.77,4.52,.05)],**dict(H,slot='roof_seam',thick=.16));ep=Body((6.8,10.0,-3.95,3.6),[E_(9.69,4.6,.15)],**dict(H,slot='roof_seam',thick=.16))
    Z=tile(R,[('sp',(-3,6.6,-12,-8.5),0,dict(open=True,bodies=[sp])),('ep',(7.05,10,-3.66,3.32),0,dict(open=True,bodies=[ep])),
              ('main',(-2.66,7.2,-9,3.42),0,dict(bodies=[main,west])),('n2',(.81,8,9.87,15),0,dict(bodies=[n2])),('n1',(-.1,8,3.42,9.87),0,dict(bodies=[n1])),
              ('strip',(-2,-.1,3.4,10),0,dict(bodies=[strip])),('low',(-8,-2.63,1.2,3.6),0,dict(bodies=[low]))],('west',0,dict(bodies=[west,main])))
    P=Plan(g,TR,dict(main=[(1.35,3.55),(5.0,6.95)],west=[(1.4,3.45),(5.0,6.8)],n1=[(1.4,3.3),(4.65,6.2)],n2=[(1.4,3.1),(3.85,5.05)],strip=[(1.45,3.0,.85)],low=[(1.45,3.4)]),
        at={('main','S'):[-.45,2.15,CD],('main','E'):[-6.3,-2.2,.3,2.2],('main','W'):[-5.6,-1.9,2.3],('main','N'):[-1.4],('west','S'):[-10.6,-7.6,-4.7],('west','W'):[-5.7,-3.3,-.9],('west','N'):[-10.2,-6.4,-4.1],
            ('n1','E'):[5.0,7.2,9.0],('n1','W'):[4.9,6.7,8.5],('n2','E'):[11.1],('n2','W'):[11.2,13.3],('n2','N'):[2.4,5.5],('strip','W'):[4.7,8.4],('low','N'):[-6.6,-3.9],('low','W'):[2.3]},
        doors=[('main','S',CD,1.55,2.65,DR,dict(z0=F0,nostep=True)),('main','E',1.2,1.0,2.35,DR,dict(z0=F0,nostep=True)),('n2','E',13.3,1.0,2.15,'#48524c',dict(z0=.42,nostep=True)),('strip','W',6.6,.95,2.1,'#48524c',{}),('low','N',-5.25,.95,2.1,'#48524c',{})],
        more=[('main','S',2.2,8.15,9.35,.95,(1,1)),('west','W',-3.3,7.6,8.55,.75,(1,1)),('west','N',-6.4,5.35,6.8,1.0,(1,1)),('west','N',-4.1,5.35,6.8,1.0,(1,1)),('n2','E',13.3,3.85,5.05,.95,(1,1)),('n2','N',3.98,5.75,6.5,.7,(1,1))],
        w=1.0,bars=(1,1),case=TR,depth=.1,edge=.6,low=dict(west=.62))
    def look(z,nb,L,s,p0,p1):
        n=z['name'];nn=nb['name'] if nb else None;o=P.ops(z,nb,L,s,p0,p1);X=P.X;G=P.G;on=P.on
        def dress(f,L,o):
            if lod:return
            a,c=f.ends;lo=at(f.low,L/2);tl,tr,tm=at(f.top,.02),at(f.top,L-.02,False),at(f.top,L/2);outer=nb is None or nn in('sp','ep')
            if outer and L>.8 or lo>3:trimmed(f,L,o,TR,.66)
            for w in o:                                                    # window caps
                if not w.get('door') and w['z1']-w['z0']>1.2 and w['z0']>lo:
                    x0,x1=w['x0']-.16,w['x1']+.16;bx(f,x0,x1,0,.15,w['z1']+.12,w['z1']+.24,TR,'wood','')
            if L>2 and n in('main','west','n1','n2') and abs(tl-tr)<.05 and abs(tm-tl)<.05:
                bx(f,a,c,0,.06,tl-.62,tl-.24,TR,'wood','');brackets(f,a+.15,c-.15,tl-.25,1.5,.32,TR,.36,.36)
            elif L>2 and n in('main','west','n2') and tm-min(tl,tr)>.5 and nb is None or n=='main' and s=='S':bx(f,a,c,0,.06,7.62 if n!='n2' else 5.5,7.86 if n!='n2' else 5.68,TR,'wood','')
            if n=='main' and s=='S' and on(CD,1.6):surround(f,X(CD),1.55,F0,2.65,TR,'flat');lamp(f,X(CD)-1.2,2.75);lamp(f,X(CD)+1.2,2.75)
            for q,k,c,x in (('main','E',1.2,-.8),('n2','E',13.3,-.8),('strip','W',6.6,-.75),('low','N',-5.25,.75)):
                if n==q and s==k and on(c,.9):lamp(f,X(c)+x,max(G(X(c)),F0 if q=='main' else -9)+2.0)
            for q,k,c in (('main','E',-7.9),('west','S',-12.1),('west','S',-2.95),('n2','E',10.1)):
                if n==q and s==k and on(c,.12):spout(f,X(c),tl-.6,TR)
            if n=='west' and s=='N' and nb is None:meter(f,X(-9.0),n=2)
            if n=='n2' and s=='N':condenser(f,X(1.9));hood(f,X(4.0),1.9)
        return dict(color=WL,slot='clapboard',ops=o,base=(.6,'brick' if 0 else 'stone',BS),extra=dress)
    B=stand(m,Z,lod,-1.7,look,cope=TR,g=g);rl=None if lod else IRON
    fl=F0-.03
    floor(m,(-2.11,6.29,-10.77,-8.48),fl,-.9,FL,'wood','#7f8078');floor(m,(7.0,9.69,-3.66,3.32),fl,-.9,FL,'wood','#7f8078')
    verandah(m,[(-1.95,-8.62),(-1.95,-10.6),(-.1,-10.6),(1.75,-10.6),(3.5,-10.6),(6.13,-10.6),(6.13,-8.62)],fl,4.38,lod,[(1.98+5.6,1.98+7.95)],TR,.1,ends=(False,False),step=2.8)
    verandah(m,[(7.17,-3.5),(9.52,-3.5),(9.52,3.15),(7.17,3.15)],fl,4.44,lod,[(2.37+4.0,2.37+5.5)],TR,.1,ends=(False,False),step=2.2)
    flight(m,(3.65,-10.77),(6.0,-10.77),fl,g(4.8,-12),rail=rl);flight(m,(9.69,.5),(9.69,2.0),fl,g(11,1.2),rail=rl)
    floor(m,(7.16,8.25,12.4,14.2),.4,-.9,FL,'wood','#7f8078');flight(m,(8.25,12.6),(8.25,14.0),.4,g(9.2,13.3),rail=None)
    if not lod:flat(m,box(7.1,12.25,8.5,14.35),lambda u,v:3.15-.25*(u-7.1),'roof_asphalt',RF);m.box(7.17,8.4,12.35,14.25,2.62,2.8,'wood',TR,'')
    for v in (12.55,14.05):m.box(8.02,8.16,v-.07,v+.07,.4,2.64,'wood',TR,'du')
    for u,v,z0,z1,w,d in ((-.25,-2.45,8.9,12.0,.85,.85),(-8.35,-6.85,7.9,11.1,1.1,.7),(4.35,2.35,8.9,10.75,.8,.95),(3.45,9.0,8.0,10.4,.8,.7)):stack(m,u,v,z0,z1,w,d,lod,BRK,2 if w>.8 else 1)
    if lod:return
    vents(m,B,((5.0,-5.0),(-6.0,-1.2),(5.4,6.8)))
draw.angle=A
build=turned(draw)
