"""Tyler Place. Card 2827 east, 2024 hip and low cross wing. See research."""
from mesh import Mesh
from math import pi
IDS=['toa-9704']
NAME='tyler_hip'
def build(b,lod,m,pieces):
    a=Mesh()
    trim='#dcd8d1'; wall='#e0ded9'; brick='#884f40'; dark='#303333'
    B=a.box
    # Square eastern block, lower ribbed west ell and south stair return.
    for l,r,f,h,z in [(-1.78,9.14,-6.55,6.28,8.23),(-12.34,-1.78,-2.95,4.56,7.54),(-4.38,-1.78,-6.52,-2.95,4.68)]:
        B(l,r,f,h,-2.88,.57,'brick',brick,'u')
        B(l,r,f,h,.57,z,'clapboard',wall,'du' if l> -2 else 'dur')
        B(l-.045,r+(.045 if l> -2 else 0),f-.045,h+.045,.54,.65,'paint',trim)
        for x in ([l] if l< -2 else [l,r]):
            for y in [f,h]:
                B(x-.097,x+.097,y-.09,y+.09,.6,z-.03,'paint',trim)
    def plane(p):
        a.poly(p,'roof_seam','#797b79')
        q=[(x,y,z-.15) for x,y,z in p]
        a.poly(q[::-1],'paint',trim)
        for i in range(len(p)):
            a.poly([q[i-1],q[i],p[i],p[i-1]],'paint',trim)
    sw,se,ne,nw=[(x,y,8.27) for x,y in [(-2.09,-6.85),(9.52,-6.85),(9.52,6.62),(-2.09,6.62)]]
    s=(3.72,-1.05,9.68);n=(3.72,.82,9.68)
    for p in [[sw,se,s],[se,ne,n,s],[ne,nw,n],[nw,sw,s,n]]:
        plane(p)
    for y,z in [(-3.19,7.58),(4.84,7.59)]:
        p=[(-12.57,y,z),(-1.75,y,z),(-1.75,.83,8.16),(-12.57,.83,8.16)]
        plane(p if y<0 else p[::-1])
        if not lod:
            for j in range(21):
                x=-12.4+.5*j
                a.tube((x,y,z),(x,.83,8.16),.022,n=5,slot='metal',color='#969694')
    for x,rev in [(-12.34,True),(-1.78,False)]:
        p=[(x,-2.95,7.5),(x,4.56,7.5),(x,.83,8.08)]
        a.poly(p[::-1] if rev else p,'clapboard',wall)
    # Small southern shed
    plane([(-4.53,-6.72,4.79),(-1.76,-6.72,4.79),(-1.76,-2.94,5.32),(-4.53,-2.94,5.32)])
    a.poly([(-4.38,-2.95,4.68),(-4.38,-6.52,4.68),(-4.38,-2.95,5.23)],'clapboard',wall)
    for y in [-3.3,3.2]:
        B(2.31,3.07,y-.27,y+.27,8.78,10.18,'brick',brick)
        B(2.25,3.13,y-.32,y+.32,10.16,10.29,'stone','#92887b')
    def elevation(x,y,angle,xs,shutters=False,lower=None):
        w=Mesh()
        for z,row in [(1.16,xs if lower is None else lower),(4.88,xs)]:
            for u in row:
                def box(l,r,d,e,h,k,slot,c):
                    w.box(u+l,u+r,-e,-d,z+h,z+k,slot,c,'b')
                box(-.53,.53,.005,.04,0,1.72,'glass','#34474d')
                if shutters:
                    for t in [-.77,.77]:
                        box(t-.165,t+.165,-.01,.094,-.04,1.76,'wood',dark)
                        if not lod:
                            for j in range(13):
                                box(t-.14,t+.14,.085,.11,.08+j*.12,.11+j*.12,'paint','#434542')
                if lod:continue
                for t in [-.55,.55]:
                    box(t-.06,t+.06,-.02,.135,-.04,1.79,'paint',trim)
                for h in [0,.84,1.69]:
                    box(-.51,.51,.035,.092,h,h+.06,'wood',trim)
                box(-.65,.65,0,.18,-.09,0,'wood',trim)
                box(-.63,.63,0,.15,1.75,1.84,'wood',trim)
                box(-.016,.016,.04,.068,.02,1.7,'wood',trim)
        a.add(w,(x,y,0),angle)
    elevation(9.14,0,pi/2,[-3.83,0,3.83],True,[-3.83,3.83])
    elevation(0,-6.55,0,[-.12,2.53,5.17,7.68])
    elevation(0,6.28,pi,[-7.53,-4.22,-.51])
    elevation(0,4.56,pi,[3.3,5.52,8.45,10.67])
    elevation(0,-2.95,0,[-10.43,-7.12])
    elevation(-12.34,0,-pi/2,[-2.68,1.19])
    # Front stoop and white Tuscan supports
    B(9.1,10.83,-2.6,2.58,-.3,.73,'brick',brick)
    B(9.08,10.91,-2.65,2.63,.73,.81,'stone','#a2988b')
    B(9.1,9.23,-.58,.58,.8,3.08,'wood','#49362c')
    for y in [-.64,.64]:
        B(9.1,9.33,y-.075,y+.075,.81,3.15,'paint',trim)
    B(9.11,9.37,-.77,.77,3.08,3.24,'paint',trim)
    B(9.23,9.25,-.42,.42,1.91,2.92,'glass','#364448')
    for y in [-2.38,2.38]:
        a.tube((10.62,y,.8),(10.62,y,4.12),.136,.107,8,'paint',trim)
        for h in [.84,3.94]:
            B(10.44,10.8,y-.18,y+.18,h,h+.19,'wood',trim)
    B(9.12,11,-2.83,2.83,4.1,4.36,'wood',trim)
    plane([(9.12,-2.89,4.82),(11.07,-2.89,4.49),(11.07,2.89,4.49),(9.12,2.89,4.82)])
    for y in [-2.8,2.8]:
        a.poly([(9.14,y,4.34),(11,y,4.34),(9.14,y,4.68)][::1 if y<0 else -1],'paint',trim)
    # Share the measured crossfall over the three treads and level landing.
    for j in range(3):
        left=.81-(j+1)*(.81-.169)/4
        right=.81-(j+1)*(.81-.218)/4
        x=10.91+j*.31
        a.extrude([(-.86,-.14),(.86,-.14),(.86,right),(-.86,left)],
                  x,x+.31,'stone','#928a80')
    if not lod:
        for y in [-.92,.92]:
            B(9.13,9.34,y-.08,y+.08,2.34,2.65,'metal',dark)
            B(9.33,9.39,y-.065,y+.065,2.4,2.61,'glass','#edcb87')
        for y in [-2.97,4.56]:
            a.tube((-11.89,y, -2.63),(-11.89,y,7.51),.063,n=8,slot='metal',color='#887e76')
        for y in [-1.31,1.99]:
            B(-12.39,-12.32,y-.53,y+.53,-1.29,-.64,'glass','#394146')
            B(-12.47,-12.32,y-.62,y+.62,-1.36,-1.28,'stone','#a29683')
        for x in [-10.88,-6.35]:
            B(x-.17,x+.17,4.54,4.79,-.14,.37,"metal","#655f56")
            a.tube((x,4.68,-2.68),(x,4.68,-.1),.035,n=6,slot="metal",color=dark)
        for h in [1.04,1.5]:
            B(9.226,9.263,-.32,.32,h,h+.31,"wood","#64483d")
        B(9.23,9.32,-.47,-.4,1.77,1.88,"metal","#b38d56")
        for y in [-2.38,2.38]:
            B(10.42,10.82,y-.2,y+.2,.795,.93,"stone",trim)
    m.add(a,yaw=.114)
