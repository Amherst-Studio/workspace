"""The connected farm complex around the Bay Road work court.

MassGIS shows the solar array, separate dark wings and pale link roof.
The survey gives ridge positions and eave heights for the existing masses.
The exterior elevations and operator could not be confirmed. Doors, utility
windows and siding at the work court are modest agricultural inferences.
"""
import math
import sys
from pathlib import Path

from shapely import set_precision
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0,str(Path(__file__).resolve().parent))
from mesh import Mesh
from old_campus_common import W, bx, face, lamp, wall

NAME='cloud_survey_02_ma_112568_898273'
IDS=['ma-112568_898273']
ANGLE=math.atan2(.73093018,.68245225)
C,S=math.cos(ANGLE),math.sin(ANGLE)
SIDING,TRIM='#aaa093','#87857a'
DARK='#535559'
LIGHT='#969791'


def z(plane,x,y):
    a,b,c=plane
    return a*x+b*y+c


def regions(site):
    remaining=site
    out=[]

    def take(x0,x1,y0,y1,plane,color):
        nonlocal remaining
        mask=box(x0,y0,x1,y1)
        clipped=remaining.intersection(mask)
        remaining=remaining.difference(mask)
        for piece in clipped.geoms if clipped.geom_type=='MultiPolygon' else (clipped,):
            if piece.geom_type=='Polygon' and piece.area>.003:
                out.append((orient(piece,sign=1),plane,color))

    def gable(x0,x1,y0,y1,ridge,crest,slope0,slope1,color,along=0):
        take(x0,x1,y0,ridge,(along,slope0,crest-slope0*ridge),color)
        take(x0,x1,ridge,y1,(along,-slope1,crest+slope1*ridge),color)

    # Northwest terminal building, the long connecting passage and solar barn.
    gable(-50,-31.85,10,30,19.6,8.96,.70,.66,DARK)
    gable(-31.85,-10.55,13,30,19.1,5.42,.35,.50,DARK,-.033)
    gable(-10.55,9.05,6.32,30,11.87,9.47,.66,.54,DARK)
    # Gable off the road and its low service-side projection.
    take(10.34,18.,-35,-10.92,(0.,0.,3.10),LIGHT)
    gable(-15,10.34,-35,-10.92,-20.04,6.65,.29,.31,DARK)
    # South-facing stepped wings wrap around the work court.
    take(14.04,37,-15,-6.34,(0.,.05,3.46),DARK)
    take(15.9,37,-6.34,-3.02,(0.,.30,6.45),DARK)
    take(15.9,37,-3.02,1.82,(0.,-.038,5.31),DARK)
    take(15.9,37,1.82,14,(0.,0.,3.64),DARK)
    take(11.80,15.90,-10.92,-6.3,(0.,0.,3.40),DARK)
    take(11.80,15.90,-6.3,-3.18,(0.,.54,6.80),DARK)
    take(11.80,15.90,-3.18,.65,(0.,0.,5.09),DARK)
    take(11.80,15.90,.65,3.25,(0.,-.56,5.45),DARK)
    take(11.80,15.90,3.25,9.9,(0.,0.,3.64),DARK)
    take(5.63,11.80,-10.92,9.9,(0.,.02,5.65),DARK)
    take(1.3,5.63,-10.92,6.36,(0.,0.,3.74),LIGHT)
    take(-14,1.3,-9,24,(0.,.105,3.06),LIGHT)
    take(-60,60,-50,50,(0.,.026,3.29),LIGHT)
    return out


