"""Smith Alumnae House.
MEASURED 2024 ring, truncated hips, gallery and annex heights.
FOUND Terrace composition in https://www.smith.edu/news-events/news/announcing-alumnae-house-renovation
INFERRED gallery faces southwest. MADE UP other elevations, sash details and service doors.
"""
import math
import numpy as np
import shapely as sh
from mesh import Mesh
from letters import sign, width

NAME = 'cloud_street_boxes_05_ma_106410_897109'
IDS = ['ma-106410_897109']
SLATE = '#79787b'
CREAM = '#e6dec9'
INK = '#393936'


def slope(p, q, height, pitch):
    """Plane rising inwards from a CCW eave."""
    x, y = np.subtract(q, p)
    a, b = np.array([-y, x]) * pitch / math.hypot(x, y)
    return np.array([a, b, height-a*p[0]-b*p[1]])


def flat(z):
    return np.array([0., 0., z])


def roof(m, points, planes, base, trim, color=SLATE, slot='roof_slate', over=0):
    """Clip intersecting planes at hips and ridges. Close verges down to level plate."""
    ring = sh.Polygon(points)
    if over:
        ring = ring.buffer(over, join_style='mitre')
    for i, plane in enumerate(planes):
        patch = ring
        for j, other in enumerate(planes):
            if i == j:
                continue
            a, b, c = plane - other
            normal = np.array([a,b])
            length = np.linalg.norm(normal)
            center = -c*normal/length**2
            u = normal/length * (200+np.linalg.norm(center))
            v = np.array([-u[1],u[0]])
            patch = patch.intersection(sh.Polygon([center-v,center+v,center+v-u,center-v-u]))
        for part in sh.get_parts(patch):
            if part.area < .001:
                continue
            def top(p):
                return (*p, np.dot(plane, (*p,1)))
            face = list(sh.orient_polygons(part).exterior.coords)
            m.poly([top(p) for p in face[:-1]],slot,color)
            for p,q in zip(face,face[1:]):
                if ring.boundary.distance(sh.Point(np.mean([p,q],axis=0))) < .0001:
                    m.poly([(*p,base),(*q,base),top(q),top(p)],'paint',trim)
    if over:
        m.poly([(*p,base) for p in list(sh.orient_polygons(ring).exterior.coords)[-2::-1]],'paint',trim)


