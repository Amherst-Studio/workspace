"""Low yard gable fitted to two survey planes. Openings and finishes are inferred."""
import math
import mesh
import numpy as np

IDS=['ma-110311_899211']
NAME='low_cross_yard_roof'
SEAT={IDS[0]:0}

def draw_envelope(b,lod,m,pieces):
    north=(-.02243,-.63949,4.71841)
    south=(.02257,.67644,5.57281)
    def high(x,y):
        return min(ax*x+ay*y+c for ax,ay,c in (north,south))
    def ridge(x):
        return ((south[0]-north[0])*x+south[2]-north[2])/(north[1]-south[1])
    # Limit the eastern overhang so it stays clear of the adjacent gable.
    ring=np.array(b['ring'])
    u=ring[2]-ring[1]
    u/=np.linalg.norm(u)
    v=np.array([-u[1],u[0]])
    lip=ring+np.array([-.12*u+.1*v,-.12*u-.53*v,.34*u-.53*v,.34*u+.1*v])
    def split(base):
        q=[]
        for j,(a,e) in enumerate(zip(base,np.roll(base,-1,axis=0))):
            q.append(a)
            if j in (0,2):
                t=(ridge(a[0])-a[1])/(e[1]-a[1]-ridge(e[0])+ridge(a[0]))
                q.append(a+t*(e-a))
        return q
    def pt(q,h=0):
        return (*q,high(*q)+h)
    trim='#e4e0d6'
    roof=split(lip)
    for ids in ((1,2,3,4),(4,5,0,1)):
        m.poly([pt(roof[i]) for i in ids],'roof_seam','#c6c5be')
        m.poly([pt(roof[i],-.115) for i in reversed(ids)],'wood',trim)
    for a,e in zip(roof,roof[1:]+roof[:1]):
        m.poly([pt(a,-.115),pt(e,-.115),pt(e),pt(a)],'wood',trim)
    path=split(ring)
    for a,e in zip(path,path[1:]+path[:1]):
        m.poly([(*a,-.42),(*e,-.42),(*e,.1),(*a,.1)],'concrete','#948e83')
        m.poly([(*a,.1),(*e,.1),pt(e,-.115),pt(a,-.115)],'board_batten','#a29e90')

def build(b,lod,m,pieces):
    draw_envelope(b,lod,m,pieces)
    ring=np.array(b['ring'])
    trim='#e4e0d6'
    gray='#525c5c'
    oak='#706956'
    metal='#3a3937'
    for j,(a,e) in enumerate(zip(ring,np.roll(ring,-1,axis=0))):
        length=np.linalg.norm(e-a)
        u=(e-a)/length
        f=mesh.Mesh()
        def slab(x,w,z,h,d1,d2,col=trim,slot='wood'):
            assert w/2<=x<=length-w/2 and h>0 and d1<d2
            if lod and slot!='concrete':
                d2=.028 if d1>.04 else .012
                d1=0
            f.box(x-w/2,x+w/2,-d2,-d1,z,z+h,slot,col,skip='lrdbu' if lod else 'b')
        def sash(x):
            slab(x,1.31,1.19,.89,.001,.055)
            slab(x,1.13,1.27,.72,.05,.064,gray,'glass')
            if not lod:
                slab(x,1.42,1.14,.095,.023,.14)
                slab(x,.055,1.27,.72,.062,.092)
                slab(x,1.13,1.61,.043,.062,.097)
        def doors(x,z):
            slab(x,3.11,z,2.39,.002,.07)
            for sign in [-1,1]:
                t=x+sign*.729
                slab(t,1.446,z,2.245,.068,.09,oak,'board_batten')
                if lod:continue
                for h in [.058,1.055,2.057]:
                    slab(t,1.414,z+h,.124,.089,.125,'#928973')
                for side in [-1,1]:
                    slab(t+side*.65,.11,z,2.245,.115,.141,'#958d7a')
                slab(x+sign*.19,.058,z+.85,.217,.089,.153,metal,'metal')
                for h in [.36,1.75]:
                    slab(x+sign*1.43,.175,z+h,.075,.072,.15,metal,'metal')
            if not lod:
                slab(x,3.26,z+2.352,.063,.038,.175,metal,'metal')
        if j==0:
            t=4.0
            slab(t,1.224,-.056,2.22,.002,.094)
            slab(t,1.022,-.051,2.1,.09,.116,oak,'board_batten')
            slab(t,1.23,-.42,.369,.0,.18,'#978d7f','concrete')
            if not lod:
                slab(t,.792,1.13,.72,.114,.138,gray,'glass')
                slab(t,.045,1.13,.72,.135,.16)
                slab(t,.792,1.46,.042,.135,.16)
                slab(t+.4,.06,.84,.16,.11,.18,metal,'metal')
                slab(t,1.37,2.13,.069,.0,.153)
            sash(1.61)
        if j==1:
            doors(4.09,-.012)
            doors(9.0,.009)
            sash(14.0)
        if j==3:
            for t in [2.91,7.65,12.37]:
                sash(t)
        if j in (0,2):
            t=4.34 if j==0 else 3.21
            slab(t,1.15,3.12,.837,.0,.05)
            slab(t,.984,3.2,.68,.048,.06,metal,'metal')
            if not lod:
                for i in range(6):
                    slab(t,.98,3.239+i*.104,.05,.058,.114,'#bbb7ab')
        for t in (.089,length-.089):
            pt=a+u*t
            h=min(4.71841-.02243*pt[0]-.63949*pt[1],5.57281+.02257*pt[0]+.67644*pt[1])
            slab(t,.143,.1,h-.284,.001,.051)
        m.add(f,at=(*a,0),yaw=math.atan2(u[1],u[0]))
