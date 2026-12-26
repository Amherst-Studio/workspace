"""Humphries House exterior, Amherst College.

MEASURED: tall hipped roof, south upper return, flat lower south wing and
          low eastern bay. Roof pitches and heights from the assigned lidar.
FOUND: the mapped dormitory and 2025 aerial agree with the T footprint,
       the south parking approach, north path, skylight and roof vents.
INFERRED: low south wing is the parking-side arrival.
MADE UP: facade finish, openings, door hardware and fixture placement.
"""
from pathlib import Path
import sys

import shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import split

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, lamp, turned, uv, wall

IDS = ['toa-16766']
NAME = 'cloud_survey_13_toa_16766'
ANGLE = 19
SIDING = '#b2aba0'
TRIM = '#d3cfc4'
ASPHALT = '#696d6b'
MEMBRANE = '#5a6466'
GROUND = (-.21,-.20,-.52,-.64,-.68,-.55,-.14,-.13,-.14,-.01,
          0,.02,.05,.06,.08,.09,.10,.03)
MAIN = ((.686,0,17.725),(-.665,0,15.831),(0,.342,9.78),(0,-.685,13.927))
SOUTH_RETURN = ((.425,0,12.813),(-.548,0,12.415),(0,.461,11.135),(0,-.14,11.13))


def z(plane,p):
    return plane[0]*p[0]+plane[1]*p[1]+plane[2]


def regions(g):
    return [p for p in shapely.get_parts(g) if p.geom_type=='Polygon' and p.area>.0001]


def envelope(domain, planes):
    for active in planes:
        cells=regions(domain)
        for other in planes:
            a,b,c=[x-y for x,y in zip(other,active)]
            if abs(a)+abs(b)<1e-7:
                continue
            if abs(a)>abs(b):
                axis=LineString([(-(b*t+c)/a,t) for t in (-50,50)])
            else:
                axis=LineString([(t,-(a*t+c)/b) for t in (-50,50)])
            cells=[p for cell in cells for p in split(cell,axis).geoms
                   if z((a,b,c),p.representative_point().coords[0])>=0]
        yield from ((orient(p),active,ASPHALT) for p in cells)


def segments(g):
    for p in shapely.get_parts(g):
        if p.geom_type=='LineString' and p.length>.008:
            yield p


def build_roofs(outline):
    low=outline.intersection(box(-30,-26,30,-3.35))
    east=outline.intersection(box(10.7,-26,30,26))
    west=outline.intersection(box(-30,-26,-6.7,.58)).difference(low)
    cross=outline.intersection(box(-6.7,-3.35,5.34,1.42))
    main=outline.difference(low.union(east).union(cross).union(west))
    return (list(envelope(main,MAIN))+list(envelope(cross,SOUTH_RETURN))
            +list(envelope(west,MAIN))
            +[(orient(p),(.016,0,7.12),MEMBRANE) for p in regions(low)]
            +[(orient(p),(0,0,4.39),MEMBRANE) for p in regions(east)])


def close_steps(m, outline, panels):
    for panel,plane,_ in panels:
        border=LineString(panel.exterior.coords)
        for other,lower,_ in panels:
            if other is panel:
                continue
            for seg in segments(panel.boundary.intersection(other.boundary)):
                a,b=seg.coords[0],seg.coords[-1]
                if outline.boundary.distance(seg.interpolate(.5,normalized=True))<.012:
                    continue
                u,v=z(plane,a)-z(lower,a),z(plane,b)-z(lower,b)
                if max(u,v)<.006:
                    continue
                distance=(border.project(Point(b))-border.project(Point(a)))%border.length
                if distance>seg.length+.02:
                    a,b,u,v=b,a,v,u
                if u*v<0:
                    t=u/(u-v)
                    crossing=tuple(x+t*(y-x) for x,y in zip(a,b))
                    if u<0:
                        a=crossing
                    else:
                        b=crossing
                high_a,high_b=z(plane,a),z(plane,b)
                low_a,low_b=min(z(lower,a),high_a),min(z(lower,b),high_b)
                seam=[(*a,low_a),(*b,low_b)]
                if high_b-low_b>.001:
                    seam.append((*b,high_b))
                if high_a-low_a>.001:
                    seam.append((*a,high_a))
                if len(seam)>2:
                    m.poly(seam,'clapboard',SIDING)


