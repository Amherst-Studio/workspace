"""Round open tank on a farm off South Maple Street, Hadley (the batch lists it as unnamed). OpenStreetMap has it since 2019 as man_made=storage_tank;
no page about it was found. It stands among barns: a store for liquid manure, of the bolted steel kind that dairy farms use (inferred).
Measured in the public laser scan of 16 April 2024: radius 15.3 m, rim 5.8 m above the ground, filled to 4.4 - 4.8 m that spring, a pipe or stair
 on the east side that comes down from the rim. The outline in the map lies 3.1 m east of the tank in the scan; the model stands on the outline.
Invented: dark blue enamelled sheets with their seams, stiffening rings, concrete footing, ladder with cage, platform, pipes, pump, fence."""
from cloud_newer_common import *
NAME,IDS='cloud_extra_farm_tank',[]
ORIGIN=(-3123.7,4235.0);ZERO=-47.4;A=0.0;SHIFT=(3.1,0)
RING=[(7.9,-13.2),(14.3,-6.1),(15.2,3.4),(13.4,7.9),(6.1,14.1),(1.4,15.2),(-3.9,14.7),(-8.6,12.5),(-12.3,8.8),(-14.6,4.0),(-15.1,-1.2),(-13.7,-6.3),(-10.8,-10.6),(-6.5,-13.7),(-1.5,-15.2)]
GROUND=[z-ZERO for z in (-47.45,-47.36,-47.37,-47.4,-47.37,-47.34,-47.37,-47.4,-47.27,-47.14,-47.29,-47.47,-47.69,-47.65,-47.58)]
R,H=15.25,5.8;SH=['#2c4858','#294353','#304d5d','#2a4656'];SEAM='#1f3440';GAL='#a3a8a8'

