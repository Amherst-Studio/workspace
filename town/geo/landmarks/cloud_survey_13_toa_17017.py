"""Colonial record with an angled north wing and crossing roof ridges.

MEASURED: separate hips, crossing pitches and a low connector, from lidar.
FOUND: MassGIS 2025 shows standing wings, west terrace, and east driveway.
INFERRED: entrance and garage bays face the driveway.
MADE UP: siding and trim, precise openings, eave profiles and porch hardware.
"""
from pathlib import Path
import sys

import shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import split

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, lamp, offset, turned, uv, wall

IDS = ['toa-17017']
NAME = 'cloud_survey_13_toa_17017'
ANGLE = -1.75
SIDING = '#a9b0a1'
TRIM = '#e9e3d8'
ASPHALT = '#5f6463'
MEMBRANE = '#77756e'
GROUND = (.14,.20,.19,.15,-.11,-.14,-.03,-.06,-.09,-.11,-.66,-.61,
          -.42,-.39,-.26,-.20,-.31,-.32,-.40,-.41,-.42,-.37,-.36,.03,.12)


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
    zones=(
        ((-23,6.15,23,23), ((.84,-.15,10.68),(-.78,.13,4.94),
                            (0,.55,1.90),(0,-.84,18.06))),
        ((-23,1.95,23,6.15), ((.864,0,7.339),(-.272,0,4.651),(0,.43,4.52))),
        ((-23,-2.60,23,1.95), ((0,-1.030,8.611),(0,.395,11.319),
                               (.490,0,11.303),(-.217,0,12.502))),
        ((-23,-7.80,23,-2.60), ((.894,0,13.127),(-.679,0,10.872),
                                (0,.988,17.756),(0,-.61,10.40))),
        ((-23,-23,23,-7.80), ((.581,0,11.530),(-.502,0,9.156),
                              (0,.881,19.587))),
    )
    return [piece for bounds,planes in zones
            for piece in envelope(outline.intersection(box(*bounds)),planes)]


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


def flash(m, outer, inner, previous, following):
    """Close the end of a vertical roof step through the overhang."""
    low,high=sorted((previous,following))
    if high-low<.018:
        return
    pts=[(*outer,low-.16),(*inner,low-.16),(*inner,high),(*outer,high)]
    m.poly(pts if previous>following else pts[::-1],'clapboard',SIDING)


def clad(m, ring, inset, i, panels, lod):
    a,b=ring[i],ring[(i+1)%len(ring)]
    c,d=inset[i],inset[(i+1)%len(inset)]
    edge=LineString([a,b]); length=edge.length
    wall_edge=LineString([c,d]); w=wall_edge.length
    if w<.18:
        return None
    cuts={0.,length}
    for p,_,_ in panels:
        for span in segments(edge.intersection(p.buffer(1e-7))):
            cuts.update(edge.project(Point(span.coords[k])) for k in (0,-1))
    stops=[]
    for q in sorted(cuts):
        if not stops or q-stops[-1]>.018:
            stops.append(q)
    stops[-1]=length
    profiles=[]
    for u,v in zip(stops,stops[1:]):
        mid=edge.interpolate((u+v)/2)
        probe=Point(mid.x-(b[1]-a[1])*.01/length,mid.y+(b[0]-a[0])*.01/length)
        _,plane,_=min(panels,key=lambda q:q[0].distance(probe))
        pa,pb=edge.interpolate(u).coords[0],edge.interpolate(v).coords[0]
        ha,hb=z(plane,pa),z(plane,pb)
        s,t=u*w/length,v*w/length
        pc,pd=wall_edge.interpolate(s).coords[0],wall_edge.interpolate(t).coords[0]
        profiles.append((s,t,ha,hb))
        m.poly([(*pa,ha-.16),(*pb,hb-.16),(*pb,hb),(*pa,ha)],'paint',TRIM)
        m.poly([(*pa,ha-.16),(*pc,ha-.16),(*pd,hb-.16),(*pb,hb-.16)],'wood',TRIM)
        if len(profiles)>1:
            flash(m,pa,pc,profiles[-2][3],ha)
    if not profiles:
        return
    roof_base=min(min(h,k) for _,_,h,k in profiles)-.20
    ga,gb=GROUND[i],GROUND[(i+1)%len(GROUND)]
    ground=max(ga,gb)+.02
    wall_color='#a3ab9d' if (a[0]+b[0])/2<-7 else SIDING
    entry=i==2
    garage=i==6 and w>6
    openings=[]
    positions=(.18,.42,.66,.85) if w>14 else (.26,.74) if w>5 else (.5,) if w>2.55 else ()
    door=w*.52
    for floor,h in enumerate((0,2.68)):
        for t in positions:
            x=t*w
            base=ground+.80+h
            if base+1.26>roof_base-.08 or ((entry or garage) and floor==0 and abs(x-door)<(2.7 if garage else 1.1)):
                continue
            openings.append(W(x,min(1.04,w*.25),base,base+1.26,frame=TRIM,
                              bars=(0,1),head=None,depth=.16))
    if garage:
        openings.append(W(door,4.1,ground,ground+2.1,frame=TRIM,
                          bars=(0,3),glass='#777c73',head=None,sill=False,depth=.16))
    if entry:
        openings.append(W(door,1.06,ground+.17,ground+2.27,door=True,frame=TRIM,
                          leaf='#4b514d',head=None,depth=.18))
    def elevation(f, size):
        low=min(ga,gb)-.24
        wall(f,size,low,roof_base,wall_color,openings,lod,'clapboard')
        for u,v,h,k in profiles:
            f.poly([(u,0,roof_base),(v,0,roof_base),(v,0,k-.16),(u,0,h-.16)],
                   'clapboard',wall_color)
        if not lod and entry:
            bx(f,door-.76,door+.76,.012,.48,ground-.09,ground+.145,'#9f9e94','stone','b')
            bx(f,door-.89,door+.89,.018,.51,ground+2.38,ground+2.49,TRIM,'wood','b')
            lamp(f,door+.88,ground+1.99)
    face(m,c,d,elevation)
    return profiles[0][2],profiles[-1][3]


def draw(m, b, lod, pieces):
    ring=uv(b['ring'],ANGLE)
    outline=Polygon(ring)
    inset=offset(ring,-.30)
    panels=build_roofs(outline)
    for p,plane,color in panels:
        for tri in shapely.constrained_delaunay_triangles(p).geoms:
            if tri.area>.00015:
                m.poly([(*q,z(plane,q)) for q in orient(tri).exterior.coords[:-1]],
                       'roof_asphalt' if plane[0] or plane[1] else 'roof_membrane',
                       '#595c56' if p.centroid.x<-7 else color)
    close_steps(m,outline,panels)
    # Visible west porch roof and an attached terrace, within the mapped projection.
    if not lod:
        m.box(-7.40,-6.95,-.34,.54,.05,.16,'wood',TRIM,'d')
    elevations=[clad(m,ring,inset,i,panels,lod) for i in range(len(ring))]
    for i,heights in enumerate(elevations):
        if heights and elevations[i-1]:
            flash(m,ring[i],inset[i],elevations[i-1][1],heights[0])


draw.angle=ANGLE
build=turned(draw)
