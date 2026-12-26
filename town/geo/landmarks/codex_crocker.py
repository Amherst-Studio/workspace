"""Crocker Farm School.
MEASURED  Ring, three courts, shallow roof planes, vents and barrel canopy.
FOUND  https://cf.arps.org/ shows sandy brick, paired sashes, light plinths,
deep brick fins, dark green canopy frame, benches and the recessed entrance.
https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer
shows a pale flat deck, gray gables and a polygonal end pavilion.
INFERRED  Alternation of classroom pairs, upper wall treatment, roof vents.
MADE UP  Other elevations, service access, courtyard glazing and small fixtures.
"""
import os, sys
import shapely
sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import *

NAME = 'codex_crocker'
IDS = ['toa-15585']
SAND = '#d2a55f'
CREAM = '#fcf5e4'
GREEN = '#60796f'
ZINC = '#74796e'
FRAME_TAN = '#a79376'


def seat(f,x):
    for j in range(5):
        bx(f,x-.97,x+.97,.89+.092*j,.97+.092*j,.46,.515,CREAM,'paint','')
        bx(f,x-.97,x+.97,.86,.92,.56+.089*j,.633+.089*j,CREAM,'paint','')
    for t in (x-.84,x+.84):
        for d in (.94,1.28):
            bx(f,t-.04,t+.04,d-.04,d+.04,-.09,.46,IRON,'metal','')
        bx(f,t-.03,t+.03,.82,.86,.4,1,IRON,'metal','')
        bx(f,t-.028,t+.028,.92,1.34,.686,.738,IRON,'metal','')
        bx(f,t-.034,t+.034,1.28,1.34,.51,.69,IRON,'metal','')


def hardware(f,x,z,main):
    dp=.86 if main else .4
    bx(f,x-1.15,x+1.15,-dp,.105,-.23,z-.008,STONE,'concrete','bd')
    bx(f,x-1.12,x+1.12,-dp,.09,z+2.11,z+2.2,ZINC,'metal')
    for sign in (-1,1):
        t=x+sign*1.015
        bx(f,t-.048,t+.048,-dp+.04,-dp+.145,z+.01,z+2.1,GREEN,'metal')
        t=x+sign*.56
        bx(f,t-.23,t+.23,-dp+.065,-dp+.16,z+1.96,z+2.065,METAL,'metal')
        bx(f,t-.425,t+.425,-dp+.037,-dp+.06,z+.028,z+.205,METAL,'metal')
        if main:
            t=x+sign*.24
            bx(f,t-.052,t+.052,-dp+.036,-dp+.102,z+.85,z+1.4,GREEN,'metal')
            for h in (.91,1.36):
                f.tube((t,dp-.045,z+h),(t,dp-.187,z+h),.025,n=8,slot='metal',color=METAL)
            f.tube((t,dp-.185,z+.89),(t,dp-.185,z+1.38),.023,n=8,slot='metal',color=CREAM)
    if main:
        bx(f,x-.05,x+.05,-dp+.04,-dp+.115,z,z+2.09,DARK,'metal')
        bx(f,x+1.46,x+1.59,.65,.71,1.05,1.34,DARK,'metal')
        bx(f,x+1.482,x+1.566,.71,.727,1.23,1.28,'#83a384','paint')
        bx(f,x-.55,x+.55,.13,.27,2.41,2.51,CREAM,'lit_glass')


def canopy(m,lod):
    # The arch has two exposed trusses, with open space below the spring line.
    n=8 if lod else 20
    def arc(i,y):
        a=(i/n-.5)*2.08
        return (13.32+4.25*math.sin(a),y,1.02+4.25*math.cos(a))
    for i in range(n):
        p=[arc(i,-31.28),arc(i+1,-31.28),arc(i+1,-22),arc(i,-22)]
        m.poly(p,'roof_seam','#dfdece',True)
        m.poly([(x,y,z-.085) for x,y,z in p[::-1]],'metal',CREAM,True)
        for y in (-31.28,-22):
            a,b=arc(i,y),arc(i+1,y)
            m.tube(a,b,.08,n=5,color=GREEN,slot='metal',caps=False)
    for y in (-30.96,-26.32):
        m.box(9.81,16.83,y-.085,y+.085,3.05,3.23,'metal',GREEN)
        for x in (10.04,16.6):
            m.box(x-.081,x+.081,y-.081,y+.081,.36,3.56,'metal',GREEN)
            m.box(x-.21,x+.21,y-.21,y+.21,-.18,.59,'concrete',CREAM)
            if not lod:
                m.box(x-.17,x+.17,y-.17,y+.17,.59,.63,'metal',GREEN,'d')
                for dx in (-.12,.12):
                    for dy in (-.12,.12):
                        m.tube((x+dx,y+dy,.63),(x+dx,y+dy,.66),.025,n=6,slot='metal',color=METAL)
                m.box(x-.101,x+.101,y-.11,y+.11,2.63,2.71,'metal',GREEN)
        if not lod:
            for x in (11.43,13.32,15.21):
                z=1+math.sqrt(4.25**2-(x-13.32)**2)
                m.box(x-.055,x+.055,y-.06,y+.06,3.22,z,'metal',GREEN)
    for x in (10.04,16.6):
        m.box(x-.09,x+.09,-31.17,-22.2,2.71,2.87,'metal',GREEN)
        m.box(x-.08,x+.08,-31.1,-22.3,3.24,3.47,'metal',GREEN)
    if not lod:
        for y in (-30.9,-28.55,-26.4):
            m.box(10,16.64,y-.075,y+.075,2.87,3,'metal',GREEN)
        m.box(9.45,17.12,-31.45,-25.24,-.4,.15,'concrete','#bdb29e')
        m.extrude([(-33.5,-.18),(-33.5,.012),(-31.45,.15),(-31.45,-.18)],
                  10.28,16.36,'concrete','#bdb29e')
        for i in range(1,n):
            x,y,z=arc(i,-31.2)
            m.tube((x,y,z),(x,-22.2,z),.022,n=4,slot='metal',color=ZINC,caps=False)


