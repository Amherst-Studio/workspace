"""Two-tone cross gable. Drive oblique shows the deep porch, sash bays and
dark lower storey. Rear lean-to, porch joinery and garden openings inferred."""
from mesh import Mesh
from math import atan2,pi

NAME = 'orchard_oxblood'
IDS = ['toa-16985']


def build(b,lod,m,pieces):
    q=Mesh()
    B=q.box
    coal,red,brown,roof='#433942','#b16558','#423237','#56545a'
    def wood(x,X,y,Y,z,Z):
        B(x,X,y,Y,z,Z,'wood',brown)
    def storeys(l,r,f,k,h):
        B(l,r,f,k,-1.21,.93,'brick','#794b42')
        B(l,r,f,k,.93,4.64,'clapboard',coal)
        B(l,r,f,k,4.64,h,'clapboard',red)
        wood(l-.055,r+.055,f-.057,k+.057,4.56,4.73)
    storeys(-3.96,4.23,-6.79,4.28,7.92)
    storeys(-4,5.79,4.28,9.01,6.3)
    storeys(-6.39,-3.96,-2.58,5.49,7.8)
    storeys(4.23,5.78,-1.59,4.28,7.77)
    # West gable rises through the transverse roof. Rear ridge steps down.
    def crest(l,r,f,k,x,h,z):
        g=Mesh()
        left = 7.85 if k>8 else h
        cross = k > 8
        g.extrude([(l,left),(r,h),(x,z-.14)],0,k-4.24 if cross else k-f,'wall_shingle',red)
        for u,h in ((l-.35,left),(r+.35,h)):
            if cross:
                # Keep the upper ridge, terminate the lower slopes inside
                # the transverse gable and omit its hidden front fascia.
                v = 4.05 if u > x else -3.72
                mid = z + (h-.25-z)*(v-x)/(u-x)
                g.extrude([(u,h-.25),(v,mid),(v,mid-.17),(u,h-.42)],
                          -.36,k-4.28,'roof_slate',roof)
                g.extrude([(v,mid),(x,z),(x,z-.17),(v,mid-.17)],
                          -.36,k-f+.36,'roof_slate',roof)
                continue
            g.extrude([(u,h-.25),(x,z),(x,z-.17),(u,h-.42)],-.36,k-f+.36,'roof_slate',roof)
            g.extrude([(u,h-.27),(x,z-.01),(x,z-.27),(u,h-.53)],k-f+.35,k-f+.46,'wood',brown)
        q.add(g,(0,k,0),-pi/2)
    crest(-3.96,4.23,-6.79,.84,.28,7.92,12.55)
    crest(-4,5.79,.56,9.04,.08,6.3,11.66)
    q.extrude([(-2.58,7.77),(5.49,7.77),(1.37,11.72)],-6.39,5.78,'wall_shingle',red)
    for y in (-2.96,5.87):
        q.extrude([(y,7.51),(1.37,11.9),(1.37,11.72),(y,7.33)],-6.79,6.18,'roof_slate',roof)
    B(-3.41,-.78,9.01,10.9,-1.15,4.35,'clapboard',coal)
    q.extrude([(8.95,4.89),(11.21,4.48),(11.21,4.31),(8.95,4.35)],-3.62,-.61,'roof_slate',roof)
    wedge=Mesh()
    wedge.extrude([(-4,6.29),(5.79,6.29),(-4,7.86)],-9.015,-4.27,'clapboard',red)
    q.add(wedge,yaw=-pi/2)
    # Deep horizontal bands and closely set attic triplet.
    for z,w in [(7.68,4.11),(8.04,4.06),(9.97,2.37)]:
        wood(.2-w,.2+w,-6.97,-6.78,z,z+.139)
    def sash(x,y,z,w,h,d,shutters):
        a,c=x-w/2,x+w/2
        B(a,c,y,y+.045*d,z,z+h,'glass','#35323a')
        for u in (a,c):
            wood(u-.072,u+.072,y+.01*d,y+.133*d,z,z+h)
            if shutters:
                v=u+(-.32 if u<x else .32)
                wood(v-.222,v+.222,y+.018*d,y+.1*d,z-.033,z+h+.032)
                if not lod:
                    for j in range(14):
                        t=z+.06+j*h/14
                        B(v-.2,v+.2,y+.106*d,y+.1*d,t,t+.035,'paint','#543938')
        for t in (z-.096,z+h):
            wood(a-.13,c+.13,y,y+.17*d,t,t+.096)
        wood(a,c,y+.055*d,y+.088*d,z+h*.5,z+h*.5+.057)
    for x in (-2.32,.21,2.71):
        sash(x,-6.79,5.43,1.12,1.86,-1,True)
    for x in (-.49,.21,.91):
        sash(x,-6.79,8.63,.49,1.03,-1,False)
    for x in (.67,2.79):
        sash(x,-6.79,1.88,1.18,1.92,-1,False)
    for x in (-2.85,1.13,3.85):
        sash(x,9.01,5.19 if x<0 else 4.88,1.03,.94 if x<0 else 1.23,1,False)
        if x>0:
            sash(x,9.01,1.72,1.14,1.92,1,False)
    for x,y in [(-6.39,-1.17),(-6.39,2.42),(-3.96,-5.36),(5.79,2.34),(5.79,6.73)]:
        for z in (1.77,4.9 if x>5 else 5.04):
            height = 1.01 if x>5 and z>4 else 1.68
            B(x-.051,x+.051,y-.57,y+.57,z,z+height,'glass','#3e3336')
            for u in (y-.6,y+.6):
                wood(x-.11,x+.11,u-.055,u+.055,z-.08,z+height+.07)
            if not lod:
                for t in (z-.065,z+height*.48,z+height):
                    wood(x-.14,x+.14,y-.54,y+.54,t,t+.062)
    # Entrance under a low projecting pediment, side porch turns south.
    wood(-3.89,4.2,-10.29,-6.74,.71,1.01)
    wood(4.2,5,-7.21,-1.61,.7,1)
    q.extrude([(-10.63,3.99),(-6.74,5.14),(-6.74,4.96),(-10.63,3.8)],-4.21,4.58,'roof_slate',roof)
    B(4.17,5.39,-7.44,-1.49,4.42,4.61,'roof_slate',roof)
    crest(-3.6,-.38,-10.35,-8.31,-2,4.05,5.14)
    wood(-4.03,4.41,-10.48,-10.2,3.61,3.99)
    wood(-3.58,-.41,-10.36,-10.11,3.93,4.09)
    for x in (-3.61,-.42,1.81,3.95):
        wood(x-.123,x+.123,-10.28,-10.03,-.44,3.69)
        wood(x-.2,x+.2,-10.36,-9.96,3.41,3.6)
    wood(-3.72,-3.51,-10.27,-6.69,3.64,3.8)
    wood(3.82,4.06,-10.27,-6.69,3.64,3.8)
    for y in (-7.04,-4.55,-1.78):
        wood(4.68,4.91,y-.12,y+.12,-.42,4.45)
    wood(4.55,5.11,-7.2,-1.56,4.27,4.44)
    for z in (1.12,1.96):
        wood(-.31,3.86,-10.24,-10.09,z,z+.1)
    if not lod:
        for j in range(23):
            x=-.21+.171*j
            wood(x,x+.061,-10.21,-10.12,1.21,1.96)
    B(-2.71,-1.37,-6.89,-6.77,1,3.63,'wood','#662e27')
    B(-2.55,-1.53,-6.93,-6.89,2.17,3.47,'glass','#30272a')
    for x in (-2.76,-1.32):
        wood(x-.068,x+.068,-6.99,-6.75,1,3.67)
    wood(-2.86,-1.22,-7.03,-6.77,3.67,3.82)
    B(-1.63,-1.45,-7.08,-6.89,1.93,1.98,'metal','#b5a567')
    for j in range(6):
        y=-10.29-j*.32
        B(-3.39,-.65,y-.32,y,-.47,.844-j*.166,'stone','#776e67')
    for x in (-3.43,-.61):
        wood(x-.07,x+.07,-12.21,-12.08,-.41,.95)
        q.tube((x,-12.16,.93),(x,-10.13,1.99),.058,color=brown)
    a,c=b['ring'][3:5]
    m.add(q,yaw=atan2(c[1]-a[1],c[0]-a[0]))
