"""Roadside compound. Surveyed high ends, low connector and flat porch.
Aerial panel array and light east roof. Inferred clapboards, glazing and posts."""
from mesh import Mesh

NAME = 'whately_three_ridges'
IDS = ['na312-234']


def build(b, lod, m, pieces):
    home=Mesh()
    box=home.box
    trim,shade,glazing='#ded9c7','#595348','#374549'

    def wing(x0,x1,s,n,r,h,pitch,wall,cap):
        a=h-(r-s)*pitch
        c=h-(n-r)*pitch
        home.extrude([(s,-.46),(n,-.46),(n,c-.13),(r,h-.13),(s,a-.13)],
                     x0,x1,'clapboard',wall)
        home.extrude([(s-.28,a-.34),(r,h-.16),(n+.24,c-.31),
                      (n+.24,c-.15),(r,h),(s-.28,a-.18)],
                     (6.60 if x0==7.95 else x0-.16),x1+.18,'roof_asphalt',cap)
        for y,z in ((s-.24,a),(n+.21,c)):
            box(x0-.18,x1+.22,y-.06,y+.06,z-.4,z-.16,'paint',trim)

    wing(-17.04,-9.21,-3.068,5.94,-.14,7.32,.62,'#968878','#605c54')
    wing(-9.23,1.84,-3.068,4.11,-1.04,5.13,.60,'#b6ad96','#55514b')
    wing(1.82,7.97,-4.43,3.14,-.55,5.3,.62,'#b6ad96','#635e59')
    wing(7.95,15.6,-5.78,3.15,-.85,7.02,.71,'#cbc2a8','#c7bdae')
    # Low light roof facing the road, open on posts
    box(15.56,17.16,-5.79,3.17,3.16,3.36,'metal','#c2bbaa')
    box(15.58,17.06,-5.77,3.14,-.4,.26,'wood','#887765')
    for y in (-5.65,-2.79,.04,2.96):
        box(16.82,17,y,y+.16,.24,3.19,'paint',trim)
    for k in range(4):
        x=-16.61+k*1.76
        home.extrude([(-3.26,5.43),(-.37,7.22),(-.37,7.32),(-3.26,5.53)],
                     x,x+1.65,'glass','#263047')
    for x,y in [(-13,-3.07),(4.9,-4.43)]:
        w=2.76 if x<0 else 1.09
        box(x-w/2-.13,x+w/2+.13,y-.09,y+.03,-.17,2.52,'paint',trim)
        box(x-w/2,x+w/2,y-.14,y-.07,.02,2.39,'wood',shade)
        if not lod:
            for j in range(3):
                box(x-w*.32+j*w*.32,x-w*.1+j*w*.32,y-.17,y-.115,1.57,2,'glass',glazing)
    box(15.58,15.7,-1.52,-.22,.22,2.62,'paint',trim)
    box(15.68,15.75,-1.39,-.35,.23,2.5,'wood','#5a5849')
    for x,y,z,angle in ([(v,-3.068,1,0) for v in (-7.7,-5,-2.3,.25)] +
                        [(v,-5.78,.91,0) for v in (9.4,11.7,14)] +
                        [(v,3.15,1.17,3.14159) for v in (3,6,9.5,12,14.4)] +
                        [(15.6,v,z,1.570796) for v,z in [(-3.73,1),(1.62,1),(-2,3.77),(.25,3.77)]] +
                        [(-17.04,v,1.15,-1.570796) for v in (-1.45,1.45,3.75)]):
        win=Mesh()
        win.box(-.54,.54,-.09,.04,0,1.43,'paint',trim)
        win.box(-.44,.44,-.13,-.07,.1,1.32,'glass',glazing)
        if not lod:
            win.box(-.48,.48,-.16,-.11,.67,.74,'paint',trim)
            win.box(-.61,.61,-.21,.02,-.05,.04,'wood',trim)
            win.box(-.03,.03,-.15,-.1,.11,1.31,'paint',trim)
        home.add(win,at=(x,y,z),yaw=angle)
    if not lod:
        box(17.02,17.41,-1.63,-.1,-.26,.14,'stone','#8a847a')
        box(3.99,5.79,-5.28,-4.35,-.32,.06,'stone','#857965')
        box(4.11,5.68,-5.05,-4.34,2.62,2.76,'metal',shade)
    m.add(home,yaw=.08490179)
