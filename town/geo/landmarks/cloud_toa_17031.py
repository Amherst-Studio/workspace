"""Orchard red tile house. Assessor oblique for pergola, centre portico,
shutters and dormer. Garage enclosure inferred from UGR sketch and flat roof returns."""
from math import atan2
from mesh import Mesh

NAME = 'orchard_pergola'
IDS = ['toa-17031']


def build(b,lod,m,pieces):
    q = Mesh()
    B = q.box
    white, plaster, tile = '#f7faf7', '#aaa295', '#e0c3b7'
    def paint(a,c,y,Y,z,Z):
        B(a,c,y,Y,z,Z,'paint',white)

    def hip(l,r,f,k,h,H,A,C):
        corners = [(l,f,h),(r,f,h),(r,k,h),(l,k,h)]
        for i in range(4):
            a,c=corners[i],corners[(i+1)%4]
            if A[1]==C[1]:
                end=[C,A] if i==0 else [C] if i==1 else [A,C] if i==2 else [A]
            else:
                end=[A] if i==0 else [C,A] if i==1 else [C] if i==2 else [A,C]
            q.poly([a,c,*end],'roof_asphalt',tile)
            q.poly([a,(*a[:2],h-.18),(*c[:2],h-.18),c],'wood','#665046')
            if not lod:
                q.tube(a,end[-1],.082,slot='roof_asphalt',color='#c56d58')
        if not lod: q.tube(A,C,.087,slot='roof_asphalt',color=tile)
        B(l+.01,r-.01,f+.01,k-.01,h-.19,h-.16,'wood','#76594a')

    # U plan. The south arm adjoins the low garage.
    for l,r,f,k,z in [(-9.21,7.6,-7.8,3.19,7.12),(-9.21,-2,3.19,7.3,7.17),
                      (1.5,7.6,3.19,5.79,7.14)]:
        B(l,r,f,k,-1.34,.59,'brick','#79574a')
        B(l,r,f,k,.59,z,'stucco',plaster)
    hip(-9.65,8.25,-8.42,3.74,7.02,10.24,(-4.14,-2.53,10.24),(3.08,-2.53,10.24))
    hip(-9.72,-1.47,-2.33,7.92,7.04,9.21,(-5.59,.42,9.21),(-5.59,3.92,9.21))
    hip(1.12,8.32,-2.31,7.58,7.01,8.99,(4.71,.24,8.99),(4.71,4.03,8.99))
    # The assessor labels this rectangle UGR. The measured low roof
    # rises slightly at the edges. No opening location can be established.
    B(2.31,9.51,5.79,12.01,-1.41,-.52,'block','#81776e')
    B(2.31,9.51,5.79,12.01,-.52,2.34,'stucco',plaster)
    B(2.26,9.56,5.78,12.06,2.34,2.55,'roof_membrane','#64625f')
    for x in (2.26,9.45):
        B(x,x+.11,5.79,12.06,2.55,2.64,'metal','#716b66')
    B(2.37,9.45,11.95,12.06,2.55,2.64,'metal','#716b66')
    B(7.59,9.45,5.79,5.9,2.55,2.64,'metal','#716b66')
    if not lod:
        for x in (2.5,9.32):
            q.tube((x,12.06,-.98),(x,12.06,2.48),.055,slot='metal',color='#726862')
    # Centred tile cap and paired attic lights.
    B(-2.13,1.32,-7.42,-4.46,7.69,9.21,'stucco',plaster)
    hip(-2.48,1.69,-7.8,-4.12,9.27,9.97,(-.75,-5.62,9.97),(-.1,-5.62,9.97))
    B(-6.22,-5.14,-1.51,-.69,8.72,11.25,'brick','#965e4b')
    B(-6.28,-5.08,-1.57,-.63,11.25,11.4,'stone','#88776a')

    B(3.78,4.86,-1.68,-.98,8.67,11.19,'brick','#955f50')
    B(3.71,4.93,-1.74,-.92,11.19,11.38,'stone','#897970')

    def casement(x,y,z,w,h,d,shutters):
        a,c=x-w/2,x+w/2
        B(a,c,y,y+d*.033,z,z+h,'glass','#354850')
        for u in (a,c):
            paint(u-.045,u+.045,y+.008*d,y+.118*d,z,z+h)
            if shutters:
                v=u+(.355 if u>x else -.355)
                B(v-.274,v+.274,y+.016*d,y+.085*d,z-.015,z+h+.016,'wood','#475856')
                if not lod:
                    for j in range(15):
                        t=z+.08+j*h/16
                        B(v-.235,v+.235,y+.085*d,y+.116*d,t,t+.028,'wood','#53635e')
        for t in (z-.092,z+h):
            paint(a-.11,c+.11,y,y+d*.17,t,t+.092)
        if not lod: paint(a,c,y+.036*d,y+.09*d,z+h*.5,z+h*.5+.05)
    for x in (-1.03,.19):
        casement(x,-7.42,8.24,.91,.86,-1,False)
    for x in (-6.43,5.08):
        casement(x,-7.8,4.51,1.35,1.94,-1,True)
    for x in (-1.29,.17):
        casement(x,-7.8,4.53,1.24,1.91,-1,False)
    for x in (-7.33,-5.75,4.97):
        casement(x,-7.8,1.24,1.22,2.05,-1,False)
    for x,y in [(-7.43,7.3),(-3.87,7.3),(3.06,5.79),(5.99,5.79)]:
        casement(x,y,4.47,1.23,1.91,1,False)
        if x<0:
            casement(x,y,1.35,1.22,1.83,1,False)
    for x in (-9.21,7.6):
        for y in (-5.44,-1.85,1.59):
            for z in (1.37,4.52):
                B(x-.055,x+.055,y-.62,y+.62,z,z+1.86,'glass','#374953')
                for h in (z-.075,z+1.86):
                    paint(x-.14,x+.14,y-.68,y+.68,h,h+.075)
                if not lod:
                    for u in (y-.64,y+.64):
                        paint(x-.112,x+.112,u-.04,u+.04,z,z+1.86)
    # Portico with a separate timber trellis on the driveway side.
    B(-4.09,2.51,-11.01,-7.8,-.52,.55,'stone','#96867a')
    B(-9.24,-4.09,-10.68,-7.8,-.43,.54,'brick','#885e52')
    hip(-4.28,2.83,-11.4,-7.74,3.81,4.24,(-2.51,-9.53,4.24),(1.02,-9.53,4.24))
    for x in (-9.05,-6.64,-3.98,-2.37,1.65):
        y=-10.49 if x<-4 else -10.78
        q.tube((x,y,.54),(x,y,3.56),.183,.146,n=7 if lod else 12,color=white)
        for z in (.53,3.52):
            paint(x-.226,x+.226,y-.226,y+.226,z,z+.151)
    B(-9.35,-3.57,-10.69,-10.38,3.48,3.68,'wood','#756454')
    for i in range(14):
        x=-9.33+i*.415
        B(x,x+.136,-10.99,-7.79,3.68,3.84,'wood','#816d5e')
    B(-4.12,2.55,-10.87,-10.62,3.65,3.75,"wood","#705745")
    B(-4.09,-2.44,-10.8,-10.36,3.49,3.61,"wood","#795e51")
    for z in (.62,1.43):
        paint(-9,-2.49,-10.58,-10.39,z,z+.092)
    if not lod:
        for j in range(23):
            x=-8.81+j*.275
            q.lathe([(.071,.71),(.099,.82),(.046,1.15),(.074,1.39),(.075,1.43)],8,(x,-10.48),color=white)
    B(-1.47,.19,-7.89,-7.79,.55,3.18,'wood','#573d34')
    for x in (-1.49,.21):
        paint(x-.085,x+.085,-8.06,-7.78,.54,3.26)
    paint(-1.61,.33,-8.11,-7.8,3.26,3.4)
    B(-1.18,-.12,-7.95,-7.89,1.54,3,'glass','#293c42')
    B(-.05,.085,-8.04,-7.9,1.44,1.49,'metal','#ac9051')
    for j in range(3):
        y=-11.01-j*.34
        B(-2.13,1.4,y-.34,y,-.38,.405-.145*j,'stone','#aa9f98')
    a,c=b['ring'][1:3]
    m.add(q,yaw=atan2(c[1]-a[1],c[0]-a[0]))
