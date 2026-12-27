"""Potwine Lane Cape with attached north wing and rear solar array.

MEASURED: principal ridge, stepped north ridges, two south cross gables.
FOUND: MassGIS 2025 shows the north drive, rear deck and solar bank.
INFERRED: north entry where the survey stairs meet the front.
MADE UP: sash counts, wall colour, doors and deck rail. LOOKS UNPROVEN.
"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "landmarks"), str(ROOT / "engine")]
from old_campus_common import W, bx, face, lamp, turned, uv, wall
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
from roofs import TH, _Wing, _emit, _envelope, _rect_poly

NAME = "Potwine Lane Cape residence"
IDS = ["toa-631"]
ANGLE = -4.22
SIDING = "#c6b49b"
TRIM = "#ede4d4"
ROOF = "#6e6c66"


def wing(rect, planes):
    return _Wing(_rect_poly(rect,(.31,)*4),[(a,b,c-TH) for a,b,c in planes])


def draw(m, record, lod, pieces):
    ring = uv(record["ring"], ANGLE)
    wings = [
        wing((-7.59,10.98,-7.13,4.89),[(0,.91,10.42),(-.023,-.95,6.92)]),
        wing((-10.19,-.79,5.99,13.82),[(1.05,0,14.39),(-1.02,0,3.05)]),
        wing((-7.27,-.79,.80,6.00),[(1.00,0,11.33),(-1.02,0,2.92)]),
        wing((-7.59,-.92,-10.95,-3.85),[(1.08,0,11.22),(-1.03,0,2.65)]),
        wing((2.81,9.46,-11.65,-5.35),[(.61,0,1.67),(-1.00,0,12.96)]),
        wing((1.43,4.69,-10.99,-6.22),[(0,.37,7.61)]),
    ]
    eave = 1.92
    _emit(m,wings,ring,{"z":eave},dict(to=lambda x,y,z:(x,y,z),slot="roof_asphalt",
          color=ROOF,wslot="clapboard",wcol=SIDING,trim=TRIM,lod=lod))

    def sash(x, width=.92, z=.53):
        return W(x,width,z,z+1.34,frame=TRIM,bars=(1,3),head=None,depth=.19)

    for i,(a,b) in enumerate(zip(ring,ring[1:]+ring[:1])):
        def facade(f,L):
            openings = {
                0:[sash(2.50,1.10,.45),sash(5.64,1.10,.55)],
                2:[sash(1.42,.83,.58)],
                4:[sash(x) for x in (2.54,6.77,10.91)],
                5:[sash(1.7,1.07),sash(4.90,1.07)],
                6:[sash(2.0,.94)],
                10:[sash(1.1,.83)], 13:[sash(2.28,1.18)], 14:[sash(2.11,.87)],
                16:[sash(x,1.09) for x in (2.56,5.15,8.03)],
                19:[sash(2.20,1.16),W(5.60,1.04,-.18,1.92,door=True,leaf="#526052",frame=TRIM,depth=.22),sash(8.2,.91)],
                20:[sash(2.05),sash(6.96,1.18)],
                21:[W(2.55,2.53,-.53,1.69,frame=TRIM,bars=(0,0),glass="#b6a994",head=None,sill=False,depth=.12),
                    W(6.76,2.53,-.53,1.69,frame=TRIM,bars=(0,0),glass="#b6a994",head=None,sill=False,depth=.12)],
            }.get(i,[])
            wall(f,L,-.86,eave,SIDING,openings,lod,"clapboard")
            if lod:
                return
            if i == 21:
                x = L/2
                bx(f,x-.53,x+.53,.018,.083,3.33,4.65,TRIM,"wood")
                bx(f,x-.40,x+.40,.084,.093,3.45,4.53,"#435152","glass")
                bx(f,x-.025,x+.025,.099,.12,3.45,4.53,TRIM,"wood")
                bx(f,x-.40,x+.40,.10,.12,3.98,4.03,TRIM,"wood")
                for o in openings:
                    for z in (-.25,.20,.65,1.10,1.55):
                        bx(f,o["x0"]+.09,o["x1"]-.09,-.086,-.076,z,z+.024,"#918778","wood")
            if i == 19:
                x = 5.60
                bx(f,x-.74,x+.74,0,.45,-.25,-.05,"#a99b84","stone","bd")
                bx(f,x-.80,x+.80,.44,.78,-.36,-.20,"#a99b84","stone","bd")
                roof = [(x-.9,-.92,2.05),(x+.9,-.92,2.05),(x+.9,.02,2.19),(x-.9,.02,2.19)]
                f.poly(roof,"roof_asphalt",ROOF)
                bx(f,x-.91,x+.91,.91,.94,1.99,2.05,TRIM,"wood","bd")
                for p in (x-.78,x+.78):
                    f.tube((p,-.13,1.73),(p,-.83,2.01),.031,n=6,slot="wood",color=TRIM)
                lamp(f,x+.95,1.70)
            if i in (0,4,13,16,19,21):
                bx(f,.04,.105,.008,.055,-.22,eave,TRIM,"wood","bd")
        face(m,a,b,facade)

    # The south terrace is visible in the aerial and mapped in the record.
    if record["decks"]:
        deck = orient(Polygon(uv(record["decks"][0],ANGLE)))
        outline = list(deck.exterior.coords)[:-1]
        m.poly([(x,y,.24) for x,y in outline],"wood","#a68568")
        for a,b in zip(outline,outline[1:]+outline[:1]):
            m.poly([(*a,.04),(*b,.04),(*b,.24),(*a,.24)],"wood","#91725b")

    # Solar modules follow the uniform south-facing portion above the cross gables.
    columns = 1 if lod else 15
    for n in range(columns):
        a,b = -6.42+16.06*n/columns,-6.42+16.06*(n+1)/columns-.035
        coords = [(a,-4.06),(b,-4.06),(b,-2.62),(a,-2.62)]
        m.poly([(x,y,_envelope(wings,x,y)+TH+.035) for x,y in coords],
               "paint","#364450" if n%2 else "#3b4954")


draw.angle = ANGLE
build = turned(draw)
