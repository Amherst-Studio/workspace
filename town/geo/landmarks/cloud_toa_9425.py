"""Amity hip roof, east solar wing and garden ell. See out/research/toa-9425.md."""
from math import radians
from mesh import Mesh

NAME = 'cloud_toa_9425'
IDS = ['toa-9425']


def build(b,lod,m,pieces):
    h=Mesh()
    white='#f5f2ed'
    grey='#e7e5e1'
    black='#272b30'
    slate='#93919c'
    # Tall square volume on a falling site, broad hip and off-axis stack.
    h.box(-10.1,1.43,-10.28,1.03,-2.36,.43,'stone','#847d73')
    h.box(-10.1,1.43,-10.28,1.03,.43,5.34,'clapboard',grey,skip='ud')
    h.box(-10.34,1.67,-10.52,1.27,5.24,5.43,'wood',white)
    corners=[(-10.37,-10.55),(1.7,-10.55),(1.7,1.30),(-10.37,1.30)]
    for j,(x,y) in enumerate(corners):
        X,Y=corners[(j+1)%4]
        h.poly([(x,y,5.43),(X,Y,5.43),(-4.27,-4.67,8.57)],'roof_asphalt',slate)
        if not lod:
            h.tube((x,y,5.43),(-4.27,-4.67,8.57),.058,n=6,slot='roof_asphalt',color='#79736f')
    h.box(-4.77,-4.14,-1.74,-.99,6.49,7.74,'brick','#965f4b')
    h.box(-4.84,-4.07,-1.81,-.92,7.74,7.87,'stone','#c6b9a6')
    # Modern wing runs farther south in the aerial than the recorded wall.
    # Keep its wall on the assigned line. The northern ridges are staggered.
    def wing(l,r,y,Y,c,e,z,base,col):
        h.box(l,r,y,Y,base,.58,'concrete','#88837e')
        h.box(l,r,y,Y,.58,e,'clapboard',col)
        for v in (y,Y):
            g=[(l,v,e),(r,v,e),(c,v,z)]
            h.poly(g if v==y else g[::-1],'clapboard',col)
        for x in (l,r):
            edge=x+(-.15 if x<c else .15)
            low=e-.15*(z-e)/abs(x-c)
            a=[(edge,y-.16,low),(c,y-.16,z),(c,Y+.16,z),(edge,Y+.16,low)]
            q = a if x<c else a[::-1]
            h.poly(q,'roof_asphalt','#656463')
            soffit=[(u,v,w-.12) for u,v,w in q]
            h.poly(soffit[::-1],'wood',white)
            for j in range(4):
                h.poly([soffit[j-1],soffit[j],q[j],q[j-1]],'paint',white)
            h.box(edge-.04,edge+.04,y-.18,Y+.18,low-.14,low,'metal',white)
            for v in (y-.16,Y+.16):
                h.tube((edge,v,low-.05),(c,v,z-.05),.085,n=6,color=white)
    wing(1.43,7.05,-5.47,.19,3.85,3.66,5.1,-.5,'#dad8d1')
    wing(.71,7.04,.19,10.42,3.82,2.51,4.49,-1.52,'#c4c3bd')
    wing(2.53,8.65,10.42,15.21,5.51,2.72,4.76,-1.85,grey)
    h.box(7.04,7.96,.08,5.4,-.15,2.84,'clapboard',grey)
    h.box(7,8.1,-.07,5.53,2.84,3,'metal',white)
    # PV rows on the morning slope.
    for l,r,c,e,z,y,Y,count in [(4.02,6.88,3.85,3.66,5.1,-5.34,-.09,5),
                                  (4.02,6.79,3.82,2.51,4.49,.44,9.96,9),
                                  (5.72,8.4,5.51,2.72,4.76,10.61,14.96,4)]:
        pitch=(z-e)/(7.05-c if c<5 else 8.65-c)
        # A continuous inclined mounting tray below each bank. Its sides
        # embed in the shingles, and the lip meets the module undersides.
        tray=[(u,v,z+.092-(u-c)*pitch) for u,v in
              [(l,y),(r,y),(r,Y-.044),(l,Y-.044)]]
        for n in range(4):
            a,A=tray[n-1],tray[n]
            h.poly([(*a[:2],a[2]-.125),(*A[:2],A[2]-.125),A,a],'metal','#42474a')
        h.poly([(x,v,H-.014) for x,v,H in tray],'metal','#43474b')
        for j in range(count):
            v=y+(Y-y)*j/count
            V=v+(Y-y)/count-.044
            for a,A in [(l,(l+r)/2-.02),((l+r)/2+.02,r)]:
                Z=z+.092-(a-c)*pitch
                H=z+.092-(A-c)*pitch
                h.poly([(a,v,Z),(A,v,H),(A,V,H),(a,V,Z)],'glass','#222f38')
    # Projecting white pediment and dark panel door.
    wing(-6.41,-2.29,-11.66,-10.28,-4.35,3.18,4.19,-.265,white)
    h.box(-6.54,-2.16,-11.91,-11.64,3.01,3.17,'paint',white)
    for x in (-6.19,-5.11,-3.59,-2.51):
        h.box(x-.12,x+.12,-11.83,-11.65,.48,3,'wood',white)
        h.box(x-.15,x+.15,-11.87,-11.64,2.83,3.01,'wood',white)
    h.box(-6.405,-2.295,-11.865,-11.64,-.115,.52,'wood',white)
    for j in range(3):
        h.box(-5.16,-3.54,-12.79-j*.3,-11.66 if not j else -12.49-j*.3,-.24,.576-.166*j,'stone','#92897e')

    def opening(x,y,rot,s,w=.84,H=1.48,shutters=False,door=False):
        f=Mesh()
        W=w*.5
        f.box(-W-.078,W+.078,-.055,.01,s-.05,s+H+.08,'wood',white)
        f.box(-W,W,-.075,-.05,s,s+H,'wood' if door else 'glass',black if door else '#485561')
        if shutters:
            for side in (-1,1):
                c=side*(W+.28)
                f.box(c-.18,c+.18,-.068,0,s,s+H,'wood',black)
                if not lod:
                    for n in range(16):
                        f.box(c-.14,c+.14,-.085,-.063,s+.05+n*.086,s+.079+n*.086,'wood','#38393b')
        if not lod:
            for a in (-W,W):
                f.box(a-.045,a+.045,-.158,-.045,s,s+H,'paint',white)
            f.box(-W-.11,W+.11,-.18,-.05,s-.07,s+.02,'paint',white)
            f.box(-W-.1,W+.1,-.15,-.05,s+H,s+H+.12,'paint',white)
            if door:
                for a in (-.28,.28):
                    for z in (.13,.83,1.53):
                        f.box(a-.215,a+.215,-.112,-.07,s+z,s+z+.49,'wood','#373739')
                f.tube((.43,-.08,s+.97),(.43,-.24,s+.97),.05,n=9,slot='metal',color='#a88956')
            else:
                for a in (-W/3,W/3):
                    f.box(a-.013,a+.013,-.103,-.07,s,s+H,'paint',white)
                for n in range(1,6):
                    z=s+H*n/6
                    f.box(-W,W,-.118,-.083,z-.015,z+.015,'paint',white)
        h.add(f,(x,y,0),radians(rot))
    opening(-4.35,-11.66,0,.58,1.18,2.19,door=True)
    for x in (-7.98,-.72):
        for z in (1.02,3.49):
            for dx in (-.53,.53):
                opening(x+dx,-10.28,0,z)
            for dx in (-1.26,1.26):
                h.box(x+dx-.17,x+dx+.17,-10.36,-10.28,z,z+1.48,'wood',black)
    for y in (-8.75,-6.04,-3.33,-.62):
        for z in (1.03,3.48):
            opening(-10.1,y,-90,z,shutters=True)
    for x in (-8.58,-5.91,-3.24,-.57):
        for z in (.96,3.45):
            opening(x,1.03,180,z)
    for y in (-8.86,-6.63):
        for z in (1.14,3.45):
            opening(1.43,y,90,z)
    for x in (2.41,3.51,5.94):
        opening(x,-5.47,0,1.14,.92,1.59)
    for y in (2,4.1,6.2,8.3):
        opening(.71,y,-90,.88,.94,1.21)
    for y in (1.12,2.7,4.28):
        opening(7.96,y,90,1.1,.95,1.24)
    for x in (3.87,5.59,7.31):
        opening(x,15.21,180,.81,.95,1.36)
    # East entrance documented in the zoning packet. The station and
    # finish are inferred. Terminate the stone at the local crossfall.
    opening(7.05,-2.6,90,.765,1.02,2.12,door=True)
    apron=[(7.05,-3.24,.751),(7.7,-3.24,.722),(7.7,-1.96,.667),(7.05,-1.96,.751)]
    for j in (1,2):
        h.poly([apron[0],apron[j],apron[j+1]],'stone','#aa9e90')
    for j in range(4):
        a,A=apron[j-1],apron[j]
        h.poly([(*a[:2],.48),(*A[:2],.48),A,a],'stone','#998d80')
    for x in (-5.55,-3.15):
        h.box(x-.083,x+.083,-11.94,-11.66,2.03,2.38,'metal',black)
        h.box(x-.065,x+.065,-11.97,-11.94,2.1,2.32,'lit_glass','#d5c79f')
    h.box(-10.2,1.53,-10.4,-10.27,2.72,2.86,"paint",white)
    for x in (-10.08,1.41):
        h.box(x-.075,x+.075,-10.39,-10.21,.41,5.3,"paint",white)
        h.tube((x,-10.43,.07),(x,-10.43,5.32),.053,n=6,color=white)
    for x in (-8.55,-5.97,-3.39):
        opening(x,1.03,180,-.93,.86,.63)
    if not lod:
        for x in (-5.55,-3.15):
            h.tube((x,-11.87,2.38),(x,-11.87,2.52),.15,.02,n=4,slot="metal",color=black)
            h.tube((x,-11.88,1.94),(x,-11.88,2.04),.02,.1,n=4,slot="metal",color=black)
        for n in range(26):
            z=.57+n*.177
            h.box(-10.09,1.42,-10.297,-10.271,z,z+.016,"clapboard","#d2d0cd")
            h.box(-10.117,-10.094,-10.27,1.02,z,z+.016,"clapboard","#d2d0cd")
        h.box(-5.89,-5.59,-11.89,-11.65,1.39,1.76,"metal","#535256")
        for y in (6.02,8.79):
            opening(7.04,y,90,.83,.82,1.29)
        h.box(8.65,8.83,11.33,11.75,.92,1.48,"metal","#76797d")
        h.tube((8.73,11.55,-.73),(8.73,11.55,.95),.035,n=8,color="#777776")
    m.add(h,yaw=radians(22.75))
