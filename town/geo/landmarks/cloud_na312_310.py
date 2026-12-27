"""Roadside farmhouse and wings, Whately.
MEASURED Asymmetric west wing, intersecting link and two stepped crests.
FOUND Road and yard in MassGIS, no verified ground elevation photo. See out/research/na312-310.md.
INFERRED Access and finishes from yard and roof evidence.
MADE UP Unseen openings, hardware and trim details.
"""
from math import sin, cos
from pathlib import Path
import sys
from mesh import Mesh

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_na312_285 import panels, wall
sys.path.pop(0)

NAME = "roadside_farmhouse"
# Align the survey datum with the game terrain around this footprint.
SEAT = {"na312-310": -0.96}
IDS = ["na312-310"]


def build(b,lod,m,pieces):
    angle = .11943
    c,s = cos(angle),sin(angle)
    ring = [(x*c+y*s,y*c-x*s) for x,y in b["ring"]]
    body = Mesh()
    a,b,c,d,e,f,g,h,i,j,k,l = ring
    trim = "#ece2cc"
    paint = "#c9c0a9"
    def west(x,y):
        return 6.17-abs(x+9.77)*(.33 if x< -9.77 else .636)
    def link(x,y):
        slope = .74 if y>.68 else (5.57-west(*k))/(.68-k[1])
        return max(2.86,5.57-abs(y-.68)*slope)
    def wing(x,y):
        return 8.39-.738*abs(x-9.16)
    def main(x,y):
        return 10.57-.756*abs(x-11.59)

    # Valley from the west roof into the link. The east gable steps up again
    # at the front of the two-storey block.
    # Intersect the two planes on the surveyed north eave.
    dh = west(-7,h[1])-link(-7,h[1])
    px = -7+dh/.636
    for _ in range(3):
        py = h[1]+(px-h[0])*(g[1]-h[1])/(g[0]-h[0])
        px += (west(px,py)-link(px,py))/.636
    p = (px,py)
    v = (-9.77+(6.17-5.57)/.636,.68)
    q = (g[0],a[1]+(b[1]-a[1])*(g[0]-a[0])/(b[0]-a[0]))
    def roof(outline,fn,cuts,color):
        return panels(body,outline,cuts,fn,color,trim,"roof_asphalt")
    left = roof([h,i,j,k,v,p],west,[[(-9.77,-20),(-9.77,5)]],"#555151")
    mid = roof([k,l,a,q,g,p,v],link,[[(-15,y),(10,y)] for y in (.68,.68-2.71*(.68-k[1])/(5.57-west(*k)))],"#66625c")
    front = roof([q,b,c,g],wing,[[(9.16,-8),(9.16,6)]],"#bcbab0")
    high = roof([g,c,d,e,f],main,[[(11.59,-4),(11.59,19)]],"#585456")
    def side(A,B,parts,head,holes,base=paint):
        wall(body,lod,A,B,parts,head,base,trim,holes,"clapboard")
    side(h,i,left,3.26,[(u,.88,1.73,1.28,"light") for u in (3,8,13,16)])
    side(i,j,left,3.02,[(u,1,1.8,1.06,"light") for u in (2,5,8,10)])
    side(j,k,left,3.08,[(4,1.05,.6,2.1,"door"),(8.1,1.1,1.25,1.3,"light"),(11,1.1,1.25,1.3,"light")])
    side(p,h,left,3.02,[(3,.9,1.67,1.2,"light"),(8,.9,1.67,1.2,"light")])
    side(g,p,mid,3.31,[(u,.87,1.2,1.28,"light") for u in (2,5,8)])
    side(k,l,mid,2.97,[(1.28,1,.39,2.1,"door"),(4.3,1.23,1.22,1.15,"light")])
    side(l,a,mid,2.61,[])
    side(a,q,mid,2.62,[(2.25,1.6,1.13,1.13,"light")])
    wall(body,1,q,b,front,4.89,paint,trim,[(1.26,1,1.09,1.51,"light"),(3.83,1,1.09,1.51,"light")],"clapboard")
    side(b,c,front,5.52,[(1.5,1,.16,2.1,"door"),(4.43,1,1,1.6,"light")])
    side(c,d,high,5.48,[(u,1,1.02,1.6,"light") for u in (1.4,3.8,6.2)])
    side(d,e,high,5.43,[(u,1.1,1,1.62,"light") for u in (1.5,4,9,11.5)],"#d3cbb6")
    side(e,f,high,5.34,[(u,1,1.05,1.59,"light") for u in (2,5,8,11)])
    # Narrow reveal on the return, with shutters rather than corner boards.
    wall(body,1,f,g,high,5.42,paint,trim,
         [(u,1,1.34,1.56,"light") for u in (1.5,5,8,11)],"clapboard")
    if not lod:
        from math import atan2
        shutters = Mesh()
        for u in (1.5,5,8,11):
            for x in (u-.79,u+.79):
                shutters.box(x-.2,x+.2,-.07,.02,1.33,2.91,"wood","#45524a")
            shutters.box(u-.025,u+.025,.03,.12,1.34,2.9,"wood",trim)
            shutters.box(u-.5,u+.5,.04,.13,2.08,2.14,"wood",trim)
        body.add(shutters,(*f,0),atan2(g[1]-f[1],g[0]-f[0]))
    # Upper sash are above the ground floor openings, with applied casings.
    for start,end,stations in [(d,e,(1.5,4,6.5,9,11.5)),(e,f,(2,5,8,11)),(q,b,(1.26,3.83)),(f,g,(1.5,5,8,11)),(c,d,(1.4,3.8,6.2))]:
        from math import atan2
        sash = Mesh()
        for u in stations:
            if lod:
                sash.poly([(u-.49,-.02,3.89),(u+.49,-.02,3.89),(u+.49,-.02,5.23),(u-.49,-.02,5.23)],"glass","#3b4950")
                continue
            sash.box(u-.53,u+.53,-.057,.02,3.82,5.31,"wood",trim)
            sash.box(u-.44,u+.44,-.076,-.051,3.91,5.22,"glass","#3b4950")
            if not lod:
                sash.box(u-.49,u+.49,-.105,-.072,4.52,4.59,"wood",trim)
                sash.box(u-.025,u+.025,-.103,-.07,3.9,5.23,"wood",trim)
                sash.box(u-.59,u+.59,-.16,.03,3.75,3.83,"wood",trim)
        body.add(sash,(*start,0),atan2(end[1]-start[1],end[0]-start[0]))
    wall(body,1,g,q,front,4.9,paint,trim,[],"clapboard")
    # Concealed joins need continuous flashing walls without corner boards.
    wall(body,1,g,c,high,5.48,paint,trim,[],"clapboard")
    m.add(body,yaw=angle)
