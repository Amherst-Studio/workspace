from math import radians, pi
from mesh import Mesh

white,glass,roof = '#e9e4de','#31404a','#a18875'
brick,siding = '#d6ad74','#ded4cb'


def build(b, lod, m, pieces):
    w=Mesh()
    box=w.box

    def window(w, x, y, z, width, shutters=False, ac=False):
        # Dark reveal, two stepped sashes and an outer sill.
        a,d=x-width/2,x+width/2
        B=w.box
        if lod:
            w.poly([(a-.06,y-.02,z-.06),(d+.06,y-.02,z-.06),(d+.06,y-.02,z+1.33),(a-.06,y-.02,z+1.33)],"paint",white)
            w.poly([(a,y-.03,z),(d,y-.03,z),(d,y-.03,z+1.27),(a,y-.03,z+1.27)],'glass',glass)
            return
        B(a,d,y-.044,y+.01,z,z+1.27,'glass',glass)
        B(a+.045,d-.045,y-.056,y-.042,z+.65,z+1.22,'glass','#475960')
        for u in ([a,d] if width<1.3 else [a,x,d]):
            B(u-.034,u+.034,y-.105,y-.025,z-.01,z+1.29,'paint',white)
        for h in [0,.61,1.23]:
            B(a-.015,d+.015,y-.112,y-.04,z+h,z+h+.047,'paint',white)
        B(a-.065,d+.065,y-.16,y+.008,z-.077,z-.015,'stone','#c9bdab')
        if shutters:
            for u in [a-.41,d+.065]:
                B(u,u+.345,y-.075,y-.005,z+.012,z+1.255,'paint','#292728')
                for h in [.07,.69]:
                    B(u+.038,u+.307,y-.092,y-.072,z+h,z+h+.49,'paint','#353134')
        if ac:
            B(x-.38,x+.38,y-.37,y+.01,z-.55,z-.11,'metal_panel','#b2a48b')
            for j in range(4):
                B(x-.3,x+.3,y-.39,y-.36,z-.49+.08*j,z-.46+.08*j,'paint','#665f57')

    def entry(x,y,level,grade,depth,span,rear=False):
        # Top landing and walk meet by equal risers. Posts start on the landing.
        left,right=x-span/2,x+span/2
        front=y-depth
        if rear or abs(x)>20:
            box(left,right,front,y,-1.32 if x<-22 and not rear else grade-.22,level,'concrete','#b8aea1')
        toe={-23.54:-10.216,23.67:-9.572,-7.09:-8.319,7.27:-8.032,
             -23.6:-10.479,-7.2:-11.742,7.25:-11.742,23.55:-10.906}[x]
        hillside=x==-23.54
        landing=.97 if hillside else .287
        if hillside:
            # Nearly 35 cm of crossfall. Walk in from high (+X) side.
            box(x-.86,x+.62,toe,toe+landing,-1.19,grade,'concrete','#bbb4a9')
            lip=Mesh()
            lip.extrude([(.62,-1.18),(.86,-1.18),(.86,-.411),(.62,grade)],0,landing,'concrete','#bbb4a9')
            w.add(lip,(x,toe+landing,0),-pi/2)
            box(x-.94,x-.86,toe-.08,toe+landing,-1.18,grade+.103,'concrete','#ada596')
            box(x-.86,x+.86,toe-.08,toe,-1.17,grade+.103,'concrete','#ada596')
            for u,v in [(-.9,.92),(-.9,-.04),(0,-.04),(.81,-.04)]:
                box(x+u-.032,x+u+.032,toe+v-.032,toe+v+.032,grade+.09,grade+.91,'paint',white)
            box(x-.94,x-.86,toe-.045,toe+landing,grade+.86,grade+.923,'paint',white)
            box(x-.92,x+.85,toe-.079,toe-.001,grade+.87,grade+.93,'paint',white)
            if not lod:
                for j in range(1,14):
                    u=x-.86+j*.121
                    box(u-.016,u+.016,toe-.057,toe-.023,grade+.1,grade+.88,'paint',white)
                for j in range(1,8):
                    v=toe+j*.115
                    box(x-.916,x-.884,v-.018,v+.018,grade+.1,grade+.88,'paint',white)
        # Keep the measured toe fixed. Finish the bottom pad above the high corner.
        n=round((level-grade)/.16)
        rise=(level-grade)/n
        run=(front-toe-landing)/(n-1)
        for j in range(n-1):
            u=front-run*j
            box(x-.86,x+.86,u-run,u,-1.22 if hillside else grade-.38,level-(j+1)*rise,'concrete','#c7bcb1')
        edge={23.67:(-.056,-.061),-7.09:(-.248,-.263),7.27:(-.12,-.091),
              -23.6:(-.139,-.13),-7.2:(-.09,-.075),7.25:(.012,.017),23.55:(-.199,-.251)}
        if not hillside:
            # Two triangles taper the last pad to measured crossfall.
            low,high=edge[x]
            q=[(x-.86,toe,low+.008),(x+.86,toe,high+.008),
               (x+.86,toe+landing,grade),(x-.86,toe+landing,grade)]
            for a,b,c in [(0,1,2),(0,2,3)]:
                w.poly([q[a],q[b],q[c]],'concrete','#bdb4a9')
            for a,b in zip(q,q[1:]+q[:1]):
                w.poly([(*a[:2],grade-.28),(*b[:2],grade-.28),b,a],'concrete','#aaa195')
        box(x-.54,x+.54,y-.045,y+.02,level,level+2.12,'paint','#443934')
        for s in [-1,1]:
            u=x+.56*s
            box(u-.048,u+.048,y-.13,y-.016,level-.02,level+2.21,'paint',white)
        box(x-.62,x+.62,y-.143,y-.01,level+2.12,level+2.22,'paint',white)
        if lod:
            return
        box(x-.427,x+.427,y-.066,y-.04,level+.18,level+2,'glass',glass)
        for h in [.19,1,1.91]:
            box(x-.44,x+.44,y-.095,y-.06,level+h,level+h+.063,'paint',white)
        box(x+.33,x+.36,y-.16,y-.092,level+.95,level+1.32,'metal',white)
        box(x-.18,x+.18,y-.28,y,level+2.29,level+2.39,'metal','#393334')
        box(x-.09,x+.09,y-.24,y-.05,level+2.23,level+2.29,'lit_glass','#f6dfa5')
        for s in [-1,1]:
            u=x+s*.803
            for j in range(n+1):
                v=front-.055-(run*(n-1))*j/n
                foot=level-j*rise
                box(u-.03,u+.03,v-.035,v+.035,level-(int((front-v)/run)+1)*rise-.015 if j<n else grade-.035,foot+.89,'paint',white)
            w.tube((u,front-.055,level+.88),(u,toe+landing-.055,grade+.88),.044,n=6,color=white)
            a=x+s*(span/2-.08)
            box(a-.05,a+.05,front+.025,front+.125,level-.012,level+.95,'paint',white)
            box(a-.045,a+.045,front+.01,y-.02,level+.89,level+.96,'paint',white)
            box(min(a,u),max(a,u),front-.04,front+.05,level+.88,level+.94,'paint',white)
            if rear:
                for k in range(4):
                    h=grade+.075+k*.122
                    box(a-.04,a+.04,front-.025,front,h,h+.05,"paint","#cfc8bd")
            for j in range(1,10):
                v=front+depth*j/10
                box(a-.018,a+.018,v-.017,v+.017,level-.005,level+.9,'paint',white)
            for j in range(1,6):
                v=u+(a-u)*j/6
                box(v-.018,v+.018,front-.018,front+.018,level-.01,level+.9,'paint',white)
    def hip(a,d,y0,y1,ridge_y,z,peak,left,right):
        p=(a,y0,z),(d,y0,z),(d,y1,z),(a,y1,z)
        l=(a+left,ridge_y,peak)
        r=(d-right,ridge_y,peak)
        w.poly([p[0],p[1],r,l],'roof_asphalt',roof)
        w.poly([p[2],p[3],l,r],'roof_asphalt',roof)
        for i,j,v,run in [(1,2,r,right),(3,0,l,left)]:
            w.poly([p[i],p[j],v],'roof_asphalt' if run else 'clapboard',roof if run else siding)
        box(a,d,y0,y1,z-.17,z,'paint',white)

    def porch(x,y,depth,z,peak,level):
        g=Mesh()
        g.extrude([(-2.18,z-.16),(2.18,z-.16),(0,peak-.04)],0,depth,'clapboard',siding)
        for s in [-1,1]:
            g.extrude([(s*2.32,z),(0,peak),(0,peak+.105),(s*2.32,z+.105)],-.24,depth+.21,'roof_asphalt',roof)
            g.extrude([(s*2.32,z-.12),(0,peak-.12),(0,peak),(s*2.32,z)],depth,depth+.23,'paint',white)
            u=x+s*1.96
            box(u-.096,u+.096,y-depth+.08,y-depth+.29,level+.17 if not lod else level,z-.13,'paint',white)
            if not lod:
                box(u-.14,u+.14,y-depth+.04,y-depth+.33,level,level+.23,'paint','#d3cec6')
        w.add(g,(x,y,0),-pi/2)

    # South range facing the oval. Shallow shed above the full-height colonnade.
    for a,d,front,back in [(-33.4,-14.22,-6.27,5.67),(14.3,33.59,-6.2,5.53),(-14.22,14.3,-4.74,7.08)]:
        box(a,d,front,back,-1.36,.48,'concrete','#928880')
        box(a,d,front,back,.48,3.56,'brick','#d2a571')
        box(a,d,front,back,3.56,6.25,'brick',brick)
    # 057 shows the light upper end wall. 006 suggests continuous brick on the long face.
    for a,d,f,r in [(-33.417,-33.4,-6.27,5.67),(33.59,33.607,-6.2,5.53)]:
        box(a,d,f+.01,r-.01,3.56,6.12,'clapboard',siding)
        box(a-.007,d+.007,f,r,3.51,3.57,'paint',white)
    hip(-33.78,-14.19,-6.65,6.04,-.27,6.21,8.76,6.22,0)
    hip(14.23,33.94,-6.59,5.91,-.37,6.22,8.75,0,6.22)
    hip(-14.36,14.44,-5.12,7.45,1.16,6.2,8.79,0,0)
    w.extrude([(-6.65,6.35),(-6.65,6.59),(-3.72,6.81),(-3.72,6.55)],-9.44,9.61,'roof_asphalt',roof)
    box(-9.47,9.64,-6.71,-6.58,6.29,6.58,'paint',white)
    box(-9.23,9.39,-6.31,-4.74,-.54,.97,'concrete','#b6a99b')
    for u in [-9,-5.89,-2.92,.07,3.06,6.05,9.16]:
        box(u-.12,u+.12,-6.27,-6.03,.97,6.43,'paint',white)
        if not lod:
            for z in [.98,6.21]:
                box(u-.166,u+.166,-6.32,-5.99,z,z+.14,'paint','#e7dfd1')
    for x,y,level,grade in [(-23.54,-6.27,.71,-.393),(23.67,-6.2,.99,-.017)]:
        entry(x,y,level,grade,1.65,4.21)
        porch(x,y,1.65,3.89,5.01,level)
    if not lod:
        box(-5.74,5.83,-6.355,-6.277,1.84,1.91,"paint",white)
        for j in range(70):
            x=-5.69+j*.166
            box(x-.019,x+.019,-6.314,-6.28,.964,1.85,"paint",white)
    # Both central doors share the raised gallery, with separate stairs.
    for x,g in [(-7.09,-.194),(7.27,-.064)]:
        entry(x,-4.74,.97,g,1.57,3.05)
        cap=Mesh()
        cap.extrude([(-.69,3.185),(.69,3.185),(0,3.55)],-.022,.17,"paint",white)
        w.add(cap,(x,-4.74,0),-pi/2)
    for s in [-1,1]:
        y=-6.27 if s<0 else -6.2
        for z in [1.73,4.54]:
            for x in [17.08,20.48,26.73,30.4]:
                window(w,s*x,y,z,1.58 if x<29 else .95,True,x==26.73)
            for x in [1.5,4.41,10.44,12.9]:
                window(w,s*x,-4.74,z,1.64 if x<11 else .62,x<5,x==10.44)
        window(w,s*7.41,-4.74,4.54,.92)
        end=Mesh()
        for z in [1.73,4.54]:
            for u in [-2.89,2.82]:
                window(end,u,0,z,.92,False,u>0)
        w.add(end,(-33.4 if s<0 else 33.59,-.28,0),s*pi/2)
        if not lod:
            for x in [14.59,33.07]:
                box(s*x-.044,s*x+.044,y-.11,y+.01,-.42,6.11,'paint',white)
    outside=w
    w=Mesh()
    box=w.box
    # South walk, four separate landings, stack just off centre.
    for x,y,g in [(-23.6,-5.53,-.099),(-7.2,-7.08,-.051),(7.25,-7.08,.036),(23.55,-5.67,-.188)]:
        entry(x,y,.98,g,2.94,3.42,True)
        for u in [-3.18,-1.39,1.4,3.18]:
            window(w,x+u,y,1.7,.83)
        for u in [-2.92,0,2.92]:
            window(w,x+u,y,4.49,1.59,False,u==0)
    for s in [-1,1]:
        for z in [1.7,4.49]:
            window(w,17.33*s,-5.53 if s<0 else -5.67,z,1.67)
            window(w,30.49*s,-5.53 if s<0 else -5.67,z,1.59,False,True)
    box(-.12,.97,-7.71,-6.58,-.36,9.24,'brick',brick)
    box(-.19,1.04,-7.79,-6.52,9.24,9.35,'stone','#a89d92')
    outside.add(w,yaw=pi)
    m.add(outside,yaw=radians(178))

NAME='cloud_toa_16585'
IDS=['toa-16585']
