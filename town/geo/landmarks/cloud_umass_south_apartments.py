"""North Apartments, UMass Amherst: the fourth of the four L-shaped halls, toa-3606.

The record has no name; the place and the shape fit the North Residential Area. The design is that of the other three halls, so the
 building code is theirs (cloud_umass_outer_north.shape); this file holds what is measured at this hall.
READ (text only): opened 2006, by Architectural Resources Cambridge; four red brick buildings of five storeys round two quadrangles.
MEASURED (2015 public laser scan): flat top at 19.1 m, ground 2.3 m higher at the east end, the place of every gable on all four long walls, the twin gabled end blocks, the
 canopy at the outer corner (3.3 m), the roof units. MEASURED (record): the outline (its half-metre jogs at three large bays are left out,
 the bays stand out in the model by themselves).
INFERRED: storeys of 2.95 m; windows line up with the gables.
INVENTED: the brick entrance porch at the high east end, window sizes, the paler brick of the large bays, trim, doors, lamps, downpipes, colours. No photograph was seen.
SEAT: the model keeps the heights of the scan; the ground file (raised 0) reads .70 m lower, so the seat is -.70.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import cloud_umass_outer_north as N

NAME='cloud_umass_south_apartments';IDS=['toa-3606'];SEAT={'toa-3606':-.70}
G={0:[-1.01,-1.02],1:[-1.02,-1.19],2:[-1.19,-1.16],3:[-1.16,-1.21],4:[-1.21,-1.11],5:[-1.11,-1.31],6:[-1.31,-1.27],7:[-1.27,-1.1],8:[-1.1,-1.08],9:[-1.08,-1.03],10:[-1.03,-1.03],11:[-1.03,-0.84,-0.82,-0.83,-0.89,-0.7,-0.8,-0.69,-0.58,-0.6],
   12:[-0.6,-0.68,-0.76,-0.78,-0.8,-0.97,-0.71],13:[-0.71,-0.46],14:[-0.46,-0.41],15:[-0.41,-0.24],16:[-0.24,0.29],17:[0.29,0.79],18:[0.79,1.92],19:[1.92,0.76],20:[0.76,0.25],21:[0.25,-0.58,-0.58,-0.71,-0.9,-0.72,-0.74,-0.71,-0.68,-0.75],
   22:[-0.75,-0.72],23:[-0.72,-0.79],24:[-0.79,-0.62,-0.52,-0.62,-0.56,-0.61,-0.71,-0.8,-0.83,-0.82,-0.76,-1.01]}
N.B['toa-3606']=dict(a=23.4,lift=.14,foot=-1.2,
     ring=[(-17.65,-39.2),(-14.6,-39.2),(-14.6,-42.5),(-6.4,-42.5),(-6.4,-39.2),(-2.7,-39.2),(-2.7,7.7),(33.9,7.7),(33.9,11.3),(37.2,11.3),(37.2,19.4),(33.9,19.4),(33.9,23.0),(-12.0,23.0),(-12.0,21.5),(-17.65,21.5)],
     walls={5:('v',(-37.0,-1),[(-37.0,1),(-32.2,0),(-26.6,0),(-22.0,1),(-17.4,0),(-11.7,0),(-7.1,1),(-2.5,0),(3.5,0)]),
            6:('u',(-1,31.5),[(-.5,0),(5.9,0),(12.0,0),(16.6,1),(21.1,0),(26.9,0),(31.5,1)]),
            12:('u',(31.5,0),[(31.4,1),(26.9,0),(21.1,0),(16.7,1),(12.0,0),(6.4,0),(.6,0),(-5.0,0),(-9.6,1)]),
            15:('v',(0,-37.0),[(19.1,1),(14.5,0),(9.0,0),(3.1,0),(-2.6,0),(-7.0,1),(-11.7,0),(-17.4,0),(-22.0,1),(-26.6,0),(-32.0,0),(-37.0,1)])},
     flat=[(-13.67,-37.0),(-6.68,-37.0),(-6.68,11.68),(31.5,11.68),(31.5,19.02),(-12.0,19.02),(-12.0,18.88),(-13.67,18.88)],
     step=((-12.0,23.0),(-12.0,21.5)),
     ends=[((-14.6,-39.2),(-6.4,-39.2),(0,-1)),((33.9,11.3),(33.9,19.4),(1,0))],
     porch=(-17.9,-12.0,21.5,24.8,3.18),door=14,well=None,
     units=[(-12.8,-10.7,-11.7,-9.2,20.25),(-12.6,-11.0,-4.8,-3.0,20.05),(-11.4,-10.4,8.4,10.2,19.45),(-9.2,-7.6,8.6,10.1,20.4),(-1,.7,15.8,17.5,20.05),(3.8,6.0,15.5,17.5,20.25)],
     G={**{k:[x+.7 for x in r] for k,r in G.items()},18:[1.49,1.8,-.35,2.4,2.62]})          # edge 18: the shared code's end door is kept low, inside the porch below

def porch(m,b,lod,pieces):
    """Brick entrance porch at the east end, where the ground is 2.3 m higher than at the other hall ends."""
    from cloud_umass_center_common import O,slab,q,bx,face
    B,L_=N.BAY,N.LIME;x0,x1,y0,y1,z0,z1=37.2,38.75,13.85,16.85,-.6,5.5;zd=2.42
    P=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    for a,c,w in ((P[0],P[1],.7),(P[1],P[2],1.8),(P[2],P[3],.7)):
        def side_(f,L):
            o=[O(L/2,w,zd,zd+2.3,'door',frame='#8e9696',leaf='#4b5658')] if w>1 else [O(L/2,w,3.3,4.7,'win',nv=0,frame=N.FR)]
            f.ends=(0,L);slab(f,L,z0,[(0,z1),(L,z1)],[(99,B,'brick')],o,lod)
            if lod:return
            bx(f,0,L+.08,0,.08,z1-.3,z1+.05,L_,'stone','')
            if w>1:
                for x in (.28,L-.28):bx(f,x-.08,x+.08,0,.12,zd+1.65,zd+2.0,'#e8dcae','lit_glass')
                bx(f,L/2-1.3,L/2+1.3,0,1.6,.8,zd-.02,L_,'concrete','d')
        face(m,a,c,side_)
    m.poly([(*p,z1) for p in P],'metal',N.CAP)
porch.angle=23.4
def build(b,lod,m,pieces):
    N.build(b,lod,m,pieces);N.turned(porch)(b,lod,m,pieces)
