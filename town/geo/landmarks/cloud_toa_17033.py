"""Two-storey office with southern entrance pavilion.
Measured roof plant, skylight and panel fields. Assessment and leasing photographs show
banded brick and a recessed arcade. Unseen openings inferred in research.
"""
import math
from mesh import Mesh

NAME = 'cloud_toa_17033'
IDS = ['toa-17033']
BRICK, BAND, CAP = '#cd8c6a', '#ded6ca', '#4e4a49'
SASH, GLASS = '#30292a', '#354748'


# Coordinates along each surveyed edge, with positive depth into the wall.
# Three paired windows per group and a wider brick break between groups.
def openings(edge, length, upper):
    if edge == 'return':
        return [(length/2,1.83)]
    if edge == 2:
        return [(1.24,1.86),(length-1.24,1.86)]
    if edge == 1:
        return [(1.35,1.75),(length-1.2,1.62)]
    if edge == 3:
        return [(1.25,1.76),(3.88,1.85),(6.43,1.78)]
    if edge in (0,4):
        if edge==4 and not upper:
            return [(2.64,1.83),(6.15,1.63),(8.19,1.63),(11.11,1.77),(13.4,1.77)]
        return [(c+dx,1.49) for c in (3.76,length-3.76) for dx in (-2.06,0,2.06)]
    centres = (4.5,13.12,25.44,length-4.52)
    groups = [(c+dx,1.53) for c in centres for dx in (-2.03,0,2.03)]
    if edge==5 and not upper:
        groups=groups[1:]
    if upper:
        groups.append((length/2,2.14))
    elif edge==6:
        groups.append((5.5*length/12,1.83))
    return sorted(groups)