def draw(m,b,lod,pieces):
    ring=uv(b['ring'],draw.angle)
    courts=[uv(h,draw.angle) for h in b['holes']]
    def elevation(f,L,i):
        front=i==28
        top=3.02 if front else (3.42 if i in (0,1,2,3,4,5,33) else 3.39 if i in (6,32) else 3.78)
        brick=(SAND,'#e5bf7e','#d3a868')[i%3]
        ops=[]
        def light(x,w):
            ops.append(W(x,w,.87,2.63,frame=FRAME_TAN,glass='#293437',
                         bars=(max(1,round(w/.86)-1),1),head=None,sill=False,depth=.2))
            if lod:return
            left,right=x-w/2,x+w/2
            bx(f,left-.08,right+.08,0,.07,.07,.84,CREAM,'concrete')
            bx(f,left-.09,right+.09,-.035,.17,.813,.861,STONE)
            bx(f,left-.07,right+.07,0,.08,2.65,2.77,FRAME_TAN,'metal')
            panes=max(2,round(w/.86))
            for t in range(panes+1):
                u=left+.052+(w-.104)*t/panes
                bx(f,u-.032,u+.032,-.158,-.097,.88,2.62,FRAME_TAN,'metal','bud')
            bx(f,left+.078,right-.078,-.154,-.076,1.715,1.785,FRAME_TAN,'metal')
            if front or (i==10 and x<L*.5):
                for t in (x-.75,x+.75):
                    q(f,t-.16,t+.16,.52,.64,.078,DARK,'metal')
                    for j in range(3):
                        bx(f,t-.155,t+.155,.08,.106,.533+j*.04,.545+j*.04,METAL,'metal')
        def entry(x,h=.14):
            ops.append(W(x,2.14,h,h+2.1,door=True,depth=.86 if front else .4,leaf=GREEN))
            if not lod:
                hardware(f,x,h,front)
                if not front:lamp(f,x+1.43,2.38)
        if front:
            # Broad piers flank the entry and a display panel just to the west.
            entry(41,.17)
            if not lod:
                bx(f,39.62,42.38,0,.13,2.31,2.65,GREEN,"metal")
            for a,d,n in ((0,31,5),(35,39,1),(44,58.9,3)):
                step=(d-a)/n
                for j in range(n):
                    x=a+step*(j+.5)
                    light(x,step-.98)
                    if not lod:
                        g=a+j*step+.045
                        bx(f,g,g+.34,0,.78,-.65,2.93,brick,'brick')
                        bx(f,g+.1,g+.19,.79,.91,.02,2.87,ZINC,'metal')
                        for h in (.48,2.055):
                            bx(f,g+.065,g+.225,.91,.94,h,h+.047,METAL,'metal')
            if not lod:
                bx(f,31,34.83,0,.84,-1,2.96,brick,'brick')
                bx(f,31.9,34.1,.84,.93,1.23,2.11,'#efeada','paint')
                for x in (36.8,45.4):
                    seat(f,x)
                for x in (39.36,42.53):
                    bx(f,x-.16,x+.16,0,.65,-.4,2.81,brick,'brick',skip="bud")
                for x in (30.65,35.18):
                    bx(f,x-.08,x+.08,0,.3,2.17,2.56,GREEN,'metal')
        elif i==10:
            for j,x in enumerate(bays(L,18,.55)):
                if j in (3,9,15):entry(x)
                else:light(x,3.65)
                if not lod:bx(f,x-2.58,x-2.13,0,.36,-1,3.57,brick,'brick')
        elif i in (17,21,26,30,32,9,24):
            n=max(2,round(L/5))
            for j,x in enumerate(bays(L,n)):
                if j==0 and i in (17,26,30,32):entry(x)
                else:light(x,L/n-1.4)
            if not lod:
                downpipe(f,L-.3,top-.4)
                if i==32:
                    louvre(f,.55,.84,1.1,2.4)
                    dumpster(f,L-2,1.45)
                    for u in (4.34,5.02):
                        bx(f,u-.25,u+.25,0,.21,1.06,1.72,METAL,'metal')
                        f.tube((u,-.12,.01),(u,-.12,1.06),.037,n=6,color=METAL,slot='metal')
                        f.tube((u,-.21,1.41),(u,-.26,1.41),.135,n=10,color=DARK,slot='metal')
        elif i==19:entry(L/2)
        elif L>4.5:
            for x in bays(L,round(L/4.3)):light(x,2.58)
        wall(f,L,-1.2,top,brick,ops,lod)
        if not lod:
            bx(f,0,L,0,.13,top-.22,top,ZINC,'metal')
            if L>4:bx(f,0,L,0,.09,top-.44,top-.23,CREAM)
    for h,outline in enumerate([ring]+courts):
        for i,p in enumerate(outline):
            face(m,p,outline[(i+1)%len(outline)],lambda f,L:elevation(f,L,-1 if h else i))

    # Cut all three open courts through the continuous white membrane.
    deck=shapely.Polygon(ring,courts)
    for cut in (shapely.box(-27.75,-30,31.25,-12),shapely.box(54.4,-25,95,-.38),shapely.box(67,-1,95,2)):
        deck=deck.difference(cut)
    for tri in shapely.constrained_delaunay_triangles(deck).geoms:
        m.poly([(x,y,3.78) for x,y in shapely.orient_polygons(tri).exterior.coords[:-1]],'roof_membrane','#dad8cf')

    def slope(P,height,base,color='#708158',slot='roof_asphalt'):
        vertices=[(x,y,height(x,y)) for x,y in P]
        m.poly(vertices,slot,color)
        for j,v in enumerate(vertices):
            u=vertices[j-1]
            m.poly([(*u[:2],base),(*v[:2],base),v,u],'brick','#b2825d')
            if not lod:m.tube(u,v,.072,n=5,color=GREEN,slot='metal',caps=False)

    # Classroom roof overhang and the high end wall behind it.
    slope([(-27.8,-26.34),(31.26,-26.34),(31.26,-11.83),(-27.8,-11.83)],
          lambda x,y:5.69+.191*(y+11.83)+.0018*x,2.77,'#818f67')
    m.box(-27.78,31.24,-26.32,-25.25,2.735,2.81,'metal',CREAM)
    m.box(-27.84,31.3,-26.46,-26.32,2.71,2.96,'metal',GREEN)
    # Raised gables on either side of the central courts.
    for y0,y1 in [(-5.9,2.16),(2.16,10.54)]:
        slope([(-47.55,y0),(-22.76,y0),(-22.76,y1),(-47.55,y1)],
              lambda x,y:7.34-.19*abs(y-2.16),3.73)
    for x0,x1 in [(26.42,41.05),(41.05,66.83)]:
        slope([(x0,-8.57),(x1,-8.57),(x1,9.41),(x0,9.41)],
              lambda x,y:6.99-.125*abs(x-41.05),3.71,'#a9b699')
    slope([(-85.74,14.92),(-68.9,-15.35),(-56.5,-8.44),(-73.35,21.83)],
          lambda x,y:5.45+.165*(x+85.74)+.092*(y-14.92),3.7)
    slope([(-70.45,22.46),(-61.45,4.28),(-56.4,8.95),(-57.74,22.46)],lambda x,y:6.16,3.76)
    slope([(-56.2,8.92),(-52.51,8.92),(-52.51,15.1),(-56.2,15.1)],
          lambda x,y:6.35+.21*(x+56.2)+.09*(y-9),3.75)
    m.box(54.39,77.1,-12.83,-.38,3.29,3.39,'roof_membrane','#d8d5cb')
    pavilion=[(73.2,-21.3)]+ring[1:5]+[(73.2,.5),(67,-6),(67,-15)]
    for i,p in enumerate(pavilion):
        m.poly([(*pavilion[i-1],3.42),(*p,3.42),(78,-10.42,5.54)],'roof_asphalt','#778960')
    # The pitched pavilion meets the lower connector on two oblique faces.
    for j in (5,7):
        a,c=pavilion[j],pavilion[(j+1)%8]
        m.poly([(*a,3.32),(*c,3.32),(*c,3.42),(*a,3.42)],'metal',ZINC)
    m.box(33.1,35.25,-19.85,-17.9,3.73,8.36,'brick',SAND)
    m.box(33,35.35,-19.95,-17.8,8.36,8.51,'stone',CREAM)
    canopy(m,lod)
    if lod:return
    for j in range(24):
        x=-47.6+4.32*j
        y=15.64+.26*(j%2)
        m.box(x-.51,x+.51,y-.51,y+.51,3.77,4.12,'metal_panel',METAL)
        m.box(x-.58,x+.58,y-.58,y+.58,4.12,4.25,'metal','#b8b8af')
    for x,y in [(-19,-4),(-18,3),(-10,-8),(-1,-7),(2,7),(23,0),(38,-13),(41,-17)]:
        plant(m,x,y,3.77,1.24,1.2,.87)

draw.angle=15.36
build=turned(draw)
