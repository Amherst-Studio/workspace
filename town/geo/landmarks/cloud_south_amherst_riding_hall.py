"""A riding hall or large farm building (toa-15365): a long one storey steel hall with a white seamed metal roof, its ridge west of the
middle, the west eave high and the east eave low. Outside only.

Building frame: u east, v north, turned 1.45 degrees; z above the ground of the scan.

MEASURED (laser scan of 2015): ridge height and line, the fall of both slopes and so both eave heights; plan and the step in the south end
(record outline, which the roof in the aerials of 2013 to 2025 follows).
FOUND (aerials, see out/research/toa-15365.md): a plain white roof without skylights or vents, a gravel track round the building.
INFERRED: tall end walls on the north and south under one low gable.
MADE UP: everything on the walls, since no photograph shows them: ribbed metal siding and its colour, the sliding doors, the other doors,
windows, the light panels of the west wall, gutters, downpipes and lamps.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import Mesh,face,q,bx,shade,turned

NAME,IDS='cloud_south_amherst_riding_hall',['toa-15365']
SEAT={'toa-15365':-.11}

SIDING='#a69d88';TRIM='#d9d8d1';ROOF='#eceeed';DOOR='#6f665a';GLASS='#2b3740';BASE='#8b877e';IRON='#3a3d3e';LIGHT='#b9c3c2';METAL='#b4b7b4'
FOOT=-.8;RIDGE=6.86;UR=-3.25;S=.335;TH=.14

def top(u):return RIDGE-S*abs(u-UR)

ROOFRING=[(-9.36,-18.6),(3.36,-18.6),(3.36,-17.46),(9.59,-17.46),(9.59,18.23),(-9.36,18.23)]
WU0,WU1,WV0,WV1,WS,WN=-9.2,9.39,-18.4,18.03,3.56,-17.26

def roof(m,lod):
    west=[(-9.36,-18.6),(UR,-18.6),(UR,18.23),(-9.36,18.23)]
    east=[(UR,-18.6),(3.36,-18.6),(3.36,-17.46),(9.59,-17.46),(9.59,18.23),(UR,18.23)]
    for P in (west,east):
        m.poly([(u,v,top(u)) for u,v in P],'roof_seam',ROOF)
        m.poly([(u,v,top(u)-TH) for u,v in P][::-1],'metal_panel',shade(TRIM,.8))
    ring=ROOFRING[:1]+[(UR,-18.6)]+ROOFRING[1:5]+[(UR,18.23),ROOFRING[5]]
    for a,b in zip(ring,ring[1:]+ring[:1]):
        m.poly([(a[0],a[1],top(a[0])-TH),(b[0],b[1],top(b[0])-TH),(b[0],b[1],top(b[0])),(a[0],a[1],top(a[0]))],'metal',TRIM)
    if not lod:
        m.tube((UR,-18.55,RIDGE+.01),(UR,18.18,RIDGE+.01),.09,.09,6,'metal',TRIM)
        for u,v0,v1 in ((-9.28,-18.55,18.18),(9.68,-17.4,18.18)):
            m.tube((u,v0,top(u)-.2),(u,v1,top(u)-.2),.08,.08,6,'metal',METAL)

def W(x,w,z0,z1,kind='window',**k):return dict(x0=x-w/2,x1=x+w/2,z0=z0,z1=z1,kind=kind,**k)

def wall(f,L,zt,ops,lod,ridge=None):
    """Siding from FOOT up to zt(x), with openings; ridge: x where zt has its peak."""
    cuts={0,L}
    if ridge is not None:cuts.add(ridge)
    if not lod:
        for o in ops:cuts|={o['x0'],o['x1']}
    cuts=sorted(cuts)
    for a,b in zip(cuts,cuts[1:]):
        if b-a<.002:continue
        z=FOOT
        if not lod:
            for o in sorted((o for o in ops if o['x0']<a+.001 and o['x1']>b-.001),key=lambda o:o['z0']):
                if o['z0']>z:f.poly([(a,0,z),(b,0,z),(b,0,o['z0']),(a,0,o['z0'])],'metal_panel',SIDING)
                z=o['z1']
        f.poly([(a,0,z),(b,0,z),(b,0,zt(b)),(a,0,zt(a))],'metal_panel',SIDING)
    for o in ops:
        if lod:
            if o['x1']-o['x0']>1:q(f,o['x0'],o['x1'],o['z0'],o['z1'],.03,DOOR if o['kind'] in ('door','slide') else GLASS,'paint')
        else:opening(f,o)

def opening(f,o):
    x0,x1,z0,z1,kind=o['x0'],o['x1'],o['z0'],o['z1'],o['kind'];dp=.12
    f.poly([(x0,dp,z1),(x1,dp,z1),(x1,0,z1),(x0,0,z1)],'metal',TRIM);f.poly([(x0,0,z0),(x1,0,z0),(x1,dp,z0),(x0,dp,z0)],'metal',TRIM)
    f.poly([(x0,dp,z0),(x0,dp,z1),(x0,0,z1),(x0,0,z0)],'metal',TRIM);f.poly([(x1,0,z0),(x1,0,z1),(x1,dp,z1),(x1,dp,z0)],'metal',TRIM)
    back=DOOR if kind in ('door','slide') else LIGHT if kind=='light' else GLASS
    f.poly([(x0,dp,z0),(x1,dp,z0),(x1,dp,z1),(x0,dp,z1)],'glass' if kind=='window' else 'paint',back)
    bx(f,x0-.09,x0,0,.035,z0,z1,TRIM,'metal');bx(f,x1,x1+.09,0,.035,z0,z1,TRIM,'metal');bx(f,x0-.09,x1+.09,0,.045,z1,z1+.1,TRIM,'metal')
    if kind=='window':
        bx(f,x0-.09,x1+.09,0,.07,z0-.08,z0,TRIM,'metal')
        for x in ((x0+x1)/2,):bx(f,x-.02,x+.02,-dp+.004,-dp+.04,z0,z1,TRIM,'paint')
        bx(f,x0,(x0+x1)/2-.022,-dp+.004,-dp+.035,(z0+z1)/2-.02,(z0+z1)/2+.02,TRIM,'paint')
        bx(f,(x0+x1)/2+.022,x1,-dp+.004,-dp+.035,(z0+z1)/2-.02,(z0+z1)/2+.02,TRIM,'paint')
    elif kind=='light':
        n=max(1,round((x1-x0)/.6))
        for i in range(1,n):x=x0+(x1-x0)*i/n;bx(f,x-.025,x+.025,-dp+.004,-dp+.05,z0,z1,TRIM,'metal')
    elif kind=='door':
        for s in (z0+.95,z1-.2):bx(f,x0+.03,x1-.03,-dp+.004,-dp+.03,s,s+.09,shade(DOOR,1.15),'paint')
        bx(f,x1-.17,x1-.13,-dp+.03,-dp+.09,z0+.98,z0+1.2,METAL,'metal')
        bx(f,x0-.15,x1+.15,0,.75,z0-.45,z0-.02,BASE,'concrete')
    else:   # two sliding leaves in front of the opening, on a rail
        w=(x1-x0)/2
        for i in range(2):
            a,b=x0+i*w-(.06 if i==0 else -.008),x0+(i+1)*w+(.06 if i==1 else -.008)
            bx(f,a,b,0,.08,z0+.04,z1+.02,DOOR,'metal_panel')
            for s,t in ((z0+.04,z0+.18),(z0+(z1-z0)*.5,z0+(z1-z0)*.5+.12),(z1-.12,z1+.02)):bx(f,a,b,.082,.11,s,t,shade(DOOR,1.2),'metal')
            h=b-.2 if i==0 else a+.16
            bx(f,h,h+.04,.112,.17,z0+1.0,z0+1.3,IRON,'metal')
        bx(f,x0-w*.95,x1+w*.95,0,.14,z1+.11,z1+.21,IRON,'metal')

def lamp(f,x,z):
    bx(f,x-.04,x+.04,0,.18,z+.06,z+.1,IRON,'metal');bx(f,x-.13,x+.13,.12,.34,z-.06,z+.06,IRON,'metal','')

def walls(m,lod):
    under=lambda u:top(u)-TH
    # south end, two parts around the step
    def south(f,L):
        U=lambda x:WU0+x
        ops=[W(UR-WU0,4.2,.02,3.9,'slide'),W(UR-WU0+4.3,1.05,.08,2.18,'door')]
        wall(f,L,lambda x:under(U(x)),ops,lod,UR-WU0)
        if not lod:lamp(f,UR-WU0+4.3,2.6);lamp(f,UR-WU0,4.55)
    face(m,(WU0,WV0),(WS,WV0),south)
    face(m,(WS,WV0),(WS,WN),lambda f,L:wall(f,L,lambda x:under(WS),[],lod))
    face(m,(WS,WN),(WU1,WN),lambda f,L:wall(f,L,lambda x:under(WS+x),[W(2.0,1.2,1.0,2.0)],lod))
    # north end
    def north(f,L):
        U=lambda x:WU1-x
        ops=[W(WU1-UR,4.8,.02,4.2,'slide'),W(WU1-UR-4.6,1.05,.08,2.18,'door')]
        wall(f,L,lambda x:under(U(x)),ops,lod,WU1-UR)
        if not lod:lamp(f,WU1-UR,4.85);lamp(f,WU1-UR-4.6,2.6)
    face(m,(WU1,WV1),(WU0,WV1),north)
    # east, low: small windows and two doors
    def east(f,L):
        ops=[W(x,1.1,1.05,1.9) for x in (3.0,7.0,11.0,19.0,23.0,27.0,32.0)]+[W(15.0,1.05,.08,2.16,'door'),W(29.6,1.05,.08,2.16,'door')]
        wall(f,L,lambda x:under(WU1),ops,lod)
        if not lod:
            for x in (.35,17.0,L-.35):f.tube((x,-.1,0),(x,-.1,under(WU1)-.02),.045,.045,6,'metal',METAL,caps=False)
    face(m,(WU1,WN),(WU1,WV1),east)
    # west, high: a band of light panels and one door
    def west(f,L):
        ops=[W(x,3.0,3.2,4.15,'light') for x in (4.0,11.0,18.2,25.4,32.4)]
        wall(f,L,lambda x:under(WU0),ops,lod)
        if not lod:
            for x in (.35,L/2,L-.35):f.tube((x,-.1,0),(x,-.1,under(WU0)-.02),.045,.045,6,'metal',METAL,caps=False)
    face(m,(WU0,WV1),(WU0,WV0),west)
    if not lod:      # corner trims and the meter box at the back
        for u,v,du,dv in ((WU0,WV0,-1,-1),(WS,WV0,1,-1),(WU1,WN,1,-1),(WU1,WV1,1,1),(WU0,WV1,-1,1)):
            m.box(u-.09+du*.03,u+.09+du*.03,v-.09+dv*.03,v+.09+dv*.03,FOOT,under(u)-.01,'metal',TRIM,'u')
        m.box(WU1,WU1+.18,10.72,11.24,1.0,1.7,'metal','#8a8e8c','l')

def build(f,b,lod,pieces):
    roof(f,lod);walls(f,lod)

turned_=build
turned_.angle=1.45
build=turned(turned_)