def wall(w, length, edge, lod):
    arcade = edge==4
    for upper in ((False,) if edge=='return' else (False,True)):
        inset=2.68 if arcade and not upper else 0
        lo=3.73 if upper else -1.20
        hi=8.16 if upper else 3.73
        start=2.68 if not upper and edge==5 else 0
        def fill(a,b,z,h):
            if b<=a or h<=z:
                return
            w.poly([(a,inset,z),(b,inset,z),(b,inset,h),(a,inset,h)],'brick',BRICK)
        interrupted=None
        for j,(centre,width) in enumerate(openings(edge,length,upper)):
            entry=edge=='return'
            service=edge==6 and not upper and abs(centre-5.5*length/12)<.01
            door=entry or service
            a,b=centre-width/2,centre+width/2
            z=4.54 if upper else .87
            h=6.47 if upper else 3.05
            # In the northeast aerial both central lights extend through
            # the two courses. Their pale surrounds return at head and sill.
            if upper and edge in (5,6) and abs(centre-length/2)<.01:
                z,h=3.96,7.06
                interrupted=(a-.19,b+.19)
                for x0,x1 in ((a-.19,a-.04),(b+.04,b+.19)):
                    w.box(x0,x1,-.091,.01,z-.15,h+.15,'stone',BAND,'b')
                for y0,y1 in ((z-.15,z-.04),(h+.04,h+.15)):
                    w.box(a-.04,b+.04,-.095,.008,y0,y1,'stone',BAND,'blr')
                if lod:
                    w.box(centre-.045,centre+.045,-.05,.01,z,h,'metal',SASH,'b')
            if door:
                z=.040 if entry else -.058
                interrupted=(a-.047,b+.047)
                if service:
                    w.extrude([(-1.15,-1.18),(.2,-1.18),(.2,-.061),(-1.15,-.08)],
                              a-.16,b+.16,'concrete','#aaa393')
                w.box(a-.04,b+.04,inset-.16,inset+.17,z-.022,z+.008,'metal','#aea48e','d')
            fill(start,a,lo,hi)
            fill(a,b,lo,z)
            fill(a,b,h,hi)
            start=b
            if lod:
                w.poly([(a,inset,z),(b,inset,z),(b,inset,h),(a,inset,h)],'glass',GLASS)
                continue
            w.box(a,b,inset+.155,inset+.2,z,h,'glass',GLASS,'lrudb')
            for x in (a,b):
                w.box(x-.047,x+.047,inset-.028,inset+.17,z,h,'metal',SASH,'bdu')
            for sill in ((h,) if door else (z,h)):
                w.box(a,b,inset-.042,inset+.175,sill-.045,sill+.045,'metal',SASH,'b')
            w.box(centre-.036,centre+.036,inset+.017,inset+.16,z,h,'metal',SASH,'bdu')
            rail=z+2.13 if door else (z+h)/2
            w.box(a,b,inset+.006,inset+.17,rail-.032,rail+.032,'metal',SASH,'b')
            if door:
                w.box(a+.014,b-.014,inset-.057,inset+.13,z,z+.19,'metal',CAP,'b')
                for x in (centre-.12,centre+.12):
                    w.tube((x,inset-.11,z+.81),(x,inset-.11,z+1.41),.026,n=8,color=BAND)
                    for k in (.82,1.4):
                        w.tube((x,inset-.11,z+k),(x,inset+.16,z+k),.021,n=6,color=BAND)
                for x in (a+.29,b-.29):
                    w.box(x-.18,x+.18,inset-.025,inset+.05,rail-.15,rail-.03,'metal',CAP)
                w.box(b+.09,b+.24,inset-.088,inset+.01,z+1,z+1.28,'metal',SASH)
                w.box(b+.11,b+.22,inset-.098,inset-.08,z+1.03,z+1.24,'paint','#bcb597')
                if service:
                    w.box(a-.2,b+.2,-1.06,.025,3.17,3.31,'metal',CAP)
        fill(start,length,lo,hi)
        x0=2.68 if not upper and edge==5 else 0
        for z in ((4.38,6.47) if upper else (.71,3.05)):
            spans=((x0,length),)
            if interrupted and (upper or z<1):
                spans=((x0,interrupted[0]),(interrupted[1],length))
            for a,b in spans:
                w.box(a,b,inset-.047,inset+.013,z,z+.16,'stone',BAND,'blr')
    if edge=='return':
        return
    w.box(0,length,-.06,.18,8.12,8.25,'metal',CAP,'lr')
    if arcade:
        w.box(0,length,-.018,2.69,3.46,3.74,'concrete',BAND,'lr')
        for x in (4.35,9.26,length-.31):
            w.box(x-.26,x+.26,-.03,.49,-1.15,3.46,'brick',BRICK,'du')
            for z in (.71,2.64):
                w.box(x-.275,x+.275,-.045,.505,z,z+.16,'stone',BAND,'du')
        if not lod:
            for x in (2.46,7.42,12.56):
                w.box(x-.17,x+.17,1.22,1.56,3.40,3.49,'lit_glass','#ffefc6')
    if edge==2:
        # Solid projecting lift bay. Its narrow centre follows the
        # rooflight and rises to a shallow pediment.
        c=length/2
        w.box(c-1.21,c+1.21,-.23,.04,-1.18,8.17,'brick',BRICK,'bdu')
        w.poly([(c-1.21,-.23,8.17),(c+1.21,-.23,8.17),(c,-.23,9.12)],'brick',BRICK)
        for z in (.04,3.05,4.38,6.47):
            w.box(c-1.225,c+1.225,-.26,-.005,z,z+.16,'stone',BAND,'b')
        for s in (-1,1):
            x=c+s*1.14
            w.box(x-.055,x+.055,-.25,-.21,5.78,6.47,'stone',BAND,'bdu')
            w.tube((c,-.25,9.12),(c+s*1.29,-.25,8.13),.076,n=6,color=CAP)
    if edge==1:
        # The stair bow is absent from the survey ring. Keep the wall on
        # the record and express the curve with its projecting stonework.
        curve=[(length/2+1.64*math.sin(t),-.42*math.cos(t)-.06)
               for t in [math.pi*(j/10-.5) for j in range(11)]]
        for a,b in zip(curve,curve[1:]):
            w.poly([(*a,-1.12),(*b,-1.12),(*b,8.13),(*a,8.13)],'brick',BRICK)
        w.poly([(*a,8.13) for a in curve],'roof_membrane','#eeeae1')
        for z in (.75,3.05,4.4,8.12):
            pts=[(length/2+1.64*math.sin(t),-.42*math.cos(t)-.09,z)
                 for t in [math.pi*(j/10-.5) for j in range(11)]]
            for a,b in zip(pts,pts[1:]):
                if lod:
                    w.poly([(*a[:2],z-.08),(*b[:2],z-.08),(*b[:2],z+.08),(*a[:2],z+.08)],'stone',BAND)
                else:
                    w.tube(a,b,.095,n=5,color=BAND if z<8 else CAP,caps=False)
    if not lod and edge in (5,6,7):
        x=length/2+1.53
        w.box(x-.06,x+.06,-.16,-.016,.09,8.14,'metal',CAP)
        for z in (.48,3.55,7.6):
            w.box(x-.09,x+.09,-.19,.02,z,z+.05,'metal',SASH)


