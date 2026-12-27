"""East entrance from assessor 7712. Stepped west roof from 2024 returns.
Only exposed glazing is represented. Concealed openings remain unresolved."""
from math import radians
from mesh import Mesh

NAME = 'cloud_toa_9253'
IDS = ['toa-9253']


def build(b,lod,m,pieces):
    g=Mesh()
    siding,trim,shingle='#dedbc7','#f6f4ec','#939099'
    def part(a,b,c,d,e,f,color=trim,slot='paint'):
        g.box(a,b,c,d,e,f,slot,color)
    def section(a,b,breaks,lo,hi):
        # Inset end walls run to the soffit. End overhangs stop at each step.
        def level(u):
            for (y,z),(v,t) in zip(breaks,breaks[1:]):
                if y<=u<=v:
                    return z+(t-z)*(u-y)/(v-y)-.15
        l=breaks[0][0]+.26
        r=breaks[-1][0]-.26
        cap=[(l,level(l))]+[(y,z-.15) for y,z in breaks[1:-1]]+[(r,level(r))]
        g.extrude([(l,-.41),(r,-.41)]+cap[::-1],a,b,'clapboard',siding)
        part(a,b,l-.015,r+.015,-2.29,-.38,'#858281','concrete')
        for (y,z),(v,t) in zip(breaks,breaks[1:]):
            g.extrude([(y,z),(v,t),(v,t-.16),(y,z-.16)],lo,hi,'roof_asphalt',shingle)
        y,z=breaks[0]
        part(lo+.02,hi-.02,y-.015,l+.02,z-.24,z-.12)
    section(-10.32,1.8,[(-5.66,3.47),(-.61,8.36),(4.36,6.23)],-10.64,2.03)
    section(1.8,3.64,[(-4.51,3.23),(-.49,7.49),(4.35,5.83)],1.8,3.64)
    section(3.64,8.38,[(-4.51,3.23),(-1.72,6.94),(-.14,5.46),(7.61,3.55)],3.64,8.51)
    section(8.38,9.66,[(-4.51,3.23),(-1.72,6.94),(-.14,5.46),(4.02,4.37)],8.51,9.66)
    section(9.66,10.08,[(-4.51,3.23),(-1.72,6.94),(-.14,5.46),(3.06,4.65)],9.66,10.4)
    # East face. A single sash to the south and a strip of glass behind shrubs.
    for a,b,z in [(-8.63,-7.38,1.17),(-2.41,.18,2.39)]:
        part(a,b,-5.445,-5.39,z+.008,2.76,'#394349','glass')
        for x in [a,b]:
            part(x-.065,x+.065,-5.57,-5.35,z+.01,2.77)
        part(a-.1,b+.1,-5.62,-5.38,z-.083,z)
        part(a-.09,b+.09,-5.56,-5.32,2.77,2.88)
        if not lod and z<2:
            part(a+.06,b-.06,-5.51,-5.42,1.94,2)
    x=-5.56
    part(x-.51,x+.51,-5.46,-5.38,.34,2.58,'#d1d5c8','wood')
    part(x-.374,x+.374,-5.506,-5.43,1.04,2.37,'#344749','glass')
    for s in [-1,1]:
        u=x+s*.59
        part(u-.081,u+.081,-5.66,-5.36,.32,2.68)
    part(x-.72,x+.72,-5.69,-5.33,2.67,2.82)
    part(x-.68,x+.68,-5.78,-5.34,.23,.354,'#938e84','metal')
    # One broad pad above rising lawn.
    part(x-.82,x+.82,-6.67,-5.37,-2.35,.265,'#908d81','stone')
    for j in range(len(g.v)-24,len(g.v)):
        u,v,w=g.v[j]
        if w>0:
            g.v[j]=(u,v,w+.04*(u-x)*(-5.37-v)/1.30)
    if not lod:
        for z in [1.01,1.52,2.37]:
            part(x-.41,x+.41,-5.55,-5.44,z,z+.053)
        for dx in [-.4,.4]:
            part(x+dx-.024,x+dx+.024,-5.54,-5.425,1.065,2.37)
        g.tube((x+.445,-5.44,1.47),(x+.445,-5.71,1.47),.055,color='#605446')
        for a,y in [(-4.54,-5.4),(2.37,-4.25)]:
            g.tube((a,y+.03,2.57),(a,y-.37,2.57),.04,color='#37332c')
            g.lathe([(.02,2.1),(.123,2.19),(.123,2.47),(.175,2.49),(.035,2.62)],center=(a,y-.37),color='#443e33')
            for dz in [2.17,2.46]:
                part(a-.142,a+.142,y-.52,y-.22,dz,dz+.026,'#2c2c27','metal')
        for a in [-10.23,1.72]:
            part(a-.074,a+.074,-5.51,-5.35,-.35,3.29)
    m.add(g,yaw=radians(103.55))