def wall(m,lod,p,q,h,count,levels,material,color,trim,frame,door=-1,
         shop='',canopy=None,entry='#664335',span=.49,panes=2):
    """Edge-local masonry panels surrounding inset windows and doors."""
    dx,dy = np.subtract(q,p)
    length = math.hypot(dx,dy)
    f = Mesh()
    def panel(a,b,z,t,sl=material,col=color,y=0):
        if b-a>.001 and t-z>.001:
            f.poly([(a,y,z),(b,y,z),(b,y,t),(a,y,t)],sl,col)
    def bar(a,b,z,t,col=frame,depth=.065):
        f.box(a,b,depth,.16,z,t,'paint',col,skip='b')
    panel(0,length,-1.2,.085,'stone','#908779')
    last = .085
    for row,(z,t) in enumerate(levels if count else []):
        panel(0,length,last,z if row or door<0 else last)
        end = 0
        for j in range(count):
            isdoor = row==0 and j==door
            w = min(1.85 if shop else 1.67,length/count*.75) if isdoor else min(length/count*span,4 if shop and not row else 1.85)
            mid = length*(j+.5)/count
            a,b = mid-w/2,mid+w/2
            low = .085 if isdoor else z
            foot = last if not row and door>=0 else z
            panel(end,a,foot,t)
            panel(a,b,foot,low)
            end = b
            glass = ['#384955','#42515a','#34424a'][(j+row)%3]
            panel(a,b,low,t,'glass',glass,.18)
            for x,sgn in ((a,1),(b,-1)):
                f.poly([(x,0,low),(x,.18,low),(x,.18,t),(x,0,t)][::sgn],'stone',trim)
            for zz,sgn in ((low,1),(t,-1)):
                f.poly([(a,0,zz),(b,0,zz),(b,.18,zz),(a,.18,zz)][::sgn],'stone',trim)
            if lod:
                continue
            for x in (a,b-.076):
                bar(x,x+.076,low,t)
            for y in (low,t-.08):
                bar(a+.076,b-.076,y,y+.08)
            if isdoor:
                f.box(a-.09,b+.09,-.35,.17,.005,.09,'stone',trim)
                bar(a+.076,b-.076,2.12,2.21,entry,.025)
                for x in (a+.08,b-.15):
                    bar(x,x+.07,.17,2.12,entry,.042)
                bar(a+.15,b-.15,.17,.53,entry,.03)
                bar(a+.15,b-.15,1,1.08,entry,.03)
                x = mid+.1 if w>1.55 else b-.23
                if w>1.55:
                    bar(mid-.055,mid+.055,.53,2.12,entry,.014)
                f.box(x,x+.034,.006,.07,.91,1.29,'metal','#caa870')
                f.box(a+.15,a+.46,.014,.08,2,2.095,'metal',INK)
                f.box(b-.28,b-.12,.03,.1,t-.35,t-.12,'lit_glass','#ffdfa2')
            else:
                f.box(a-.07,b+.07,-.085,.17,z-.095,z-.009,'stone',trim)
                bar(a+.08,b-.08,z+(t-z)*.59,z+(t-z)*.59+.05)
                for k in range(1,panes):
                    x = a+k*w/panes
                    bar(x-.021,x+.021,z+.08,t-.08,frame,.086)
        panel(end,length,foot,t)
        last = t
    panel(0,length,last,h)
    if canopy:
        a,b = (.1,length-.1) if shop else (length*(door+.5)/count-1.18,length*(door+.5)/count+1.18)
        f.extrude([(-1.08,2.58),(-1.08,2.78),(0,3.19),(0,3.03)],a,b,'metal_panel',canopy)
    m.add(f,(*p,0),math.atan2(dy,dx))


def capped_roof(m,points,planes,base,trim,color='#79787b',slot='roof_slate',over=0):
    """Close gables on the wall line and carry just the thin roof past it."""
    if not over:
        return roof(m,points,planes,base,trim,color,slot)
    core=Mesh()
    roof(core,points,planes,base,trim,color,slot)
    for indices,mat,col,_ in core.f:
        if mat=='paint':
            m.poly([core.v[k] for k in indices],mat,col)
    outline=sh.Polygon(points).buffer(over,join_style='mitre',mitre_limit=1.14)
    skin=Mesh()
    roof(skin,list(outline.exterior.coords)[:-1],planes,base,trim,color,slot)
    lip=np.array([0,0,.125])
    for indices,mat,col,_ in skin.f:
        face=np.array([skin.v[k] for k in indices])
        if mat=='paint':
            a,c=face[2:]
            m.poly([c-lip,a-lip,a,c],mat,col)
        else:
            m.poly(face,mat,col)
            m.poly(face[::-1]-lip,'paint',trim)


