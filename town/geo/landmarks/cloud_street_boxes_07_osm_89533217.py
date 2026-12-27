"""Green and West corner, Grécourt Bookshop.
MEASURED 2024 roof and two open rear courts inside an older outline.
FOUND Long shop glazing and location per The Sophian
https://thesophian.com/mixed-reactions-to-grecourt-bookshops-new-location/
INFERRED The terminal southwest spur in the record is paving.
MADE UP Finishes, doors, individual bays, loading area and sign placement.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, bays, bx, face, q, shade, turned, uv, wall

from letters import sign

IDS = ['osm-89533217']
NAME = 'grecourt_corner'
CREAM = '#e1d1b0'
BLUE = '#293954'
BRICK = '#995442'
SLATE = '#565455'


def entrance(f, c, w, frame, leaf, double=True):
    """Framed leaves in a deep reveal with pulls and overhead closers."""
    a, b = c-w/2, c+w/2
    bx(f, a-.12, b+.12, 0, .44, -.22, .08, '#aaa79e', 'concrete')
    for x in (a+.045, b-.045):
        bx(f, x-.045, x+.045, -.36, -.07, .08, 2.26, frame, 'metal')
    bx(f, a+.09, b-.09, -.36, -.07, 2.18, 2.26, frame, 'metal')
    for side in ((-1, 1) if double else (1,)):
        x = c+side*(w*.25-.045) if double else c
        h = (w-.18)/(4 if double else 2)
        for off in (-h+.04, h-.04):
            bx(f, x+off-.04, x+off+.04, -.32, -.245, .08, 2.18, leaf, 'metal')
        bx(f, x-h+.08, x+h-.08, -.32, -.245, .08, .36, leaf, 'metal')
        bx(f, x-h+.08, x+h-.08, -.32, -.245, 2.03, 2.18, leaf, 'metal')
        bx(f, x-.13, x+.13, -.245, -.18, 2.06, 2.14, '#656769', 'metal')
        u = x-side*(h-.05)
        bx(f, u-.02, u+.02, -.17, -.13, .88, 1.34, '#c3b592', 'metal', '')
        for z in (.92, 1.3):
            bx(f, u-.02, u+.02, -.245, -.17, z-.02, z+.02, '#948d7c', 'metal')


def storefront(f,L,side,lod):
    count = {'green':7,'west':10,'corner':1}[side]
    ops = []
    for k,x in enumerate(bays(L,count)):
        door = (side,k) in (('green',1),('west',5),('west',1))
        w = 2.27 if door else L/count-.32
        frame = BLUE if side != 'west' or k>3 else '#57433a'
        ops.append(W(x,w,.08 if door else .49,3.56,depth=.36 if door else .17,
                     bars=(1,0) if door else (2,0),sill=not door,head=None,frame=frame,
                     glass=('#36535e','#455965','#384452')[k%3]))
        if not lod:
            bx(f,x-w/2+.05,x+w/2-.05,-.14,-.085,2.73,2.82,frame,'metal')
            if door:
                bx(f,x-1.38,x+1.38,1.37,1.43,3.49,3.74,frame,'metal','')
                for u in (x-.92,x+.92):
                    bx(f,u-.17,u+.17,.67,.89,3.51,3.57,'#fff1c8','lit_glass','')
                entrance(f,x,w,CREAM,frame)
                for xx in (x-.74,x+.74):
                    bx(f,xx-.13,xx+.13,-.2,-.09,2.39,2.62,'#ebd5a2','lit_glass','')
            else:
                for xx in (x-w/2+.08,x+w/2-.08):
                    bx(f,xx-.06,xx+.06,-.14,-.018,.5,3.53,frame,'metal')
        if door:
            bx(f,x-1.69,x+1.69,0,1.39,3.57,3.78,frame,'metal')
            if not lod:
                for xx in (x-1.38,x+1.38):
                    f.tube((xx,-.04,4.39),(xx,-1.2,3.78),.023,n=7,slot='metal',color=BLUE)
    wall(f,L,-1.2,4.62,CREAM if side!='west' else '#bf986e',ops,lod,'stone')
    bx(f,0,L,-.15,.21,4.40,4.5,BLUE,'metal','')
    if side == 'green':
        bx(f,.22,10.48,0,.19,3.81,4.39,BLUE,'metal')
        sign(f,'GRECOURT BOOKSHOP',5.35,-.21,3.94,.39,0,.018,'metal','#f1e8cd',lod=lod)
    if side == 'west' and not lod:
        for a,b in ((.4,14.4),(16.1,22.7),(24,37.8)):
            bx(f,a,b,0,.29,3.89,4.26,'#644839' if a<1 else BLUE,'wood')


def monitor(f,a,b,run,eave,rise,lod,finish=SLATE):
    """One folded street roof, measured perpendicular to its wall."""
    peak = eave+rise
    f.poly([(a,0,eave),(b,0,eave),(b,run,peak),(a,run,peak)],'roof_slate',finish)
    def lights(g,L):
        ops = []
        if eave > 6.3:
            for x in bays(L, max(1,round(L/2.2))):
                ops.append(W(x,1.19,eave-1.26,eave-.32,bars=(1,0),sill=True,head=None,frame=CREAM))
        wall(g,L,4.62,eave,BRICK,ops,lod)
    face(f,(a,0),(b,0),lights)
    f.poly([(b,run,5.54),(a,run,5.54),(a,run,peak),(b,run,peak)],'metal_panel','#736e64')
    for x in (a,b):
        v = [(x,0,4.62),(x,run,4.62),(x,run,peak),(x,0,eave)]
        f.poly(v if x==b else v[::-1],'brick',BRICK)
    if not lod:
        for k in range(1,int((b-a)/.6)):
            x = a+.6*k
            f.poly([(x,0,eave+.025),(x+.042,0,eave+.025),
                    (x+.042,run,peak+.025),(x,run,peak+.025)],'metal','#756f65')
        bx(f,a+.02,b-.02,-.15,.18,eave-.13,eave,CREAM,'metal','')



def draw(m,b,lod,pieces):
    r = uv(b['ring'],draw.angle)
    # Older courtyard polygon includes an empty paved spur. Close the walls
    # on the scanned returns, retaining the outside street and party lines.
    p = (r[1][0]+.75*(r[2][0]-r[1][0]),r[1][1]+.75*(r[2][1]-r[1][1]))
    end = (r[8][0]+.352*(r[9][0]-r[8][0]),r[8][1]+.352*(r[9][1]-r[8][1]))
    R = [r[0],r[1],p,(-3.14,-.86),(-3.14,2.95),(-1.18,2.95),end,r[9],r[10]]
    # Inner flat roof meets the backs of the sloping perimeter roofs.
    def inner(i,d):
        x,y = r[i]
        u,v = r[(i+1)%len(r)]
        L = math.hypot(u-x,v-y)
        return (x-d*(v-y)/L,y+d*(u-x)/L)
    a = inner(0,4.73)
    h = (r[1][0]+.321*(p[0]-r[1][0]),r[1][1]+.321*(p[1]-r[1][1]))
    # High masonry firewall continues beyond the store into the court.
    def firewall(f,L):
        bx(f,.33,L,-1.13,0,5.75,7.34,'#795247','brick','')
        bx(f,.33,L,-1.17,0,7.34,7.44,'#918577','stone','')
        q(f,math.dist(r[1],p),L,-1.2,5.75,0,BRICK)
        bx(f,math.dist(r[1],p),L,-1.13,0,-1.2,5.75,BRICK,'brick','f')
    face(m,r[1],r[2],firewall)
    def green(f,L):
        storefront(f,L,'green',lod)
        monitor(f,0,12.55,4.89,4.86,2.97,lod)
        # The scan peaks across, not along, this projection.
        for x,u,z,h in ((6.85,12.55,5.43,8.54),(12.55,18.7,8.54,5.04)):
            f.poly([(x,0,z),(u,0,h),(u,5.06,h),(x,5.06,z)],'roof_slate',SLATE)
            f.poly([(x,.04,4.62),(u,.04,4.62),(u,.04,h),(x,.04,z)],'brick',BRICK)
            f.poly([(u,5.06,4.62),(x,5.06,4.62),(x,5.06,z),(u,5.06,h)],'metal_panel','#797369')
            f.poly([(x,-.08,z-.15),(u,-.08,h-.15),(u,-.08,h),(x,-.08,z)],'wood',CREAM)
        monitor(f,12.55,L-.08,4.97,4.63,2.83,lod)
    face(m,R[0],R[1],green)
    def west(f,L):
        storefront(f,L,'west',lod)
        monitor(f,0,6.18,3.01,5.89,.86,lod)
        monitor(f,6.18,15.13,3.47,5.19,1.87,lod)
        monitor(f,15.13,24.49,4.18,6.51,2.16,lod)
        monitor(f,24.49,L,3.07,6.0,1.88,lod)
    face(m,R[7],R[8],west)
    face(m,R[8],R[0],lambda f,L:storefront(f,L,'corner',lod))
    # Chamfered corner cap ties both pitches into the mitre.
    u = (R[8][0]-2.89,R[8][1])
    m.poly([(*R[8],6),(*R[0],4.86),(*a,7.83)],'roof_slate',SLATE)
    m.poly([(*R[8],6),(*a,7.83),(*u,7.88)],'roof_slate',SLATE)
    m.poly([(*R[8],4.62),(*R[0],4.62),(*R[0],4.86),(*R[8],6)],'brick',BRICK)
    deck = [(8.62,16.59),h]+R[2:7]+[(R[7][0]-2.83,R[7][1]),(8.52,-3.7),(8.03,-3.7),(8.03,5.18),(8.62,5.18)]
    m.poly([(*p,5.73) for p in deck],'roof_membrane','#77726a')
    for i in range(1,7):
        def rear(f,L):
            ops = []
            if i in (5,6):
                for k,x in enumerate(bays(L,round(L/3.4))):
                    if k==1:
                        ops.append(W(x,1.22,.08,2.57,frame=BLUE,bars=(0,0),
                                     head=None,sill=False,depth=.36))
                        if not lod:
                            entrance(f,x,1.22,BLUE,'#64584e',False)
                    else:
                        ops.append(W(x,1.51,1.45,2.91,frame=CREAM,bars=(2,1),head=None))
            wall(f,L,-1.2,5.74,BRICK,ops,lod)
            if not lod and i in (5,6):
                bx(f,.08,L-.08,-.12,.07,5.62,5.81,'#817b70','metal','')
                x = 1.5*L/round(L/3.4)
                bx(f,x-.94,x+.94,0,.72,2.74,2.89,BLUE,'metal')
                bx(f,x-.3,x+.3,.23,.41,2.67,2.74,'#f9efc5','lit_glass','')
        face(m,R[i],R[i+1],rear)
    for x0,x1,y0,y1,z in [(-3.8,7.85,4.04,5.11,6.27),(-6.4,-5.35,1.8,3.69,6.71),
                         (-5.97,-3.35,-.45,1.72,6.49)]:
        m.box(x0,x1,y0,y1,5.71,z,'metal_panel','#96938b','d')
        if not lod:
            for k in range(1,int(x1-x0)):
                m.box(x0+k,x0+k+.06,y0-.05,y1+.05,z-.27,z+.04,'metal','#747570','d')
    # Masonry vent straddles the return into the courtyard.
    m.box(-8.68,-7.36,-1.81,-.47,-1.2,9.44,'brick',BRICK,'d')
    m.box(-8.69,-7.35,-1.82,-.46,9.44,9.6,'stone','#a99681','d')
    for x,y,z,w,d in [(-6.48,4.65,6.74,1.48,3.52),(-1.49,12.23,10.24,2.31,1.68),
                      (.29,9.98,7.11,1.92,2.68),(7.63,4.97,9.42,1.38,1.62),
                      (7.33,-3.39,9.41,1.48,1.59),(-.91,5.23,7.79,1.49,1.35),
                      (6.13,2.29,7.05,2.37,2.16),(1.45,-8.01,6.7,2.63,1.71),(5.7,-12.59,6.8,2.6,1.77)]:
        m.box(x-w/2,x+w/2,y-d/2,y+d/2,5.55,z,'metal_panel','#85827e','d')
        if not lod:
            for k in range(6):
                m.box(x-w*.39,x+w*.39,y-d/2-.03,y-d/2,z-.83+.115*k,z-.76+.115*k,'metal','#44494a','b')


draw.angle = -6.09561
build = turned(draw)
