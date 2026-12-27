"""Hadley, narrow gate row. Paired lockers at the camera corner."""
from math import atan2, hypot
from mesh import Mesh

NAME = 'cloud_ma_111434_900127'
IDS = ['ma-111434_900127']
IVORY = '#e5dac6'
BLUE = '#32668b'
TRACK = '#19364a'


def build(b, lod, m, pieces):
    r = b['ring']
    # Low folded deck. The last few metres by the gate have brighter sheets.
    n, w, s, e = r
    north, south = [(a+c)/2 for a,c in zip(n,w)], [(a+c)/2 for a,c in zip(s,e)]
    for a,c,d,f in ((s,south,north,w),(south,e,n,north)):
        z = [3.12 if p in (north,south) else 3.035 for p in (a,c,d,f)]
        def sheet(t):
            return [(x+(u-x)*t,y+(v-y)*t,h) for (x,y),(u,v),h in zip((a,c),(f,d),z)]
        for l,h,col in [(0,.082,'#ecebe3'),(.082,1,'#cccac4')]:
            m.poly(sheet(l)+sheet(h)[::-1], 'roof_seam', col)
        if not lod:
            for k in range(1,66):
                m.poly([(x,y,z+.012) for x,y,z in sheet(k/66)+sheet(k/66+.0006)[::-1]],'metal','#a3a6a4')

    for side,(a,c) in enumerate(zip(r,r[1:]+r[:1])):
        dx,dy=c[0]-a[0],c[1]-a[1]
        length=hypot(dx,dy)
        wall=Mesh()
        box=wall.box
        count=2 if side%2==0 else 20
        pitch=length/count
        box(0,length,.003,.23,-.23,2.98,'concrete','#888781')
        box(0,length,-.18,.09,2.87,3.055,'metal',IVORY)
        if side%2==0:
            wall.poly([(0,0,3.035),(length,0,3.035),(length/2,0,3.12)],'metal',IVORY)
        for j in range(count+1):
            x=j*pitch
            box(max(0,x-.17),min(length,x+.17),-.16,.03,-.222,2.88,'paint',IVORY)
        for j in range(count):
            x=(j+.5)*pitch
            paired=side in (0,2) or (side==3 and j in (0,4,5,6,7)) or (side==1 and j>=16)
            foot=([-.055,-.042] if side==0 else [.055,.03])[j % 2]
            if side in (1,3):
                levels=([-6,-3,-2,-3,-5,-5,-5,-1,1,0,2,3,3,3,3,5,3] if side==1
                        else [-5,-4,-6,-8,-9,-10,-9,-8,-6,-5,-6,-4,-4,-5,-4,-6,-12])
                t=16*x/length
                k=int(t)
                foot=(levels[k]+(t-k)*(levels[k+1]-levels[k]))*.01+.03
            box(x-1.4,x+1.4,-.09,.015,2.281,2.87,'metal_panel','#f5ebdf')
            box(x-1.34,x+1.34,-.042,.01,foot,2.28,'metal',BLUE,skip='lrubd')
            box(x-1.34,x+1.34,-.18,.024,-.21,foot-.001,'concrete','#aba69a')
            if paired:
                box(x-.07,x+.07,-.095,.019,foot+.002,2.29,'metal',TRACK)
            if lod:
                continue
            for k in range(1,23):
                h=foot+k*(2.28-foot)/23
                wall.poly([(x-1.33,-.044,h),(x+1.33,-.044,h),(x+1.33,-.058,h+.019),(x-1.33,-.058,h+.019)],'metal','#346081')
            for sign in (-1,1):
                u=x+sign*1.32
                box(u-.028,u+.028,-.083,.022,foot+.004,2.29,'metal',TRACK)
            for off in ((-.21,.21) if paired else (1.17,)):
                box(x+off-.074,x+off+.074,-.11,-.04,1,1.073,'metal','#b7b9b8')
                box(x+off-.024,x+off+.024,-.132,-.10,.975,1.04,'metal','#484b4b')
            for k in range(5):
                h=2.32+k*.107
                box(x-1.35,x+1.35,-.108,-.08,h,h+.018,'metal','#d0d0d0',skip='lrbd')
        if side==2:
            for u in (.03,length-.03):
                wall.tube((u,-.34,-.23),(u,-.34,1.29),.081,n=16,slot='paint',color='#fed900')
                if not lod:
                    wall.tube((u,-.34,1.15),(u,-.34,1.18),.084,color='#36302c')
            if not lod:
                box(length-.15,length-.008,-.22,0,1.32,1.57,'metal','#686460')
                box(length-.16,length-.02,-.24,-.20,1.38,1.52,'glass','#222929')
                wall.tube((length,-.15,2.83),(length+.17,-.28,2.74),.071,color='#343535')
        m.add(wall,(*a,0),atan2(dy,dx))
