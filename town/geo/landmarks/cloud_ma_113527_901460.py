"""Hadley McDonald's. Stone entrance, brick ordering wall and overhead
clearance canopy from local photographs. Measured raised returns, curved
front trim and mechanical clusters. Other bays inferred, see research.
"""
from mesh import Mesh
from letters import sign
import math

NAME = 'hadley_twin_lane'
IDS = ['ma-113527_901460']


def build(b, lod, m, pieces):
    cafe = Mesh()
    box = cafe.box
    rust, umber, stone = '#a75942', '#51443e', '#c9bcb7'
    yellow, silver = '#e3c97d', '#b2afab'
    frame, glass = '#37383a', '#314553'
    # Membrane with shallow crossfall to either long wall.
    for x0,x1,z0,z1 in [(0,7,4.52,4.69),(7,14.06,4.69,4.53)]:
        cafe.poly([(x0,0,z0),(x1,0,z1),(x1,26.34,z1),(x0,26.34,z0)],
                  'roof_membrane','#dfded8')
    # Canted flashing joins the high kitchen parapets to the membrane.
    for x,dx,y in [(.27,1,8.9),(13.79,-1,9.3)]:
        for a,c,z,t in [(0,.45,5.74,5.32),(.45,1.10,5.32,4.54)]:
            strip=[(x+dx*a,y,z),(x+dx*c,y,t),(x+dx*c,26.05,t),(x+dx*a,26.05,z)]
            cafe.poly(strip if dx>0 else strip[::-1],"roof_membrane","#bcb8ac")
    # Inside edges of the tall front returns, distinct from the low outside bays.
    x=1.72
    box(x,x+.48,1.29,9.09,4.51,6.43,'metal_panel','#a4a29c')
    box(x-.035,x+.52,1.27,9.13,6.43,6.52,'metal',silver)
    box(1.67,13.69,.89,1.29,4.48,6.44,'metal_panel','#908e87')
    box(1.64,13.72,.84,1.27,6.44,6.51,'metal',silver)
    # The measured high point of the street-facing bow is east of centre.
    def bow(x):
        return 6.38-.017*(x-8.75)**2
    n=10 if lod else 28
    for j in range(n):
        a=1+13.46*j/n
        c=1+13.46*(j+1)/n
        p,q=bow(a),bow(c)
        cafe.poly([(a,-.14,p-.32),(c,-.14,q-.32),(c,-.14,q),(a,-.14,p)],'paint',yellow)
        cafe.poly([(a,-.14,p),(c,-.14,q),(c,.9,q),(a,.9,p)],'metal_panel',yellow)
        cafe.poly([(a,.9,p-.32),(c,.9,q-.32),(c,-.14,q-.32),(a,-.14,p-.32)],'metal',umber)
    for x in [1,14.46]:
        h=bow(x)
        cap=[(x,-.14,h-.32),(x,.9,h-.32),(x,.9,h),(x,-.14,h)]
        cafe.poly(cap if x>2 else cap[::-1],'paint',yellow)
    if not lod:
        for i in range(3):
            h=4.96+i*.12
            box(1.86,13.81,.21,.88,h,h+.05,'metal',silver)
    for x in [1.22,3.38,5.7,7.92,10.12,12.26,13.75]:
        box(x,x+.105,.12,.32,4.82,bow(x)-.09,'metal',silver)
    # Each face follows a different run of openings, from the south corner CCW.
    for side in range(4):
        w=Mesh()
        slab=w.box
        L=[14.06,26.34,14.06,26.34][side]
        if side==0:
            lights=[(2.04,4.8,.47,3.01),(5.25,8.22,.47,3.01),(8.67,11.5,.47,3.01)]
            parts=[(0,14.06,4.87)]
        elif side==1:
            lights=[(1,3.86,.52,2.98),(5.45,8.06,.05,3.02),(9.85,12.38,.52,2.98)]
            parts=[(0,4.61,4.9),(4.61,9.24,5.03),(9.24,L,5.81)]
        elif side==2:
            lights=[]
            parts=[(0,L,5.86)]
        else:
            lights=[(5.18,6.79,1,2.42),(12.64,14.29,1,2.46),(19.25,22.18,.55,2.97)]
            parts=[(0,17.56,5.86),(17.56,L,4.85)]
        for a,c,h in parts:
            door=side==1 and a==4.61
            slot,col=('stone',stone) if door or side==0 else ('brick',rust)
            def pier(l,r):
                slab(l,r,0,.28,-.49,h-.13,slot,col,skip='du'+('l' if l==a else '')+('r' if r==c else ''))
            start=a
            for l,r,z,t in lights:
                if not a<=l<c:
                    continue
                pier(start,l)
                start=r
                slab(l,r,0,.28,-.49,-.04 if door else z,slot,col,skip='d')
                slab(l,r,0,.28,t,h-.13,slot,col,skip='u')
                slab(l+.012,r-.012,.141,.22,z+.01,t-.01,'glass',glass)
                pickup=side==3 and l<15
                for x in [l+.04,r-1.05 if door else (l+r)/2,r-.04]:
                    slab(x-.034,x+.034,.043,.15,z,t,'paint',silver if door else frame)
                for btm in [z,t-.097,2.17 if door else 1.73 if pickup else 2.43]:
                    slab(l+.02,r-.02,.015,.146,btm+.005,btm+.08,'metal',silver if door else frame)
                if door:
                    slab(l,r,-1.21,.13,3.05,3.31,'metal_panel',yellow)
                    # The parking approach falls toward the street corner.
                    toe=(-.010,-.001,.008,.015,.023)
                    track=(.018,.031,.037,.043,.050)
                    for j in range(4):
                        x=l+.015+j*(r-l-.03)/4
                        u=x+(r-l-.03)/4
                        A,B=(x,-.68,toe[j]),(u,-.68,toe[j+1])
                        C,D=(u,.17,track[j+1]),(x,.17,track[j])
                        E,F=(x,-.68,-.29),(u,-.68,-.29)
                        for face in [(A,B,C),(A,C,D),(A,E,F,B)]:
                            w.poly(face,'concrete','#bdb7a9')
                        if j==0:
                            w.poly([A,D,(x,.17,-.29),E],'concrete','#bdb7a9')
                        if j==3:
                            w.poly([B,F,(u,.17,-.29),C],'concrete','#bdb7a9')
                        # Extend the sill to the graded slab below the door rail.
                        w.poly([(x,.014,track[j]-.01),(u,.014,track[j+1]-.01),
                                (u,.014,.061),(x,.014,.061)],'metal',silver)
                    slab(l+.04,7.01,.034,.143,1.02,1.067,'metal',silver)
                    sign(w,'M',8.79,-.046,3.16,.74,color=yellow,lod=lod)
                    sign(w,'Welcome',(l+r)/2,-.035,3.56,.29,color=frame,lod=lod)
                    if not lod:
                        for x in [7.16]:
                            slab(x-.018,x+.018,-.072,.129,.91,1.28,'metal',silver)
                            slab(x+.29,x+.61,-.014,.048,2.06,2.16,'metal',frame)
                            slab(x-.05,x+.77,-.024,.042,1.01,1.058,'metal',silver)
                        slab(8.32,8.52,-.14,.01,2.59,2.78,'paint','#973427')
                        for x in [5.74,7.72]:
                            slab(x,x+.085,-1.05,0,3.03,3.12,'metal',silver)
                        slab(l+.03,r-.03,-.012,.117,.14,.28,'metal',silver)
                elif pickup:
                    slab(l-.08,r+.08,-.23,.02,.93,1.01,'metal',silver)
                    slab(l-.14,r+.14,-.18,.07,t,t+.28,'metal_panel',silver)
                    if not lod:
                        slab(l+.04,l+.22,-.17,.01,.65,.87,'metal_panel','#77302d')
                        for x in [l-.23,r+.28]:
                            w.tube((x,-.19,-.4),(x,-.19,1.12),.075,n=10,color=yellow)
                else:
                    slab(l-.06,r+.06,-.079,.02,z-.095,z,'stone',stone)
                    if not lod:
                        for x in [l+.65,r-.65]:
                            slab(x-.019,x+.019,.075,.153,z+.02,t-.02,'metal',frame)
            pier(start,c)
            slab(a,c,-.024,.33,h-.13,h,'metal_panel',silver,skip='lrd')
            if h>5.7 and not door:
                slab(a+.01,c-.01,-.06,.015,4.59,h-.135,'metal_panel',umber)
        if side==0:
            slab(1.53,12.22,-.8,.02,3.12,3.34,'metal_panel',yellow)
            if not lod:
                for x in [2.21,4.6,5.47,7.99,8.94,11.3]:
                    slab(x,x+.085,-.71,.016,3.045,3.13,'metal',frame)
            sign(w,"McDonald's",7,-.07,3.67,.73,color='#efece5',lod=lod)
        if side==1:
            for x in [1,9.79]:
                slab(x,x+2.8,-.87,.04,3.16,3.35,'metal_panel',yellow)
            # Edge 2 has its own projecting arch, open below the yellow lip.
            # The scan catches the high strip slightly inboard of the stone.
            def crown(u):
                return 6.52-.009*(u-5.29)**2
            count=10 if lod else 24
            for j in range(count):
                a=.97+8.11*j/count
                c=.97+8.11*(j+1)/count
                p,q=crown(a),crown(c)
                w.poly([(a,-.19,p-.23),(c,-.19,q-.23),(c,-.19,q),(a,-.19,p)],'paint',yellow)
                w.poly([(a,-.19,p),(c,-.19,q),(c,.96,q),(a,.96,p)],'metal_panel',yellow)
                w.poly([(a,.96,p-.23),(c,.96,q-.23),(c,-.19,q-.23),(a,-.19,p-.23)],'metal',umber)
                w.poly([(c,.96,q-.23),(a,.96,p-.23),(a,.96,p),(c,.96,q)],'metal',silver)
            for u in [.97,9.08]:
                z=crown(u)
                end=[(u,-.19,z-.23),(u,.96,z-.23),(u,.96,z),(u,-.19,z)]
                w.poly(end if u>5 else end[::-1],'paint',yellow)
            for x in [1.24,3.7,5.23,7.03,8.68]:
                slab(x,x+.13,.05,.25,4.73,crown(x)-.18,'metal',silver)
                slab(x-.025,x+.155,-.12,.74,crown(x)-.34,crown(x)-.22,'metal',silver)
            for z in [5.13,5.39,5.65]:
                slab(.98,9.17,-.115,.061,z,z+.105,'metal',silver)
            if not lod:
                for x in [2.03,4.37,5.95,7.88]:
                    slab(x,x+.045,-.075,.09,4.85,5.73,'metal',frame)
                    slab(x-.066,x+.11,-.135,.12,5.04,5.092,'metal',silver)
                for x in [14.32,20.51,24.73]:
                    slab(x,x+.3,-.15,.03,3.18,3.4,'metal',frame)
        if side==3:
            # Corner guard stays against the return. Boards face arriving cars.
            guard='#f4bc16'
            w.tube((.12,-.145,-.4),(.12,-.145,1.64),.083,n=10,color=guard)
            for x,num in [(4.66,'1'),(12.07,'2')]:
                for y in [-.85,-.26]:
                    slab(x,x+.035,y,y+.033,3.09,3.32,'metal',frame)
                slab(x-.019,x+.056,-.92,-.14,2.73,3.11,'metal_panel',guard)
                slab(x-.045,x-.01,-.909,-.605,2.744,3.095,'paint',frame)
                sign(w,num,x-.046,-.757,2.785,.259,-math.pi/2,depth=.018,color=guard,lod=lod)
                if not lod:
                    sign(w,'Drive',x-.02,-.37,2.88,.105,-math.pi/2,depth=.014,color=frame,lod=lod)
            slab(3.32,17.26,-.96,.025,3.3,3.58,'metal_panel',umber)
            slab(3.31,17.27,-.99,-.87,3.52,3.63,'metal',silver)
            if not lod:
                for x in [3.61,5.7,8.39,10.73,12.89,15.76]:
                    slab(x,x+.09,-.91,.02,3.21,3.31,'metal',frame)
                    slab(x+.11,x+.48,-.84,-.71,3.27,3.32,'paint','#e7e5d1')
                for z in [.45,2.88]:
                    for l,r in [(.1,5),(7,12.49),(14.48,17.38)]:
                        slab(l,r,-.022,.03,z,z+.045,'brick','#693726')
        if side==2:
            for x in [2.22,8.94]:
                slab(x,x+1.43,-.08,.01,2.31,3.6,'metal_panel',frame)
                if not lod:
                    for j in range(9):
                        slab(x+.02,x+1.41,-.135,-.06,2.37+j*.134,2.42+j*.134,'metal',silver)
            if not lod:
                for x in [1,6.7,12.54]:
                    w.tube((x,-.066,-.39),(x,-.066,4.56),.072,color=umber)
                slab(4.19,5.44,-.27,.02,.49,1.56,'metal_panel',silver)
        cafe.add(w,[(0,0,0),(14.06,0,0),(14.06,26.34,0),(0,26.34,0)][side],side*math.pi/2)
    for x,y,w,d,h in [(9.96,7.12,3.68,2.93,6.26),(4.69,21.49,3.24,2.91,6.21),
                      (9.95,20.66,1.68,2.13,5.84),(8.28,24.24,1.74,1.18,5.84),
                      (4.75,11.35,1.18,2.4,5.38)]:
        box(x-w/2,x+w/2,y-d/2,y+d/2,4.49,h-.08,'metal_panel','#a9a8a0')
        box(x-w/2-.03,x+w/2+.03,y-d/2-.03,y+d/2+.03,h-.08,h,'metal','#cdcec4')
        if not lod:
            for k in [-.21,.21]:
                cafe.tube((x+k*w,y,h),(x+k*w,y,h+.046),w*.17,n=12,color=frame)
            for j in range(5):
                z=h-.61+j*.1
                box(x-.39*w,x+.39*w,y-d/2-.03,y-d/2+.07,z,z+.042,'metal',frame)
    for x,y in [(2.21,14.93),(5.8,16.84),(5.8,18.2)]:
        cafe.tube((x,y,4.5),(x,y,5.74),.21,n=10,color=silver)
        cafe.tube((x,y,5.74),(x,y,5.88),.29,n=10,color=frame)
    m.add(cafe,(*b['ring'][1],0),.606354599)