def roof(m,cells,site):
    for area,plane,color in cells:
        ring=list(area.simplify(.001).exterior.coords)[:-1]
        m.poly([(x,y,z(plane,x,y)) for x,y in ring],'roof_seam',color)
    def segments(geom):
        if geom.geom_type=='LineString':
            yield from zip(geom.coords,list(geom.coords)[1:])
        elif hasattr(geom,'geoms'):
            for part in geom.geoms:
                yield from segments(part)
    for i,(area,p,_) in enumerate(cells):
        for other,q,_ in cells[:i]:
            for a,b in segments(area.boundary.intersection(other.boundary)):
                L=math.dist(a,b)
                if L<.006:
                    continue
                dx,dy=(b[0]-a[0])/L,(b[1]-a[1])/L
                pa,pb=z(p,*a),z(p,*b)
                qa,qb=z(q,*a),z(q,*b)
                runs=[(a,b,pa,pb,qa,qb)]
                if (pa-qa)*(pb-qb)<0:
                    t=(pa-qa)/(pa-qa-pb+qb)
                    c=(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
                    h=z(p,*c)
                    runs=[(a,c,pa,h,qa,h),(c,b,h,pb,h,qb)]
                for a1,b1,h0,h1,l0,l1 in runs:
                    if max(abs(h0-l0),abs(h1-l1))<.002:
                        continue
                    left=Point((a1[0]+b1[0])/2-dy*.001,(a1[1]+b1[1])/2+dx*.001)
                    above=area if h0+h1>l0+l1 else other
                    if h0+h1<l0+l1:
                        h0,h1,l0,l1=l0,l1,h0,h1
                    pts=[(*a1,l0),(*b1,l1),(*b1,h1),(*a1,h0)]
                    pts=list(dict.fromkeys((x,y,round(h,5)) for x,y,h in pts))
                    m.poly(pts if above.covers(left) else pts[::-1],'metal_panel',SIDING)


def walls(m,site,cells,lod):
    ring=list(orient(site,sign=1).exterior.coords)
    for a,b in zip(ring,ring[1:]):
        edge=LineString([a,b])
        L=edge.length
        if L<.04:
            continue
        ticks={0.,round(L,5)}
        for area,_,_ in cells:
            for xy in area.exterior.coords:
                node=Point(xy)
                if edge.distance(node)<.002:
                    ticks.add(round(edge.project(node),5))
        points=sorted(ticks)
        spans=[]
        dx,dy=(b[0]-a[0])/L,(b[1]-a[1])/L
        for x,y in zip(points,points[1:]):
            if y-x<.004:
                continue
            mid=edge.interpolate((x+y)/2)
            node=Point(mid.x-dy*.001,mid.y+dx*.001)
            area,plane,_=min(cells,key=lambda p:p[0].distance(node))
            spans.append((x,y,z(plane,*edge.interpolate(x).coords[0]),
                         z(plane,*edge.interpolate(y).coords[0])))
        top=min(min(c,d) for _,_,c,d in spans)
        entry=L>9.0 and dx>.63 and 7<max(a[1],b[1])<24

        def draw(f,size):
            ops=[]
            if entry and top>2.8:
                ops.append(W(size*.34,1.10,.025,2.125,door=True,
                             frame=TRIM,glass='#485053',bars=(0,0)))
            if size>4.1 and top>2.14:
                for k in (.12,) if entry else (.30,.70) if size>11 else (.45,):
                    ops.append(W(size*k,1.22,1.00,min(top-.14,2.13),frame=TRIM,
                                 glass='#505658',bars=(1,0),depth=.14))
            wall(f,size,-.76,.0,'#827d72',slot='concrete')
            wall(f,size,.0,top,SIDING,ops,lod,slot='metal_panel')
            for x,y,c,d in spans:
                part=[(u,0,h) for u,h in ((y,d),(x,c)) if h-top>.002]
                if part:
                    f.poly([(x,0,top),(y,0,top),*part],'metal_panel',SIDING)
                f.poly([(x,-.013,c-.13),(y,-.013,d-.13),(y,-.013,d),(x,-.013,c)],
                       'metal',TRIM)
            if entry and not lod:
                bx(f,size*.34-.83,size*.34+.83,0,.75,-.16,.01,'#918c82','concrete')
                lamp(f,size*.34+.74,2.31)
                if size>13:
                    c=size*.69
                    bx(f,c-1.52,c+1.52,.016,.053,.0,2.63,'#77726a','metal_panel')
                    for j in range(1,6):
                        h=.432*j
                        bx(f,c-1.48,c+1.48,.053,.067,h,h+.014,'#635f59','metal')

        face(m,a,b,draw)


def build(record,lod,mesh,pieces):
    local=Mesh()
    site=set_precision(Polygon([(C*x+S*y,-S*x+C*y) for x,y in record['ring']]),.0001)
    cells=regions(site)
    roof(local,cells,site)
    walls(local,site,cells,lod)
    for i in range(14):
        for j in range(4):
            x,y=-7.92+i*1.04,13.30+j*1.12
            pts=[(x,y),(x+.99,y),(x+.99,y+1.08),(x,y+1.08)]
            local.poly([(a,b,9.47-.54*(b-11.87)+.085) for a,b in pts],
                       'metal_panel','#334452')
    for x,y in ((19.5,-2.4),(24.2,-2.1),(28.1,-2.5),(4.8,-19.6)):
        plane=min(cells,key=lambda p:p[0].distance(Point(x,y)))[1]
        h=z(plane,x,y)
        local.box(x-.19,x+.19,y-.19,y+.19,h-.25,h+.26,'metal','#777972')
    mesh.add(local,yaw=ANGLE)
