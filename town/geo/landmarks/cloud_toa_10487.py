"""Melville House, UMass. Measured flat deck and two stair towers.
Found courtyard rhythm in UMass Southwest directory. See
north opening per UMass 1429. Other doors and roof fittings inferred.
"""
from mesh import Mesh
from math import atan2, hypot

NAME = 'cloud_toa_10487'
IDS = ['toa-10487']
GRADE = [-2.34,-2.46,-2.70,-2.81,-2.79,-2.97,-3,-3.10,-3.14,-2.6,-2.53,
         -3.15,-3.13,-2.66,-2.81,-.85,-.55,-.18,-.10,-.09,-.23,.01,.07,
         -.03, .01,.05,.02,-2.63]
STONE = '#efe2cf'
METAL = '#3a322d'
DECK = '#ded7cc'


def build(b, lod, m, pieces):
    ring = b['ring']
    m.poly([(x,y,11.35) for x,y in ring], 'roof_membrane', DECK)
    # Pale service strip and elbow vent seen above the long east arm.
    strip = Mesh()
    strip.box(0,29,-.58,.58,11.34,11.43,'metal_panel','#e3e4df')
    m.add(strip,(-6,6.07,0),.064)
    m.box(-12,-10,4,6,11.34,11.96,'metal_panel','#8e9087')
    for j in range(5):
        m.box(-12.03,-9.97,3.91,4.01,11.46+.09*j,11.50+.09*j,'metal',METAL)
    for x,y in [(20,8),(20,10),(-9,-16)]:
        m.tube((x,y,11.33),(x,y,11.84),.16,slot='metal',color='#787675')
    for i,(x,y) in enumerate(ring):
        k = (i+1)%len(ring)
        X,Y = ring[k]
        L = hypot(X-x,Y-y)
        wall = Mesh()
        box = wall.box
        def panel(a,b,z,t,d,kind,colour):
            wall.poly([(a,-d,z),(b,-d,z),(b,-d,t),(a,-d,t)],kind,colour)

        tower = i in (13,14,15,22,23,24)
        top = 13.91 if tower else 11.35
        # Grade breaks at the north retaining slope and south stair.
        count = 10 if i==26 else 2 if i==14 else 1
        for j in range(count):
            heights = [GRADE[i],GRADE[k]]
            if i==26:
                heights = [.02,.06,.02,-.46,-1.58,-2.02,-2.26,-2.28,-2.43,-2.63,-2.63][j:j+2]
            if i==14:
                heights = [-2.81,-1.92,-.85][j:j+2]
            z = min(heights)-.33
            a,c = j*L/count,(j+1)*L/count
            panel(a,c,z,top,0,'concrete' if tower else 'brick',
                  STONE if tower else ('#b87b60','#b97a63','#b87961')[i%3])
            panel(a,c,z,min(heights)+.22,.012,'concrete','#948577')
        box(0,L,-.034,.17,top-.043,top+.105,'metal','#928c84')

        def sash(pos,width,z,height=1.49):
            a,c = pos-width/2,pos+width/2
            t = z+height
            panel(a,c,z,t,.035,'glass','#374046')
            if lod: return
            for u in (a,c):
                box(u-.053,u+.053,-.18,0,z,t,'metal',METAL)
            box(a-.055,c+.055,-.21,0,z-.09,z,'stone','#a58e76')
            box(a-.052,c+.052,-.18,0,t,t+.065,'metal',METAL)
            if width>1:
                box(pos-.03,pos+.03,-.107,-.03,z,t,'metal',METAL)
                panel(a+.05,c-.05,t-(.26 if z<5 else .40 if z<8 else .35),t-.02,.055,'paint','#e3ddce')

        if tower:
            for z in (2.83,5.67,8.51,11.35,13.7):
                panel(0,L,z,z+.034,.021,'concrete','#958776')
        if i in (14,23):
            box(.03,L-.03,.017,6.45,11.32,13.89,'concrete',STONE)
            box(.01,L-.01,.022,6.47,13.88,13.94,'roof_membrane',DECK)
            for z in (3.53,6.37,9.21): sash(L*.5,.41,z,1.32)
            for j in range(13):
                panel(L*.47,L*.53,11.79+j*.104,11.86+j*.104,.042,'metal',METAL)
        # Exterior runs on UMass 1431. The two court faces share a
        # wider elbow bay, reversed as the ring turns north to east.
        pitch = 3.7084
        if i in (11,17,20,26):
            n = {11:6,17:5,20:8,26:9}[i]
            elbow = i in (17,20)
            start = (L-(n+.5*elbow)*pitch)/2
            for j in range(n):
                # Place the normal bays from the stair end toward the elbow.
                u = start + (.5+j)*pitch
                if elbow:
                    if j==n-1: u += pitch*.25
                if i==20: u=L-u
                for row,z in enumerate((3.32,6.16,9.00)):
                    # In the photograph the top row starts with adjacent
                    # wider lights. The next row starts wide, slit, wide.
                    hand = 1 if (j+row)%2 else -1
                    if i==20: hand = -hand
                    sash(u-.29*hand,1.54,z)
                    if row==1 or j%2 or (elbow and j==n-1):
                        sash(u+1.29*hand,.45,z)
                if not elbow:
                    sash(u,1.61,.43)
                    if i==11 or j>=5: sash(u,1.42,-1.92,1.26)
        if i in (2,7):
            for z in (3.32,6.16,9.00):
                sash(.26*L,1.52,z)
                sash(.72*L,1.52,z)
            for u in (.24*L,.72*L):
                sash(u,1.61,.43)
                sash(u,1.42,-1.92,1.26)
        if i in (12,16,21,25,4):
            for z in (3.32,6.16,9): sash(L*.5,.52,z)
        if i in (17,20):
            n = 6 if i==17 else 9
            depth = 1.35 if i==17 else .87
            box(0,L,-depth,.04,2.57,2.86,'concrete',STONE)
            for j in range(n):
                a,c = j*L/n,(j+1)*L/n
                if i!=17 or j!=4:
                    sash((a+c)/2,c-a-.53,.28,2.13)
                box(a+.02,a+.27,.22-depth,.41-depth,-.54,2.59,'concrete',STONE)
                if not lod:
                    wall.tube(((a+c)/2,-.54,2.53),((a+c)/2,-.54,2.58),.095,slot='paint',color='#fff9ed')
        if i==0:
            # Single opening in the north return (UMass 1429). Keep
            # 0.28 m clear on each side of the inset stair and landing.
            mid = L/2
            sill = -2.32
            box(mid-.98,mid+.98,-.99,0,-2.82,sill,'concrete',STONE)
            box(mid-.90,mid+.90,-1.32,-.99,-2.81,-2.47,'concrete',STONE,skip='b')
            box(mid-.56,mid+.56,-.051,-.009,sill+.01,sill+2.13,'metal_panel','#524943')
            panel(mid-.39,mid+.39,sill+.86,sill+1.94,.065,'glass','#35444b')
            for u in (mid-.56,mid+.56):
                box(u-.048,u+.048,-.145,0,sill+.02,sill+2.14,'metal',METAL)
            box(mid-.61,mid+.61,-.15,0,sill+2.14,sill+2.24,'metal',METAL)
            if not lod:
                box(mid-.49,mid-.46,-.17,-.046,sill+.92,sill+1.17,'metal','#b5aca1')
                box(mid-.51,mid+.51,-.069,-.05,sill+.01,sill+.23,'metal','#998e81')
                box(mid+.73,mid+.93,-.20,0,sill+1.85,sill+2.14,'paint','#ece8d9')
        if i in (17,23):
            center,sill = {17:(L*.75,-.09),23:(L*.5,.055)}[i]
            a,c = center-1.08,center+1.08
            box(a-.14,c+.14,-.88,0,sill-.38,sill,'concrete',STONE)
            panel(a,c,sill,2.39+sill,.044,'glass','#263744')
            for u in (a,center,c):
                box(u-.043,u+.043,-.17,0,sill+.01,sill+2.4,'metal',METAL)
            for z in (.04,.93,2.09,2.34):
                box(a,c,-.122,0,sill+z,sill+z+.07,'metal',METAL)
            if not lod:
                for u in (center-.16,center+.16):
                    box(u-.022,u+.022,-.213,-.113,sill+.87,sill+1.3,'metal','#cbbeab')
                box(a-.2,a-.10,-.1,0,sill+1.04,sill+1.23,'metal',METAL)
                for u in (a+.17,c-.17):
                    box(u-.115,u+.115,-.15,-.04,sill+1.98,sill+2.06,"metal",METAL)
                if i==17:
                    box(c+.14,c+.36,-.18,0,sill+1.7,sill+2.03,"paint","#e9e8da")
            if i!=17:
                box(0,L,-1.05,.02,sill+2.44,sill+2.6,'concrete',STONE)
        m.add(wall,(x,y,0),atan2(Y-y,X-x))
