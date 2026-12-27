"""Card 2820 west Cape. Survey defines change in rear pitch and both transverse roofs.
Hidden north and south ends, drive opening and rear fenestration unresolved."""
from math import radians
from mesh import Mesh

NAME = 'cloud_toa_9189'
IDS = ['toa-9189']


def build(b,lod,m,pieces):
    h = Mesh()
    cream, ivory, grey = '#e2dbd0','#f1eadc','#898780'
    pine, pane = '#30443e','#364141'
    def block(a,b,c,d,e,f,color=ivory,slot='paint'):
        h.box(a,b,c,d,e,f,slot,color)
    def plane(obj,l,r,a,z,b,t):
        obj.extrude([(a,z),(b,t),(b,t-.14),(a,z-.14)],l,r,'roof_asphalt',grey)
    # Rear shed pitch picks up the main ridge before the east eave.
    h.extrude([(-5.68,-1),(2.64,-1),(2.64,4.64),(-1.66,6.94),(-5.68,2.88)],-8.18,2.87,'clapboard',cream)
    plane(h,-8.49,3.2,-6.05,2.67,-1.66,7.08)
    plane(h,-8.49,3.2,-1.66,7.08,3.02,4.57)
    block(-8.4,3.11,-6.07,-5.65,2.48,2.57)
    block(-8.19,2.88,-5.71,2.65,-1.02,-.06,'#998d7e','stone')
    def cross(profile,start,end,color):
        wing=Mesh()
        wall=[(-profile[-1][0],-1.1),(-profile[0][0],-1.1)]
        wall.extend((-x,z-.13) for x,z in profile)
        wing.extrude(wall,start,end,'clapboard',color)
        for (x,z),(u,t) in zip(profile,profile[1:]):
            plane(wing,start-.18,end+.22,-x,z,-u,t)
        h.add(wing,yaw=radians(90))
    cross([(-12.49,3.05),(-10.23,4.97),(-7.83,2.94)],-1.77,4.76,cream)
    # North-east lean-to behind the Cape.
    h.extrude([(2.48,-.97),(4.72,-.97),(4.72,2.51),(2.48,3.32)],-8.17,-3.87,'clapboard',cream)
    plane(h,-8.25,-3.79,2.45,3.46,4.95,2.57)
    # Lower glazed link and red drive wing.
    h.extrude([(-.79,-.96),(2.73,-.96),(2.73,2.79),(1,4.37),(-.79,2.79)],2.76,6.19,'wall_shingle',cream)
    plane(h,2.74,6.24,-1.07,2.69,1,4.5)
    plane(h,2.74,6.24,1,4.5,3,2.69)
    cross([(6.04,4.87),(10.21,7.41),(14.01,4.38)],-2.32,4.56,'#8b090d')
    for s in [6.12,13.92]:
        block(s-.065,s+.065,-2.41,-2.25,-.45,4.24)
    # Stack and two projecting pots.
    block(-1.75,-.52,-2.55,-1.47,5.81,7.94,ivory,'stucco')
    block(-1.83,-.44,-2.62,-1.39,7.91,8.07,'#514942','stone')
    for x in [-1.44,-.83]:
        block(x-.18,x+.18,-2.19,-1.81,8.02,8.19,'#594e47','brick')

    def light(x,y,z,w,height,shutters=False):
        block(x-w,x+w,y-.03,y+.01,z,z+height,pane,'glass')
        block(x-w-.09,x+w+.09,y-.165,y+.02,z-.065,z+.01)
        if shutters:
            for s in [-1,1]:
                a=x+s*(w+.25)
                block(a-.185,a+.185,y-.115,y+.03,z-.02,z+height+.04,pine)
        if lod:
            return
        for s in [-1,1]:
            u=x+s*(w+.036)
            block(u-.04,u+.04,y-.14,y+.055,z+.01,z+height)
        block(x-w-.08,x+w+.08,y-.135,y+.06,z+height,z+height+.08)
        for i in range(1,6):
            a=z+i*height/6
            t=.03 if i==3 else .011
            block(x-w+.012,x+w-.012,y-.083,y-.016,a-t,a+t,'#928970')
        for i in [-.5,0,.5]:
            a=x+i*w
            block(a-.011,a+.011,y-.071,y-.012,z+.02,z+height,'#8d856e')
    for x in [-7.05,-5.27,-.52,1.53]:
        light(x,-5.68,.84,.406,1.42,True)
    for x in [-5.75,.84]:
        g=Mesh()
        g.extrude([(-.74,3.39),(.74,3.39),(.74,4.96),(0,5.51),(-.74,4.96)],-5.08,-2.92,'wall_shingle',cream)
        for u in [-.92,.92]:
            plane(g,-5.33,-2.87,0,5.64,u,4.96)
        h.add(g,(x,0,0),radians(90))
        light(x,-5.08,3.63,.34,1.19)
        block(x-.82,x+.82,-5.28,-5.04,4.91,5.02)
    for x in [3.94,4.94]:
        light(x,-.79,.13,.38,1.95)
    for y in [-5.03,-4.12]:
        block(2.85,2.91,y-.32,y+.32,.82,2.21,pane,'glass')
    block(-3.29,-2.23,-5.74,-5.67,.075,2.24,pine,'wood')
    for x in [-3.35,-2.17]:
        block(x-.055,x+.055,-5.87,-5.66,.05,2.27)
    block(-3.43,-2.09,-5.9,-5.64,2.26,2.36)
    block(-3.54,-1.98,-6.68,-5.64,-.86,.064,'#897d6b','stone')
    block(-3.56,-1.96,-6.99,-6.68,-.89,-.09,'#918679','stone')
    block(-3.58,-1.94,-7.30,-6.99,-.92,-.245,'#918679','stone')
    if not lod:
        block(-3.21,-2.31,-5.77,-5.72,1.18,2.14,pane,'glass')
        for z in [.29,.87,1.11]:
            block(-3.25,-2.27,-5.83,-5.73,z,z+.062,pine)
        block(-2.79,-2.73,-5.81,-5.71,.26,1.12,pine)
        h.tube((-3.15,-5.74,1.03),(-3.15,-5.91,1.03),.038,color='#998455')
        h.tube((-3.84,-5.67,1.98),(-3.84,-5.93,1.98),.047,color=pine)
        h.lathe([(.02,1.71),(.085,1.81),(.09,2.02),(.015,2.1)],center=(-3.84,-5.93),color=pine)
        for x in [-8.1,2.8]:
            block(x-.065,x+.065,-5.78,-5.66,-.2,2.58)
    m.add(h,yaw=radians(-74.87))
