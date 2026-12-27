"""Eastern storage row behind the detached gabled gatehouse."""
from math import atan2, hypot
from mesh import Mesh

NAME = 'cloud_ma_111447_900140'
IDS = ['ma-111447_900140']
FRAME = '#e6dbc8'
SHUTTER = '#32668b'
STEEL = '#17364a'


def build(b, lod, m, pieces):
    ne,nw,sw,se = b['ring']
    # Scan crest is west of the centreline. Preserve both surveyed drip lines.
    def fold(a,b):
        return [x+.45*(y-x) for x,y in zip(a,b)]
    top = fold(nw,ne)
    toe = fold(sw,se)
    for a,c,d,e,h,k in [(sw,toe,top,nw,3.005,3.11),(toe,se,ne,top,3.11,2.99)]:
        def seam(t,z):
            return [(p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),v+z)
                    for p,q,v in ((a,e,h),(c,d,k))]
        m.poly(seam(0,0)+seam(1,0)[::-1],'roof_seam','#cbc9c2')
        if not lod:
            for j in range(1,67):
                t=j/67
                m.poly(seam(t,.014)+seam(t+.0007,.014)[::-1],'metal','#949892')

    # Measured south end has the office behind the camera. Keep the apron open.
    for side,(start,stop) in enumerate(((ne,nw),(nw,sw),(sw,se),(se,ne))):
        face=Mesh()
        box=face.box
        x,y=start
        dx,dy=stop[0]-x,stop[1]-y
        L=hypot(dx,dy)
        short=side in (0,2)
        pitch=L/(3 if short else 20)
        box(0,L,.012,.24,-.205,2.955,'concrete','#878885',skip='lr')
        box(0,L,-.165,.12,2.835,3.01,'paint',FRAME)
        if short:
            face.poly([(0,0,2.988),(L,0,2.988),(L*(.55 if side==0 else .45),0,3.11)],'metal',FRAME)
        grade=([-6,-3,-5,-7],[-7,-1,4,4,2,0,0,-1,-4,-3,-3,-2,1,3,4,3,2],
               [2,0,-1,-2],[-2,-3,-4,-4,-5,-7,-6,-5,-5,-7,-7,-7,-6,-4,-3,-3,-6])[side]
        for j in range(3 if short else 20):
            mid=(j+.5)*pitch
            k=mid/L*(len(grade)-1)
            low=int(k)
            z=(grade[low]*(1-k+low)+grade[low+1]*(k-low)+3)*.01
            half=1.315
            a,c=mid-half,mid+half
            # The gatehouse photograph resolves the split doors across the end.
            split=short or (side==1 and j in (0,1,2,3,4))
            box(j*pitch,a,-.137,.048,-.215,2.831,'paint',FRAME,skip='bud')
            box(c,(j+1)*pitch,-.137,.048,-.215,2.831,'paint',FRAME,skip='bud')
            box(a,c,-.072,.03,2.255,2.84,'metal_panel','#f5ebdf')
            box(a,c,-.031,.02,z,2.25,'metal',SHUTTER,skip='lrubd')
            box(a,c,-.158,.041,-.21,z-.001,'concrete','#aba99e')
            if split:
                box(mid-.065,mid+.065,-.086,.035,z+.002,2.252,'metal',STEEL)
            if lod:
                continue
            for u in (a+.03,c-.03):
                box(u-.03,u+.03,-.095,.036,z+.003,2.253,'metal',STEEL)
            for u in ([mid-.2,mid+.2] if split else [c-.19]):
                box(u-.08,u+.08,-.096,-.02,1.025,1.092,'metal','#c3c3be')
                box(u-.032,u+.032,-.124,-.09,1,1.066,'metal','#484540')
            for row in range(1,24):
                h=z+(2.25-z)*row/24
                face.poly([(a,-.032,h),(c,-.032,h),(c,-.048,h+.022),(a,-.048,h+.022)],'metal','#426f8e')
            for row in range(5):
                h=2.31+.108*row
                box(a,c,-.091,-.071,h,h+.017,'metal','#c1bdb5',skip='lrbd')
            if side==1 and j in (4,9,14,18):
                u=c+.14
                box(u-.045,u+.045,-.225,-.126,z+.11,2.85,'metal','#ded9ce')
                box(u-.058,u+.058,-.25,-.129,z+.074,z+.18,'metal','#908e88')
        if side==2:
            face.tube((.05,-.31,-.21),(.05,-.31,1.21),.078,n=16,slot='paint',color='#ffea00')
            if not lod:
                face.tube((.05,-.31,1.04),(.05,-.31,1.072),.08,color='#544523')
        m.add(face,(x,y,0),atan2(dy,dx))
