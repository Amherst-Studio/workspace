"""Food Mart, Hadley.
MEASURED  2024 USGS 18TXM697690. Long gable, peak south of centre,
cross ridge over the paired doors, end walls on the record rectangle.
FOUND  Loc8NearMe Gibbs Hadley exterior and MassGIS spring 2025 imagery.
White clapboards, panelled bases, transoms, louvred roundel, red cabinet.
INFERRED  Roof penetrations from aerial, blind gable ends.
MADE UP  Rear service arrangement, utilities, lamp and door hardware details.
"""
from math import atan2, pi
from mesh import Mesh
from letters import sign

NAME = 'cloud_ma_109757_899684'
IDS = ['ma-109757_899684']
TRIM, WALL, PANEL = '#f0f0eb', '#dededa', '#dedfd9'
TILE, EDGE, DARK = '#96958b', '#565955', '#313634'
GLASS, METAL = '#293a40', '#949995'


def build(b, lod, m, pieces):
    q = Mesh()
    box = q.box
    # The fascia is deeper on the shop side. The north pitch ends lower.
    box(-12.07,12.07,-5.535,5.535,-.68,.16,'concrete','#88857d')
    box(-12.07,12.07,-5.535,5.535,.16,3.04,'clapboard',WALL,skip='d')
    q.extrude([(-5.535,3.035),(5.535,3.035),(-.44,6.37),(-5.535,3.38)],-12.06,12.06,'clapboard',WALL)
    profile = [(-6.12,3.29),(-.44,6.46),(5.59,3.13)]
    for (y,z),(v,t) in zip(profile,profile[1:]):
        q.extrude([(y,z-.16),(v,t-.16),(v,t),(y,z)],-12.29,12.29,'roof_asphalt',TILE)
        for x in [-12.31,12.31]:
            q.extrude([(y,z-.22),(v,t-.22),(v,t+.01),(y,z+.01)],x-.022,x+.022,'paint',TRIM)
    box(-12.31,12.31,-6.15,-5.5,3.005,3.16,'wood',TRIM)
    box(-12.28,12.28,-6.22,-6.11,3.12,3.24,'metal',METAL)
    box(-12.23,12.23,5.52,5.69,2.96,3.1,'metal',METAL)
    # Cross gable returns into the main slope. Local y is shop frontage.
    g = Mesh()
    g.extrude([(-2.58,3.31),(2.58,3.31),(0,6.04)],1.03,6.145,'clapboard',WALL)
    for side in (-1,1):
        end = side*2.75
        g.extrude([(0,6.04),(end,3.22),(end,3.38),(0,6.2)],.95,6.08,'roof_asphalt',TILE)
        g.extrude([(0,5.95),(end,3.13),(end,3.29),(0,6.11)],6.145,6.19,'wood',TRIM)
    cx = -3.54
    q.add(g,(cx,0,0),-pi/2)
    box(cx-1.48,cx+1.48,-6.31,-6.13,3.4,4.02,'metal','#822326')
    box(cx-1.42,cx+1.42,-6.34,-6.30,3.45,3.975,'paint','#ce302b')
    sign(q,'Food Mart',cx,-6.345,3.54,.377,depth=.027,color=TRIM,lod=lod)
    q.tube((cx,-6.13,4.87),(cx,-6.205,4.87),.305,n=16,color=TRIM)
    q.tube((cx,-6.20,4.87),(cx,-6.22,4.87),.239,n=16,color=EDGE)
    if not lod:
        for j in range(-3,4):
            r = (.232**2-(j*.058)**2)**.5
            box(cx-r,cx+r,-6.245,-6.215,4.86+j*.058,4.888+j*.058,'metal',TRIM)
    # Set the glass behind the stiles and build up each fielded panel.
    def front(a,c,z,t,depth,color,slot='paint'):
        if lod:
            q.poly([(a,-depth,z),(c,-depth,z),(c,-depth,t),(a,-depth,t)],slot,color)
        else:
            box(a,c,-depth,-5.525,z,t,slot,color,skip='blrd' if slot in ('glass','wood') else 'b')
    bays = [-10.48,-9.24,-8,-6.72,-5.49,-4.57,-2.51,-1.11,.24,1.76,3.12,4.53,5.99,7.46,8.93]
    for j,(a,c) in enumerate(zip(bays,bays[1:])):
        x=(a+c)/2
        if j==5:
            continue
        low = .23 if j in (4,6) else 1.26
        front(a,c,low+.008,2.912,5.574,[GLASS,'#304047','#34454b'][j%3],'glass')
        if low>1:
            front(a,c,.18,1.23,5.622,PANEL,'wood')
            if not lod:
                front(a+.13,c-.13,.33,1.09,5.648,'#b2b6b0')
                front(a+.18,c-.18,.39,1.04,5.681,TRIM)
            front(a+.01,c-.01,1.2,1.27,5.714,TRIM)
        if j<2:
            front(a+.04,c-.04,1.36,2.875,5.59,'#819191','metal_panel')
            if not lod:
                for k in range(14):
                    z=1.4+k*.1
                    front(a+.08,c-.08,z,z+.02,5.61,'#a5b4b0')
        elif not lod and j<12:
            front(a+.012,c-.012,2.07,2.096,5.64,METAL,'metal')
            if j in (2,3,6,7,9,10,11):
                front(x-.016,x+.016,low,2.92,5.66,TRIM)
    for j,x in enumerate(bays):
        r=.123 if j in (5,6,8,11) else .047
        front(x-r,x+r,-.17 if j in (5,6) else .16,2.96,5.737,TRIM)
    front(bays[0]-.1,bays[-1]+.1,2.92,3.02,5.75,TRIM)
    front(cx-.94,cx+.94,2.02,2.91,5.57,GLASS,'glass')
    front(cx-.93,cx+.93,1.94,2.06,5.715,TRIM)
    for s in [-1,1]:
        x=cx+s*.45
        front(x-.444,x+.444,-.148,1.932,5.589,GLASS,'glass')
        for u in [x-.412,x+.412]:
            front(u-.032,u+.032,-.161,1.94,5.695,TRIM,'metal')
        for z,t in [(-.161,-.025),(.81,.89),(1.86,1.935)]:
            front(x-.38,x+.38,z,t,5.692,TRIM,'metal')
        if not lod:
            front(x-.32,x+.32,.91,.96,5.746,METAL,'metal')
            front(x-.21,x+.21,1.77,1.85,5.658,EDGE,'metal')
            u=x-s*.31
            for z in (.66,1.03):
                q.tube((u,-5.58,z),(u,-5.81,z),.023,n=8,slot='metal',color=METAL)
            q.tube((u,-5.81,.64),(u,-5.81,1.05),.023,n=8,slot='metal',color=METAL)
    # Surveyed game grades at the outer corners are -.213 and -.203.
    box(cx-1.04,cx+1.04,-5.71,-5.54,-.45,-.161,'metal',METAL)
    # A low apron at the doors leaves the striped access aisle clear.
    q.extrude([(-6.24,-.48),(-5.53,-.48),(-5.53,-.158),(-6.24,-.209)],cx-1.18,cx+1.18,'concrete','#adaaa2')
    for x in (-11.97,11.97):
        box(x-.09,x+.09,-5.615,5.61,.165,3.01,'wood',TRIM)
    for x,y,r,t in [(-8.46,2.56,.22,.78),(-.36,1.52,.072,.43),(4.77,1.47,.085,.46),(10.2,.91,.082,.49),(10.1,3.76,.064,.43)]:
        z=6.46-(y+.44)*.552
        q.tube((x,y,z-.2),(x,y,z+t),r,n=8,slot='metal',color=METAL)
        q.tube((x,y,z+t),(x,y,z+t+.06),r*1.35,n=8,slot='metal',color=EDGE)
    # Service door, louvres and small electrical bank on the screened back.
    box(7.4,8.57,5.53,5.61,.17,2.36,'metal',TRIM)
    box(7.48,8.49,5.59,5.635,.18,2.28,'metal_panel','#848981')
    if not lod:
        for x in (-11.8,11.8):
            for y in (-5.66,5.65):
                q.tube((x,y,.09),(x,y,3.09),.065,n=8,color=TRIM)
            box(x-.1,x+.1,-5.76,-5.56,2.54,2.74,'metal',EDGE)
            box(x-.079,x+.079,-5.78,-5.75,2.56,2.7,'lit_glass','#f1ddbe')
        for x in (-8.3,-7.45,-6.6):
            box(x-.29,x+.29,5.51,5.78,.87,1.68,'metal_panel',METAL)
            q.tube((x,5.69,1.4),(x,5.85,1.4),.13,n=12,slot='metal',color=EDGE)
            q.tube((x,5.64,.04),(x,5.64,.92),.036,n=8,slot='metal',color=METAL)
        box(7.6,7.77,5.625,5.73,1.07,1.13,'metal',DARK)
        for x in (-12.11,12.11):
            box(x-.05,x+.05,-1.02,.14,3.84,4.61,'metal',EDGE)
            for j in range(8):
                box(x-.075,x+.075,-.97,.09,3.89+j*.09,3.93+j*.09,'metal',WALL)
    a,c=b['ring'][2:]
    m.add(q,yaw=atan2(c[1]-a[1],c[0]-a[0]))
