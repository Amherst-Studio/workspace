"""Continuation of #496. The drive-side and field-side insets
are measured. Interpreting them as closed paired doors is a design choice."""
import math
import mesh

NAME='offset_yard_gable'
IDS=['ma-110327_899202']
SEAT={IDS[0]:0}

def build(b,lod,m,pieces):
    # Keep the original two survey planes and offset ridge of the study.
    def crest(x):
        return (1.683 - .045*x) / 1.319
    def height(x, y):
        return min(7.992 + .014*x + .662*y, 9.675 - .031*x - .657*y)
    def point(x, y, dz=0):
        return (x, y, height(x,y)+dz)
    trim='#dbd7ca'
    iron='#464745'
    dark='#38494a'
    siding='#968b7e'
    roof='#bdbcb5'
    west,east=-6.78,7.08
    for south in (True,False):
        def span(x):
            return (-8.67,crest(x)) if south else (crest(x),8.55)
        a,d=span(west)
        e,f=span(east)
        corners=[(west,a),(east,e),(east,f),(west,d)]
        m.poly([point(*p) for p in corners],'roof_seam',roof)
        m.poly([point(*p,-.13) for p in reversed(corners)],'wood',trim)
        for j in ([0,1,3] if south else [1,2,3]):
            u,v=corners[j],corners[(j+1)%4]
            m.poly([point(*u,-.13),point(*v,-.13),point(*v),point(*u)],'wood',trim)
    ring=b['ring']
    for j,(a,d) in enumerate(zip(ring,ring[1:]+ring[:1])):
        length=math.dist(a,d)
        dx,dy=[(v-u)/length for u,v in zip(a,d)]
        face=mesh.Mesh()
        def top(t):
            return height(a[0]+t*dx,a[1]+t*dy)-.13
        def board(t,w,z,h,p,q,c=trim,mat='wood'):
            assert 0<=t-w/2 and t+w/2<=length and h>0 and p<q
            # Keep distant accents close to the siding. Recessed doors stay at full depth.
            if lod and q>0:
                q=.028 if p>.05 else .012
                p=0
            face.box(t-w/2,t+w/2,-q,-p,z,z+h,mat,c,skip='lrdbu' if lod else 'b')
        def panel(i,k,l,h,mat='board_batten',c=siding):
            face.poly([(i,0,l),(k,0,l),(k,0,h),(i,0,h)],mat,c)
        def lintel(i,k,h):
            face.poly([(i,0,h),(k,0,h),(k,0,top(k)),(i,0,top(i))],'board_batten',siding)
        if j in (0,2):
            # The low returns on both gables sit about a quarter metre
            # behind their upper wall planes, at the same northing.
            middle=(1.12-a[1])/dy
            left,right=middle-1.53,middle+1.53
            ridge=(crest(a[0])-a[1])/(dy+.045*dx/1.319)
            sill=-.085 if j==0 else .055
            depth=.26 if j==0 else .24
            head=2.88
            for i,k in ((0,left),(right,length)):
                panel(i,k,-.5,.13,'concrete','#857f74')
                lintel(i,k,.13)
            lintel(left,ridge,head)
            lintel(ridge,right,head)
            # Recess the physical door planes inside the footprint.
            face.poly([(left,0,sill),(left,depth,sill),(left,depth,head),(left,0,head)],'wood',trim)
            face.poly([(right,0,head),(right,depth,head),(right,depth,sill),(right,0,sill)],'wood',trim)
            face.poly([(left,0,head),(left,depth,head),(right,depth,head),(right,0,head)],'wood',trim)
            face.box(left,right,-.13,depth,-.5,sill,'concrete','#979389')
            for t,color in ((middle-.765,'#726658'),(middle+.765,'#786c5e')):
                board(t,1.53,sill,head-sill,-depth-.04,-depth,color,'board_batten')
                if not lod:
                    for z in (sill+.07,head-.19,1.28):
                        board(t,1.47,z,.116,-depth-.004,-depth+.045,'#a59984')
                    for side in (-1,1):
                        board(t+side*.697,.105,sill,head-sill,-depth+.04,-depth+.07,'#928572')
                    hand=t+(.56 if t<middle else -.56)
                    board(hand,.055,1.03,.207,-depth,-depth+.12,iron,'metal')
            for t in (left-.08,right+.08):
                board(t,.16,sill,head-sill,.001,.12)
            board(middle,3.54,head,.21,.002,.16)
            if not lod:
                board(middle,3.71,head+.2,.05,.002,.25,iron,'metal')
                for x in (left+.153,right-.153):
                    for z in (.4,1.31,2.52):
                        board(x,.306,z,.085,-depth+.066,-depth+.088,iron,'metal')
            # Narrow slatted vent beneath the high point.
            board(ridge,1.42,5.94,1.32,.002,.085)
            board(ridge,1.19,6.04,1.11,.08,.1,iron,'metal')
            if not lod:
                for i in range(9):
                    board(ridge,1.19,6.08+.12*i,.057,.1,.18,'#aba79c')
        else:
            panel(0,length,-.5,.13,'concrete','#857f74')
            lintel(0,length,.13)
            for frac in (.19,.5,.81):
                t=length*frac
                board(t,1.41,1.18,.92,.002,.09)
                board(t,1.23,1.26,.75,.085,.105,dark,'glass')
                if not lod:
                    board(t,1.51,1.14,.085,.02,.18)
                    for sign in (-1,1):
                        board(t+sign*.208,.048,1.26,.75,.101,.136)
                    board(t,1.23,1.612,.045,.104,.138)
        for t in (.089,length-.089):
            board(t,.156,.128,min(top(t-.08),top(t+.08))-.129,.001,.075)
        m.add(face,at=(*a,0),yaw=math.atan2(dy,dx))
