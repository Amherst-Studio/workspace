"""Third row from west. South equipment and 28 east doors from the two
operator aerial photographs. West rhythm and north cladding inferred.
"""
from math import atan2, dist, pi, sin, cos
from mesh import Mesh

NAME='cloud_ma_112379_900474'
IDS=['ma-112379_900474']
WHITE='#dedfdc'
RIB='#c6c9c6'
SHUTTER='#104033'


def endcap(q,w,south,lod):
    q.box(0,w,0,.21,-.28,3.2,'metal_panel',WHITE,'lrubd')
    q.poly([(0,0,3.2),(w,0,3.2),(w/2,0,3.32)],'metal',RIB)
    q.box(0,w,-.07,0,2.61,2.68,'metal',RIB,'b')
    if not lod:
        for j in range(32):
            x=w*(j+.5)/32
            q.box(x-.014,x+.014,-.025,0,.08,3.19,'metal',WHITE,'b')
        q.box(0,w,-.058,0,.04,.12,'metal',RIB,'b')
    if south:
        x=w/2
        q.box(x-.14,x+.14,-.205,-.015,2.83,3.04,'metal','#414545','b')
        for u in (-.13,w+.13):
            octagon=[(u+.105*cos(j*pi/4),-.11+.105*sin(j*pi/4)) for j in range(8)]
            for a,b1 in zip(octagon,octagon[1:]+octagon[:1]):
                q.poly([(*a,-.18),(*b1,-.18),(*b1,1.12),(*a,1.12)],'paint','#ffaf00')
            q.poly([(*a,1.12) for a in octagon],'paint','#ffaf00')
        if not lod:
            q.box(x-.13,x+.13,-.18,-.03,2.795,2.83,'lit_glass','#f8ebcf','u')
            q.box(x-.16,x+.16,-.195,-.02,.72,1.37,'metal','#8e9495','b')
            q.tube((x,-.19,1.15),(x,-.26,1.15),.105,n=10,slot='glass',color='#444b4b')
            for u in (x-.085,x+.085):
                q.tube((u,-.085,.02),(u,-.085,.73),.031,n=6,slot='metal',color=RIB)


def drive(q,length,lod,east):
    pitch=length/28
    q.box(0,length,0,.23,-.31,.1,'concrete','#ada89c','bdlr')
    q.box(0,length,0,.2,2.67,3.2,'metal_panel',WHITE,'bulr')
    q.box(0,length,-.11,.02,3.07,3.21,'metal',RIB,'b')
    for j in range(28):
        c=(j+.5)*pitch
        a,b=c-1.29,c+1.29
        q.box(j*pitch,a,0,.17,.1,2.67,'metal_panel',WHITE,'lbud')
        q.box(b,(j+1)*pitch,0,.17,.1,2.67,'metal_panel',WHITE,'rbud')
        q.poly([(a,.13,.1),(b,.13,.1),(b,.13,2.67),(a,.13,2.67)],'metal',SHUTTER)
        if lod:
            continue
        q.box(a+.008,b-.008,.044,.13,.1,.16,'metal',RIB,'bd')
        for x in (a-.04,b+.04):
            q.box(x-.04,x+.04,-.032,0,.11,2.68,'metal',RIB,'b')
        for k in range(25):
            z=.2+.097*k
            q.extrude([(.13,z),(.102,z+.021),(.13,z+.052)],a,b,'metal','#10392c',caps=False)
        q.box(b-.18,b+.04,-.06,.13,.81,.89,'metal','#929187','b')
        q.box(b-.108,b-.035,-.098,-.06,.76,.855,'metal','#625e52','b')
        q.box(c-.13,c+.13,.015,.06,.12,.18,'metal','#535954','b')
    if not lod:
        for i in ([4,10,16,22,27] if east else [1,7,13,19,25]):
            u=i*pitch
            q.box(u-.061,u+.061,-.115,0,.2,3.07,'metal',WHITE,'bu')
            q.tube((u,-.06,.22),(u,-.2,.1),.064,n=8,slot='metal',color=WHITE)


def build(b,lod,m,pieces):
    ring=b['ring']
    for i,p in enumerate(ring):
        r=ring[(i+1)%4]
        wall=Mesh()
        if i%2:
            drive(wall,dist(p,r),lod,i==3)
        else:
            endcap(wall,dist(p,r),i==2,lod)
        m.add(wall,(*p,0),atan2(r[1]-p[1],r[0]-p[0]))
    def crown(i):
        return (*(sum(pair)/2 for pair in zip(ring[i],ring[i+1])),3.32)
    N,S=crown(0),crown(2)
    for a,d,l,r in [(1,2,S,N),(3,0,N,S)]:
        m.poly([(*ring[a],3.2),(*ring[d],3.2),l,r],'roof_seam','#bcbebd')
