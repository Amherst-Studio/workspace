"""Federal house and carriage range.
MEASURED gables, shallow rear slope, chimney groups and projecting entry.
FOUND clapboard, slate, porches, garage (Amherst card 1338).
FOUND five upper sashes, yellow leaf, fanlight and blue-grey front on card.
INFERRED carriage doors toward the drive. MADE UP return and back openings.
"""
from math import pi, radians
from mesh import Mesh

NAME = 'cloud_toa_16236'
IDS = ['toa-16236']


def plane(m, points, colour, trim, slot='roof_slate', edges=None, depth=.16):
    """Planar roof face with an underside and fascia along its exposed edges."""
    low = [(x, y, z-depth) for x, y, z in points]
    m.poly(points, slot, colour)
    m.poly(low[::-1], 'wood', trim)
    for j in range(len(points)) if edges is None else edges:
        m.poly([low[j-1], low[j], points[j], points[j-1]], 'wood', trim)


def flue(m, x, y, z, h, w=.71, d=.66, brick='#965846'):
    m.box(x-w/2, x+w/2, y-d/2, y+d/2, z, h-.12, 'brick', brick, 'du')
    m.box(x-w/2-.07, x+w/2+.07, y-d/2-.07, y+d/2+.07, h-.12, h, 'stone', '#817b71')
    m.box(x-.15, x+.15, y-.14, y+.14, h, h+.14, 'brick', '#693d2d', 'd')


def face(m, lod, side, line, start, end, height, openings, siding, trim, *,
         material='clapboard', base=.33, sill='#8b8275', grid=(3, 4), detail=None,
         peak=None, corners=True, glass='#344956', solid=False, lamps=True, panelled=False):
    """A wall in compass coordinates. Stations increase east or north.
    Each opening gives station, sill, width, height and optional joinery.
    The detail callback works from the left jamb of the elevation, looking in.
    """
    w = end-start
    origin, angle = {'S': ((start, line, 0), 0), 'E': ((line, start, 0), pi/2),
                     'N': ((end, line, 0), pi), 'W': ((line, end, 0), -pi/2)}[side]
    def station(u):
        return u-start if side in 'SE' else end-u

    f = Mesh()
    def panel(l, r, z, t, depth, slot, colour):
        if r-l > .001 and t-z > .001:
            f.poly([(l,depth,z), (r,depth,z), (r,depth,t), (l,depth,t)], slot, colour)

    bays = []
    for u,z,width,h,*extra in openings:
        x = station(u)
        bays.append((z, z+h, x-width/2, x+width/2, extra[0] if extra else grid))
    cuts = sorted({0, w, *(a for _,_,l,r,_ in bays for a in (l,r))})
    for a,b in zip(cuts, cuts[1:]):
        bottom = -1.2
        for z,t,l,r,kind in sorted(bays, key=lambda q:q[0]):
            if l < (a+b)/2 < r:
                assert 0 <= l < r <= w and bottom <= z, (side, line, l, r, z)
                panel(a,b,bottom,min(base,z),0,'stone',sill)
                panel(a,b,max(base,bottom),z,0,material,siding)
                bottom = t
        panel(a,b,bottom,base,0,'stone',sill)
        panel(a,b,max(bottom,base),height,0,material,siding)
    if peak:
        u,h = peak
        f.poly([(0,0,height), (w,0,height), (station(u),0,h)],material,siding)
    if corners and not lod:
        for a in (0,w-.115):
            f.box(a,a+.115,-.044,.008,base,height-.06,'wood',trim,'bdulr')
    for z,t,l,r,kind in bays:
        x = (l+r)/2
        door = isinstance(kind,str)
        colour = kind if door else glass
        if lod:
            panel(l-.08,r+.08,z-.07,t+.105,-.012,'wood',trim)
            panel(l+.036,r-.036,z,t,-.025,'wood' if door else 'glass',colour)
            continue
        panel(l,r,z,t,.105,'wood' if door else 'glass',colour)
        for a in (l,r):
            f.box(a-.055,a+.055,-.05,.115,z,t,'wood',trim,'bud')
        f.box(l-.094,r+.094,-.09,.117,t,t+.105,'wood',trim,'b')
        f.box(l-.08,r+.08,-.145,.125,z-.07,z,'stone' if door else 'wood',
              sill if door else trim,'b')
        if door:
            if r-l > 2:
                for j in range(1,5):
                    y = z+(t-z)*j/5
                    f.box(l+.055,r-.055,.081,.106,y-.012,y+.012,'metal','#49494a','b')
                if solid:
                    continue
                for j in range(round((r-l)/.82)):
                    a = l+.1+j*(r-l)/round((r-l)/.82)
                    panel(a,a+(r-l)/round((r-l)/.82)-.2,t-.77,t-.53,.076,'glass',glass)
                continue
            if panelled:
                continue
            panel(l+.13,r-.13,z+1.04,t-.15,.07,'glass',glass)
            for a in ([x-.135,x+.135] if solid else [x]):
                f.box(a-.018,a+.018,.03,.073,z+1.04,t-.15,'wood',trim,'b')
            for y in ([z+1.04,z+1.34,z+1.64,t-.15] if solid else (z+1.04,(z+t+.89)/2,t-.15)):
                f.box(l+.11,r-.11,.01,.078,y-.02,y+.02,'wood',trim,'b')
            for a,b in ((l+.11,x-.04),(x+.04,r-.11)):
                f.box(a,b,.065,.103,z+.15,z+.89,'wood',kind,'b')
            f.tube((r-.135,.1,z+.96),(r-.135,-.026,z+.96),.041,n=8,slot='metal',color='#bc9254')
            if not lamps:
                continue
            a = l-.29
            f.box(a-.086,a+.086,-.18,0,z+1.55,z+1.8,'lit_glass','#ffdfa2','b')
            for y in (z+1.52,z+1.8):
                f.box(a-.11,a+.11,-.21,.01,y,y+.044,'metal','#363831','b')
        else:
            nx,ny = kind
            for j in range(1,nx):
                a = l+(r-l)*j/nx
                f.box(a-.014,a+.014,.061,.107,z,t,'wood',trim,'bud')
            for j in range(1,ny):
                y = z+(t-z)*j/ny
                k = .034 if j*2 == ny else .012
                f.box(l+.055,r-.055,.032,.098,y-k,y+k,'wood',trim,'blr')
            f.box(l-.114,r+.114,-.117,.018,t+.105,t+.14,'wood',trim,'b')
    if detail:
        detail(f, station)
    m.add(f,origin,angle)


