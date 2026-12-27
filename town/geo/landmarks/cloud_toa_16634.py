from math import radians, pi
from mesh import Mesh

white,glass,roof = '#e9e4de','#31404a','#93796a'
brick,siding = '#ce9970','#d4c9bd'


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
        box(left,right,front,y,grade-.22,level,'concrete','#b8aea1')
        toe={-23.7:-9.455,-7.25:-7.915,7.19:-7.915,23.56:-9.505}[x] if not rear else {
             -23.55:-10.012,-7.18:-11.325,7.19:-11.325,23.72:-10.032}[x]
        landing=.287
        hillside=False
        # Keep the measured toe fixed. Finish the bottom pad above the high corner.
        n=round((level-grade)/.16)
        rise=(level-grade)/n
        run=(front-toe-landing)/(n-1)
        for j in range(n-1):
            u=front-run*j
            box(x-.86,x+.86,u-run,u,grade-.38,level-(j+1)*rise,'concrete','#c7bcb1')
        edge=({-23.7:(-.16,-.134),-7.25:(-.107,-.121),7.19:(-.096,-.068),23.56:(-.042,-.024)}
              if not rear else {-23.55:(-.173,-.183),-7.18:(-.24,-.236),7.19:(-.177,-.163),23.72:(-.177,-.206)})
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

    # Two hipped end blocks straddle the recessed brick stair bays.
    for a,d,front,back in [(-33.5,-14.22,-6.24,5.42),(14.25,33.5,-6.29,5.4),(-14.22,14.25,-4.7,7.0)]:
        mid=a==-14.22
        box(a,d,front,back,-1.04,.32,'concrete','#948c81')
        box(a,d,front,back,.32,3.29,'brick',brick)
        box(a,d,front,back,3.29,5.91,'brick' if mid else 'clapboard','#d19d75' if mid else siding)
        if not lod and not mid:
            box(a-.02,d+.02,front-.04,back+.04,3.26,3.32,'paint',white)
    hip(-33.87,-14.16,-6.64,5.79,-.4,5.9,8.41,6.13,0)
    hip(14.2,33.86,-6.66,5.77,-.44,5.89,8.4,0,6.15)
    hip(-14.36,14.4,-5.07,7.37,1.09,5.88,8.43,0,0)
    for x,y,level,grade in [(-23.7,-6.24,.69,-.108),(-7.25,-4.7,.72,-.097),(7.19,-4.7,.78,-.056),(23.56,-6.29,.83,-.008)]:
        tall=abs(x)<10
        entry(x,y,level,grade,1.78,4.26)
        porch(x,y,1.78,5.96 if tall else 3.56,7.07 if tall else 4.71,level)
        if tall:
            window(w,x,y,4.21,1.52)
    for s in [-1,1]:
        for h in [1.48,4.23]:
            for x in [17,20.45,26.81,30.52]:
                window(w,s*x,-6.24 if s<0 else -6.29,h,1.7 if x<29 else .91,h<2,x==20.45)
            for x in [1.43,3.66,10.56,12.82]:
                window(w,x*s,-4.7,h,.58 if x in (1.43,12.82) else 1.57,False,x==10.56)
        end=Mesh()
        for u in [-3.44,2.42]:
            for h in [1.48,4.23]:
                window(end,u,0,h,.94,False,u<0)
        w.add(end,(33.5*s,-.32,0),s*pi/2)
        if not lod:
            for x,y in [(33.29,-6.29),(14.54,-6.29),(13.95,-4.7)]:
                box(s*x-.042,s*x+.042,y-.115,y+.08,-.25,5.76,'paint',white)
    # West decks on the hedge side. The northern deck continues as a fenced terrace.
    outside=w
    w=Mesh()
    box=w.box
    for x,y,g,span in [(-23.55,-5.4,-.16,3.5),(-7.18,-7,-.217,3.52),(7.19,-7,-.151,3.56),(23.72,-5.42,-.165,3.54)]:
        entry(x,y,.73,g,2.89,span,True)
        for u in [-3.19,-1.48,1.48,3.19]:
            window(w,x+u,y,1.46,.86)
        for u in [-2.82,0,2.82]:
            window(w,x+u,y,4.22,1.49,False,u==0)
    for s in [-1,1]:
        for z in [1.45,4.22]:
            window(w,17.42*s,-5.4 if s<0 else -5.42,z,1.68)
            window(w,30.12*s,-5.4 if s<0 else -5.42,z,1.64,False,True)
    box(-30.42,-25.3,-8.26,-5.4,-.98,.71,'concrete','#a99d91')
    box(-30.48,-30.36,-8.27,-5.4,.71,1.78,'paint',white)
    box(-30.36,-25.3,-8.26,-8.13,.71,1.78,'paint','#dbd6d1')
    box(-.12,1.03,-7.58,-6.61,-.62,8.85,'brick',brick)
    box(-.18,1.09,-7.63,-6.56,8.85,8.96,'stone','#afa596')
    outside.add(w,yaw=pi)
    m.add(outside,yaw=radians(88))

NAME='cloud_toa_16634'
IDS=['toa-16634']