def elevation(m, edge, a, b, panels, lod):
    border=LineString([a,b]); L=border.length
    cuts={0.,L}
    for panel,_,_ in panels:
        for span in segments(border.intersection(panel.buffer(.0000001))):
            cuts.update(border.project(Point(span.coords[k])) for k in (0,-1))
    stops=[]
    for u in sorted(cuts):
        if not stops or u-stops[-1]>.012:
            stops.append(u)
    stops[-1]=L
    roof=[]
    for u,v in zip(stops,stops[1:]):
        mid=border.interpolate((u+v)/2)
        inside=Point(mid.x-(b[1]-a[1])*.008/L,mid.y+(b[0]-a[0])*.008/L)
        _,plane,_=min(panels,key=lambda p:p[0].distance(inside))
        roof.append((u,v,z(plane,border.interpolate(u).coords[0]),
                         z(plane,border.interpolate(v).coords[0])))
    if not roof:
        return
    cap=min(min(p[2:]) for p in roof)-.12
    ga,gb=GROUND[edge],GROUND[(edge+1)%len(GROUND)]
    ground=max(ga,gb)
    openings=[]
    for t in ((.17,.39,.60,.82) if L>10 else (.28,.72) if L>5.5 else (.5,) if L>2.8 else ()):
        for floor in (0,1,2):
            bottom=ground+.84+floor*2.65
            if bottom+1.32 < cap-.17:
                openings.append(W(L*t,min(1.15,L*.28),bottom,bottom+1.32,
                                  head=None,frame=TRIM,bars=(1,1),depth=.16))
    entry=edge in (7,16)
    if entry:
        x=L*.52
        openings=[o for o in openings if o['z0']>ground+2.25 or
                  o['x1']<x-.91 or o['x0']>x+.91]
        openings.append(W(x,1.68,ground,ground+2.10,door=True,frame=TRIM,
                          leaf='#5b514a',depth=.19,head=None))
    def section(f,size):
        wall(f,size,min(ga,gb)-.26,cap,SIDING,openings,lod,'clapboard')
        for u,v,h,k in roof:
            f.poly([(u,0,cap),(v,0,cap),(v,0,k-.10),(u,0,h-.10)],
                   'clapboard',SIDING)
            f.poly([(u,0,h-.10),(v,0,k-.10),(v,0,k),(u,0,h)],'paint',TRIM)
        if not lod and entry:
            bx(f,x-1.03,x+1.03,.018,.49,ground-.22,ground-.035,
               '#9d9990','concrete','b')
            lamp(f,x+1.15,ground+2.37)
    face(m,a,b,section)


def draw(m,b,lod,pieces):
    ring=uv(b['ring'],ANGLE)
    outline=Polygon(ring)
    panels=build_roofs(outline)
    for panel,plane,color in panels:
        for tri in shapely.constrained_delaunay_triangles(panel).geoms:
            if tri.area>.00015:
                m.poly([(*p,z(plane,p)) for p in orient(tri).exterior.coords[:-1]],
                       'roof_asphalt' if color==ASPHALT else 'roof_membrane',color)
    close_steps(m,outline,panels)
    for i,(a,c) in enumerate(zip(ring,ring[1:]+ring[:1])):
        elevation(m,i,a,c,panels,lod)
    if not lod:
        for x,y,w in ((.2,.9,1.6),(-9.5,5.1,.8),(6.9,6.2,.67)):
            _,plane,_=min(panels,key=lambda p:p[0].distance(Point(x,y)))
            pts=[(x-w/2,y-w/2),(x+w/2,y-w/2),(x+w/2,y+w/2),(x-w/2,y+w/2)]
            m.poly([(*p,z(plane,p)+.065) for p in pts],'glass','#bdc4bc')


draw.angle=ANGLE
build=turned(draw)
