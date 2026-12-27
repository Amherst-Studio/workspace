"""Office ell. B24 parallel gables, town card 7452 porch and cream sash. South deck and east bays inferred."""
NAME = 'south_amherst_15272'
IDS = ['toa-15272']

import math
from mesh import Mesh


def build(b, lod, m, pieces):
    house = Mesh()
    box = house.box
    quarter = math.pi / 2

    def elevation(x, y, turn, length, height, openings, material, color, sill=-1.2):
        """Cut the wall around the scheduled lights, in metres along the face."""
        face = Mesh()
        f = face.box
        if lod:
            f(0, length, 0, .1, sill, height, material, color, skip='blr')
            for a, c, z, h, kind in openings:
                face.poly([(a,-.02,z),(c,-.02,z),(c,-.02,h),(a,-.02,h)], 'glass', glass)
            house.add(face, (x, y, 0), turn * quarter)
            return
        edges = sorted({0, length, *[u for left, right, *_ in openings for u in (left, right)]})
        for a, c in zip(edges, edges[1:]):
            z = sill
            for left, right, bottom, head, *_ in sorted(openings, key=lambda r: r[2]):
                if left <= a and c <= right:
                    if bottom > z:
                        f(a, c, 0, .16, z, bottom, material, color, skip='blr')
                    z = head
            if height > z:
                f(a, c, 0, .16, z, height, material, color, skip='blr')
        for a, c, z, h, kind in openings:
            center = (a + c) / 2
            door = kind == 'door'
            f(a, c, .13, .17, z, h, 'glass', glass)
            for u in (a, c):
                f(u-.045, u+.045, -.055, .135, z, h, 'paint', trim)
            f(a-.08, c+.08, -.095, .14, z-.06, z+.025, 'concrete' if door else 'paint', trim)
            f(a-.07, c+.07, -.075, .14, h-.04, h+.09, 'paint', trim)
            if door:
                f(a+.045, c-.045, .03, .12, z+.03, z+.35, 'paint', leaf)
                f(a+.04, c-.04, .02, .12, z+.95, z+1.05, 'paint', leaf)
                f(c-.17, c-.14, -.08, .03, z+.92, z+1.24, 'metal', '#c5ad76')
                f(c-.36, c-.06, .01, .125, h-.15, h-.055, 'metal', '#787571')
                f(a-.06, c+.06, -.39, .01, -1.15, z-.05, 'concrete', '#a19c90')
                f(a-.32, a-.14, -.19, 0, h-.33, h-.04, 'lit_glass', '#f4ddb0')
                f(a-.36, a-.10, -.22, .01, h-.04, h+.025, 'metal', '#45413b')
            else:
                mid = (z+h)/2
                f(a,c,.018,.13,mid-.039,mid+.039,'paint',trim)
                for u in (a+(c-a)/3, c-(c-a)/3):
                    f(u-.014,u+.014,.06,.125,z+.03,h-.04,'paint',trim)
                for v in ((z+mid)/2,(mid+h)/2):
                    f(a,c,.042,.11,v-.016,v+.016,'paint',trim)
        house.add(face, (x, y, 0), turn * quarter)

    trim, glass, leaf = '#eddfc6', '#39424a', '#e2d5bb'
    wall = ('clapboard','#d9cabf')

    def sash(centers,z):
        return [(u-.46,u+.46,z,z+1.32,'sash') for u in centers]

    # The upper floor projects over the north gallery.
    elevation(9.58,8.03,2,14.12,5.58,sash([1.48,4.23,7.05,9.8,12.65],3.51),*wall,sill=2.8)
    elevation(9.58,6.52,2,14.12,2.81,
              sash([1.48,5.55,8.56,12.65],.87)+[(3.45,4.5,.29,2.45,'door'),
                                                    (9.85,10.9,.29,2.45,'door')],*wall)
    box(-4.54,9.58,6.51,8.04,2.65,2.82,'wood',trim)
    box(-4.58,9.62,6.48,8.2,-.5,.225,'concrete','#b6ac96')
    for x in (-4.37,-2.01,1.08,3.84,6.94,9.43):
        box(x-.096,x+.096,7.74,7.94,.225,2.65,'wood',trim)
        if not lod:
            for z in (.23,2.51):
                box(x-.145,x+.145,7.70,7.98,z,z+.12,'wood','#ddcbb0')
    for x,turn,base in [(-4.54,-1,8.03),(9.58,1,-6.63)]:
        if turn == 1:
            elevation(x,base,turn,13.15,5.58,sash([2,5,8.14,11.15],.89)+
                      sash([2,5,8.14,11.15],3.51),*wall)
            elevation(x,6.52,turn,1.51,5.58,[],*wall,sill=2.81)
        else:
            elevation(x,6.52,turn,4.76,5.58,sash([2.62],.89)+sash([1.35,3.86],3.51),*wall)
            elevation(x,8.03,turn,1.51,5.58,[],*wall,sill=2.81)
        house.poly([(x,y,z) for y,z in ([(-6.63,5.58),(8.03,5.58),(.62,10.51)][::turn])],*wall)
        if not lod:
            house.tube((x, .55, 7.3),(x+turn*.12,.55,7.3),.53,n=24,color=trim)
            house.tube((x+turn*.12,.55,7.3),(x+turn*.15,.55,7.3),.42,n=24,color=glass)
            box(x-.18,x+.18,.52,.58,6.87,7.73,'paint',trim)
            box(x-.18,x+.18,.13,.97,7.27,7.33,'paint',trim)
    elevation(-4.54,1.76,2,7.48,5.61,[(.85,1.89,.27,2.4,'door')]+
              sash([3.85,6.26],.88)+sash([1.39,3.85,6.26],3.5),*wall)
    elevation(-12.02,1.76,-1,8.39,5.61,sash([1.86,5.98],.84)+sash([1.86,5.98],3.51),*wall)
    elevation(-12.02,-6.63,0,21.6,5.58,sash([1.32,4.2,11.2,14,16.8,20],.83)+
              sash([1.32,4.2,7.88,11.2,14,16.8,20],3.51)+[(7.38,8.41,.28,2.41,'door')],*wall)
    house.extrude([(-6.63,5.60),(1.76,5.60),(-2.54,8.35)],-12.02,-4.54,*wall)
    for a,c,l,r,y,h in [(-4.83,9.9,-6.96,8.32,.62,10.69),
                         (-12.32,-4.55,-6.96,2.05,-2.54,8.53)]:
        house.extrude([(l,5.32),(y,h-.19),(r,5.32),(r,5.51),(y,h),(l,5.51)],
                      a,c,'roof_asphalt','#67594e')
        for v in (l,r):
            box(a+.04,c-.04,v-.076,v+.076,5.22,5.4,'paint',trim)
    # Deck follows the mapped narrow south landing.
    box(-4.81,-3.36,-9.62,-6.61,-.42,.22,'wood','#998168')
    for j in range(3):
        box(-4.8,-3.37,-9.92-.3*j,-9.62-.3*j,-.72,.06-.16*j,'wood','#a48d72')
    for x in (-4.75,-3.41):
        box(x-.05,x+.05,-9.61,-6.65,1.11,1.18,'wood',trim)
        for j in range(3 if lod else 15):
            y = -9.54+2.79*j/(2 if lod else 14)
            box(x-.035,x+.035,y-.035,y+.035,.22,1.11,'wood',trim)
    if not lod:
        for x in (-1.55,2.25):
            house.extrude([(4,8.34),(5.25,7.48),(5.25,7.71),(4,8.55)],x,x+1.05,'metal','#514d48')
            house.extrude([(4.08,8.47),(5.17,7.73),(5.17,7.80),(4.08,8.54)],x+.07,x+.98,'glass','#77838c')
        for x,y in ((-11.96,1.82),(-4.46,8.1),(9.5,8.1),(9.5,-6.71),(-11.97,-6.71)):
            box(x-.07,x+.07,y-.07,y+.07,-.48,5.4,'paint',trim)
    m.add(house,yaw=math.radians(-2.37))