def draw(m,b,lod,pieces):
    n=24 if lod else 56;P=lambda r,i,z:(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z);K=4
    for i in range(n):
        for a,c,co in ([(.3+(H-.3)*k/K,.3+(H-.3)*(k+1)/K,SH[(i//2+k*3+(i//2)//3)%4]) for k in range(K)] if not lod else [(.3,H,SH[0])]):
            m.poly([P(R,i,a),P(R,i+1,a),P(R,i+1,c),P(R,i,c)],'metal_panel',co,True)
        m.poly([P(R-.06,i+1,4.),P(R-.06,i,4.),P(R-.06,i,H),P(R-.06,i+1,H)],'metal_panel','#56666c',True)
        m.poly([P(R+.42,i,-1.2),P(R+.42,i+1,-1.2),P(R+.42,i+1,.3),P(R+.42,i,.3)],'concrete','#a29e95',True);m.poly([P(R,i,.3),P(R+.42,i,.3),P(R+.42,i+1,.3),P(R,i+1,.3)],'concrete','#aca89e')
        z=H;m.poly([P(R-.06,i,z),P(R+.09,i,z),P(R+.09,i+1,z),P(R-.06,i+1,z)],'metal',GAL)
        if not lod:
            m.poly([P(R+.09,i,z-.1),P(R+.09,i+1,z-.1),P(R+.09,i+1,z),P(R+.09,i,z)],'metal',GAL)
            for z in (.3+(H-.3)*k/K for k in (1,2,3)):
                m.poly([P(R+.07,i,z-.05),P(R+.07,i+1,z-.05),P(R+.07,i+1,z+.05),P(R+.07,i,z+.05)],'metal',SEAM);m.poly([P(R,i,z+.05),P(R+.07,i,z+.05),P(R+.07,i+1,z+.05),P(R,i+1,z+.05)],'metal',SEAM);m.poly([P(R,i+1,z-.05),P(R+.07,i+1,z-.05),P(R+.07,i,z-.05),P(R,i,z-.05)],'metal',SEAM)
            if i%2==0:
                for k in range(K):                                        # upright seams, staggered from sheet to sheet
                    j=i+(k%2);t=2*math.pi*j/n;c,s=math.cos(t),math.sin(t);a0,a1=.35+(H-.3)*k/K,.25+(H-.3)*(k+1)/K;w=.05
                    m.poly([((R+.02)*c+w*s,(R+.02)*s-w*c,a0),((R+.02)*c-w*s,(R+.02)*s+w*c,a0),((R+.02)*c-w*s,(R+.02)*s+w*c,a1),((R+.02)*c+w*s,(R+.02)*s-w*c,a1)],'metal',SEAM)
    m.poly([P(R-.06,i,4.55) for i in range(n)],'concrete','#4a4334')          # the filling, with a dried crust
    if not lod:
        import random;r=random.Random(4)
        for i in range(16):
            a,d,w=r.random()*6.28,r.random()**.6*12.5,1+r.random()*1.6;c=(d*math.cos(a),d*math.sin(a));k=7
            m.poly([(c[0]+w*(.75+.25*math.sin(j*2.1+i))*math.cos(2*math.pi*j/k),c[1]+w*(.75+.25*math.cos(j*1.7+i))*math.sin(2*math.pi*j/k),4.56+.004*i) for j in range(k)],'concrete',('#575040','#5f5745','#50493a')[i%3])
    # ---- frame on the east side: x = out from the wall, y along it
    f=Mesh();g0=-.05
    f.tube((R+1.9,-2.2,-.4),(R+1.9,-2.2,1.0),.12,n=6 if lod else 10,slot='metal',color='#8b3a2e');f.tube((R+1.9,-2.2,1.0),(R+.45,-2.2,H+.45),.12,n=6 if lod else 10,slot='metal',color='#8b3a2e');f.tube((R+.45,-2.2,H+.45),(R-1.1,-2.2,H+.45),.12,n=6 if lod else 10,slot='metal',color='#8b3a2e')
    f.tube((R-1.1,-2.2,H+.45),(R-1.1,-2.2,4.4),.12,n=6 if lod else 10,slot='metal',color='#8b3a2e')
    f.box(R+.42,R+3.9,-3.6,-.8,-.8,.12,'concrete','#a9a59b','d')
    f.box(R+2.3,R+3.5,-2.7,-1.7,.12,.95,'metal_panel','#8b3a2e','d');f.box(R+2.5,R+3.3,-3.3,-2.75,.12,.7,'metal','#5c6467','d')
    # platform with a stair ladder and a cage
    z=H-1.0;f.box(R+.1,R+1.5,.2,2.4,z-.1,z,'metal',GAL,'')
    if not lod:
        for y in (.3,2.3):
            f.tube((R+1.4,y,-.4),(R+1.4,y,z-.1),.05,n=6,slot='metal',color=GAL,caps=False);f.tube((R+1.4,y,1.2),(R+.1,y,z-.4),.03,n=5,slot='metal',color=GAL,caps=False)
        for a,c in (((R+.15,.24),(R+1.46,.24)),((R+1.46,.24),(R+1.46,1.0)),((R+1.46,1.7),(R+1.46,2.36)),((R+1.46,2.36),(R+.15,2.36))):railing(f,a,c,z,1.05,GAL,1.3,wires=2)
        for y in (1.05,1.6):f.tube((R+1.75,y,-.1),(R+1.62,y,z+1.),.03,n=5,slot='metal',color=GAL,caps=False)
        for i in range(17):zz=.25+i*.29;f.tube((R+1.75-.022*i*.29,1.05,zz),(R+1.75-.022*i*.29,1.6,zz),.016,n=4,slot='metal',color=GAL,caps=False)
        for i in range(4):
            zz=2.5+i*.85;Q=[(R+1.7+.38*math.sin(math.pi*k/6)*1.8,1.325-.42*math.cos(math.pi*k/6),zz) for k in range(7)]
            for a,c in zip(Q,Q[1:]):f.tube(a,c,.018,n=4,slot='metal',color=GAL,caps=False)
        for k in (1,3,5):y=1.325-.42*math.cos(math.pi*k/6);x=R+1.7+.38*math.sin(math.pi*k/6)*1.8;f.tube((x,y,2.5),(x,y,z+.95),.018,n=4,slot='metal',color=GAL,caps=False)
        f.tube((R+2.9,-2.2,.95),(R+2.9,-2.2,1.25),.2,n=10,slot='metal',color='#5c6467')                # motor
        f.tube((R+2.3,-2.2,.5),(R+1.9,-2.2,.5),.12,n=8,slot='metal',color='#8b3a2e',caps=False)
        f.box(R+.45,R+.6,-4.4,-3.9,.9,1.6,'metal','#7a8082','');f.tube((R+.52,-4.15,-.3),(R+.52,-4.15,.9),.035,n=5,slot='metal',color='#7a8082',caps=False)
    m.add(f,yaw=math.radians(4))
draw.angle=A
build=turned(draw)
if __name__=='__main__':raise SystemExit(finish(globals(),'newer','src/map.json, buildings, index 25824'))
