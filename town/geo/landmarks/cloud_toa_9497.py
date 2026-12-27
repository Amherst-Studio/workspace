"""Main Street. Local facade coordinates run east to west from Paradise of India."""
from math import pi, atan2, sin, cos
from letters import sign
from mesh import Mesh

NAME = 'cloud_toa_9497'
IDS = ['toa-9497']
GRADES = [[-1.28,-1.35],[-1.35,-1.21,-1.09,-.96],[-.96,-.89],
          [-.89,-.67,-.47,-.33,-.15],[-.15,.15,.26,.39,.63,1.11,1.81],
          [1.81,1.43,1],[1,1.07,1.11],[1.11,.46,.4],[.4,.44,.49],
          [.49,.3],[.3,.04,-.23,-.34],[-.34,-.53,-.70,-.77],
          [-.77,-.85,-.89,-1.02,-1.32],[-1.32,-1.28]]
RED = '#a66d56'
DARK = '#262723'
GREEN = '#2e4238'
WHITE = '#e3e1d4'
GOLD = '#e7ca8e'
PANE = '#20251e'


def frontage(lod):
    f = Mesh()
    box = f.box

    def display(a,b,y,z,t,paint):
        box(a,b,y,y+.13,z,t,'glass',PANE)
        for x in (a,b):
            box(x-.055,x+.055,y-.1,y+.04,z-.02,t+.03,'paint',paint)
        for h in (z,t):
            box(a-.04,b+.04,y-.12,y+.05,h-.06,h+.06,'paint',paint)
        if not lod:
            box(a-.07,b+.07,y-.155,y+.08,z-.15,z-.07,'stone','#867764')
            if 1.8<b-a<5 and paint==WHITE:
                box(a+.05,b-.05,y-.071,y+.01,t-.55,t-.04,'paint',WHITE)
            elif 1.8<b-a<5:
                box(a,b,y-.084,y,t-.67,t-.58,'metal',paint)
                for i in range(1,10):
                    x = a+i*(b-a)/10
                    box(x-.017,x+.017,y-.061,y+.02,t-.58,t-.02,'metal',paint)

    def entry(a,b,grades,paint):
        x = (a+b)/2
        # The walk falls across the opening as well as toward the street.
        # Triangulate both slopes and carry the crossfall into the door sill.
        rows = [[(u,y,h+.008) for u,h in zip((a,x,b),samples)]
                for y,samples in zip((-.12,.55,1.),grades)]
        for front,back in zip(rows,rows[1:]):
            for j in range(2):
                f.poly([front[j],front[j+1],back[j+1]],'concrete','#91887b')
                f.poly([front[j],back[j+1],back[j]],'concrete','#91887b')
        perimeter = rows[0]+[rows[1][-1]]+rows[2][::-1]+[rows[1][0]]
        for p,q in zip(perimeter,perimeter[1:]+perimeter[:1]):
            f.poly([(*p[:2],p[2]-.19),(*q[:2],q[2]-.19),q,p],'concrete','#796f64')
        z = rows[-1][-1][2]+.006
        for p,q in zip(rows[-1],rows[-1][1:]):
            f.poly([p,q,(*q[:2],z+.045),(*p[:2],z+.045)],'metal',DARK)
        for k in (a,b):
            box(k-.09,k+.09,0,1.16,z-.25,z+2.9,'brick',RED)
        box(a,b,1,1.2,z+.045,z+2.88,'wood',paint)
        display(x-.46,x+.46,.96,z+.43,z+1.97,paint)
        if not lod:
            for k in (x-.56,x+.56):
                box(k-.05,k+.05,.84,1.05,z,z+2.24,'metal',DARK)
            box(x-.59,x+.59,.8,.97,z+2.1,z+2.2,'metal',DARK)
            box(x-.45,x+.45,.92,1,z+.05,z+.26,'metal','#9b8766')
            box(x+.34,x+.38,.72,.83,z+.85,z+1.21,'metal',GOLD)
            for h in (.87,1.19):
                box(x+.339,x+.381,.78,.97,z+h,z+h+.023,'metal',GOLD)
            box(x-.21,x+.21,.3,.51,z+2.51,z+2.59,'paint',WHITE)
        box(a,b,-.04,1.13,z+2.61,z+2.84,'metal',paint)

    # The eastern bay projects under the striped awning. Its entry returns
    # behind the westernmost white post.
    box(-.69,6.8,0,.35,-1.67,4.43,'brick',RED)
    box(6.79,8.33,-.005,.38,1.68,4.44,'brick',RED)
    box(-.68,.05,-.28,.03,-1.64,4.41,'brick',RED)
    box(.03,6.8,-1.12,.02,-1.65,-.56,'brick',RED)
    box(.02,.28,-1.13,.04,-1.55,2.10,'brick',RED)
    box(.14,6.74,-1.05,-.01,1.74,2.09,'metal',WHITE)
    display(.31,6.68,-1.11,-.51,1.73,WHITE)
    for i in range(1,5):
        a = .31+i*1.28
        box(a-.074,a+.074,-1.235,-1.07,-.52,1.74,'paint',WHITE)
    box(6.65,6.74,-1.09,.01,-.58,1.76,'glass',PANE)
    box(6.68,6.79,-1.16,-1.06,-.55,1.77,'paint',WHITE)
    box(6.70,6.79,-1.08,.02,-.57,-.48,'paint',WHITE)
    box(6.71,6.80,-1.08,.02,1.67,1.75,'paint',WHITE)
    entry(6.87,8.26,[(-.962,-.930,-.897),(-.919,-.889,-.857),
                     (-.884,-.862,-.829)],DARK)
    box(8.31,11.71,0,.29,-1.18,4.46,'brick',RED)
    box(11.71,15.7,0,.29,-.93,4.46,'brick',RED)
    box(15.67,17.89,-.005,.31,2.2,4.45,'brick',RED)
    box(17.86,22.03,0,.32,-.75,4.46,'brick',RED)
    entry(15.76,17.8,[(-.455,-.408,-.365),(-.397,-.355,-.312),
                      (-.358,-.319,-.276)],'#684130')
    display(8.65,11.32,-.08,.02,2.91,WHITE)
    display(11.68,15.51,-.09,.16,3.02,DARK)
    display(18.03,21.61,-.09,.32,3.12,DARK)

    # The parapet breaks coincide with the LiDAR highs along the street.
    spans = [(-.69,1.6,4.68,4.68),(1.6,3.25,4.49,4.49),
                    (3.25,10.92,4.85,5.94),(10.92,17.91,5.94,5.02),
                    (17.91,20.55,4.72,4.72),(20.55,22.03,4.87,4.87)]
    for i,(a,b,l,h) in enumerate(spans):
        for y,rev in ((-.015,False),(.22,True)):
            p = [(a,y,4.42),(b,y,4.42),(b,y,h),(a,y,l)]
            f.poly(p[::-1] if rev else p,'brick',RED)
        f.poly([(a,-.04,l),(b,-.04,h),(b,.26,h),(a,.26,l)],'metal',DARK)
        f.poly([(a,-.04,l-.07),(b,-.04,h-.07),(b,-.04,h),(a,-.04,l)],'metal',DARK)
        # Expose only the actual step between successive coping runs.
        left = spans[i-1][3] if i else 4.42
        if left != l:
            lo,hi = sorted((left,l))
            p = [(a,-.015,lo),(a,.22,lo),(a,.22,hi),(a,-.015,hi)]
            f.poly(p if left>l else p[::-1],'brick',RED)
        if i==len(spans)-1:
            f.poly([(b,-.015,4.42),(b,.22,4.42),(b,.22,h),(b,-.015,h)],'brick',RED)
    box(4.19,7.57,-.095,-.01,3.39,4.07,'wood','#963f30')
    sign(f,'Paradise of India',5.88,-.096,3.69,.257,depth=.018,color=GOLD,style='serif',lod=lod)
    sign(f,'RESTAURANT',5.88,-.096,3.46,.154,depth=.017,color=GOLD,lod=lod)

    def canopy(a,b,d,z,t,col,word):
        f.extrude([(-d,z),(-d,z+.24),(-.1,t),(-.1,t-.12),(-d+.07,z+.14),(-d+.07,z)],a,b,'paint',col)
        if word:
            sign(f,word,(a+b)/2,-d,z+.038,.172,depth=.011,color=GOLD,style='serif',lod=lod)
    canopy(.04,8.27,1.54,1.64,2.91,GREEN,'')
    if lod:
        for i in range(32):
            u = .05+i*.255
            f.poly([(u,-1.55,1.89),(u+.11,-1.55,1.89),(u+.11,-.11,2.92),(u,-.11,2.92)],'paint','#d9c492')
    else:
        for i in range(32):
            a = .05+i*.255
            for x,w,c in ((a,.08,'#d9c492'),(a+.08,.04,WHITE),(a+.15,.021,'#9a925f')):
                f.poly([(x,-1.55,1.89),(x+w,-1.55,1.89),(x+w,-.11,2.92),(x,-.11,2.92)],'paint',c)
        sign(f,'ENTRANCE',7.46,-1.54,1.69,.125,depth=.01,color=WHITE)
        for x in (1.01,3.31,4.52,5.66,7.71):
            for a,b in [((x,0,3.18),(x,-.32,3.43)),((x,-.32,3.43),(x,-.61,3.34)),((x,-.61,3.34),(x,-.65,3.15))]:
                f.tube(a,b,.023,n=6,color=WHITE)
            f.tube((x,-.65,3.15),(x,-.65,2.97),.042,.156,n=10,color=WHITE)
            f.tube((x,.01,3.18),(x,-.12,3.18),.087,n=8,color=WHITE)
    canopy(8.43,11.5,.84,2.83,3.34,DARK,'CAFE')
    canopy(11.52,15.61,.84,3.02,3.51,DARK,'DELICATESSEN')
    canopy(17.94,21.86,.87,3.11,3.65,DARK,'BAKERY')
    canopy(15.62,17.92,1.52,2.32,4.42,DARK,'THE BLACK SHEEP')
    # Rolled valances, seam piping and the narrow glazed returns inside the vestibule.
    if not lod:
        for a,b,d,z in ((8.43,11.5,.84,2.83),(11.52,15.61,.84,3.02),
                        (17.94,21.86,.87,3.11),(15.62,17.92,1.52,2.32)):
            for j in range(16):
                x = a+(b-a)*j/16
                r = (b-a)/32
                f.poly([(x,-d,z),(x+r,-d,z-.055),(x+2*r,-d,z)],'paint',DARK)
            box(a+.025,b-.025,-d-.015,-d+.015,z+.228,z+.245,'paint','#b3a98e')
        for x in (15.88,17.68):
            box(x-.02,x+.02,.03,.92,.37,1.97,'glass','#383935')
            for z in (.34,1.97):
                box(x-.05,x+.05,.01,.96,z,z+.05,'metal',DARK)
        for x in (7.56,16.77):
            box(x-.43,x+.43,.88,.94,1.94,2.15,'glass','#44443a')
        for x in (11.63,15.58,17.96,21.68):
            box(x-.042,x+.042,-.24,-.12,.22,3.11,'metal',DARK)
        for x in (15.86,17.7):
            f.tube((x,-.12,3.74),(x,-1.43,2.42),.023,n=6,color=DARK)
        box(.07,8.28,-.24,-.03,2.87,2.96,'paint',WHITE)
        box(.03,8.24,-.084,-.01,3.08,3.16,'brick','#703627')
    return f


