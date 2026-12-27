"""Main Street, narrow gable over an inset shop. North from card 5349."""
from mesh import Mesh
import numpy as np
IDS=['toa-9489']
NAME='main_gable'
def build(b,lod,m,pieces):
    a=Mesh()
    B=a.box
    t='#ede6db';w='#dad4cc';r='#833d39';d='#343339';g='#384956'
    ring=np.array(b['ring'])@np.array([[np.cos(.072),-np.sin(.072)],[np.sin(.072),np.cos(.072)]])
    def roof(p,c='#626363'):
        q=[(x,y,z-.12) for x,y,z in p]
        a.poly(p,'roof_asphalt',c)
        a.poly(q[::-1],'paint',t)
        for i in range(len(q)):
            a.poly([q[i-1],q[i],p[i],p[i-1]],'paint',t)
    def ridge(x):return 7.54-.54*abs(x-2.27)
    def shed(x):return 3.32+.153*(x+6.4)
    for i,(u,v) in enumerate(zip(ring,np.roll(ring,-1,axis=0))):
        fn=shed if i in (0,1,13,14,15,16) else ridge
        parts=[u,v]
        if i==2: parts.insert(1,np.array([-1.255,-8.5]))
        if fn==ridge and (u[0]-2.27)*(v[0]-2.27)<0:
            parts.insert(1,u+(v-u)*(2.27-u[0])/(v[0]-u[0]))
        for l,h in zip(parts,parts[1:]):
            top=lambda q: 5.65+.207*(q[1]+10.89) if i in (2,3,4) and (i!=2 or l[1]<=-8.5) else fn(q[0])
            a.poly([(*l,-1.77),(*h,-1.77),(*h,-.56),(*l,-.56)],'brick','#815849')
            a.poly([(*l,-.56),(*h,-.56),(*h,top(h)-.07),(*l,top(l)-.07)],'block' if fn==shed else 'clapboard','#836556' if fn==shed else w)
    for x in [-1.42,5.96]:
        p=[(x,-8.68,ridge(x)),(2.27,-8.68,7.54),(2.27,8.8,7.54),(x,8.8,ridge(x))]
        roof(p if x<0 else p[::-1])
    roof([(x,y,shed(x)) for x,y in [(-6.46,-6.23),(-1.36,-6.23),(-1.36,8.76),(-6.46,8.76)]],'#b1ada1')
    roof([(-1.32,-11,5.69),(2.92,-11,5.69),(2.92,-8.49,6.21),(-1.32,-8.49,6.21)])
    # Exposed clerestory wall above the western lean-to.
    a.poly([(-1.265,-1.82,3.96),(-1.265,-4.9,3.96),(-1.265,-4.9,5.55),(-1.265,-1.82,5.55)],"clapboard",w)
    for x in [-1.27,5.8]:
        B(x-.055,x+.055,-8.54,7.55,5.39,5.54,"paint",t)
    for x in [-.65,5.3]:
        B(x-.071,x+.071,8.57,8.74,-1.4,5.68,"wood",t)
    # South cheek above rear lean-to
    a.poly([(-1.26,-8.5,5.5),(2.85,-8.5,5.5),(2.85,-8.5,6.1),(-1.26,-8.5,6.1)],"clapboard",w)
    a.poly([(0,-8.5,6.1),(2.85,-8.5,6.1),(2.85,-8.5,ridge(2.85)-.08),(2.27,-8.5,7.46),(-.23,-8.5,6.1)],'clapboard',w)
    def sash(x,y,z,sign=1):
        def box(l,h,f,k,z0,z1,s,c):
            B(x+l,x+h,y+sign*f,y+sign*k,z+z0,z+z1,s,c)
        box(-.49,.49,.018,.06,0,1.44,'glass',g)
        for j in [-.53,.53]:
            box(j-.05,j+.05,-.02,.14,-.04,1.53,'paint',t)
        box(-.62,.62,0,.19,-.1,.01,'wood',t)
        box(-.61,.61,0,.15,1.44,1.56,'paint',t)
        if not lod:
            box(-.48,.48,.06,.095,.7,.76,'wood',t)
            box(-.025,.025,.06,.08,0,1.44,'wood',t)
    for x in [2.13,4.18]:
        sash(x,8.63,3.78)
        for j in [-.77,.77]:
            u=x+j
            B(u-.164,u+.164,8.59,8.72,3.73,5.27,'wood',r)
            if not lod:
                for h in range(12):
                    B(u-.14,u+.14,8.717,8.745,3.79+.12*h,3.825+.12*h,'paint','#984945')
    B(1.94,2.6,8.6,8.72,6.44,6.93,'metal',d)
    for j in range(5):
        B(1.93,2.61,8.72,8.79,6.44+j*.101,6.48+j*.101,'wood',t)
    # Bay at left, hood and red valance
    B(1.32,5.18,8.59,9.04,-1.48,2.48,'clapboard',w)
    for left in [1.73,3.69]:
        B(left,left+1.06,9.04,9.08,1.44,2.27,'glass',g)
    for x in [1.7,2.25,2.8,3.68,4.22,4.78]:
        B(x-.053,x+.053,9.015,9.18,1.4,2.37,'paint',t)
    B(1.37,5.1,9.01,9.23,1.35,1.45,'wood',t)
    roof([(1.18,8.58,2.98),(5.32,8.58,2.98),(5.32,9.38,2.56),(1.18,9.38,2.56)],'#695950')
    B(1.23,5.28,9.33,9.41,2.03,2.54,'paint','#ba5069')
    B(-.46,.79,8.58,8.68,-1.008,1.31,'wood',d)
    B(-.35,.68,8.68,8.71,-.34,1.18,'glass','#26343a')
    for x in [-.54,.87]:
        B(x-.08,x+.08,8.58,8.89,-1.008,1.43,'wood',t)
    B(-.63,.96,8.56,8.95,1.3,1.63,'paint',t)
    # Level bearing below both jambs, then a short splayed apron.
    B(-.64,.97,8.6,8.90,-1.46,-1.008,'stone','#928577','b')
    lip=[(-.64,8.90,-1.008),(.97,8.90,-1.008),(.91,9.32,-1.141),(-.56,9.32,-1.059)]
    for i in (1,2):
        a.poly([lip[0],lip[i],lip[i+1]],'stone','#928577')
    for u,v in zip(lip[1:],lip[2:]+lip[:1]):
        a.poly([(*u[:2],-1.46),(*v[:2],-1.46),v,u],'stone','#928577')
    B(.54,.59,8.69,8.81,-.25,.17,'metal','#afa281')
    # Western shopfront terminates at party line
    B(-6.32,-1.47,8.57,8.76,-1.22,3.17,'metal','#494340')
    B(-6.29,-1.49,8.75,8.89,2.09,3.1,'paint','#ccc4ad')
    for l,h in [(-6.16,-4.68),(-4.59,-3.07),(-2.94,-1.66)]:
        B(l,h,8.76,8.8,-.46,1.98,'glass','#29353b')
        B(l,h,8.8,8.9,1.4,1.48,'metal',d)
    B(-2.94,-1.66,8.78,8.83,-.91,-.45,'metal',d)
    B(-2.82,-2.77,8.81,8.92,-.12,.37,'metal',t)
    for x in [-.4,1.74]:
        sash(x,-10.89,3.17,-1)
    sash(4.37,-8.51,.71,-1)
    B(.38,1.48,-10.99,-10.86,.41,2.57,'metal','#525952')
    B(.5,1.35,-11.02,-10.99,1.62,2.39,'glass',g)
    B(.25,1.59,-11.19,-10.87,-.08,.43,'stone','#847e78')
    if not lod:
        for x in [-.39,1.62]:
            B(x-.11,x+.11,-11.12,-10.87,2.04,2.32,'metal',d)
        for x in [-5.4,-4.51,-3.62]:
            B(x-.22,x+.22,-6.37,-6.09,1.23,1.9,'metal','#77736a')
            a.tube((x,-6.24,-.67),(x,-6.24,1.26),.04,n=6,slot='metal',color=d)
        for x in [-.44,.77]:
            s=1 if x<0 else -1
            a.poly([(x,8.91,1.32),(x+s*.28,8.91,1.32),(x,8.91,.97)][::s],"wood",t)
        for x in [1.54,2.72,3.83,4.96]:
            B(x-.08,x+.08,9.01,9.21,2.03,2.16,"wood",t)
        for x in [-4.61,-3.01,-1.62]:
            B(x-.035,x+.035,8.79,8.94,-.8,2.12,"metal",d)
        for j in range(6):
            B(-6.43,-6.36,-3.2,-2.18,1.8+j*.09,1.85+j*.09,"metal",d)
        B(5.78,5.88,-7.41,-6.54,3.12,3.51,"metal","#625e56")
        for j in range(4):
            B(5.86,5.91,-7.38,-6.57,3.16+j*.09,3.2+j*.09,"metal",d)
        a.tube((5.66,-8.56,-.44),(5.66,-8.56,5.49),.047,n=7,slot="metal",color="#827970")
    m.add(a,yaw=.072)