def build(b,lod,m,pieces):
    wall = '#a3afa2'
    ivory = '#f1ead9'
    slate = '#787979'
    green = '#28473d'
    def elevation(*args, **kw):
        face(m,lod,*args,wall,ivory,**kw)

    # Principal block. The carriage range has a parallel ridge across the yard.
    for a,c,y0,y1,r,h,e in [(11.91,19.08,-5.47,7.11,15.54,8.19,5.91),
                             (-18.15,-7.45,-10.02,.94,-12.89,8.12,4.57)]:
        s,n = y0-.29,y1+.29
        plane(m,[(a-.27,s,e-.19),(r,s,h),(r,n,h),(a-.27,n,e-.19)],slate,ivory,edges=[0,1,3])
        plane(m,[(r,s,h),(c+.27,s,e-.19),(c+.27,n,e-.19),(r,n,h)],slate,ivory,edges=[1,2,3])
    def fan(f,at):
        # Half-round attic sash under the rake, with radiating muntins.
        from math import sin, cos
        x = at(15.68)
        arc = [(x+.62*cos(j*pi/12),-.032,6.23+.62*sin(j*pi/12)) for j in range(13)]
        f.poly(arc,'glass','#38434d')
        if not lod:
            for a,c in zip(arc,arc[1:]+arc[:1]):
                f.tube(a,c,.05,n=5,slot='wood',color=ivory)
            for j in (3,6,9):
                f.tube((x,-.05,6.23),arc[j],.018,n=5,slot='wood',color=ivory)
    for side,y in [('S',-5.47),('N',7.11)]:
        elevation(side,y,11.91,19.08,5.88,
                  [(x,z,.96,1.59) for x in (13.46,17.62) for z in (1,3.79)],
                  peak=(15.54,8.1),detail=fan)
    elevation('W',11.91,-5.47,7.11,5.88,[(6.04,3.72,.81,1.46)])
    def pilasters(f,at):
        from math import cos, sin
        for u in (-5.31,-.59,2.33,6.96):
            x=at(u)
            f.box(x-.121,x+.121,-.105,.01,.41,5.62,'wood',ivory,'b')
            for z in (.39,5.62):
                f.box(x-.17,x+.17,-.143,.02,z,z+.129,'wood',ivory,'b')
        f.box(-.08,12.66,-.201,.015,5.7,5.82,'wood',ivory,'b')
        x=at(.87)
        for a in (x-.679,x+.679):
            f.box(a-.12,a+.12,-.165,.02,.43,3.29,'wood',ivory,'b')
        f.box(x-.569,x+.569,-.129,.01,2.57,3.28,'wood',ivory,'b')
        arc=[(x+.505*cos(j*pi/14),-.14,2.631+.495*sin(j*pi/14)) for j in range(15)]
        f.poly(arc,'glass','#394344')
        if lod:return
        for j in (2,4,7,10,12):
            f.tube((x,-.16,2.63),arc[j],.018,n=5,slot='wood',color=ivory)
        f.tube(arc[4],arc[10],.01,n=4,slot='wood',color=ivory)
        for z,t in ((.59,1.06),(1.17,1.95),(2.06,2.39)):
            for a in (x-.393,x+.052):
                f.box(a,a+.341,.064,.102,z,t,'wood','#e7d597','b')
        f.tube((x-.41,.088,1.46),(x-.41,-.061,1.46),.048,n=8,slot='metal',color='#654828')
        for x in (.19,12.4):
            f.tube((x,-.143,.12),(x,-.143,5.74),.052,n=6,slot='metal',color=ivory)
    elevation('E',19.08,-5.47,7.11,5.89,
              [(y,z,.98,1.69) for y in (-3.79,-2.08,3.79,5.48) for z in (1.31,3.79)]
              +[(.87,3.79,.98,1.69),(.87,.43,1.11,2.13,'#e3d193')],detail=pilasters,grid=(3,5),lamps=False,panelled=True)
    # Two column portico with a recessed pediment and deep cornice.
    m.box(19.05,20.85,-1.02,2.86,-1.17,.42,'stone','#948f83','ld')
    for j in range(6):
        m.box(20.85+j*.31,21.16+j*.31,-.25,2.09,-1.19,.26-j*.17,'stone','#a6a194','ld')
    for y in (-.69,2.43):
        m.tube((20.55,y,.54),(20.55,y,3.25),.135,.109,n=6 if lod else 16,slot='wood',color=ivory)
        for z in (.42,3.25):
            m.box(20.37,20.73,y-.18,y+.18,z,z+.12,'wood',ivory)
    for k in range(3):
        m.box(19.07,20.83+.068*k,-1.04-.05*k,2.88+.05*k,3.37+.102*k,3.472+.102*k,
              'wood',ivory,'l'+('d' if k else ''))
    for a,c,h1,h2 in [(-1.24,.92,3.67,4.52),(.92,3.08,4.52,3.67)]:
        plane(m,[(19.05,a,h1),(21.08,a,h1),(21.08,c,h2),(19.05,c,h2)],slate,ivory)
    m.poly([(20.87,-1.17,3.66),(20.87,3.01,3.66),(20.87,.92,4.47)],'wood',wall)
    # Ell with a south gallery and a lower catslide into the rear kitchen.
    for a,c,profile in [(5.86,12.04,[(-5.74,3.12),(-3.72,3.72),(-3.72,5.52),(-.75,7.04),(5.35,3.04)]),
                         (3.08,5.98,[(-5.74,3.12),(-3.52,3.79),(1.45,5.74),(5.35,3.04)]),
                         (-2.78,3.19,[(-3.2,2.59),(1.48,5.72),(5.35,3.08)]),
                         (-12.79,-2.61,[(-3.17,2.56),(.71,4.87),(9.74,3.92)])]:
        for (y,z),(v,t) in zip(profile,profile[1:]):
            if y == v:
                continue
            plane(m,[(a,y,z),(c,y,z),(c,v,t),(a,v,t)],slate,ivory,edges=[0,1,2])
        for x,sign in [(a,-1),(c,1)]:
            x -= sign*.17
            floor = 3.84 if a < -10 else 2.47
            verts=[(x,profile[0][0],floor),(x,profile[-1][0],floor)]+[(x,y,z-.09) for y,z in profile[::-1]]
            if a < -10:
                verts=[(x,.7,3.84),(x,9.45,3.84),(x,9.45,3.88),(x,.7,4.78)]
            m.poly(verts[::sign],'clapboard',wall)
    elevation('S',-3.7,6.03,11.91,5.47,[(x,3.99,.91,1.15) for x in (7.01,8.96,10.81)])
    elevation('S',-5.47,4.01,11.91,3.09,[(5.15,.36,1,2.09,green)]+[(x,.84,1.06,1.66) for x in (6.87,8.31,9.75,11.16)])
    elevation('W',4.01,-5.47,-2.88,3.25,[(-4.5,.82,.91,1.51)])
    elevation('S',-2.88,-7.45,4.01,2.72,[(x,.88,1.17,1.4) for x in (-6.12,-3.95,-1.84,2.78)]+[(.54,.31,1.01,2.12,green)])
    elevation('N',5.09,-2.9,11.91,3.11,[(x,1.12,1.28,1.29) for x in (-1.67,.14,3.34,7.54,10.48)]+[(5.45,.52,.98,2.12,green)])
    elevation('N',9.45,-12.55,-2.9,3.98,[(x,1.21,1.4,1.62) for x in (-10.64,-7.85,-4.97)])
    elevation('E',-2.9,5.09,9.45,3.96,[(7.01,1.22,1.56,1.61)])
    elevation('W',-12.55,.94,9.45,3.96,[(y,1.22,1.17,1.48) for y in (2.47,5.36,7.98)])
    for x,y,z in [(5.15,-5.47,.36),(.54,-2.88,.31)]:
        for j in range(4):
            a=y+(.32*j if y>0 else -.32*(j+1))
            m.box(x-.79,x+.79,a,a+.32,-1.13,z-.04-.17*j,'stone','#9c9387','d')
    # Raised kitchen deck, open between the centre newels.
    m.box(2.7,8.1,5.075,7.26,.28,.507,'wood','#977458')
    for x in (2.83,4.67,6.23,7.95):
        m.box(x-.074,x+.074,7.01,7.16,-.62,1.47,'wood',ivory)
    for l,r in ((2.83,4.67),(6.23,7.95)):
        m.box(l,r,7,7.17,1.39,1.46,'wood',ivory)
        if not lod:
            for j in range(1,11):
                x=l+(r-l)*j/11
                m.box(x-.022,x+.022,7.06,7.11,.5,1.39,'wood',ivory,'du')
    for j in range(4):
        m.box(4.73,6.17,7.26+j*.31,7.57+j*.31,-.54,.345-j*.16,'wood','#937359','bd')
    for side,y in [('N',.94),('S',-10.02)]:
        f=Mesh()
        f.box(-.62,.62,-.062,0,5.19,6.96,'wood',green,'b')
        for x in (-.67,.67):
            f.box(x-.05,x+.05,-.12,.02,5.19,6.98,'wood',ivory,'b')
        for z in (5.1,6.98):
            f.box(-.76,.76,-.136,.01,z,z+.09,'wood',ivory,'b')
        for z in (5.39,6.68):
            f.box(-.58,.58,-.083,-.062,z,z+.115,'wood','#527062','b')
        m.add(f,(-13,y,0),pi if side=='N' else 0)
    # Garage fronts face the north drive. Narrow hayloft openings at both ends.
    elevation('N',.94,-18.15,-7.45,4.56,[(-16.39,.03,2.76,2.59,green),(-13.61,.33,.9,2.09,green)],
              peak=(-12.89,8.06))
    elevation('S',-10.02,-18.15,-7.45,4.56,[(x,.91,1.02,1.51) for x in (-16.84,-14.25,-11.45,-8.88)],
              peak=(-12.89,8.06))
    elevation('W',-18.15,-10.02,.94,4.56,[(y,1.32,1.4,1.22) for y in (-8.4,-5.17,-1.67)])
    elevation('E',-7.45,-10.02,.94,4.56,[(y,.86,1.07,1.51) for y in (-8.66,-6.19,-4.23)])
    for x,y,z,h in [(13.12,4.26,6.12,9.4),(12.94,-2.67,6.05,9.37),(.38,-.38,3.8,7.09)]:
        flue(m,x,y,z,h,.86,.95)
