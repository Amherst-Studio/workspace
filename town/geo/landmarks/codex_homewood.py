"""Homewood Suites, Hadley
MEASURED ring and USGS B24, solar arrays visible in Esri aerial.
FOUND south hotel and patio https://www.hilton.com/en/hotels/bdlhahw-homewood-suites-hadley-amherst/gallery/
INFERRED covered arrival in courtyard, stepped parapets.
MADE UP unseen elevations, door and utility details, panel subdivisions.
"""
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from old_campus_common import *
from letters import sign

NAME='codex_homewood'
IDS=['ma-113112_901435']
WHITE='#bdbbb7'
TAN='#bec0b7'
OCHRE='#c18122'
BLUE='#57778a'
BRICK='#986855'
GLAZE='#547284'


def draw(m,b,lod,pieces):
    R=uv(b['ring'],9)
    roof=10.21
    plan=R[:14]+[(-2.4,-16.4)]+R[19:]
    m.poly([(x,y,roof) for x,y in plan],'roof_membrane',WHITE)
    for i,p in enumerate(R):
        if 14<=i<=16:continue
        end=R[(i+1)%len(R)]
        if i==13:end=(14.8,-16.4)
        if i==17:p=(14.8,-16.4)
        if i==18:p=(-2.4,-16.4)
        if i==17:end=(-2.4,-16.4)

        def side(f,L):
            tower=i in (8,9,10)
            h=12.57 if tower or i==17 else 11.55+i*.001
            n=round(L/4.6) if L>3.9 else 0
            centers=bays(L,n) if n else []
            if i==9:centers=[1.7,5,11.5,14.8]
            if i==11:centers=[2.4,5.9]
            upper=[]
            lower=[]
            for j,x in enumerate(centers):
                for z in (4.34,7.74):
                    if i==11 and j and z>7:continue
                    upper.append(W(x,1.65,z,z+2.18,bars=(1,0),depth=.155,frame=WHITE,
                                   glass=GLAZE,head=None,sill=False))
                if i in (9,11,17) or (i==7 and j>=2):continue
                door=(i==7 and j==0) or (i==4 and j==5) or (i==20 and j==1)
                lower.append(W(x,1.2 if door else 1.65,.06 if door else .72,2.21 if door else 3.05,
                               bars=(0,0) if door else (1,1),glass=WHITE if door else GLAZE,
                               head=None,sill=False,frame=WHITE))
            if i==9:
                lower=[W(x,1.66,.14,3.29,bars=(1,1),head=None,sill=False,glass=GLAZE)
                       for x in (1.7,5,8.25,11.5,14.8)]
            if i==11:lower=[W(2.4,1.19,.05,2.17,bars=(0,0),glass=WHITE,head=None,sill=False)]
            if i==7:lower.append(W(15,2.24,.06,2.23,bars=(1,0),head=None,sill=False))
            if i==17:
                lower=[W(8.3,4.1,.05,3.23,bars=(3,0),frame=WHITE,glass='#293943',head=None,sill=False)]
                lower.extend(W(x,2.85,.46,3.21,bars=(2,0),head=None,sill=False) for x in (3.4,13.3))
            wall(f,L,-1.2,3.52,BRICK,lower,lod)
            if i==9:
                for a,c,col in [(0,3.4,OCHRE),(3.4,13.1,BLUE),(13.1,L,OCHRE)]:
                    sub=Mesh()
                    wall(sub,c-a,3.52,h,col,[dict(o,x0=o['x0']-a,x1=o['x1']-a) for o in upper if a<o['x0']<c],lod,'stucco')
                    f.add(sub,(a,0,0))
                bx(f,3.4,13.1,0,.1,10.13,h+.64,'#00295e','stucco')
                bx(f,3.2,13.3,-.5,.98,h+.64,h+.92,WHITE,'paint','')
                for z,text,size in [(11.93,'HOMEWOOD',.65),(11.19,'SUITES',.56),(10.56,'by Hilton',.32)]:
                    sign(f,text,8.25,-.13,z,size,lod=lod)
            else:
                wall(f,L,3.52,h,OCHRE if tower else shade(TAN,.98 if i%2 else 1),upper,lod,'stucco')
            bx(f,0,L,0,.18,3.49,3.74,WHITE,'paint','lr')
            for a,c in ([(0,3.4),(13.1,L)] if i==9 else [(0,L)]):
                bx(f,a,c,-.26,.68,h-.12,h+.16,WHITE,'paint','lr')
                bx(f,a,c,0,.2,h-.57,h-.14,WHITE,'stucco','lr')
            f.poly([(L,.24,roof),(0,.24,roof),(0,.24,h),(L,.24,h)],'metal_panel',WHITE)
            for o in upper:
                a,c,z=o['x0'],o['x1'],o['z0']
                q(f,a,c,z,z+.51,-.075,'#cbd4dc','metal_panel')
                if not lod:q(f,a,c,z+1.81,z+1.86,-.084,WHITE,'metal')
            if i==7:
                bx(f,9,L,0,1,3.14,3.45,WHITE,'paint','')
                for x in (10,15,20.8):
                    bx(f,x-.11,x+.11,2.32,2.54,-.6,2.87,'#ad773f','wood','')
                bx(f,9,22,2.29,2.58,2.76,3,'#ac7136','wood','')
                if not lod:
                    for j in range(27):
                        x=9+j*.48
                        bx(f,x,x+.09,0,2.9,3,3.13,'#bd884a','wood')
            if not lod:
                for o in lower:
                    a,c,z,t=[o[k] for k in ('x0','x1','z0','z1')]
                    x=(a+c)/2
                    for j in range(o['bars'][0]+2):
                        u=a+j*(c-a)/(o['bars'][0]+1)
                        bx(f,u-.04,u+.04,-.205,-.063,z+.01,t-.01,WHITE,'metal')
                    bx(f,a-.08,c+.08,-.2,.1,t,t+.13,WHITE,'metal','bd')
                    bx(f,a-.05,c+.05,-.21,.14,z-.09,z,WHITE,'concrete','bu')
                    if z>.1:
                        if i==9:
                            q(f,a,c,z,z+.56,-.047,WHITE,'metal_panel')
                            bx(f,a,c,-.18,-.05,t-.58,t-.52,WHITE,'metal')
                        continue
                    main=i==17
                    if main:
                        bx(f,a,c,-.17,-.04,2.15,2.25,WHITE,'metal')
                        bx(f,a-.65,c+.65,0,3.4,-.3,.04,'#bcb7ae','concrete')
                    for s in ((-1,1) if c-a>2 else (1,)):
                        h=x+s*(.14 if c-a>2 else .37)
                        bx(f,h-.025,h+.025,-.08,.015,.89,1.34,WHITE,'metal','')
                        for k in (.9,1.29):
                            bx(f,h-.02,h+.02,-.2,-.06,k,k+.03,WHITE,'metal','')
                        u=x+s*.48
                        bx(f,u-.21,u+.21,-.18,-.03,2,2.11,METAL,'metal')
                    for u in ([a-.48,c+.48] if main else [a-.28]):
                        lamp(f,u,2.4)
                    bx(f,c+.14,c+.32,0,.07,1.05,1.32,IRON,'metal')
                    q(f,c+.17,c+.29,1.23,1.27,.085,'#98c7c3','lit_glass')
                if i==11:
                    for x in (1,7.1):louvre(f,x,.43,2.81,3.25)
                if i==7:
                    for x in (7,8.5):
                        bx(f,x-.69,x+.69,.13,1.06,.03,1.02,METAL,'metal','')
                        bx(f,x-.61,x+.61,.22,.94,1.02,1.41,IRON,'metal','')
                        for j in range(5):
                            u=x-.44+.22*j
                            bx(f,u-.045,u+.045,1.04,1.14,.83,.93,IRON,'metal')
                        bx(f,x-.43,x+.43,.93,1.12,1.21,1.25,WHITE,'metal')
                    for x in (6.1,9.4):
                        bx(f,x-.15,x+.15,0,1.2,-.6,1.08,BRICK,'brick')
                if i==9:
                    for u in (5,11.5):lamp(f,u,3.98)
            f.f=[(a,'metal' if sl=='wood' and co in (WHITE,FRAME) else sl,co,s) for a,sl,co,s in f.f]
        face(m,p,end,side)

    m.box(5.5,14.8,-16.45,-1.7,5.8,6.25,'stucco',TAN)
    m.box(5.24,15.06,-16.55,-1.43,6.25,6.46,'roof_membrane',WHITE)
    for x in (6.3,14):
        m.box(x-.53,x+.53,-3.5,-2.44,-1,5.8,'brick',BRICK)
        if not lod:
            m.box(x-.64,x+.64,-3.61,-2.33,-1,.54,'stone',TAN,'d')
            m.box(x-.62,x+.62,-3.59,-2.35,3.76,4,'paint',WHITE)
    # Flat returns behind projecting cornices, in the hotel's own axes.
    caps=[
        (-23.4,-21.36,-25,36.4,11.78),(-23.2,-15.3,-26,-22.45,11.81),
        (-20.1,-17.5,-37,-26,11.8),(-19.9,-6,-37.4,-34.2,11.76),
        (-6,3,-37.4,-34.7,10.84),(3,19.4,-40.7,-37.56,12.84),
        (2.45,5.95,-37.7,-32.4,11.78),(16.5,19.9,-37.7,-32.4,11.78),
        (19.4,29.6,-36.5,-32.55,11.78),(26.6,29.6,-32.55,-16.3,11.78),
        (15,27,-19.9,-16.3,11.8),(-4.8,5.4,-19.9,-16.4,11.8),
        (5.4,15,-18.3,-14.7,12.82),(5.4,8.35,-21,-18.3,12.82),
        (11.55,15,-21,-18.3,12.82),(-5.75,-2.4,-16.4,17.6,11.79),
        (-5,27,17.6,20.5,11.78),(23.95,29.55,20.5,38.2,11.8),
        (-2,23.95,35.9,38.2,11.8),(-12.5,-2,37.5,39.5,10.87),
        (-20,-12.5,35.35,39.5,13.98),(-9.4,-4.8,-26,-19.5,12.38),
        (8,9.35,20.5,35.9,11.77)]
    # Twin stepped returns around the two tall stair bays.
    for left,right,low,high in [(-23.6,-17.55,-3.5,14.4),(-8.55,-2.41,-3.45,13.5)]:
        west=left < -10
        for y,t,z in ([(low,-.5,11.81),(-.5,3.4,12.81),(7.5,11.4,12.81),(11.4,high,11.8)]
                      if west else [(low,-1.5,11.81),(-1.5,2.5,12.81),(5.7,9.5,12.81),(9.5,high,11.8)]):
            caps.append((left,right,y,t,z))
    caps.extend([(-23.39,-20.6,3.4,7.5,12.79),(-5.8,-2.45,2.5,5.7,12.79),
                 (-18,-14.8,-29.6,-26,11.8),(-11.6,-7,-34.1,-32.4,11.8),
                 (-21,-15,-26.9,-25.85,11.79),(-5,-1,-22.5,-19.9,11.76),
                 (15,19,-22.2,-19.9,11.77)])
    for a,c,d,e,z in caps:
        m.box(a+.025,c-.025,d+.025,e-.025,roof-.03,z,'roof_membrane',WHITE,'d')
    # Arrays leave access aisles to the mechanical equipment.
    arrays=[(-19,-14,-20,30),(-12,-9,-17,32),(-8,3,22,29),
            (10,25,22,28),(10,25,30,34),(-15,-10,-33,-28),
            (-4,24,-32,-28),(0,24,-26,-22)]
    for a,c,d,e in arrays:
        for k in range(1 if lod else round((e-d)/2)):
            pitch=(e-d)/(1 if lod else round((e-d)/2))
            y=d+k*pitch
            m.box(a,c,y,y+pitch-.09,roof,roof+.14,'glass','#343f4c','d')
    for x,y in [(-16,31),(-13,-18),(4.8,31),(18,-27)]:
        plant(m,x,y,roof,2.1,1.4,.95,lod)


draw.angle=9
build=turned(draw)
