"""Mill Valley office and attached low storage wing.
Survey sections and two south perspectives documented in out/research.
Local y follows the storage ridge. The west step is part of the office.
"""
from math import atan2, pi, sin, cos
from mesh import Mesh

NAME = 'cloud_ma_112414_900479'
IDS = ['ma-112414_900479']
WHITE, CEDAR, STONE = '#e9e7e1', '#d6aa72', '#cec7bd'
GREEN, GLASS, DARK = '#134639', '#35454e', '#272727'


def window(m, x, w, foot, spring, rise, lod, entry=False):
    # Segmental fanlight and a projecting curved archivolt.
    r = w/2
    def arc(i, extra, depth):
        t = pi*i/12
        return (x+(r+extra)*cos(t), depth, spring+(rise+extra)*sin(t))
    m.poly([(x-r,-.02,foot),(x+r,-.02,foot)] +
           [arc(i,0,-.02) for i in range(13)], 'glass', GLASS)
    trim = GREEN if entry else WHITE
    for i in range(12):
        m.poly([arc(i,0,-.12),arc(i,.075,-.12),arc(i+1,.075,-.12),
                arc(i+1,0,-.12)],'paint',trim)
        if not lod:
            for e in (0,.075):
                face=[arc(i,e,0),arc(i,e,-.12),arc(i+1,e,-.12),arc(i+1,e,0)]
                m.poly(face if not e else face[::-1],'paint',trim)
    for a in (x-r-.075,x+r):
        m.box(a,a+.075,-.12,0,foot,spring,'paint',trim,'bud' if entry else 'bu')
    m.box(x-r,x+r,-.095,0,spring-.05,spring,'wood',trim,'b')
    if entry:
        m.box(x-.52,x+.52,-.1,-.03,foot,spring-.05,'wood','#622d20','bd')
    if lod:
        return
    for i in (3,6,9):
        m.tube((x,-.06,spring),arc(i,0,-.06),.014,n=6,color=trim)
    if entry:
        for s in (-1,1):
            a=x+s*.55
            m.box(a-.035,a+.035,-.13,0,foot,spring-.06,'wood',GREEN,'bd')
            m.box(x+s*.42,x+s*.06,-.126,-.1,.2,.72,'wood','#733e29','b')
        m.poly([(x+.28*cos(i*pi/12),-.112,1.45+.55*sin(i*pi/12))
                for i in range(24)],'glass','#253637')
        m.tube((x+.39,-.17,.89),(x+.39,-.17,1.18),.028,slot='metal',color='#d6b774')
        for z in (.89,1.18):
            m.tube((x+.39,-.17,z),(x+.39,-.09,z),.026,slot='metal',color='#aa8d57')
        for i in range(12):
            m.poly([arc(i,.09,-.62),arc(i,.09,-.06),arc(i+1,.09,-.06),
                    arc(i+1,.09,-.62)][::-1],'metal',GREEN)
    else:
        m.box(x-r-.1,x+r+.1,-.18,0,foot-.08,foot,'paint',WHITE,'b')
        for j in range(1,6):
            a=x-r+w*j/6
            thick=.036 if (j==3 if w<1.7 else j in (2,4)) else .012
            m.box(a-thick,a+thick,-.075,-.025,foot,spring-.05,'paint',WHITE,'b')
        for j in range(1,4):
            z=foot+(spring-foot)*j/4
            m.box(x-r,x+r,-.086,-.076,z-.015,z+.015,'paint',WHITE,'b')


