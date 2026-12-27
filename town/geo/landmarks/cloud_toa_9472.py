"""Amity south walks. Offset high west end, three low gables and angled east entry."""
from mesh import Mesh
from math import pi

NAME='amity_south_walks'
IDS=['toa-9472']
white='#e6e6df'
blue='#848d8e'
shingle='#737775'
dark='#43515b'


def build(b,lod,m,pieces):
    h=Mesh()
    box=h.box
    def span(a,c,f,r,top):
        box(a,c,f,r,-1.83,.46,'concrete','#908d84')
        box(a,c,f,r,.46,top,'clapboard',blue)

    returns=[(-10.15,6.8,6.53,1.55),(-4.95,5.1,5.16,1.54),(.2,5.1,5.16,1.51),(5.65,5.1,5.16,1.85),(10.55,4.45,5.62,1.55)]
    def pitch(a,c,f,r,y,z,e,n):
        span(a,c,f,r,min(e,n)-.15)
        h.extrude([(f,min(e,n)-.15),(r,min(e,n)-.15),(r,n-.13),(y,z-.13),(f,e-.13)],a,c,'clapboard',blue)
        for edge,t in ((f-.21,e-.15),(r+.21,n-.15)):
            h.extrude([(y,z),(edge,t),(edge,t-.14),(y,z-.14)],a-.12,c+.12,'roof_asphalt',shingle)
            # Stop the fascia where the angled entry roof ties into the eaves.
            start,end=a-.13,c+.13
            if edge<f and a==-7.89:end=6.24
            if edge<f and a==7.5:start=10.2
            for x,wall,_,width in returns:
                if edge>r and wall==r:
                    stop=x-width-.05
                    if stop>start:
                        box(start,stop,edge-.04,edge+.04,t-.21,t-.08,'paint',white)
                    start=x+width+.05
            box(start,end,edge-.04,edge+.04,t-.21,t-.08,'paint',white)
    pitch(-13,-7.89,-3.8,6.8,1.45,10.56,6.6,6.53)
    pitch(-7.89,7.5,-5.45,5.1,-.33,9.37,5.39,5.16)
    pitch(7.5,13.4,-5.44,4.45,-.9,9.64,6.23,5.62)
    pitch(-14.8,-13,-1.2,3.3,1,5.64,3.98,3.91)
    pitch(13.4,14.3,-3.7,.8,-1.42,5.96,4.26,4.3)

    def window(x,y,z,w,t,angle=0):
        f=Mesh()
        a=w/2
        f.box(-a-.05,a+.05,-.085,.018,z-.045,z+t+.05,'paint',white)
        f.box(-a,a,-.095,-.076,z,z+t,'glass',dark,skip='lrudb' if lod else '')
        if not lod:
            for u in (-a,a):
                f.box(u-.027,u+.027,-.145,-.066,z+.01,z+t-.01,'paint',white)
            f.box(-a-.063,a+.063,-.16,-.06,z-.07,z-.012,'paint',white)
            for j in (1,2,3):
                q=z+t*j/4
                d=.024 if j==2 else .008
                f.box(-a+.01,a-.01,-.117,-.09,q-d,q+d,'paint',white)
            for u in (-a/3,a/3):
                f.box(u-.009,u+.009,-.105,-.087,z+.015,z+t-.015,'paint',white)
        h.add(f,(x,y,0),angle)

    def peak(x,y,base,e,z):
        span(x-1.87,x+1.87,y,base,e)
        g=Mesh()
        g.extrude([(-1.87,e),(0,z),(1.87,e)],-base-1.68,-y,'clapboard',blue)
        for d in (-2.05,2.05):
            g.extrude([(0,z+.13),(d,e),(d,e-.13),(0,z)],-base-1.68,-y+.21,'roof_asphalt',shingle)
            g.extrude([(0,z+.11),(d,e-.02),(d,e-.16),(0,z-.03)],-y+.21,-y+.26,'paint',white)
        h.add(g,(x,0,0),-pi/2)
        box(x-.21,x+.21,y-.11,y,z-.83,z-.33,'paint',white)
        for j in (-1,0,1):
            w=.72 if j else 1.09
            window(x+j*1.045,y,e-4.42,w,1.72)
            window(x+j*1.045,y,e-1.79,w,1.08 if j else 1.67)
        if not lod:
            for j in range(6):
                k=z-.77+.07*j
                box(x-.175,x+.175,y-.13,y-.1,k,k+.04,'metal',dark)
            for d in (-1.81,1.81):
                box(x+d-.058,x+d+.058,y-.06,y+.06,.42,e-.04,'paint',white)
    peak(-11.1,-4.65,-3.8,6.59,8.02)
    peak(-6,-6.4,-5.45,5.34,6.77)
    peak(-.8,-6.4,-5.45,5.35,6.78)
    peak(4.4,-6.4,-5.45,5.38,6.81)
    peak(11.45,-7.15,-5.44,5.77,7.2)

    # The southeast wall turns slightly between the two forward bays.
    bridge=Mesh()
    bridge.box(-1.69,1.78,0,.84,-.63,5.56,'clapboard',blue)
    # Closed rake cheeks beneath the angled shingle cap.
    bridge.extrude([(0,5.56),(.84,5.56),(.84,6.34),(0,5.73)],-1.69,1.78,'clapboard',blue)
    bridge.extrude([(-.22,5.56),(.93,6.39),(.93,6.51),(-.22,5.68)],-1.73,1.82,"roof_asphalt",shingle)
    h.add(bridge,(7.9,-5.8,0),-.185)
    def entry(x,y,z,turn=0):
        f=Mesh()
        f.box(-.565,.565,-.103,.025,z,z+2.33,'paint',white)
        f.box(-.47,.47,-.115,-.09,z+.025,z+2.24,'wood','#832d29')
        f.box(-.61,.61,-.95,.03,-.66,z,'concrete','#aa9984')
        if not lod:
            for u in (-.51,.51):
                f.box(u-.04,u+.04,-.22,-.09,z+.01,z+2.31,'paint',white)
            f.box(-.47,.47,-.24,-.12,z-.01,z+.046,'metal',white)
            f.box(.31,.38,-.22,-.11,z+.94,z+1.04,'metal','#c1a06a')
            f.box(-.1,.1,-.22,.02,z+2.39,z+2.59,'lit_glass','#f8e9cc')
        # Across the sloping walk the outer landing edge follows the crossfall.
        fall=.074 if x < -8 else .047 if turn else .009
        f.v=[(u,v,w+fall*u/.61) if v<-.94 and w==z else (u,v,w) for u,v,w in f.v]
        h.add(f,(x,y,0),turn)
    entry(-8.57,-3.8,-.123)
    entry(-3.4,-5.45,.211)
    entry(1.8,-5.45,.32)
    entry(7.04,-5.64,.468,-.185)
    entry(8.69,-5.95,.603,-.185)
    # West transverse entrance and tall corner lights from the return view.
    window(-14.8,.97,2.86,1.33,1.02,-pi/2)
    for y,landing in ((-.42,-.839),(1.02,-.905)):
        box(-14.89,-14.78,y-.51,y+.51,landing,landing+2.41,"paint",white)
        box(-14.91,-14.88,y-.43,y+.43,landing+.05,landing+2.32,"wood","#782d28")
        box(-15.79,-14.8,y-.62,y+.62,-1.92,landing,"concrete","#968778")
        for j in range(2):
            box(-16.06-j*.27,-15.79-j*.27,y-.61,y+.61,-1.95,landing-.16-j*.16,"concrete","#968778")
    window(-13,-2.47,2.55,1.24,1.73,-pi/2)
    window(-13,-2.47,.12,1.24,1.74,-pi/2)
    window(-13,-2.47,4.82,1.24,1.55,-pi/2)
    window(14.3,-1.4,1.29,1.38,1.72,pi/2)
    window(-13,1,6.47,1.27,1.57,-pi/2)
    window(13.4,-1.39,6.26,1.21,1.43,pi/2)
    # Five shallow garden returns sit beneath extensions of the main slopes.
    for x,y,t,w in returns:
        span(x-w,x+w,y,y+1,t-.96)
        h.extrude([(y,t-.96),(y+1,t-.96),(y+1,t-.93),(y,t-.18)],x-w,x+w,'clapboard',blue)
        h.extrude([(y,t-.06),(y+1.16,t-.93),(y+1.16,t-1.06),(y,t-.19)],x-w-.05,x+w+.05,'roof_asphalt',shingle)
        for u in (-.57,.57):
            window(x+u,y+1,.61,.93,1.8,pi)
        if not lod:
            box(x+w-.07,x+w+.01,y+1,y+1.09,-1.54,t-1,'metal',white)
    for x,y,z in [(2.35,2.61,10.37),(-8.1,1.2,10.87)]:
        box(x-.35,x+.35,y-.42,y+.42,6.15,z,'clapboard',blue)
        box(x-.43,x+.43,y-.5,y+.5,z,z+.15,'metal',dark)
    m.add(h,yaw=.06)