def arcade_walk(m):
    # Finished levels in mm, south to north in the rotated office frame.
    # Both exposed edges clear the supplied terrain by 8 mm. The first
    # 20 cm at the door are level, then blend into the longitudinal fall.
    xs=(4.1,4.3,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19.3)
    sections=(
        (-18.35,(40,40,41,43,44,46,47,55,69,78,90,102,111,110,95,79,61)),
        (-17.00,(40,40,30,23,22,24,25,34,48,62,74,88,100,97,85,71,54)),
        (-15.65,(40,40,30,18,10, 5, 5,17,32,45,62,76,89,87,75,63,48)),
    )
    rows=[[(x,y,z/1000) for x,z in zip(xs,levels)] for y,levels in sections]
    for south,north in zip(rows,rows[1:]):
        for a,b,c,d in zip(south,south[1:],north[1:],north):
            for triangle in ((a,b,c),(a,c,d)):
                m.poly(triangle,'concrete','#aba093')
    # Close the apron below grade along the open south and east edges.
    for edge in (rows[0],[row[-1] for row in rows]):
        for a,b in zip(edge,edge[1:]):
            m.poly([(*a[:2],-1.16),(*b[:2],-1.16),b,a],'concrete','#948b81')


def build(b,lod,m,pieces):
    ring=b['ring']
    for e,(a,c) in enumerate(zip(ring,ring[1:]+ring[:1])):
        w=Mesh()
        wall(w,math.dist(a,c),e,lod)
        m.add(w,(*a,0),math.atan2(c[1]-a[1],c[0]-a[0]))
    m.poly([(*p,8.07) for p in ring],'roof_membrane','#eeeae1')
    roof=Mesh()
    # Arcade under the southeast upper floor. Continue the pavilion
    # wall behind the recessed corner, with the walk inside edge 4.
    # The leasing photo shows glazing over masonry opposite the walk.
    # The mat turns west beneath the overhang beside the stair tower.
    entry=Mesh()
    wall(entry,2.68,'return',lod)
    roof.add(entry,(4.10,-18.34,0),math.pi/2)
    arcade_walk(roof)
    # Rows stop around the central service court and at the skylight.
    for j in range(14):
        y=-14.45+j*2.27
        if j==0:
            spans=[(-17,-5),(5,17)]
        elif j<=3:
            spans=[(-17,-1.8),(1.8,17)]
        elif j<=9:
            spans=[(-17,-9),(8,17)]
        elif j==13:
            spans=[(-17,3)]
        else:
            spans=[(-17,17)]
        for a,c in spans:
            n=round((c-a)/1.14) if not lod else 1
            step=(c-a)/n
            for k in range(n):
                left=a+k*step
                roof.extrude([(y,8.085),(y+1.88,8.186),(y+1.88,8.24),(y,8.139)],
                             left,left+step-.043,'metal_panel','#a39e96' if k%3 else '#aba59a')
            if not lod:
                roof.box(a,c-.06,y+1.41,y+1.5,8.055,8.18,'metal',CAP,'du')
    roof.box(-4.4,.8,-6.4,-2.72,8,11.09,'metal_panel','#8b8780','d')
    roof.box(-4.49,.89,-6.5,-2.63,11.06,11.17,'roof_membrane','#d9d8d0')
    if not lod:
        for j in range(11):
            roof.box(-4.01,.35,-6.52,-6.36,8.46+.18*j,8.56+.18*j,'metal',CAP)
    for x,y in ((-2,4.25),(1,-1),(-1,1),(7,16.8),(10,16.2)):
        roof.box(x-.64,x+.64,y-.52,y+.52,8.03,8.65,'metal_panel','#aeada6','d')
        if not lod:
            roof.tube((x,y,8.64),(x,y,8.69),.37,n=12,color=CAP)
    # South raised rooflight on a continuous curb.
    roof.box(-1.14,1.14,-26.08,-12.46,8.01,8.48,'metal',CAP,'d')
    light=Mesh()
    for s in (-1,1):
        light.extrude([(0,9.09),(s*1.13,8.43),(s*1.13,8.52),(0,9.18)],12.45,26.09,'glass',GLASS)
        if not lod:
            for j in range(10):
                x=12.48+j*1.51
                light.tube((x,0,9.18),(x,s*1.13,8.52),.043,n=5,color=SASH)
    for x in (12.48,26.06):
        cap=[(x,-1.13,8.46),(x,1.13,8.46),(x,0,9.15)]
        light.poly(cap if x>20 else cap[::-1],'glass',GLASS)
    roof.add(light,yaw=-math.pi/2)
    m.add(roof,yaw=math.radians(-5.1))
