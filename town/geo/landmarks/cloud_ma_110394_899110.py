"""Three intersecting gables of different heights."""
import mesh
import numpy as np
import math
IDS=['ma-110394_899110']
NAME='stepped_colonial'
SEAT={IDS[0]:0}

def roof(b,lod,m,pieces):
    s,hs,hn,n,w,e=np.array([[.00593,.40189,5.97367],[.00699,.4048,7.7412],
        [-.01059,-.41389,7.3899],[-.01534,-.40649,4.75538],
        [.41089,-.01281,7.17756],[-.41302,-.00699,2.36037]])
    def X(x):return np.array([1.,0.,-x])
    def Y(y):return np.array([0.,1.,-y])
    def cross(a,b):return np.linalg.solve([a[:2],b[:2]],[-a[2],-b[2]])
    def H(f,p):return f@[*p,1.]
    trim='#eae7de'
    wall='#cfc9ba'
    def deck(f,t,edges):
        hi=[(*p,H(f,p)) for p in t]
        lo=[(x,y,z-.115) for x,y,z in hi]
        m.poly(hi,'roof_asphalt','#726e6a')
        m.poly(lo[::-1],'wood',trim)
        for i in edges:
            j=(i+1)%len(hi)
            m.poly([lo[i],lo[j],hi[j],hi[i]],'wood',trim)
    # Upper roof covers the eastern two-storey block.
    east,west=X(9.79),X(.33)
    rid=hs-hn
    deck(hs,[cross(west,Y(-5.51)),cross(east,Y(-5.51)),cross(east,rid),cross(west,rid)],[0,1,3])
    deck(hn,[cross(west,rid),cross(east,rid),cross(east,Y(4.75)),cross(west,Y(4.75))],[1,2,3])
    # South pitch continues below the taller front wall.
    east,west=X(.94),X(-6.92)
    front=Y(-7.43)
    rid=s-n
    deck(s,[cross(west,front),cross(east,front),cross(east,rid),cross(west,rid)],[0,3])
    deck(s,[cross(east,front),cross(X(4.3),front),cross(X(4.3),Y(-4.72)),cross(east,Y(-4.72))],[0,1])
    # Unequal valleys meet at the north wing ridge.
    knot=cross(w-e,w-n)
    left,right=cross(west,w-n),cross(X(-1.46),e-n)
    cut=Y(knot[1])
    deck(n,[cross(west,rid),cross(east,rid),cross(east,cut),cross(west,cut)],[3])
    deck(n,[cross(west,cut),knot,left],[2])
    deck(n,[knot,cross(east,cut),cross(east,Y(right[1])),right],[2])
    tip=cross(w-e,Y(6.77))
    start=cross(west,Y(.68))
    deck(w,[left,knot,tip],[])
    deck(w,[start,left,tip,cross(X(-10.48),Y(6.77)),cross(X(-10.48),Y(.68))],[2,3,4])
    deck(e,[knot,right,cross(X(-1.46),Y(6.77)),tip],[1,2])
    m.poly([(*start,H(w,start)-.115),(*left,H(w,left)-.115),(*start,H(n,start)-.115)][::-1],'wood',trim)
    # Use every recorded corner. Low side projections are screened enclosures.
    ring=np.array(b['ring'])
    def walls(p,q,planes,mode='min',bottom=-.51):
        split=[0,1]
        for i,f in enumerate(planes):
            for other in planes[i+1:]:
                u,v=H(f-other,p),H(f-other,q)
                if u*v<0:split.append(u/(u-v))
        split.sort()
        def top(a):
            h=[H(i,a) for i in planes]
            if mode=='valley':return max(h[0],min(h[1:]))-.115
            return min(h)-.115
        if bottom<0:
            m.poly([(*p,bottom),(*q,bottom),(*q,.31),(*p,.31)],'concrete','#a19789')
        for i,j in zip(split,split[1:]):
            a=p+(q-p)*i
            c=p+(q-p)*j
            m.poly([(*a,.31),(*c,.31),(*c,top(c)),(*a,top(a))],'clapboard',wall)
    highback=np.array([.94,4.427])
    highfront=np.array([.94,-4.72])
    for j,(a,c) in enumerate(zip(ring,np.roll(ring,-1,axis=0))):
        if j in (0,13,14):walls(a,c,[hs,hn])
        elif j==1:
            walls(a,highback,[hn])
            walls(highback,c,[n,w,e],'valley')
        elif j==2:walls(a,c,[e])
        elif j==3:walls(a,c,[w,e])
        elif j in (4,5):walls(a,c,[w])
        elif j==6:walls(a,c,[n,w,e],'valley')
        elif j==10:walls(a,c,[s])
        elif j in (11,12):walls(a,c,[s])
    walls(ring[7],ring[10],[s,n])
    walls(ring[15],ring[0],[hs,hn])
    walls(highback,highfront,[hs,hn])
    walls(highfront,ring[13],[hs])

