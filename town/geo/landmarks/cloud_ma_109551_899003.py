"""Short roadside gable with red ends and a line of pale ridge outlets."""
import math

NAME = 'bay_road_red_gable'
IDS = ['ma-109551_899003']


def build(b, lod, m, pieces):
    half = 13.865
    eave = 4.84
    peak = -.342
    vermilion = '#c35c50'
    dark = '#ac392c'
    # Separate fits to road and field slopes. Red verge wraps the west end.
    def height(y):
        return min(7.78+.664*y, 7.342-.617*y)

    m.extrude([(-eave,-.36), (eave,-.36), (eave,height(eave)-.08),
               (peak,7.47), (-eave,height(-eave)-.08)], -half, half,
              'board_batten', vermilion)
    for y in (-5.14, 5.14):
        h = height(y)
        m.extrude([(y,h-.11), (peak,7.445), (peak,7.553), (y,h)],
                  -14.12, 14.12, 'roof_asphalt', '#7c6e64')
        m.box(-14.15,14.15,y-.03,y+.03,h-.17,h+.015,'paint',dark)
        for sign in (1,-1):
            m.extrude([(y,h-.16), (peak,7.393), (peak,7.566), (y,h+.013)],
                      sign*14.11,sign*14.18,'wood','#da7050')
    for x in (-9.5,-3.3,3.1,9.4):
        m.box(x-.095,x+.095,peak-.09,peak+.09,7.48,7.76,'metal','#b1a99b')
        m.box(x-.135,x+.135,peak-.135,peak+.135,7.76,7.81,'metal','#cec6b8')
    # Broad panels between the darker upright joints. No side access onto the road.
    for side in (-1,1):
        def strip(x, w, depth, tint):
            m.box(x-w,x+w,side*eave,side*(eave+depth),-.31,height(side*eave)-.11,'wood',tint)
        for x in (-13.79,-10.56,-7.04,-3.53,0,3.53,7.04,10.56,13.79):
            strip(x,.065,.068,dark)
        if not lod:
            for j in range(-54,55):
                if j%14:
                    strip(j*.252,.017,.019,('#ba594b','#c15b4f','#bc5348')[j%3])
        m.box(-half,half,side*(eave-.01),side*(eave+.10),height(side*eave)-.28,
              height(side*eave)-.10,'paint','#ac3726')

    # West pair faces the field. East sill runs down to the lower verge.
    for sign, base in ((-1,.02),(1,-.045)):
        def board(y0,y1,z0,z1,d0,d1,tint,slot='wood'):
            m.box(sign*(half+d0),sign*(half+d1),y0,y1,z0,z1,slot,tint)
        board(-4.82,4.82,3.95,4.08,0,.109,dark)
        for s in (1,-1):
            board(s*4.67,s*4.84,-.31,height(s*4.84)-.12,0,.115,'#da5136')
            board(s*2.56,s*2.68,-.24,3.93,0,.101,dark)
            board(s*.018,s*2.55,base,3.91,0,.052,'#b33a29')
            if not lod:
                for j in range(12):
                    t = .03+j*.21
                    board(s*t,s*(t+.198),base+.009,3.89,.052,.08,
                          ('#c74931','#ca4934','#bd422e')[(s+j)%3])
                board(s*.05,s*.19,base+1.05,base+1.28,.08,.12,'#653e2c','metal')
                for z in (.38,3.52):
                    board(s*1.98,s*2.62,z,z+.065,.08,.121,'#803026','metal')
        if not lod:
            for j in range(-19,20):
                t = j*.238
                board(t-.02,t+.02,4.09,height(t)-.12,0,.037,'#d75134')
        # Three stations at the outer edge of the compacted approach.
        toe = (-.007,.01,.01) if sign<0 else (-.088,-.057,-.086)
        for j in (0,1):
            y = (j-1)*2.55
            x = sign*half
            u = sign*(half+.55)
            p,q = (x,y,base),(x,y+2.55,base)
            r,t = (u,y,toe[j]),(u,y+2.55,toe[j+1])
            for face in ((p,r,t),(p,t,q),((u,y,-.29),(u,y+2.55,-.29),t,r)):
                m.poly(face if sign>0 else face[::-1],'stone','#91816b')
            Y = y+2.55*j
            edge = [(x,Y,-.29),(u,Y,-.29),(u,Y,toe[2*j]),(x,Y,base)]
            m.poly(edge if sign*(1-2*j)>0 else edge[::-1],'stone','#867765')
    a = -.1472
    c,s = math.cos(a),math.sin(a)
    m.v = [(c*x-s*y,s*x+c*y,z) for x,y,z in m.v]