def build(b,lod,m,pieces):
    r = np.array(b['ring'])
    split = r[13]+.65*(r[14]-r[13])
    # Each wing has its own eave and roof pitch.
    north = r[[3,4,19,20]]
    south = [r[8],r[9],split,r[16]]
    link = r[[5,6,7,16,17,18]]
    for pts,levels,cap,base in [(north,[6.8,8.52,6.8,5.96],10.8,5.56),
                                (south,[8.87,10.46,8.7,7.52],13.31,7.15)]:
        capped_roof(m,pts,[slope(a,c,z,.9) for a,c,z in zip(pts,np.roll(pts,-1,axis=0),levels)]+[flat(cap)],base,CREAM,over=.32)
    capped_roof(m,r[[0,1,2,21]],[slope(r[j],r[(j+1)%22],4.94,.34) for j in [1,21]],4.58,CREAM,over=.3)
    for a,c in [(5,17),(6,16)]:
        capped_roof(m,r[[a,a+1,c,c+1]],[slope(r[j],r[j+1],5.16,1.08) for j in (a,c)]+[flat(8 if a==5 else 7.99)],4.55,CREAM,over=.3)
    # Gallery stair housing at the return into the north hip.
    stair = np.array([[1.7,9.8],[6.7,9.8],[6.7,14.4],[1.7,14.4]])
    angle = math.radians(50)
    stair = stair @ [[math.cos(angle),math.sin(angle)],[-math.sin(angle),math.cos(angle)]]
    capped_roof(m,stair,[flat(10.18)],7.7,CREAM)
    capped_roof(m,[split,r[14],r[15],r[16]],[flat(5.09)],4.83,CREAM,'#444348','roof_membrane')
    capped_roof(m,r[10:14],[slope(r[11],r[12],8.64,.78)],8.2,CREAM,over=.31)
    heights=[4.58,4.58,5.56,5.56,5.56,4.55,4.55,7.15,7.15,7.15,8.2,8.2,8.2,7.15,4.83,4.83,4.55,4.55,5.56,5.56,5.56,4.58]
    for j,count in enumerate([3,2,1,5,2,3,3,3,5,0,1,1,1,5,4,2,4,3,0,4,1,2]):
        h=heights[j]
        levels=[(.48,3.43)] if h<5 else [(.68,2.91),(3.79,5.29)] if h<7 else [(.71,3.27),(4.7,6.9)]
        gallery=j in (5,6)
        wall(m,lod,r[j],split if j==13 else r[(j+1)%22],h,count,levels,'stucco','#d7d3ca',CREAM,INK if gallery else CREAM,
             {5:1,6:1,11:0,15:0,17:1}.get(j,-1),span=.65 if gallery else .46,panes=3)
    wall(m,lod,split,r[14],4.83,2,[(.8,3.4)],'stucco','#cfc3a9',CREAM,INK)
    for a,c,h in [(21,2,5.56),(5,18,5.56),(16,7,7.15),(10,13,7.15)]:
        wall(m,lod,r[a],r[c],h,0,[],'stucco','#d7d3ca',CREAM,INK)
    wall(m,lod,split,r[16],7.15,0,[],'stucco','#d7d3ca',CREAM,INK)
    # Four dormers facing the garden, three facing the street.
    for a,c,n in [(r[16],r[8],4),(r[9],split,3),(r[8],r[9],2)]:
        dx,dy=c-a
        for k in range(n):
            f=Mesh()
            f.box(-.85,.85,.75,3.4,9.25,11.26,'paint',CREAM,skip='d')
            f.poly([(-.62,.73,9.73),(.62,.73,9.73),(.62,.73,11),(-.62,.73,11)],'glass','#495561')
            f.box(-.03,.03,.66,.74,9.7,11.05,'wood',CREAM)
            capped_roof(f,[(-.96,.55),(.96,.55),(.96,3.6),(-.96,3.6)],[np.array([s*.45,0,11.81]) for s in (-1,1)],11.24,CREAM)
            m.add(f,(*(a+(c-a)*(.21+.58*k/(n-1))),0),math.atan2(dy,dx))
    for x,y,z in [(-16.2,10.15,12.1),(-10.8,15,12.1),(7.14,-16.22,14.3),(11.66,-10.66,14.3),(-.35,8.4,10.24),(6.36,1.22,10.75)]:
        m.box(x-.79,x+.79,y-.79,y+.79,z-3.4,z,'stucco',CREAM,skip='d')
    # East end of the high roof has a flat service enclosure and a tall stack.
    plant = Mesh()
    plant.box(5.9,9.7,-19.35,-11.65,7.18,12.82,'metal_panel','#797675',skip='d')
    plant.box(9.18,10.04,-19.2,-14.32,6.7,14.81,'stucco','#d2c8b4',skip='d')
    m.add(plant,yaw=math.radians(35))