def build(b,lod,m,pieces):
    h=Mesh()
    a=atan2(.93,11.74)
    south,join,north=-47.92,-37.87,48.86
    mid=-.53
    for lo,hi,y,end,eave,peak,c,slot in [
            (-7.04,5.98,south,join,5.80,8.49,'#69564d','roof_asphalt'),
            (-5.82,5.95,join,north,3.20,3.35,'#cecfcb','roof_seam')]:
        office=y==south
        center=(lo+hi)/2
        for l,r,z,t in [(lo,center,eave,peak),(center,hi,peak,eave)]:
            h.poly([(l,y,z),(r,y,t),(r,end,t),(l,end,z)],slot,c)
        for face,rev in [(y,False),(end,True)]:
            tri=[(lo,face,eave),(hi,face,eave),(center,face,peak)]
            h.poly(tri[::-1] if rev else tri,'wall_shingle' if office else 'metal_panel',
                   CEDAR if office else WHITE)
        if office:
            h.box(lo,hi,y,end,-.32,3.64,'stone',STONE,'du')
            h.box(lo,hi,y,end,3.64,eave,'wall_shingle',CEDAR,'du')
            front=Mesh()
            # Both LODs meet the door flush. Grade samples are in the
            # unrotated office frame, with pavement at -0.154 m at the toe.
            threshold=-.055
            # Leave the back open where concrete meets the foundation.
            profile=[(0,threshold),(-.26,threshold),(-2.38,-.154),(-2.38,-.26),(0,-.26)]
            for start,stop in zip(profile,profile[1:]):
                front.poly([(-1.1,*start),(-1.1,*stop),(1.1,*stop),(1.1,*start)],
                           'concrete','#b4aea1')
            for side in (-1,1):
                front.poly([(side*1.1,*pt) for pt in profile[::side]],
                           'concrete','#b4aea1')
            for dx in (-3.47,0,3.47):
                window(front,dx,1.62,3.72,5.27,.31,lod)
                window(front,dx,2.04 if dx else 1.78,.61 if dx else threshold,
                       2.4,.41,lod,dx==0)
            for side in (-1,1):
                x=side*6.51
                front.box(x,x-side*.25,-.14,.02,-.16,5.8,'paint',WHITE,'bd')
                front.tube((0,-.13,8.46),(x,-.13,5.77),.135,n=6,color=WHITE)
                if lod:
                    continue
                u=side*1.33
                front.box(u-.05,u+.05,-.26,0,1.82,2.12,'metal',DARK,'b')
                front.lathe([(0,1.66),(.13,1.78),(.11,2.02),(0,2.17)],8,
                            (u,-.27),'lit_glass','#e9c88c')
                for z in (1.77,2.04):
                    front.box(u-.14,u+.14,-.41,-.14,z-.03,z+.03,'metal',DARK)
            front.box(-.3,.3,-.09,0,6.7,7.3,'paint',WHITE,'b')
            front.box(-.16,.16,-.22,-.09,6.93,7.15,'metal',DARK,'b')
            h.add(front,(mid,y,0))
            for side in (-1,1):
                flank=Mesh()
                flank.box(-5,5,-.026,0,.52,5.79,'wall_shingle',CEDAR,'b')
                for u in (-1.55,1.55):
                    for z in (.74,3.78):
                        flank.box(u-.64,u+.64,-.1,-.03,z,z+1.62,'paint',WHITE,'b')
                        flank.box(u-.56,u+.56,-.11,-.1,z+.08,z+1.54,'glass',GLASS,'b')
                        if not lod:
                            flank.box(u-.56,u+.56,-.14,-.11,z+.8,z+.85,'paint',WHITE,'b')
                flank.box(-5,5,-.18,0,5.62,5.81,'paint',WHITE,'b')
                h.add(flank,(hi if side>0 else lo,(y+end)/2,0),side*pi/2)
        else:
            h.box(lo,hi,y,end,-.29,eave,'metal_panel',WHITE,'duf')
            for side in (-1,1):
                row=Mesh()
                length=end-y
                row.box(0,length,-.16,0,3,3.21,'metal',WHITE,'b')
                for j in range(28):
                    u=(j+.5)*length/28
                    row.box(u-1.32,u+1.32,-.025,0,.09,2.62,'metal_panel',GREEN,'b')
                    if lod:
                        continue
                    for p in (u-1.37,u+1.37):
                        row.box(p-.05,p+.05,-.145,0,.05,2.72,'metal',WHITE,'bd')
                    for i in range(1,20):
                        z=.1+i*.125
                        row.box(u-1.31,u+1.31,-.043,-.025,z,z+.023,'metal','#10392d','b')
                    row.box(u+1.13,u+1.36,-.16,-.03,.69,.78,'metal','#92928d','b')
                h.add(row,(hi if side>0 else lo,y if side>0 else end,0),side*pi/2)
    if not lod:
        for x in (-5.72,5.84):
            h.box(x-.07,x+.07,north,north+.13,.17,3.2,"metal",WHITE,"b")
            h.tube((x,north+.06,.21),(x,north+.24,.1),.072,slot="metal",color=WHITE)
        for x in (-6.94,5.88):
            h.box(x-.09,x+.09,join,join+.12,3.22,5.76,"paint",WHITE,"f")
    m.add(h,yaw=a)
