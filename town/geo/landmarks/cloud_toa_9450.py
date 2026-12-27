"""MEASURED intersecting ridges, porch hip and diagonal southwest bay.
FOUND north and west upper walls on https://gis.amherstma.gov/images/cards/2483.pdf .
INFERRED entry behind hedge. MADE UP rail profile, east and south openings.
"""
from mesh import Mesh
from math import radians,atan2,hypot
NAME='cloud_toa_9450'
IDS=['toa-9450']

def build(b,lod,m,pieces):
    h=Mesh()
    yellow='#f1ded0'
    plum='#674842'
    sash='#e3d6cf'
    slate='#b1a99f'
    stone='#857969'
    def side(a,b,H,lights):
        x,y=a
        dx,dy=b[0]-x,b[1]-y
        L=hypot(dx,dy)
        s=Mesh()
        s.box(0,L,0,.14,-.52,.57,'stone',stone,skip='udblr')
        def band(l,r,z,t,d,col):
            s.box(l,r,-d,.016,z,t,'wood',col,skip='b')
        if lod:
            s.box(0,L,0,.1,.57,H,'clapboard',yellow,skip='budlr')
        else:
            cuts=sorted({0,L,*[u+j*w/2 for u,z,w,t,n in lights for j in (-1,1)]})
            for l,r in zip(cuts,cuts[1:]):
                v=.57
                for u,z,w,t,n in sorted(lights,key=lambda q:q[1]):
                    if abs((l+r)/2-u)<w/2:
                        if z>v:s.box(l,r,0,.13,v,z,'clapboard',yellow,skip='bdu')
                        v=z+t
                s.box(l,r,0,.13,v,H,'clapboard',yellow,skip='bdu'+('l' if l==0 else '')+('r' if r==L else ''))
        for u,z,w,t,n in lights:
            l=u-w/2;r=u+w/2
            if lod:
                band(l-.074,r+.074,z-.06,z+t+.07,.041,sash)
                s.box(l,r,-.063,-.038,z,z+t,'glass' if n else 'wood','#394445' if n else plum,skip='b')
                continue
            for j in range(max(n,1)+1):
                p=l+j*w/max(n,1)
                s.box(p-.051,p+.051,-.09,.104,z,z+t,'wood',sash,skip='bdu')
            band(l-.116,r+.116,z+t,z+t+.125,.119,sash)
            if n:
                s.box(l,r,.057,.09,z,z+t,'glass','#343839',skip='bdu')
                band(l-.12,r+.12,z-.09,z,.155,plum)
                band(l,r,z+t*.49,z+t*.49+.057,.035,sash)
                for j in range(n):
                    p=l+(j+.5)*w/n
                    s.box(p-.017,p+.017,.018,.067,z+.52*t,z+t,'wood',sash,skip='b')
            else:
                s.box(l,r,.042,.11,z,z+t,'wood',plum,skip='bud')
                s.box(l+.13,r-.13,-.012,.05,z+.86,z+1.94,'glass','#384249')
                for j in (-.21,.21):
                    band(u+j-.16,u+j+.16,z+.14,z+.73,.039,'#8a6151')
                s.tube((r-.127,.045,z+.82),(r-.127,-.126,z+.82),.044,slot='metal',color='#94784e')
                for j in (-.81,.81):
                    p=u+j
                    s.box(p-.071,p+.071,-.195,.025,2.12,2.48,'metal',plum)
                    s.box(p-.054,p+.054,-.213,-.19,2.18,2.41,'lit_glass','#e6c99e')
        if not lod:
            band(.02,L-.02,H-.18,H,.167,plum)
            if H>6:band(.02,L-.02,3.83,3.93,.069,sash)
            band(.04,.139,.57,H-.186,.061,sash)
        h.add(s,(x,y,0),atan2(dy,dx))
    # Counterclockwise around the enclosed walls, inset from open porch edges.
    side((-5.09,4.89),(-5.09,-3.75),7.42,[(1.47,.63,1.12,2.19,0),(4.58,1.39,1,1.65,1),(7.02,1.36,.96,1.71,1),(1.82,4.53,1.68,1.87,2),(4.69,4.52,.89,1.88,1),(7.14,4.53,1.02,1.87,1)])
    side((-5.09,-3.75),(-6.65,-3.75),7.54,[])
    side((-6.65,-3.75),(-3.82,-6.64),7.61,[(2.01,z,1.72,1.63,2)for z in (1.37,4.56)])
    side((-3.82,-6.64),(-2.47,-5.5),7.42,[])
    side((-2.47,-5.5),(-.35,-5.5),7.02,[(1.08,z,.76,1.33,1)for z in (1.54,4.74)])
    side((-.35,-5.5),(-.35,-6.58),7.06,[])
    side((-.35,-6.58),(5.35,-6.58),8.42,[(u,z,1,1.64,1)for z in (1.4,4.72)for u in (1.43,4.18)])
    side((5.35,-6.58),(5.35,-5.38),8.35,[])
    side((5.35,-5.38),(7.61,-5.38),6.17,[(1.12,1.43,.88,1.5,1)])
    side((7.61,-5.38),(7.61,-.62),6.15,[(1.18,1.4,.9,1.71,1),(3.41,1.37,.9,1.76,1),(2.24,4.27,1.29,1.26,2)])
    side((7.61,-.62),(8.98,-.62),4.8,[])
    side((8.98,-.62),(8.98,3.61),4.8,[(2.08,.69,1.02,2.1,0)])
    side((8.98,3.61),(6.49,3.61),4.82,[(1.25,1.27,1.31,1.71,2)])
    side((6.49,3.61),(6.49,5.66),7.27,[])
    side((6.49,5.66),(-3.81,5.66),6.97,[(1.55,1.53,1.11,1.76,1),(4.37,1.44,1.17,1.88,1),(7.04,1.2,1.49,2.82,2),(8.94,1.51,.86,.72,1),(1.55,4.56,1.13,1.79,1),(4.37,4.61,1.06,1.74,1),(7.04,5.46,1.47,.72,2),(9.03,4.52,.97,1.85,1)])
    side((-3.81,5.66),(-3.81,4.89),7,[])
    side((-3.81,4.89),(-5.09,4.89),7,[])
    def cap(points,color=slate):
        h.poly(points,'roof_slate',color)
        h.poly([(x,y,z-.135)for x,y,z in reversed(points)],'wood',plum)
        for A,B in zip(points,points[1:]+points[:1]):
            x,y,z=A;u,v,w=B
            h.poly([A,(x,y,z-.135),(u,v,w-.135),B],'wood',plum)
    # Clipped west end. Hip joins the long ridge above the paired attic lights.
    A=(-5.42,-2.8,10.06);B=(-5.42,2.26,10.06);P=(-2.74,-.27,12.49)
    D=(2.35,-.27,12.49)
    cap([A,P,B])
    cap([(-5.42,-5.93,7.05),(2.35,-5.93,7.05),D,P,A])
    cap([B,P,D,(2.35,5.34,7.1),(-5.42,5.34,7.1)])
    # Project the three hip planes to the inset west wall. Seat tops
    # 35 mm inside the 135 mm roof skin, including both shoulder breaks.
    hip_z=A[2]+(P[2]-A[2])*.33/(P[0]-A[0])
    south_slope=(P[2]-7.05)/5.66
    north_slope=(P[2]-7.1)/5.61
    west=[(4.89,7.42),(-3.75,7.42),(-3.75,7.05+2.18*south_slope-.10),
          (P[1]-(P[2]-hip_z)/south_slope,hip_z-.10),
          (P[1]+(P[2]-hip_z)/north_slope,hip_z-.10),
          (4.89,7.1+.45*north_slope-.10)]
    h.poly([(-5.09,y,z) for y,z in west],'clapboard',yellow)
    for y in (-1.03,-.24,.55):
        h.box(-5.135,-5.07,y-.318,y+.318,8.06,9.36,'glass','#3a3935')
        for j in (-.342,.342):h.box(-5.21,-5.085,y+j-.039,y+j+.039,8.04,9.38,'wood',sash)
        for z in (7.97,8.69,9.38):h.box(-5.23,-5.08,y-.377,y+.377,z,z+.057,'wood',sash)
    h.box(-5.29,-5.04,-3.77,4.83,7.31,7.46,'wood',plum)
    # Transverse gable and east extension continue down to the service door.
    def plane(l,r,y,Y,z,t):
        cap([(l,y,z),(r,y,t),(r,Y,t),(l,Y,z)])
    plane(-2.1,2.42,-5.77,5.96,7.03,11.44)
    plane(-.6,2.42,-6.85,-5.77,8.49,11.44)
    plane(2.42,5.64,-6.85,5.96,11.44,8.31)
    plane(5.64,7.86,-5.65,3.84,8.31,6.16)
    plane(5.64,6.74,3.84,5.96,8.31,7.24)
    plane(7.86,9.24,-.83,3.84,6.16,4.82)
    # Carry both sides of each rake down to the rectangular wall head.
    def rake(y,left,right,base,pitch):
        peak=11.44-.10
        profile=[(left,base),(right,base),(right,peak-(right-2.42)*3.13/3.22),
                 (2.42,peak),(left,peak-(2.42-left)*pitch)]
        h.poly([(x,y,z) for x,z in profile][::-1 if y>0 else 1],'clapboard',yellow)
    rake(-6.58,-.35,5.35,8.42,2.95/3.02)
    rake(5.66,-1.92,6.49,6.97,4.41/4.52)
    h.box(-3.95,-1.81,4.81,5.86,6.95,7.28,'roof_membrane',slate)
    for y,k in [(5.66,1),(-6.58,-1)]:
        for x in (1.79,2.51,3.23):
            h.box(x-.288,x+.288,y-.044,y+.044,8.59,9.61,'glass','#3b3d3b')
            if not lod:
                for u in (x-.317,x+.317):h.box(u-.035,u+.035,y-.102,y+.102,8.56,9.63,'wood',sash)
    h.extrude([(-2.14,7.84),(.03,10.39),(2.44,7.74)],4.24,6.84,'roof_slate',slate)
    # Rake infill at the stepped wing ends, continuing the plane to each return.
    for x,X,y,z,Z,H in [(5.35,7.61,-5.38,8.43,6.24,6.17),(7.61,8.98,-.62,6.24,4.91,4.8),(6.49,8.98,3.61,7.36,4.94,4.82)]:
        h.poly([(x,y,H),(X,y,H),(X,y,Z),(x,y,z)][::-1 if y>0 else 1],'clapboard',yellow)
    h.box(4.27,4.95,-1.18,-.15,9.41,12.06,'brick','#825446')
    h.box(4.21,5.01,-1.24,-.09,12.06,12.22,'stone',stone)
    h.box(6.45,6.52,3.61,5.69,7.23,7.39,'wood',plum)
    h.box(5.29,5.36,-6.57,-5.37,8.31,8.50,'wood',plum)
    h.box(7.55,7.62,-5.36,-.6,6.11,6.30,'wood',plum)
    h.box(8.92,8.99,-.61,3.59,4.77,4.96,'wood',plum)
    h.box(-.35,-.29,-6.55,-5.48,7.05,8.38,'clapboard',yellow,skip='l')
    h.poly([(2.35,-1.58,11.23),(2.35,1.02,11.23),D],'clapboard',yellow)
    h.box(-.94,.14,-5.16,-4.26,8.39,12.12,'brick','#905441')
    h.box(-1,.2,-5.23,-4.19,12.12,12.28,'stone',stone)
    def hip(points,tip):
        # Continuous soffit bears on the gallery beams or bay wall plates.
        seat=points[0][2]-.15
        h.poly([(x,y,seat) for x,y,_ in reversed(points)],'wood',sash)
        for p,q in zip(points,points[1:]+points[:1]):
            cap([p,q,tip])
            h.poly([(p[0],p[1],seat+.015),(p[0],p[1],seat),(q[0],q[1],seat),(q[0],q[1],seat+.015)],'wood',plum)
    # Stepped lintels follow the two short returns of the diagonal bay.
    for a,b,z in [((-5.09,-3.75),(-6.65,-3.75),7.54),
                  ((-6.65,-3.75),(-3.82,-6.64),7.61),
                  ((-3.82,-6.64),(-2.47,-5.5),7.42)]:
        beam=Mesh()
        beam.box(0,hypot(b[0]-a[0],b[1]-a[1]),-.08,.08,z-.045,7.67,'wood',plum)
        h.add(beam,(*a,0),atan2(b[1]-a[1],b[0]-a[0]))
    hip([(-6.99,-3.81,7.78),(-3.87,-6.95,7.78),(-1.83,-5.23,7.78),(-5.22,-2.26,7.78)],(-3.96,-4.09,9.77))
    # West gallery and higher pyramidal corner over north landing.
    plane(-8.21,-4.99,-3.98,1.94,3.58,5.04)
    hip([(-9.2,1.04,3.61),(-4.17,1.04,3.61),(-4.17,5.93,3.61),(-9.2,5.93,3.61)],(-6.62,3.53,5.57))
    h.box(-8.9,-5.06,1.25,5.66,-.51,.63,'stone',stone)
    h.box(-7.95,-5.06,-3.75,1.25,-.51,.63,'stone',stone)
    for x,y in [(-8.72,5.48),(-8.72,1.48),(-5.28,5.48),(-7.76,-3.5),(-7.76,-1.22)]:
        h.box(x-.083,x+.083,y-.083,y+.083,.63,3.64,'wood',plum)
        for z in (.65,3.39):h.box(x-.13,x+.13,y-.13,y+.13,z,z+.18,'wood',sash)
        if not lod:
            for d in (-1,1):
                h.tube((x,y,2.98),(x,y+d*.48,3.57),.054,n=6,slot='wood',color=plum)
    for x in (-8.72,-5.27):
        h.box(x-.114,x+.114,1.37,5.58,3.41,3.63,'wood',plum)
    h.box(-8.89,-5.13,5.37,5.65,3.36,3.62,'wood',plum)
    h.box(-7.91,-7.61,-3.61,1.38,3.48,3.76,'wood',plum)
    for x in (-8.72,-5.28):
        for j in (-1,1):
            h.tube((x,5.48,2.91),(x+j*.51,5.48,3.52),.052,n=6,slot='wood',color=plum)
    h.box(-8.78,-8.64,1.47,5.47,1.48,1.57,'wood',sash)
    h.box(-7.83,-7.68,-3.51,1.39,1.48,1.57,'wood',sash)
    if not lod:
        for x,y,n in [(-8.72,1.61,22),(-7.76,-3.34,27)]:
            for j in range(n):
                v=y+j*.17
                h.box(x-.023,x+.023,v,v+.043,.64,1.48,'wood',sash)
        for x in (-7.69,-5.75):
            h.box(x-.074,x+.074,5.45,5.61,.61,1.62,'wood',plum)
            h.tube((x,5.52,1.53),(x,6.88,.87),.048,slot='wood',color=plum)
            h.box(x-.055,x+.055,6.8,6.91,-.37,.89,'wood',plum)
        for y in (2.27,4.57):
            h.box(-5.37,-5.08,y-.06,y+.06,.61,3.36,'wood',sash)
        for j in (-1,1):
            y=3.42+j*.69
            h.box(-5.225,-5.08,y-.071,y+.071,.68,2.96,'wood',plum)
        h.box(-5.24,-5.07,2.56,4.28,2.96,3.1,'wood',plum)
        for z in (1.56,2.03,2.54):
            h.box(-5.163,-5.08,2.98,3.86,z,z+.05,'wood',sash)
        h.box(-5.16,-5.08,3.395,3.445,1.61,2.54,'wood',sash)
        for x,y in ((6.4,5.78),(9.06,3.5),(-3.7,5.78)):
            h.tube((x,y,-.41),(x,y,4.88 if x>8 else 7.11),.061,slot='metal',color=plum)
    for j in range(4):h.box(-7.58,-5.86,6.68-j*.34,7.02-j*.34,-.5,-.005+j*.159,'stone','#978878')
    for y in (.91,2.01):
        for x,z in ((9.12,1.58),(9.86,1.58),(10.76,1.08)):
            h.box(x-.041,x+.041,y-.04,y+.04,-.12,z,'metal',plum)
        h.tube((9.12,y,1.58),(9.86,y,1.58),.039,n=6,slot='metal',color=plum)
        h.tube((9.86,y,1.58),(10.76,y,1.08),.039,n=6,slot='metal',color=plum)
    h.box(8.93,9.98,.82,2.1,-.25,.69,'concrete',stone)
    for j in range(3):h.box(10.62-j*.32,10.94-j*.32,.82,2.1,-.24,.19+j*.167,'concrete','#9e9487')
    m.add(h,yaw=radians(9.22))