def build(b,lod,m,pieces):
    roof(b,lod,m,pieces)
    trim='#f4f0e7'
    glass='#465962'
    shutter='#3d514e'
    ring=np.array(b['ring'])
    # Two brick flues set against the tall east gable.
    m.box(9.085,9.84,-2.97,-1.81,-.42,8.355,'brick','#995e4c',skip='ud')
    m.box(9.024,9.90,-3.03,-1.75,8.355,8.45,'concrete','#ada497',skip='d')
    if not lod:
        for y in (-2.65,-2.1):
            m.box(9.3,9.62,y-.17,y+.17,8.45,8.535,'brick','#a8684c',skip='d')
            m.box(9.34,9.58,y-.128,y+.128,8.535,8.55,'metal','#463c37',skip='d')
    for j,(a,c) in enumerate(zip(ring,np.roll(ring,-1,axis=0))):
        v=c-a
        length=np.linalg.norm(v)
        v/=length
        yaw=math.atan2(v[1],v[0])
        f=mesh.Mesh()
        def panel(x,w,z,h,p,q,col=trim,material='wood',solid=False):
            assert x-w/2>=0 and x+w/2<=length and h>0
            f.box(x-w/2,x+w/2,-q,-p,z,z+h,material,col,skip='b' if solid or not lod else 'blrud')
        def kit(name,t,z,sy=1.0):
            if not lod:pieces.append((name,*(a+v*t),z,yaw,1.,sy))
        def window(x,z,w=1.06,h=1.29,shutters=True):
            panel(x,w,z,h,0,.056)
            panel(x,w-.142,z+.09,h-.18,.053,.074,glass,'glass')
            if not lod:
                panel(x,w+.12,z-.03,.09,.0,.148)
                panel(x,w-.08,z+h*.48,.06,.065,.119)
                panel(x,.032,z+.08,h-.16,.068,.10)
                for frac in (.28,.71):panel(x,w-.13,z+h*frac,.029,.07,.096)
            if shutters:
                for s in (-1,1):
                    t=x+s*(w/2+.198)
                    panel(t,.34,z+.042,h-.084,.001,.051,shutter,'paint')
                    if not lod:
                        for y in (.081,h*.5,h-.138):
                            panel(t,.34,z+y,.053,.048,.079,'#526c64','paint')
        def bay(x):
            panel(x,3.033,.082,2.389,0,.09)
            panel(x,2.793,.082,2.253,.089,.119,'#cec7b8','paint')
            for i in range(4):
                t=x+(i-1.5)*.684
                panel(t,.554,1.87,.334,.117,.146,glass,'glass')
                if not lod:
                    for y in [.18,.735,1.29]:
                        panel(t,.616,y,.435,.115,.137)
                        panel(t,.532,y+.048,.339,.135,.149,'#e0dbd2','paint')
            if not lod:panel(x,3.11,2.45,.057,.001,.149,shutter,'metal')
        def door(x,z,steps,rear):
            if lod:
                panel(x,1.26,z,2.265,.0,.035)
                panel(x,1.075,z,2.14,.034,.061,'#784735','paint')
            else:
                kit('door_half_glass' if rear else 'door_panel',x,z)
                kit('sconce',x+.862,z+1.623)
            for i in range(steps):
                dep=1.08+i*.308
                panel(x,1.655,-.452,z+.452-i*.157,.0 if i==0 else dep-.309,dep,'#acaa9f','concrete',True)
        if j==11:
            bay(2.008)
            bay(5.214)
            door(8.064,.501,3,False)
            if not lod:panel(3.612,.105,.14,2.62,.0,.119)
        if j==13:
            for t in (1.23,2.665,4.1):
                window(t,1.09,1.22,1.53,False)
                window(t,3.88,1.03,1.27,False)
        if j==1:
            door(6.748,.449,4,True)
            for t in (1.56,4.125,6.748):
                window(t,3.825)
                if t!=6.748:window(t,.997)
        if j==3:
            for t in (1.52,3.32,5.21,7.06):
                window(t,1.013,1.27,1.37,False)
        if j==4:
            window(1.49,1.02)
            kit('electric_meter',3.461,-.138,.97)
        if j==10:window(2.06,1.34,1.23,.862,False)
        if j==14:
            window(.923,1.22,.86,1.23,False)
            window(.923,3.764,.86,1.32,False)
            window(3.59,3.764,.86,1.32,False)
        if j==16:
            # Set the second-storey window on the house behind the enclosure.
            a=ring[15]
            yaw=math.atan2(*(ring[0]-a)[::-1])
            window(2.055,3.764,1.06,1.32)
            m.add(f,at=(*a,0),yaw=yaw)
            a=ring[16]
            yaw=math.atan2(v[1],v[0])
            f=mesh.Mesh()
        if j in (7,8,9,15,16,17):
            ht=1.94 if j>=15 else 2.04
            f.box(0,length,-.009,.065,-.48,ht,'board_batten','#9f9986',skip='dlu')
            f.box(-.034,length+.034,-.112,.094,ht-.012,ht+.073,'wood',trim)
            if not lod:
                for x in np.linspace(.069,length-.069,1+math.ceil(length/1.5)):
                    panel(x,.112,-.25,ht+.345,.0,.14)
        m.add(f,at=(*a,0),yaw=yaw)

    if not lod:
        # Short returns from the two principal eaves into wall-mounted leaders.
        for x0,x1,y0,y1,h0,h1,wall,pipe in [
                (-6.909,4.29,-7.46,-7.354,2.83,2.898,-6.54,-6.286),
                (.34,9.78,4.67,4.787,5.305,5.205,4.39,8.885)]:
            shade='#dedbd2'
            m.poly([(x0,y0,h0-.035),(x1,y0,h1-.035),(x1,y0,h1+.099),(x0,y0,h0+.099)],'metal',shade)
            m.poly([(x1,y1,h1-.035),(x0,y1,h0-.035),(x0,y1,h0+.099),(x1,y1,h1+.099)],'metal',shade)
            m.poly([(x0,y1,h0-.035),(x1,y1,h1-.035),(x1,y0,h1-.035),(x0,y0,h0-.035)],'metal',shade)
            m.poly([(x0,y0,h0+.099),(x1,y0,h1+.099),(x1,y1,h1+.099),(x0,y1,h0+.099)],'metal',shade)
            for x,h in [(x0,h0),(x1,h1)]:
                face=[(x,y0,h-.035),(x,y1,h-.035),(x,y1,h+.099),(x,y0,h+.099)]
                m.poly(face if x==x1 else face[::-1],'metal',shade)
            z=h0+(h1-h0)*(pipe-x0)/(x1-x0)
            side=1 if y0>wall else -1
            mid=(y0+y1)/2
            wy=wall+.069*side
            def line(y,t,z0,z1,width=.042):
                m.box(pipe-width,pipe+width,min(y,t),max(y,t),z0,z1,'metal',shade)
            line(mid-.04,mid+.04,z-.229,z)
            line(mid,wy,z-.231,z-.146,.044)
            line(wy-.042,wy+.042,.183,z-.158)
            line(wy,wy+.19*side,.133,.205,.045)
