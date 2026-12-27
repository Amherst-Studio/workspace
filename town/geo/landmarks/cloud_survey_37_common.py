"""Tanglewood houses: straight eaves, trim and opening details.

The two nearby houses use the same size casing and cornice. Each builder
supplies its own survey dimensions, apertures and inferred palette.
"""
from mesh import Mesh
from old_campus_common import W, bx, face, lamp, q, wall


def sash(x,z,w=.96,h=1.39):
    return W(x,w,z,z+h,bars=(0,1),depth=.13,frame='trim',head=None,sill=False)


def entry(x,z=.15,w=1.07):
    return W(x,w,z,z+2.10,door=True,depth=.17,leaf='door',head=None)


def garage(x,z=.07,w=2.46):
    return W(x,w,z,z+2.21,door=True,depth=.15,leaf='trim',head=None,garage=True)


def wall_side(m,a,b,top,lod,p,openings=(),foot=-.48,foundation_top=.055):
    def draw(f,length):
        ops=[dict(o, frame=p['trim'],leaf=p['door']) for o in openings]
        wall(f,length,foot,top,p['wall'],ops,lod,slot='clapboard')
        bx(f,.012,length-.012,-.015,.024,foot-.02,foundation_top,p['foundation'],'concrete')
        if not lod:
            for x in (.01,length-.093):
                bx(f,x,x+.083,-.018,.031,foundation_top+.005,top,p['trim'],'wood',skip='bd')
            for o in ops:
                x,y,z,w=(o[k] for k in ('x0','x1','z0','z1'))
                if o.get('garage'):
                    q(f,x+.016,y-.016,z+.02,w-.013,-.078,p['trim'],'wood')
                    for height in (.52,1.04,1.56,2.08):
                        q(f,x+.024,y-.024,z+height,z+height+.024,-.073,p['foundation'],'wood')
                for l,r,d,u in ((x-.064,x,z,w),(y,y+.064,z,w),
                                (x-.064,y+.064,w,w+.063),
                                (x-.064,y+.064,z-.041,z)):
                    bx(f,l,r,-.01,.038,d,u,p['trim'],'wood')
    face(m,a,b,draw)


def span(m,box,crest,peak,k1,k2,lod,p,openings=((),(),(),()),
         over=.35,foot=-.48,wall=True,foundation_top=.055):
    """Rectangular gable; y is along pitch, with separate slopes for saltboxes."""
    a,b,c,d=box
    def h(y):
        return peak-(k1 if y<crest else k2)*abs(y-crest)
    base=min(h(c),h(d))
    if wall:
        wall_side(m,(a,c),(b,c),h(c),lod,p,openings[0],foot,foundation_top)
        wall_side(m,(b,d),(a,d),h(d),lod,p,openings[1],foot,foundation_top)
        wall_side(m,(b,c),(b,d),base,lod,p,openings[2],foot,foundation_top)
        wall_side(m,(a,d),(a,c),base,lod,p,openings[3],foot,foundation_top)
    for x,right in ((a,False),(b,True)):
        edge=[(x,c,base),(x,d,base),(x,d,h(d)),(x,crest,peak),(x,c,h(c))]
        edge=list(dict.fromkeys(edge))
        m.poly(edge if right else edge[::-1],'clapboard',p['wall'])
    for y0,y1 in ((c-over,crest),(crest,d+over)):
        x0,x1=a-over,b+over
        pts=[(x0,y0,h(y0)),(x1,y0,h(y0)),(x1,y1,h(y1)),(x0,y1,h(y1))]
        m.poly(pts,'roof_asphalt',p['roof'])
        if not lod:
            m.poly([(x,y,z-.13) for x,y,z in pts[::-1]],'wood',p['trim'])
            for x,positive in ((x0,False),(x1,True)):
                e=[(x,y0,h(y0)-.13),(x,y1,h(y1)-.13),
                   (x,y1,h(y1)),(x,y0,h(y0))]
                m.poly(e if positive else e[::-1],'wood',p['trim'])
            y=y0 if y0<crest else y1
            m.box(x0+.031,x1-.031,y-.024,y+.024,h(y)-.165,h(y)-.006,'wood',p['trim'])


def landing(m,x,y,z,side,p,lod):
    f=Mesh()
    f.box(-.65,.65,.005,.68,z-.23,z-.025,'concrete',p['foundation'])
    f.box(-.73,.73,.681,.91,z-.31,z-.135,'concrete',p['foundation'])
    if not lod:
        f.box(-.81,.81,-.03,.80,z+2.19,z+2.32,'wood',p['trim'])
        face(f,(.65,0),(-.65,0),lambda o,l:lamp(o,.19,z+1.9))
    m.add(f,at=(x,y,0),yaw=side)
