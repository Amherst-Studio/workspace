"""Clark Avenue row beside the trail.
MEASURED 2024 footprint, two ridges, repeated cross gables and shed roofs.
FOUND Esri World Imagery and https://www.openstreetmap.org/#map=19/42.31516/-72.63517
INFERRED Attached residential bays and a converted utility end.
MADE UP Elevations, finishes, door placement and number of openings.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, bays, bx, face, q, shade, turned, uv, wall

from old_campus_common import offset, opening

IDS = ['ma-106421_896696']
NAME = 'clark_row'
TRIM = '#e7dbbe'
ROOF = '#96928a'
WALL = '#af804d'
BAY = '#63817d'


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


def doorstep(f,x,leaf,lod,w=1.22):
    if lod:
        return
    entrance(f,x,w,TRIM,leaf,False)
    for u in (x-.38,x+.38):
        bx(f,u-.024,u+.024,-.23,-.155,.22,1.54,shade(leaf,1.4),'wood')
    a = w/2-.18
    for h in (.36, .96):
        bx(f,x-a,x+a,-.36,-.27,h,h+.58,leaf,'wood')
        bx(f,x-a+.085,x+a-.085,-.27,-.248,h+.08,h+.5,shade(leaf,.78),'wood')
    bx(f,x-a,x+a,-.35,-.24,1.54,1.6,leaf,'wood')
    for x1 in (x-.32,x+.32):
        bx(f,x1-.065,x1+.065,-.28,-.12,2.29,2.44,'#ffe6ac','lit_glass','')


def slab(m, plan, level, finish, color, trim, lod, depth=.18):
    """Pitched plane with a closed rake and soffit. Plan runs CCW."""
    top = [(x,y,level(x,y)) for x,y in plan]
    low = [(x,y,z-depth) for x,y,z in top]
    m.poly(top, finish, color)
    if not lod:
        m.poly(low[::-1], 'wood', trim)
    for i in range(len(plan)):
        m.poly([low[i-1],low[i],top[i],top[i-1]], 'wood', trim)


def rect(a,b,c,d):
    return [(a,c),(b,c),(b,d),(a,d)]


def run_wall(m,p,r,profile,color,doors,lod,base=-1.2):
    """Build straight courses below a triangular gable or a shed rake."""
    def draw_face(f,L):
        top = min(z for u,z in profile)-.09
        ops = []
        if L > 2 and base < 0:
            count = max(1,round(L/2.56))
            for k,x in enumerate(bays(L,count)):
                for j in range(2):
                    h = 3.31*j
                    if h+2.6 > top:
                        continue
                    if not j and k in doors:
                        ops.append(W(x,1.22,.08,2.49,depth=.36,head=None,
                                     sill=False,bars=(0,0),frame=TRIM))
                        doorstep(f,x,('#713a2d','#224b48','#594032')[k%3],lod)
                        bx(f,x-1.07,x+1.07,0,1.12,2.63,2.82,'#4a5f5e','roof_seam')
                        if not lod:
                            for xx in (x-.89,x+.89):
                                f.tube((xx,-.06,3.09),(xx,-.97,2.82),.028,n=6,slot='metal',color='#49433c')
                    else:
                        ops.append(W(x,1.12 if k%4 else 1.34,h+.8,h+2.58,
                                     frame=TRIM,bars=(1,2),head=None,
                                     glass=('#384850','#4c585a','#374445')[(j+k)%3]))
        wall(f,L,base,top,color,ops,lod,'clapboard')
        f.poly([(0,0,top),(L,0,top)]+[(u*L,0,z) for u,z in profile[::-1]],'clapboard',color)
    face(m,p,r,draw_face)


def main_roof(m,a,b,y0,ridge,y1,peak,pitch,centers,color,lod):
    for sign,v in ((-1,y0),(1,y1)):
        lo,hi = sorted([ridge,v+sign*.4])
        plan = rect(a-.35,b+.35,lo,hi)
        if sign > 0 and a < -30:
            plan = plan[:3]+[(-34.95,hi),(-34.95,6.86),(a-.35,6.86)]
        slab(m,plan,lambda x,y:peak-pitch*abs(y-ridge),
             'roof_asphalt',ROOF,TRIM,lod)
        # Each cross ridge dies into the main slope. The cheeks extend into
        # that roof and finish with a paired window below a closed pediment.
        for x in centers:
            if sign > 0:
                v = 7.53 if a < -30 else 8.92+.008*(x+12)
            else:
                v = -3.19
            z = peak-.76
            edge = z-1.72
            w = 1.93
            near,far = sorted([v+sign*.31,ridge+sign*.57])
            for s in (-1,1):
                l,r = sorted([x,x+s*(w+.12)])
                slab(m,rect(l,r,near,far),lambda u,v:z-.88*abs(u-x),
                     'roof_asphalt',shade(ROOF,.95),TRIM,lod,.145)
                p = [(x+s*w,v,6.41),(x+s*w,ridge+sign*.64,6.41),
                     (x+s*w,ridge+sign*.64,edge),(x+s*w,v,edge)]
                m.poly(p if s*sign<0 else p[::-1],'clapboard',color)
            # Frame the attic lights across the spring line of the gable.
            def light(f,L):
                bottom = peak-pitch*abs(v-ridge)-.13
                h = max(8.54,bottom+.33)
                cap = h+1.18
                left = .99
                for a1,b1 in ((0,left),(L-left,L)):
                    f.poly([(a1,0,bottom),(b1,0,bottom),(b1,0,z-.88*abs(b1-w)),
                            (a1,0,z-.88*abs(a1-w))],'clapboard',color)
                q(f,left,L-left,bottom,h,0,color,'clapboard')
                q(f,left,w-.87,h,cap,0,color,'clapboard')
                q(f,w+.87,L-left,h,cap,0,color,'clapboard')
                f.poly([(left,0,cap),(L-left,0,cap),(L-left,0,z-.88*(w-left)),
                        (w,0,z),(left,0,z-.88*(w-left))],'clapboard',color)
                if lod:
                    q(f,w-.87,w+.87,h,cap,0,'#435159','glass')
                else:
                    opening(f,W(w,1.74,h,cap,head=None,bars=(1,1),frame=TRIM),color,'clapboard')
            face(m,(x+sign*w,v),(x-sign*w,v),light)


def draw(m,b,lod,pieces):
    r = uv(b['ring'],draw.angle)
    def at(i,x):
        (a,c),(b,d) = r[i],r[(i+1)%len(r)]
        return (x,c+(d-c)*(x-a)/(b-a))
    front,back = at(6,12.49),at(0,12.49)
    join = at(6,-14.86)
    def straight(p,t,z,color,doors=()):
        run_wall(m,p,t,[(0,z),(1,z)],color,doors,lod)
    def end(p,t,peak,ridge,k,color,base=-1.2):
        y,v = p[1],t[1]
        run_wall(m,p,t,[(0,peak-k*abs(y-ridge)),((ridge-y)/(v-y),peak),
                        (1,peak-k*abs(v-ridge))],color,(),lod,base)
    main_roof(m,-36.89,-14.86,-3.23,1.08,7.68,12.14,.78,
              [-31.65,-26.8,-22.4,-17.15],WALL,lod)
    main_roof(m,-14.86,12.49,-3.23,1.86,9.08,12.64,.8,
              [-8.6,-3.58,8.45],BAY,lod)
    straight(r[6],join,8.79,WALL,(1,4,7))
    straight(join,front,8.59,BAY,(2,4,8))
    run_wall(m,back,r[1],[(0,6.78),(1,6.93)],BAY,(2,7),lod)
    run_wall(m,r[1],r[2],[(0,6.93),(1,8.02)],BAY,(),lod)
    run_wall(m,r[2],r[3],[(0,7.04),(1,6.9)],WALL,(1,6),lod)
    run_wall(m,r[3],r[4],[(0,6.9),(1,7.91)],WALL,(),lod)
    straight(r[4],r[5],7.99,WALL)
    end(r[5],r[6],12.14,1.08,.78,WALL)
    end(front,back,12.64,1.86,.8,BAY,2.6)
    # Closed gable ends behind the chevron where the ridge moves north.
    end((-14.87,-3.23),(-14.87,7.56),12.14,1.08,.78,WALL,6.63)
    end((-14.85,7.56),(-14.85,-3.23),12.64,1.86,.8,BAY,6.63)
    # Low angled service range with a higher north lean-to and an east cap.
    east = [front]+r[7:]+[r[0],back]
    roofs = [(east,lambda x,y:3.98-.105*y,'#b8b5ab',-1.2),
             (rect(12.53,23.6,1.18,9.1),lambda x,y:7.41-.103*y,'#868786',3.0),
             ([r[9],r[10],r[11],r[12],r[13],r[14],(30.45,-1.82)],
              lambda x,y:5.33-.05*(x-32)-.145*y,'#a6a699',3.15)]
    for j,(ring,level,col,base) in enumerate(roofs):
        slab(m,offset(ring,.31),level,'roof_membrane',col,TRIM,lod)
        for i,p in enumerate(ring):
            if not j and i in (3,4,5,6,7,len(ring)-1):
                continue
            other = ring[(i+1)%len(ring)]
            run_wall(m,p,other,[(0,level(*p)-.08),(1,level(*other)-.08)],
                     '#ae9f81' if not j else '#817b67',(1,) if i in (0,1) else (),lod,-1.2 if j == 2 and i < 5 else base)


draw.angle = 40.8585
build = turned(draw)
