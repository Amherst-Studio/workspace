"""Georgian Colonial residence in Amherst, exterior only.

MEASURED: central steep ridge, shallow east/west links, north cross gable
and low east wing; lidar in record metres. FOUND: gray shingles and the
south approach in MassGIS and Esri imagery. INFERRED: porch entry and
window rhythm. MADE UP: opening details, side siding and service hardware.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, wall

ID = 'toa-15449'
IDS = [ID]
NAME = 'cloud_survey_17_toa_15449'
SEAT = {ID: 0.0}

ROOF = '#686b68'
SIDING = '#aaa89e'
TRIM = '#dedacf'
BASE = '#8b867b'
FOOT = -.84


def window(x,z,w=1.05,h=1.29):
    return W(x,w,z,z+h,depth=.16,bars=(1,1),frame=TRIM,head=False)


def door(x,z,w=1.03):
    return W(x,w,z,z+2.1,depth=.18,door=True,frame=TRIM,leaf='#535950',head=False)


def gable(m, bounds, axis, profile, openings, lod, foot=FOOT):
    """Build one measured roof section and its four exterior wall faces."""
    x0,y0,x1,y1 = bounds
    X = axis == 'x'

    def point(s,t,h):
        return (s,t,h) if X else (t,s,h)

    for (a,h),(b,k) in zip(profile,profile[1:]):
        t0,t1 = (y0,y1) if X else (x0,x1)
        vertices = [point(a,t0,h),point(b,t0,k),point(b,t1,k),point(a,t1,h)]
        m.poly(vertices if X else vertices[::-1],'roof_asphalt',ROOF)

    corners = [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    for i,p in enumerate(corners):
        q = corners[(i+1)%4]
        j = 0 if X else 1
        length = abs(q[0]-p[0])+abs(q[1]-p[1])
        if abs(p[j]-q[j])<.001:
            h=profile[0][1] if p[j]==profile[0][0] else profile[-1][1]
            ends=[(0,h),(length,h)]
        else:
            ends=sorted((abs(s-p[j]),h) for s,h in profile)
        cap=min(h for _,h in ends)-.13

        def side(f,L):
            ops=[op for op in openings[i] if op['z1'] < cap-.10]
            wall(f,L,foot,cap,SIDING,ops,lod,'clapboard')
            for (a,h),(b,k) in zip(ends,ends[1:]):
                if k>cap+.131:
                    f.poly([(a,0,cap),(b,0,cap),(b,0,k-.13)],'clapboard',SIDING)
                if h>cap+.131:
                    f.poly([(a,0,cap),(b,0,k-.13),(a,0,h-.13)],'clapboard',SIDING)
                f.poly([(a,0,h-.13),(b,0,k-.13),(b,0,k),(a,0,h)],'paint',TRIM)
        face(m,p,q,side)


def build(b,lod,m,pieces):
    # Main house and the lower links at either side.
    gable(m,(-12.51,-6.29,2.24,4.34),'y',
          ((-6.29,6.42),(-1.04,11.35),(4.34,6.43)),(
        (window(2.08,.91),window(4.73,.91),door(7.10,.28,1.26),
         window(9.48,.91),window(12.13,.91),
         window(2.08,3.60),window(4.73,3.60),window(7.10,3.60),
         window(9.48,3.60),window(12.13,3.60)),
        (window(1.72,1.0),window(6.22,3.57)),
        (window(2.66,1.0),window(5.01,1.0),door(10.80,.16),
         window(2.66,3.58),window(11.18,3.58)),
        (window(1.48,1.05),window(1.48,3.58),window(8.96,3.58)),
    ),lod)
    gable(m,(-17.27,-3.7,-12.01,4.30),'y',((-3.7,4.02),(-.29,7.03),(4.30,3.68)),(
        (window(2.44,1.04,1.49),),(),(window(2.65,1.10),),
        (window(4.95,1.05),door(2.16,.13)),
    ),lod)
    gable(m,(2.20,-3.66,8.36,4.16),'y',((-3.66,3.11),(.22,7.13),(4.16,3.66)),(
        (window(2.98,.85,1.68),),(),(window(3.40,1.03,1.46),),(),
    ),lod)
    gable(m,(7.71,-4.67,15.12,6.70),'x',((7.71,4.15),(11.44,7.08),(14.22,5.38),(15.12,4.47)),(
        (window(2.14,.93,1.29),window(5.43,.93,1.29)),
        (window(2.21,.95),window(5.50,.95,1.42),window(8.81,.95)),
        (window(1.85,1.0),window(5.82,1.0)),(),
    ),lod)
    # The central north cross gable continues beyond the main roof slope.
    gable(m,(-7.37,1.2,-2.50,4.77),'x',((-7.37,7.91),(-4.79,9.86),(-2.50,8.12)),(
        (),(),(window(2.36,6.29,1.0,1.15),),(),
    ),lod)
    gable(m,(9.58,6.65,13.08,8.69),'y',((6.65,4.15),(8.69,3.42)),(
        (), (window(.98,1.12,.87),),(door(1.73,.14,1.2),),(),
    ),lod)
    # South entry hood and step. The roof remains below the upper windows.
    gable(m,(-6.87,-7.43,-3.00,-6.18),'x',((-6.87,3.07),(-5.0,3.90),(-3.00,3.07)),(
        (door(1.93,.28,1.28),),(),(),(),
    ),lod)
    m.box(-5.82,-4.04,-7.92,-7.40,FOOT,.28,'concrete',BASE,'du')
    m.box(-5.42,-4.73,-1.49,-.76,10.76,11.92,'brick','#816358','d')
    m.box(-5.47,-4.67,-1.54,-.71,11.92,12.02,'concrete',BASE,'d')
    for center,peak in ((-10.20,8.65),(-5.01,8.53),(-.24,8.53)):
        gable(m,(center-.64,-5.82,center+.64,-3.82),'x',
              ((center-.64,peak-.46),(center,peak),(center+.64,peak-.46)),
              ((window(.64,peak-1.31,.48,.55),),(),(),()),lod,foot=6.9)
    if not lod:
        for x in (-6.25,-3.58):
            m.box(x-.07,x+.07,-7.50,-7.39,1.83,2.07,'metal','#555851','b')
        for x in (-10.4,-1.0):
            m.tube((x,4.41,.25),(x,4.41,5.97),.042,.042,6,'metal',TRIM)
        m.box(14.91,15.21,2.1,2.55,.98,1.52,'metal','#787a74','l')