def build(b,lod,m,pieces):
    f = Mesh()
    ring = b['ring']
    a = atan2(.58,13.7)
    R = [(x*cos(a)+y*sin(a),y*cos(a)-x*sin(a)) for x,y in ring]
    f.add(frontage(lod),at=(12,10.365,0),yaw=pi)
    # South addition, lower service passage and gently sloping main deck.
    def height(y):
        if y>=-3.3:
            return 4.16+.031*y
        if y>=-6.4:
            return 4.058+.076*(y+3.3)
        if y>=-10.2:
            return 3.822-.112*(y+6.4)
        if y>=-12.66:
            return 4.248+.084*(y+10.2)
        return 3.64
    rows = [(-12.66,-10.2,2.096),(-10.2,-6.4,2.096),(-6.4,-3.3,2.096),(-3.3,10.37,12.7)]
    for y,t,r in rows:
        f.poly([(-10.04,y,height(y)),(r,y,height(y)),(r,t,height(t)),(-10.04,t,height(t))],'roof_membrane','#c2c1ba')
    f.box(-5.29,-.58,-17.44,-12.61,3.51,3.66,'roof_membrane','#acaea9')
    f.box(-5.28,-.6,-12.72,-12.55,3.58,4.05,'brick',RED)
    f.box(12.61,12.69,10.31,10.64,4.42,4.55,'metal',DARK)
    for i in range(4,14):
        x,y = R[i]
        u,v = R[(i+1)%len(R)]
        g = GRADES[i]
        def level(t):
            return 3.64 if i in (6,7,8) else height(max(-12.66,t))
        cuts = {j/(len(g)-1) for j in range(len(g))}
        if abs(v-y)>2:
            cuts.update((k-y)/(v-y) for k in (-10.2,-6.4,-3.3) if 0<(k-y)/(v-y)<1)
        def point(k,top):
            t = k*(len(g)-1)
            j = min(int(t),len(g)-2)
            Y = y+k*(v-y)
            return (x+k*(u-x),Y,level(Y) if top else g[j]+(t-j)*(g[j+1]-g[j])-.31)
        cuts = sorted(cuts)
        for l,r in zip(cuts,cuts[1:]):
            f.poly([point(l,0),point(r,0),point(r,1),point(l,1)],'brick',RED)
            p,q = point(l,1),point(r,1)
            f.tube(p,q,.073,n=5,slot='metal',color=DARK,caps=False)
    # Service door and a louvred plant intake on the south wall facing parking.
    f.box(5.2,6.54,-3.44,-3.27,-.45,1.88,'metal','#5d665f')
    f.box(5.05,6.69,-3.63,-3.26,-.86,-.45,'concrete','#85837a')
    f.box(5.09,6.68,-3.84,-3.26,1.94,2.05,'metal',DARK)
    f.box(8,9.46,-3.39,-3.29,1.07,2.34,'metal',DARK)
    if not lod:
        for j in range(11):
            f.box(8,9.46,-3.5,-3.36,1.12+j*.107,1.16+j*.107,'metal','#8a8780')
        f.box(6.23,6.47,-3.54,-3.39,.54,.6,'metal',WHITE)
        f.box(5.67,6.09,-3.49,-3.31,2.32,2.52,'paint',WHITE)
        for x in (3.15,11.94):
            f.tube((x,-3.41,-.47),(x,-3.41,4.09),.067,n=8,slot='metal',color=DARK)
    if not lod:
        for x in (-4.85,-1.12):
            f.tube((x,-17.51,.34),(x,-17.51,3.62),.062,n=8,slot='metal',color=DARK)
        for z in (2.67,2.99):
            f.box(-3.75,-2.23,-17.52,-17.41,z,z+.18,'metal','#665e53')
    for x,y,h in ((9,6.5,5.62),(-8,2,4.61)):
        f.box(x-.72,x+.72,y-.84,y+.84,4.13,h,'metal_panel','#949791')
        f.box(x-.78,x+.78,y-.9,y+.9,h,h+.08,'metal','#646863')
        if not lod:
            for k in range(7):
                f.box(x-.58,x+.58,y-.88,y-.83,h-.34+k*.044,h-.32+k*.044,'metal',DARK)
    m.add(f,yaw=a)
