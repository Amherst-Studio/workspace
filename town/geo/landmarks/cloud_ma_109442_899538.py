"""Russell gable beside the gravel drive.
MEASURED B24: longitudinal roof, lower rear ridge and shallow north porch.
FOUND Homes.com 2023 exterior: paired projecting bay, returns, enclosed porch.
INFERRED west and south openings. See the research note for alignment limits.
"""
from math import pi
from mesh import Mesh

NAME = 'Russell enclosed sunporch'
IDS = ['ma-109442_899538']
SIDING, TRIM, SASH = '#e5ecf4', '#f1f0e5', '#c6d2d4'
ROOF, GLASS = '#61737a', '#243237'


def build(b, lod, m, pieces):
    h = Mesh()
    box = h.box

    def elevation(at, yaw, length, top, openings, base=.14):
        # Cut the clapboard into piers and spandrels, recess each sash.
        w = Mesh()
        def board(a, c, z, t):
            if c-a > .001 and t-z > .001:
                w.poly([(a,0,z),(c,0,z),(c,0,t),(a,0,t)], 'clapboard', SIDING)
        if base < .2:
            w.box(0,length,.012,.19,-.52,base,'concrete','#888478','ud')
        last = 0
        for x, sill, width, height in openings:
            l,r = x-width/2,x+width/2
            z = sill+height
            board(last,l,base,top)
            board(l,r,base,sill)
            board(l,r,z,top)
            last = r
            door = sill < .4
            if lod:
                w.poly([(l,0,sill),(r,0,sill),(r,0,z),(l,0,z)],'glass',GLASS)
                continue
            for a,c in [(l-.072,l+.045),(r-.045,r+.072)]:
                w.box(a,c,-.042,.135,sill-.035,z+.055,'paint','#d8e5ef')
            w.box(l+.045,r-.045,-.038,.14,z-.055,z+.055,'paint',TRIM)
            w.box(l-.09,r+.09,-.09,.14,sill-.05,sill+.032,'wood',SASH)
            w.box(l+.04,r-.04,.103,.135,sill+.03,z-.05,'glass',GLASS)
            w.box(l+.04,r-.04,.042,.104,sill+height*.49,sill+height*.49+.045,'wood',SASH)
            if door:
                for a in (l+.052,r-.142):
                    w.box(a,a+.09,.01,.1,sill+.03,z-.045,'wood',TRIM)
                w.box(l+.115,r-.115,.02,.09,sill+.04,sill+.9,'wood',SIDING)
                w.box(r-.18,r-.14,-.055,.025,sill+.9,sill+1.09,'metal','#484439')
        board(last,length,base,top)
        if not lod:
            for a in (0,length-.085):
                w.box(a,a+.085,-.025,.01,base,top-.16,'paint',TRIM)
            w.box(.012,length-.012,-.048,.01,top-.16,top-.017,'wood',TRIM)
        h.add(w,(*at,0),yaw)

    def sash(x,z=.92): return x,z,.82,1.53

    # The two rows on the long elevation do not share the same centres.
    def long_wall(x,y,angle,width,lower,upper):
        elevation((x,y),angle,width,3.02,lower)
        elevation((x,y),angle,width,5.94,upper,3.02)
    long_wall(3.77,-3.82,pi/2,7.24,[sash(4.04),sash(6.12)],
              [sash(1.22,3.78),sash(4.92,3.78)])
    long_wall(-4.13,3.42,-pi/2,7.24,[sash(1.4),sash(5.8)],
              [sash(1.4,3.78),sash(5.8,3.78)])
    elevation((3.77,3.42),pi,7.90,5.94,[sash(1.88,3.87),sash(5.51,3.87)],2.84)
    elevation((-4.13,-3.82),0,7.9,5.94,[sash(.79),sash(7.3)])
    for x,y,a in [(3.76,-7.68,pi/2),(-2.55,-3.82,-pi/2)]:
        elevation((x,y),a,3.86,3.1,[sash(1.79)])
        elevation((x,y),a,3.86,5.54,[sash(1.81,3.7)],3.1)
    elevation((-2.55,-7.68),0,6.31,5.54,[sash(1.25),sash(4.95)])

    def gable(left,right,peak,y0,y1,eave,ridge):
        for y,sign in [(y0,-1),(y1,1)]:
            tri=[(left,y,eave-.02),(right,y,eave-.02),(peak,y,ridge)]
            h.poly(tri[::(-sign)],'clapboard',SIDING)
            if not lod:
                for x in (left,right):
                    box(x-.12,x+.19,y-.21,y+.21,eave-.14,eave,'wood',TRIM)
        for a,c,u,v in [(left-.18,peak,eave-.13,ridge),(peak,right+.18,ridge,eave-.13)]:
            p=[(a,y0-(1.18 if ridge>8 else .17),u),(c,y0-(1.18 if ridge>8 else .17),v),(c,y1+.17,v),(a,y1+.17,u)]
            h.poly(p,'roof_asphalt',ROOF)
            q=[(x,y,z-.14) for x,y,z in p]
            h.poly(q[::-1],'wood',TRIM)
            for i in (0,1,2,3):
                j=(i+1)%4
                h.poly([q[i],q[j],p[j],p[i]],'paint',TRIM)
    gable(-4.13,3.77,.65,-3.82,3.42,5.94,8.75)
    gable(-2.55,3.76,1.04,-7.68,-3.82,5.54,7.66)
    for y in (3.42,-7.68):
        z=6.6 if y>0 else 6.03
        box(-.02,.72,y-.05,y+.05,z,z+1.08,'wood',TRIM)
        box(.05,.65,y-.061,y+.061,z+.09,z+.99,'glass',GLASS)
    box(.09,.58,-3.17,-2.65,8.25,9.16,'brick','#795445')
    box(.045,.625,-3.21,-2.61,9.16,9.25,'stone','#534e45')

    # Enclosed front porch with a narrow screen door between unequal groups.
    elevation((3.77,7.09),pi,7.90,2.91,
              [sash(.91),sash(2.13),sash(3.35),(4.82,.17,1,2.17),sash(6.13),sash(7.13)])
    elevation((3.77,3.42),pi/2,3.67,2.91,[sash(1.89)])
    elevation((-4.13,7.09),-pi/2,3.67,2.91,[sash(1.74)])
    box(-1.68,-.42,7.06,8.05,-.19,.166,'concrete','#88867d')
    a,b,c,d=(-4.34,3.4,3), (3.99,3.4,3),(3.99,7.28,3),(-4.34,7.28,3)
    l,r=(-2.1,3.4,3.62),(1.76,3.4,3.62)
    for p in ([a,l,d],[d,l,r,c],[c,r,b]):
        h.poly(p,'roof_asphalt','#505655')
    box(-4.34,3.99,3.39,7.28,2.86,2.995,'wood',TRIM)

    # Shallow cantilevered dining bay on the drive.
    elevation((4.29,-3.54),pi/2,2.35,2.84,
              [(.65,.81,.81,1.71),(1.7,.81,.81,1.71)],.58)
    for y in (-3.54,-1.19):
        box(3.76,4.28,y-.033,y+.033,.58,2.84,'clapboard',SIDING)
    h.extrude([(-3.54,2.84),(-1.19,2.84),(-2.365,3.39)],3.74,4.44,'roof_asphalt',ROOF)
    box(3.76,4.3,-3.56,-1.17,.52,.61,'wood',TRIM)
    if not lod:
        for y in (-3.54,-1.19):
            h.tube((4.45,y,2.86),(4.45,-2.365,3.41),.066,n=4,color=TRIM)
        box(4.29,4.46,-3.58,-1.15,2.77,2.83,'wood',TRIM)
        for z in (.36,.79):
            box(-1.39,-.71,7.074,7.083,z,z+.036,'paint',SASH)
        box(-1.45,-.65,7.085,7.115,1.03,1.09,'wood',TRIM)
        for y in (-3.29,-1.43):
            h.tube((3.76,y,.18),(4.24,y,.55),.061,n=4,color=TRIM)
        box(3.77,3.92,2.75,3.02,.49,.79,'metal','#7d8281')
        box(3.8,3.84,2.86,2.9,-.28,.5,'metal','#787976')
        for x in (-4.16,3.8):
            box(x-.055,x+.055,-3.85,3.48,5.76,5.86,'metal',TRIM)
        box(3.74,3.81,3.39,3.46,3.56,5.79,'metal',SASH)
    m.add(h,yaw=.286)
