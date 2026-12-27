"""Stepped pair, three roof levels plus cross gables. Local north is +y."""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import turned, face, q, bx, W, wall, lamp, louvre, steps

NAME = 'cloud_toa_9405'
IDS = ['toa-9405']
BLUE, WHITE, ROOF = '#495f64', '#e1e3dd', '#908d78'


def draw(m, b, lod, pieces):
    def wing(a, c, south, north, peak, cross=False, ends=(True,True), notch=None):
        # Clockwise quarter-turn maps the south face to the west.
        mid = (a+c)/2 if cross else (south+north)/2
        half = (c-a)/2 if cross else (north-south)/2
        low = peak-.735*half
        h = low-.11
        u,v = (south,north) if cross else (a,c)

        def point(x,y,z):
            return (2*mid-y,x,z) if cross else (x,y,z)

        for sign in (-1,1):
            e = mid+sign*(half+.15)
            panels = [(u-.16,v+.16,e,h)]
            if notch:
                left,right = notch
                # Hide the apron under the cross gable, leaving both cheeks.
                stop = mid+sign*(half-1.0)
                panels = [(u-.16,left,e,h),(left,right,stop,low+.735),
                          (right,v+.16,e,h)]
            for x0,x1,y,z in panels:
                path = [point(x0,mid,peak),point(x0,y,z),
                        point(x1,y,z),point(x1,mid,peak)][::-sign]
                m.poly(path,'roof_asphalt',ROOF)
                m.poly([(*p[:2],p[2]-.12) for p in reversed(path)],'wood',WHITE)
                for i,p in enumerate(path):
                    r = path[i-1]
                    if p[2] == r[2] == peak:
                        continue
                    if len(panels)>1 and p[2] != r[2] and p[0] in notch:
                        continue
                    m.poly([r,(*r[:2],r[2]-.12),(*p[:2],p[2]-.12),p],'wood',WHITE)
        for x,sign,show in [(u,-1,ends[0]),(v,1,ends[1])]:
            if show:
                m.poly([point(x,mid-half,low-.08),point(x,mid+half,low-.08),
                        point(x,mid,peak-.08)][::sign],'clapboard',BLUE)
        return low-.08

    def sash(x,z,w=1.08,height=1.43):
        return W(x,w,z,z+height,depth=.105,frame=WHITE,bars=(1,2),
                 head=None,sill=False,glass='#455660')

    def triple():
        return [sash(x,z,w,1.87 if x==1.84 and z>2 else 1.35)
                for z in (.77,3.42) for x,w in ((.74,.79),(1.84,1.13),(2.94,.79))]

    def side(a,b,height,ops=(),door=None,vent=None,pipe=False,corner=True):
        def elevation(f,L):
            openings = list(ops)
            if door:
                openings.append(W(door,1.16,.28,2.48,door=True,depth=.33,
                                  leaf='#702e29',glass='#492424'))
            wall(f,L,-1,height,BLUE,openings,lod,'clapboard')
            if lod:
                return
            for o in openings:
                x,y,z,t = o['x0'],o['x1'],o['z0'],o['z1']
                for k in (x-.031,y+.031):
                    bx(f,k-.03,k+.03,0,.054,z,t,WHITE,'wood')
                bx(f,x-.062,y+.062,0,.062,t,t+.065,WHITE,'wood')
                if not o.get('door'):
                    bx(f,x-.062,y+.062,0,.094,z-.068,z,WHITE,'wood')
            if door:
                steps(f,door-.78,door+.78,.28,tread=.42)
                lamp(f,door-.83,1.52)
            if vent:
                louvre(f,L/2,.49,vent-.55,vent)
                for j in range(7):
                    z = vent-.55+j*.086
                    bx(f,L/2-.25,L/2+.25,.095,.12,z,z+.032,WHITE,'wood')
            if pipe:
                bx(f,.04,.13,0,.11,-.48,height,WHITE,'metal')
            if corner:
                bx(f,L-.087,L,0,.05,-.65,height,WHITE,'wood')
        face(m,a,b,elevation)

    # West low roof with a return over the smaller porch.
    w = wing(-6.94,-3.45,-5.3,4.72,6.77)
    mid = wing(-3.45,1.22,-5.32,4.74,8.14,notch=(-3.18,.62))
    east = wing(1.22,6.87,-5.39,4.79,9.32)
    porch = wing(-7,-3.69,2.9,6.38,4.18,True,(False,True))
    side((-3.69,6.38),(-7,6.38),porch,door=1.63,vent=3.51)
    side((-7,6.38),(-7,2.9),porch,[sash(1.1,.94,.78,1.12)])
    side((-3.69,2.9),(-3.69,6.38),porch)
    side((-3.45,4.72),(-6.94,4.72),w)
    side((-6.94,4.72),(-6.94,-5.3),w,[sash(2.64,.88),sash(8.83,.84)],pipe=True)
    side((-6.94,-5.3),(-3.45,-5.3),w,[sash(1.74,.74,2.14,1.57)])
    side((-3.45,4.74),(-3.45,-5.29),mid)
    side((1.22,4.79),(1.22,-5.36),east,corner=False)
    side((6.87,-5.39),(6.87,4.79),east,[sash(x,z,.92) for x in (1.2,2.53,8.69)
         for z in (.84,3.34)],pipe=True)

    # A narrow strip of the lower roof remains between the paired front bays.
    center = wing(-3.23,.65,1.1,5.14,6.83,True,(False,True))
    side((.65,5.14),(-3.23,5.14),center,triple(),vent=6.11)
    side((.65,1.1),(.65,5.14),center)
    side((-3.23,5.14),(-3.23,1.1),center)
    side((1.22,4.74),(-3.45,4.74),mid)
    side((6.87,4.79),(1.22,4.79),east,door=4.65)
    high = wing(3.09,6.8,2.5,6,6.76,True,(False,True))
    side((6.8,6),(3.09,6),high,triple(),vent=6.12)
    side((3.09,6),(3.09,2.5),high,[sash(.58,z,.73) for z in (.77,3.42)])
    side((6.8,2.5),(6.8,6),high,pipe=True)

    # Rear dining gable and low garden room.
    rear = wing(-3.18,.62,-5.4,-1.1,6.76,True,(True,False))
    side((-3.45,-5.32),(1.22,-5.32),mid)
    side((-3.18,-5.4),(.62,-5.4),rear,[sash(1.89,.63,2.56,1.8),
         sash(1.32,3.36,.89),sash(2.46,3.36,.89)],vent=5.98)
    side((.62,-5.4),(.62,-1.1),rear)
    side((-3.18,-1.1),(-3.18,-5.4),rear)
    side((1.22,-5.39),(6.87,-5.39),east,[sash(4.87,.91,.89),
         sash(.68,3.42,.86),sash(4.65,3.42,1.17)],pipe=True)
    m.poly([(2.43,-6.35,4.98),(5.58,-6.35,4.98),(5.58,-5,5.94),(2.43,-5,5.94)],'roof_asphalt',ROOF)
    side((2.51,-6.25),(5.5,-6.25),5.03,[sash(2.3,.76,.84),sash(1.49,3.32,2.08)],door=.96)
    for x,s in ((2.51,-1),(5.5,1)):
        side((x,-5.39),(x,-6.25),5.03) if s<0 else side((x,-6.25),(x,-5.39),5.03)
        m.poly([(x,-6.25,5.03),(x,-5.39,5.03),(x,-5.39,5.65)][::s],'clapboard',BLUE)

    for a,c,y,peak in [(-7.97,-6.38,-.8,4.04),(6.33,7.88,.39,4.39)]:
        h = wing(a,c,y-1.92,y+1.92,peak)
        side((a,y-1.92),(c,y-1.92),h)
        side((c,y+1.92),(a,y+1.92),h)
        start,end = ((a,y+1.92),(a,y-1.92)) if a<0 else ((c,y-1.92),(c,y+1.92))
        side(start,end,h,[sash(x,.78,.8) for x in (.88,1.92,2.96)],pipe=True)

    m.box(-.28,.48,1.54,2.24,6.1,9.71,'clapboard',BLUE)
    if not lod:
        for x in (-.28,.41):
            m.box(x,x+.07,2.24,2.28,6.9,9.71,'wood',WHITE)
    m.box(-.35,.55,1.47,2.31,9.71,9.84,'metal',WHITE)


draw.angle = 3.1
build = turned(draw)
