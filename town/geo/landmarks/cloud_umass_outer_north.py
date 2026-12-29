"""North Apartments, UMass Amherst: two of the four L-shaped halls, toa-3587 and toa-3592.

The records have no name; the place and the shape fit the North Residential Area.
READ (text only): opened 2006, by Architectural Resources Cambridge; four red brick buildings of five storeys round two
 quadrangles, with apartments of four bedrooms.
MEASURED (2015 public laser scan): eaves at about 12 m, a steep slope (1.72 m up for each metre in) to a flat top at 19.0 m
 (19.35 m over the scan's zero at toa-3592); small gables to 17.1 m and large gables to 18.95 m, each at its own place along
 every wall; a ledge at 14.9 m on the large gable bays; the twin gabled end blocks; the entrance canopy at the outer corner
 (3.1 and 3.5 m); the sunk roof plant (toa-3587) and the roof units.
MEASURED (record): the outline. The ground falls to 2.5 m below the floor along part of the west side of toa-3587.
INFERRED: four full storeys of 2.95 m and a fifth in the roof; windows line up with the gables; the main door is under the canopy;
 a few gables on the shaded court walls are placed to match the wall behind them.
PHOTO: paired court windows, dark base, horizontal courses, grey dormer faces with inset triangles, large brick
 gables above a stack of taller windows with pale spandrels. Applied the same rhythm across all four halls.
INFERRED: exact widths, panel divisions, colours, unseen elevations, doors, lamps and downpipes.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_outer import *

NAME='cloud_umass_outer_north';IDS=['toa-3587','toa-3592']
BRICK='#a24f46';BAY='#9c4b42';LIME='#c2baac';ROOF='#56585c';ROOF2='#606367'
FR='#cdcac0';CAP='#717c83';GL=('#32434a','#405457')
BASE_BRICK='#594345';COURSE='#826366';DORMER='#7e8c98';FASCIA='#433c3b'
BAY_WIDTH=3.04
BAY_SILLS=(.50,3.40,6.30,9.20,12.10)
BAY_HEIGHT=2.14
EV,TOP,D=12.1,18.98,3.98                                       # eave, flat top, how far in the slope runs
SM=(17.1,13.9,1.78);BG=(18.95,15.0,2.3)                        # ridge, eave, half width of the small and the large gables
FL=(.70,3.58,6.48,9.38)                                         # sills
B={'toa-3587':dict(a=23.2,lift=0.,foot=-1.2,
     ring=[(-17.75,-39.2),(-14.2,-39.2),(-14.2,-42.5),(-5.9,-42.5),(-5.9,-39.2),(-2.45,-39.2),(-2.45,7.8),(34.1,7.8),(34.1,11.6),(37.5,11.6),(37.5,19.6),(34.1,19.6),(34.1,23.1),(-11.9,23.1),(-11.9,21.3),(-17.75,21.3)],
     # wall index: (kind, slope ends, gables measured along u or v)
     walls={5:('v',(-36.9,-1),[(-36.9,1),(-32.2,0),(-26.9,0),(-21.9,1),(-17.2,0),(-11.9,0),(-7.0,1),(-2.68,0),(3.2,0)]),
            6:('u',(-1,31.7),[(.7,0),(6.1,0),(12.3,0),(16.8,1),(21.4,0),(26.9,0),(31.7,1)]),
            12:('u',(31.7,0),[(31.8,1),(26.9,0),(21.4,0),(16.8,1),(12.3,0),(6.35,0),(.8,0),(-5.1,0),(-9.65,1)]),
            15:('v',(0,-36.9),[(19.25,1),(14.35,0),(8.8,0),(3.2,0),(-2.75,0),(-7.1,1),(-11.95,0),(-17.3,0),(-21.9,1),(-26.9,0),(-32.2,0),(-36.9,1)])},
     flat=[(-13.77,-36.9),(-6.43,-36.9),(-6.43,11.78),(31.7,11.78),(31.7,19.12),(-11.9,19.12),(-11.9,18.98),(-13.77,18.98)],
     step=((-11.9,23.1),(-11.9,21.3)),
     ends=[((-14.2,-39.2),(-5.9,-39.2),(0,-1)),((34.1,11.6),(34.1,19.6),(1,0))],
     porch=(-17.9,-11.9,21.3,24.9,3.12),door=14,
     well=(-13.0,-8.1,-28.0,-18.2),
     units=[(-.6,1.0,16,17.9,19.9),(4.1,6.8,15.9,18.2,20.2),(25.2,27.6,15.5,17.2,20.0),(-7.4,-4.2,13.2,14.8,20.0),(-11.9,-9.4,9.1,10.9,20.1),(-9,-7,8.2,9.8,20.3),(-13,-10.6,-4.6,-2.2,20.0),(-12.9,-10.2,-11.4,-8.2,20.2)],
     G={0:[.7,.48],1:[.48,.09,-.04,-.01,0,-.01,-.13,-.19,-.1,-.1],2:[-.1,-.09],3:[-.09,-.16],4:[-.16,.07,.15,-.04,-.02,-.54,-2.37,-2.33,-2.03,-2.48,-1.53,-.08],8:[-.13,-.07],9:[-.07,-.14],10:[-.14,-.17],11:[-.17,-.06],
        14:[-.03,-.14,-.1,-.07,-.2,-.11,-.01,-.07,-.04,-.05],15:[-.05,-.06,-.03,-.05,-.05,-.05,0,.29],18:[.39,.51],19:[.51,.68],20:[.68,.72],21:[.72,.7]}),
   'toa-3592':dict(a=23.5,lift=.2,foot=-1.2,
     ring=[(2.05,39.4),(2.05,-7.7),(-34.6,-7.7),(-34.6,-11.0),(-38.0,-11.0),(-38.0,-19.1),(-34.6,-19.1),(-34.6,-22.95),(10.7,-22.95),(10.7,-21.6),(17.75,-21.6),(17.75,39.4),(14.1,39.4),(14.1,42.7),(5.9,42.7),(5.9,39.4)],
     walls={0:('v',(37.1,-1),[(37.1,1),(32.5,0),(27.5,0),(22.6,1),(17.6,0),(12.0,0),(7.6,1),(3.0,0),(-3.1,0)]),
            1:('u',(-1,-32.4),[(-.4,0),(-6.9,0),(-12.8,0),(-17.5,1),(-22.0,0),(-27.5,0),(-32.4,1)]),
            7:('u',(-32.4,0),[(-32.4,1),(-27.6,0),(-22.0,0),(-17.6,1),(-12.9,0),(-7.2,0),(-1.1,0),(4.2,0),(8.6,1)]),
            10:('v',(0,37.1),[(-18.7,1),(-14.1,0),(-8.6,0),(-3.0,0),(2.9,0),(7.4,1),(12.0,0),(17.6,0),(22.6,1),(27.2,0),(32.6,0),(37.1,1)])},
     flat=[(6.03,37.1),(6.03,-11.68),(-32.4,-11.68),(-32.4,-18.97),(10.7,-18.97),(10.7,-19.28),(13.77,-19.28),(13.77,37.1)],
     step=((10.7,-22.95),(10.7,-21.6)),
     ends=[((14.1,39.4),(5.9,39.4),(0,1)),((-34.6,-11.0),(-34.6,-19.1),(-1,0))],
     porch=(10.75,16.55,-24.9,-21.6,3.35),door=9,well=None,
     units=[(-7,-5.1,-18.8,-14.9,20.4),(-2,.9,-18,-15.2,20.2),(5,8.9,-10.8,-8.2,20.4),(8,10.9,9,11.6,20.4),(8.1,10.9,3,5.8,20.2),(9.2,10.8,-12,-10.4,20.0)],
     G={0:[-.51,-.41],1:[-.41,-.46],4:[-.44,-.31,-.21,-.17,-.11,-.03,-.04,-.02,.02,-.03],5:[-.03,-.1,-.17,-.17,-.07,-.15,-.55,-1.21],6:[-1.21,-1.4],7:[-1.4,-1.63],8:[-1.63,-1.85],9:[-1.85,-1.4],10:[-1.4,-1.13],
        13:[-.87,-.39,-.1,.03,-.15,-.07,-.01,-.08,0],16:[.05,-.03],17:[-.03,-.03],20:[-.04,-.01,.04,.04,.06,.01,-.05,-.14,-.4,-.28,-.18,-.21],23:[-.21,-.22],24:[-.22,-.31],25:[-.31,-.51]})}

def tri(m,p,slot,c):m.poly(p,slot,c)

def up(m,p,slot,c):
    """A roof plane that faces up whatever the order of its corners: the game does not draw the back of a surface."""
    n=sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)));m.poly(p if n>0 else p[::-1],slot,c)

def bay_light(x,s):
    z=BAY_SILLS[s]
    return W(x,BAY_WIDTH,z,z+BAY_HEIGHT,bars=(0,0),head=None,frame=FR,glass=GL[s%2],depth=.11,sill=False)

def bay_frame(f,x,s,lod):
    # Brick jambs flank an almost continuous strip of glazing and opaque metal panels.
    a=x-BAY_WIDTH/2;b=x+BAY_WIDTH/2;z=BAY_SILLS[s];h=z+BAY_HEIGHT
    if not lod:
        for t in (a+.47,x,b-.47):
            q(f,t-.046,t+.046,z+.10,h-.09,-.066,FR,'metal')
        q(f,a+.09,b-.09,z+.46,z+.54,-.054,FR,'metal')
    if s:
        low=BAY_SILLS[s-1]+BAY_HEIGHT
        if lod:q(f,a,b,low,z,.036,LIME,'metal_panel')
        else:
            bx(f,a,b,0,.047,low,z,LIME,'metal_panel')
            for t in (a+.47,x,b-.47):q(f,t-.018,t+.018,low,z,.057,'#938e85','metal')
    for t in (a,b):
        if lod:q(f,t-.055,t+.055,z if not s else low,h,.05,CAP,'metal')
        else:bx(f,t-.055,t+.055,0,.09,z if not s else low,h,CAP,'metal','bdu')

def brick_wall(f,L,zf,top,colour,ops,lod):
    # The base changes brick at the first floor line. Keep openings intact through grade changes.
    split=2.85
    if top<=split or any(o['z0']<split<o['z1'] for o in ops):
        wall(f,L,zf,top,colour,ops,lod)
    else:
        wall(f,L,zf,split,BASE_BRICK,[o for o in ops if o['z1']<=split],lod)
        wall(f,L,split,top,colour,[o for o in ops if o['z0']>=split],lod)
    for z in (1.43,2.85,4.36,5.76,7.26,8.66,10.16,11.56):
        if lod or z+.09>=top:continue
        a=0
        for x0,x1 in sorted((o['x0'],o['x1']) for o in ops if o['z0']<z+.09 and o['z1']>z)+[(L,L)]:
            q(f,a,x0,z,z+.09,.012,COURSE)
            a=max(a,x1)

def gable(f,x,big,lod,end=0):
    """Wall gable centred at x: front, two roof planes and the rake boards. end: -1/+1 leaves out the outer plane at a wing end."""
    zr,ze,hw=BG if big else SM;pr=.25 if big else 0;ov=.3;w=hw+(.0 if big else .18);z0=ze-(0 if big else .18*(zr-ze)/hw)
    c=BAY if big else DORMER
    slot='brick' if big else 'metal_panel'
    o=bay_light(hw,4) if big else W(hw,2.44,12.25,13.83,bars=(1,0),head=None,sill=False,depth=.13,frame=CAP,glass=GL[1])
    g=Mesh()
    wall(g,2*hw,EV-.02,ze,c,[o],lod,slot)
    if big:bay_frame(g,hw,4,lod)
    f.add(g,at=(x-hw,-pr,0))
    f.poly([(x-hw,-pr,ze),(x+hw,-pr,ze),(x,-pr,zr-.1)],slot,c)
    if not big and not lod:
        for r,d,y,tone in ((1.31,.024,.33,'#596975'),(1.13,.04,.42,DORMER)):
            f.poly([(x-r,-d,ze+y),(x+r,-d,ze+y),(x,-d,ze+y+1.69*r)],slot,tone)
        q(f,x-.07,x+.07,12.25,13.83,-.058,DORMER,'metal')
    if not big and lod:q(f,x-.08,x+.08,12.25,13.83,.05,DORMER,'metal')
    dr=(zr-EV)/1.72;de=max(.0,(z0-EV)/1.72)
    for s in (-1,1):
        if s==end:continue
        p=[(x+s*w,-pr-ov,z0),(x,-pr-ov,zr),(x,dr,zr),(x+s*w,de,z0)];f.poly(p if s<0 else p[::-1],'roof_asphalt',ROOF2)
        if lod:continue
        p=[(x+s*w,-pr-ov,z0-.24),(x,-pr-ov,zr-.24),(x,-pr-ov,zr),(x+s*w,-pr-ov,z0)];f.poly(p if s<0 else p[::-1],'metal',FASCIA if big else CAP)
        p=[(x+s*w,-pr-ov,z0-.24),(x,-pr-ov,zr-.24),(x,-pr,zr-.24),(x+s*w,-pr,z0-.24)];f.poly(p[::-1] if s<0 else p,'metal',FASCIA if big else CAP)
        p=[(x+s*w,-pr-ov,z0-.24),(x+s*w,-pr-ov,z0),(x+s*w,de,z0),(x+s*w,0,z0-.24)];f.poly(p if s>0 else p[::-1],'metal',FASCIA if big else CAP)
    for s in (-1,1):                                           # cheeks between the gable front and the main slope
        p=[(x+s*hw,0,EV),(x+s*hw,(ze-EV)/1.72,ze),(x+s*hw,0,ze)];f.poly(p if s>0 else p[::-1],slot,c)
        if big:
            p=[(x+s*hw,-pr,EV-.02),(x+s*hw,0,EV-.02),(x+s*hw,0,ze),(x+s*hw,-pr,ze)];f.poly(p if s>0 else p[::-1],slot,c)
    if big and not lod:
        bx(f,x-hw-.12,x+hw+.12,pr,pr+.24,14.62,14.92,LIME,'stone','b')


def louvre_at(f,x,d,w,z0,z1):
    g=Mesh();louvre(g,x,w,z0,z1);bx(g,x-w/2-.1,x+w/2+.1,0,.07,z1,z1+.12,LIME);bx(g,x-w/2-.1,x+w/2+.1,0,.09,z0-.12,z0,LIME);f.add(g,at=(0,-d,0))

def draw(m,b,lod,pieces):
    K=B[b['id']];f0=Mesh();shape(f0,b,K,lod);m.add(f0,at=(0,0,K['lift']))

def shape(m,b,K,lod):
    R=K['ring'];n=len(R);lift=K['lift'];g=slope(uv(b['ring'],K['a']),K['G'],lift);foot=-3.4
    def low(p0,p1):
        return min(g(p0[0]+(p1[0]-p0[0])*t/8,p0[1]+(p1[1]-p0[1])*t/8) for t in range(9))
    for i in range(n):
        p0,p1=R[i],R[(i+1)%n];L=math.dist(p0,p1);w=K['walls'].get(i);k='v' if abs(p1[1]-p0[1])>abs(p1[0]-p0[0]) else 'u'
        j=1 if k=='v' else 0;sg=1 if p1[j]>p0[j] else -1;at=lambda q:(q-p0[j])*sg
        zf=min(-1.2,low(p0,p1)-.9);bays_,smalls=[],[]
        G_=[(min(max(at(q),BG[2]+.03),L-BG[2]-.03) if big else at(q),big) for q,big in w[2]] if w else []   # end bays 3 cm in from the end wall
        ops=[];top=EV
        if w and w[2]:
            # One pair directly under each grey dormer. Large bays have their own wall.
            for x,big in G_:
                if big:continue
                wd=min(2.78,2*min(x,L-x)-.32)
                if wd<1.2:continue
                for s,z in enumerate(FL):
                    ops.append(W(x,wd,z,z+1.8,bars=(1,0),head=None,frame=FR,glass=GL[(s+int(x))%2],depth=.14,sill=False))
        elif i==K['door']:
            ops=[W(L/2,3.4,.06-lift,2.6,door=True,frame='#8e9696',leaf='#4b5658',depth=.5,head=None)]+[W(x,1.5,z,z+1.65,bars=(1,1),head=None,frame=FR,glass=GL[0]) for x in (L*.2,L*.5,L*.8) for z in FL[1:]+(12.5,)];top=14.95
        elif L>3 and abs(L-8)>.6:
            top=15.0  # Solid side returns around the twin gables.
        elif L>7:                                              # front of an end block: a stair window between two rooms
            ops=[W(x,1.35,z,z+1.65,bars=(1,1),head=None,frame=FR,glass=GL[1]) for x in (1.55,L-1.55) for z in FL+(12.5,)]
            ops+=[W(L/2,1.5,z,z+1.9,bars=(1,1),head=None,frame='#8e9696',glass='#3f545c') for z in (3.2,6.1,9.0,11.9)]
            gz=g((p0[0]+p1[0])/2,(p0[1]+p1[1])/2);ops.append(W(L/2,1.7,max(-.0,gz+.05) if gz>-.4 else .1,2.35,door=True,frame='#8e9696',leaf='#4b5658',head=None));top=14.95
        else:top=15.0 if L>2 else EV
        dz=[o for o in ops if o.get('door')];ops=dz+clear([o for o in ops if not o.get('door')],p0,p1,g,.12)
        if w and low(p0,p1)<-1.5:                              # the downhill side shows a basement storey
            for x,big in G_:
                t=x/L;z_=g(p0[0]+(p1[0]-p0[0])*t,p0[1]+(p1[1]-p0[1])*t)
                if z_<-1.95 and not big and 1.5<x<L-1.5:ops.append(W(x,2.7,-1.65,-.35,bars=(1,0),head=None,frame=FR,glass=GL[0]))
        def fn(f,L):
            brick_wall(f,L,zf,top,BRICK,ops,lod)
            for o in ops:
                if not w or o['z0'] not in FL:continue
                a,b_=o['x0'],o['x1'];x=(a+b_)/2;z=o['z0'];h=o['z1']
                if lod:q(f,x-.065,x+.065,z,h,.05,FR,'metal')
                else:
                    bx(f,a-.10,b_+.10,0,.085,z-.12,z,FR,'stone')
                    for t in (a,b_,x):q(f,t-.065,t+.065,z,h,.034,FR,'metal')
                    q(f,a-.065,b_+.065,h,h+.11,.038,FR,'metal')
                    q(f,a,b_,z+.34,z+.405,-.073,FR,'metal')
                    # Unevenly drawn roller shades behind the sash.
                    for side,(l,r) in enumerate(((a+.09,x-.04),(x+.04,b_-.09))):
                        sample=(round(x*10)+i*5+FL.index(z)*7+side*3)%11
                        if sample<4:
                            q(f,l,r,h-(.52,.83,1.11,1.57)[sample],h-.09,-.125,'#a1aea7','paint')
            for x,big in G_:
                if not big:continue                            # projecting bay under each large gable
                hw=BG[2];o2=[bay_light(hw,s) for s in range(4)]
                q0=(p0[0]+(p1[0]-p0[0])*(x-hw)/L,p0[1]+(p1[1]-p0[1])*(x-hw)/L);q1=(p0[0]+(p1[0]-p0[0])*(x+hw)/L,p0[1]+(p1[1]-p0[1])*(x+hw)/L)
                h=Mesh()
                openings=clear(o2,q0,q1,g,.12)
                brick_wall(h,2*hw,zf,EV-.02,BAY,openings,lod)
                for s,o in enumerate(o2):
                    if o in openings:bay_frame(h,hw,s,lod)
                f.add(h,at=(x-hw,-.25,0))
                for s in (-1,1):
                    p=[(x+s*hw,-.25,zf),(x+s*hw,0,zf),(x+s*hw,0,EV-.02),(x+s*hw,-.25,EV-.02)];f.poly(p if s>0 else p[::-1],'brick',BAY)
            if not w:return
            a,c=w[1];e0,e1=(at(a) if abs(a)>1 else 0),(at(c) if abs(c)>1 else L)
            s0,s1=e0+(D*(1 if a==1 else -1) if abs(a)==1 else 0),e1-(D*(1 if c==1 else -1) if abs(c)==1 else 0)
            f.poly([(e0,0,EV),(e1,0,EV),(s1,D,TOP)]+([(e0+2.32,D,TOP),(e0,(15.0-EV)/1.72,15.0)] if a==0 else [(s0,D,TOP)]),'roof_asphalt',ROOF)
            # The eave continues under the metal dormers and meets the return at the inner corner.
            t=e0
            cut=sorted((x-BG[2],x+BG[2]) for x,big in G_ if big)
            for x0,x1 in cut+[(e1+(.4 if c==1 else 0),1e3)]:
                if t==e0 and a==1:t=e0-.4
                if x0-t>.15:
                    z_=EV-.4*1.72
                    f.poly([(t,-.4,z_),(x0,-.4,z_),(x0,0,EV),(t,0,EV)],'roof_asphalt',ROOF)
                    f.poly([(t,-.4,z_-.22),(x0,-.4,z_-.22),(x0,-.4,z_),(t,-.4,z_)],'wood',FASCIA)
                    if not lod:
                        edge=x0-.4 if c==-1 and x0==e1 else x0
                        f.poly([(t,0,z_-.22),(edge,0,z_-.22),(edge,-.4,z_-.22),(t,-.4,z_-.22)],'wood',FASCIA)
                        bx(f,t,edge-.12 if edge<x0 else edge,.4,.52,z_-.13,z_-.01,CAP,'metal','b')
                t=max(t,x1)
            for x,big in G_:gable(f,x,big,lod,(-1 if x<3 else 1 if x>L-3 else 0) if big and (x<2.6 and abs(a)>1 or x>L-2.6 and abs(c)>1) else 0)
            if lod:return
            for x,big in G_:
                if big and 4<x<L-4:
                    for s in (-1,1):f.tube((x+s*(BG[2]+.25),-.1,-.1),(x+s*(BG[2]+.25),-.1,EV-.9),.05,n=5,slot='metal',color=CAP,caps=False)
        face(m,p0,p1,fn)
        if L>7 and abs(L-8.2)<.4 and not w and i!=K['door']:   # twin gables of the end block, and its door
            def twin(f,L):
                h=L/2;y=1.52
                f.poly([(0,0,14.95),(L,0,14.95),(h+y,0,18.85),(h,0,17.0),(h-y,0,18.85)],'brick',BRICK)
                if lod:return
                for a,b_ in (((-.1,14.95),(h-y,18.98)),((h-y,18.98),(h,17.1)),((h,17.1),(h+y,18.98)),((h+y,18.98),(L+.1,14.95))):
                    f.poly([(a[0],-.22,a[1]-.24),(b_[0],-.22,b_[1]-.24),(b_[0],-.22,b_[1]),(a[0],-.22,a[1])],'wood',FASCIA)
                    f.poly([(a[0],0,a[1]-.24),(b_[0],0,b_[1]-.24),(b_[0],-.22,b_[1]-.24),(a[0],-.22,a[1]-.24)],'wood',FASCIA)
                    f.poly([(a[0],-.22,a[1]),(b_[0],-.22,b_[1]),(b_[0],0,b_[1]),(a[0],0,a[1])],'metal',CAP)
                for x in (h-1.52,h+1.52):louvre_at(f,x,0,.8,15.9,17.0)
                gz=g((p0[0]+p1[0])/2,(p0[1]+p1[1])/2);dz=next(o for o in ops if o.get('door'))['z0']
                bx(f,h-1.3,h+1.3,0,1.3,2.62,2.8,CAP,'metal','b');lamp(f,h+1.25,2.0)
                if dz-gz>.2:stair(f,h,2.0,dz,gz-lift*0,0,True,LIME)
                else:bx(f,h-1.2,h+1.2,0,1.5,-1.0,dz-.015,LIME,'concrete','bd')
            face(m,p0,p1,twin)
    # ---- flat top, with the plant well cut out
    P=Polygon(K['flat']);w=K['well'];hole=box(w[0],w[2],w[1],w[3]) if w else None
    flat(m,P.difference(hole) if w and not lod else P,TOP,'roof_membrane','#8a8b88')
    if w and not lod:
        flat(m,hole,15.3,'roof_membrane',MEMB);h=[(w[0],w[2]),(w[0],w[3]),(w[1],w[3]),(w[1],w[2])]
        for a,c in zip(h,h[1:]+h[:1]):m.poly([(*a,15.3),(*c,15.3),(*c,TOP),(*a,TOP)],'metal_panel',CAP)
    if w:
        x0,x1,y0,y1=w[0]+.05,w[1]-.35,w[2]+.4,-20.3;m.box(x0,x1,y0,y1,15.3 if not lod else TOP,20.15,'metal_panel','#9a9f9f','d')
        if not lod:
            m.box(x0-.03,x1+.03,y0-.03,y1+.03,19.3,19.42,'metal','#7b8081','')
            for v in (-26,-24.2,-22.4):m.tube(((x0+x1)/2,v,20.15),((x0+x1)/2,v,20.45),.7,n=12,slot='metal',color=METAL)
    for u0,u1,v0,v1,z in K['units']:
        m.box(u0,u1,v0,v1,TOP,z,'metal_panel','#9a9f9f','d')
        if not lod:m.box(u0-.1,u1+.1,v0-.1,v1+.1,TOP,TOP+.15,'metal',DARK,'d');m.tube(((u0+u1)/2,(v0+v1)/2,z),((u0+u1)/2,(v0+v1)/2,z+.2),min(u1-u0,v1-v0)*.33,n=10,slot='metal',color=METAL)
    # ---- step beside the entrance corner
    (a,c)=K['step'];d=abs(c[1]-a[1]);t=1 if c[1]<a[1] else -1
    zs=lambda x:EV+x*(TOP-EV)/D;i=K['door'];right=R[(i+1)%n][0]>R[i][0]                             # the open side faces away from the long wing
    def cheek(p,flip):
        p=[(a[0],a[1]-t*y,z) for y,z in p];nx=(p[1][1]-p[0][1])*(p[2][2]-p[1][2])-(p[1][2]-p[0][2])*(p[2][1]-p[1][1]);m.poly(p if (nx>0)==(right!=flip) else p[::-1],'brick',BRICK)
    if zs(d)>15:cheek([(0,EV),(d,EV),(d,15.0),(d+2.32,TOP),(D,TOP)],False)
    else:cheek([(0,EV),(d,EV),(d,zs(d))],False);cheek([(d,zs(d)),(d+2.32,zs(d+2.32)),(d+2.32,TOP),(d,15.0)],True)
    i=K['door'];(a0,a1),(b0,b1)=R[i],R[(i+1)%n];ux=1 if b0>a0 else -1;ny=-ux;L=abs(b0-a0)          # shoulder roof over the entrance
    X=lambda x,d,z:(a0+ux*x,a1-ny*d,z);e0,e1=0,L+.25
    up(m,[X(e0,-.3,14.5),X(e1,-.3,14.5),X(e1,2.32,18.95),X(e0,2.32,18.95)],'roof_asphalt',ROOF2)
    if not lod:m.poly([X(e0,-.3,14.26),X(e1,-.3,14.26),X(e1,-.3,14.5),X(e0,-.3,14.5)],'wood',FASCIA);m.poly([X(e0,0,14.26),X(e1,0,14.26),X(e1,-.3,14.26),X(e0,-.3,14.26)],'wood',FASCIA)
    # ---- wing ends: the end slope, and the block that stands in front of it
    for p,r,(nx,ny) in K['ends']:
        L=math.dist(p,r);ux,uy=(r[0]-p[0])/L,(r[1]-p[1])/L;X=lambda s,d,z:(p[0]+ux*s-nx*d,p[1]+uy*s-ny*d,z)
        # s along the end wall, d inwards. The shoulders reach to the long walls.
        Rn=[q for q in R if abs((q[0]-p[0])*nx+(q[1]-p[1])*ny)<.01];S=[(q[0]-p[0])*ux+(q[1]-p[1])*uy for q in Rn];s0,s1=min(S)-.25,max(S)+.25
        up(m,[X(s0,-.3,14.5),X(s1,-.3,14.5),X(s1,2.32,18.95),X(s0,2.32,18.95)],'roof_asphalt',ROOF2)
        if not lod:
            for a_,b_ in ((s0,0),(L,s1)):
                m.poly([X(a_,-.3,14.26),X(b_,-.3,14.26),X(b_,-.3,14.5),X(a_,-.3,14.5)],'wood',FASCIA);m.poly([X(a_,0,14.26),X(b_,0,14.26),X(b_,-.3,14.26),X(a_,-.3,14.26)],'wood',FASCIA)
        dp=max(abs((q[0]-p[0])*nx+(q[1]-p[1])*ny) for q in R if -.1<(q[0]-p[0])*ux+(q[1]-p[1])*uy<L+.1 and (q[0]-p[0])*nx+(q[1]-p[1])*ny>.5 and math.dist(q,p)<12);h=L/2;y=1.52;e=2.32
        up(m,[X(-.12,-dp,14.76),X(h-y,-dp,18.96),X(h-y,e,18.96),X(-.12,e,14.76)],'roof_asphalt',ROOF)
        up(m,[X(L+.12,-dp,14.76),X(h+y,-dp,18.96),X(h+y,e,18.96),X(L+.12,e,14.76)],'roof_asphalt',ROOF)
        up(m,[X(h-y,-dp,18.96),X(h,-dp+1.9,18.96),X(h+y,-dp,18.96),X(h+y,e,18.96),X(h-y,e,18.96)],'roof_membrane','#8a8b88')
        up(m,[X(h-y,-dp,18.96),X(h,-dp,17.02),X(h,-dp+1.9,18.96)],'roof_asphalt',ROOF2);up(m,[X(h+y,-dp,18.96),X(h,-dp+1.9,18.96),X(h,-dp,17.02)],'roof_asphalt',ROOF2)
    # ---- entrance canopy
    u0,u1,v0,v1,z=K['porch'];m.box(u0,u1,v0,v1,z-.35,z,'metal_panel',FR,'');s=1 if v1>22 else -1;vo=v1-.35 if s>0 else v0+.35;vi=v0 if s>0 else v1
    if not lod:
        m.box(u0-.08,u1+.08,v0-(.08 if s<0 else 0),v1+(.08 if s>0 else 0),z,z+.1,'metal',CAP,'d')
        for u in (u0+.4,(u0+u1)/2,u1-.4):m.box(u-.22,u+.22,vo-.22,vo+.22,-1.0,z-.35,'brick',BAY,'du')
        m.box(u0+.02,u1-.02,v0+.02,v1-.02,-1.0,-.0-lift+.04,'concrete',LIME,'d')
        for u in (u0+1.4,u1-1.4):m.box(u-.9,u+.9,vi+s*.5-.22,vi+s*.5+.22,.35-lift,.45-lift,'wood','#7a5a3c','')
draw.angle=0
def build(b,lod,m,pieces):
    f=lambda m_,b_,l,p:draw(m_,b_,l,p);f.angle=B[b['id']]['a'];turned(f)(b,lod,m,pieces)
