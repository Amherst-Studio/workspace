"""Cape matched by the garage, jog and raised doors on Amherst card 6926.
3DEP fixes the long rear shed and north cross gable. Rear dormer lights,
utility door, end windows and porch joinery are individually inferred.
"""
import math
from mesh import Mesh

NAME="pomeroy_double_entry"
IDS=["toa-15168"]


def build(b,lod,m,pieces):
    a=Mesh()
    box=a.box
    siding,trim,shingle,accent,glass=('#a69e90', '#e9e7dd', '#807b76', '#e4e3d9', '#35444b')

    def wall(x,y,angle,length,height,openings,slot='clapboard',color=siding,base=.14):
        """Opening stations measured from the left as viewed outside."""
        f = Mesh()
        def face(l,r,z,t,depth,material,tint):
            if r-l>.001 and t-z>.001:
                f.poly([(l,depth,z),(r,depth,z),(r,depth,t),(l,depth,t)],material,tint)
        if base<1: face(0,length,-1.2,.14,0,'concrete','#938e83')
        last=0
        for u,w,z,h,kind in sorted(openings):
            l,r,t=u-w/2,u+w/2,z+h
            assert l>=last and r<=length and t<=height,(u,l,r,last,height)
            face(last,l,base,height,0,slot,color)
            face(l,r,base,z,0,slot,color)
            face(l,r,t,height,0,slot,color)
            last=r
            door=kind=='door'
            face(l,r,z,t,.105,'wood' if door else 'glass',accent if door else glass)
            if lod:
                face(l-.06,l,z,t,-.02,'paint',trim)
                face(r,r+.06,z,t,-.02,'paint',trim)
                continue
            for j in (l,r):
                f.box(j-.048,j+.048,-.055,.115,z,t,'paint',trim)
            f.box(l-.069,r+.069,-.075,.12,t,t+.091,'paint',trim)
            f.box(l-.074,r+.074,-.12,.12,z-.067,z,'paint',trim)
            if door:
                face(l+.14,r-.14,z+.94,t-.16,.085,'glass',glass)
                for j in (l+.26,r-.26):
                    f.box(j-.137,j+.137,.067,.102,z+.16,z+.78,'wood',accent)
                f.box(r-.19,r-.105,-.02,.102,z+.89,z+1.13,'metal','#b29765')
                f.box(r-.32,r-.117,-.07,-.02,z+.98,z+1.02,'metal','#dec48f')
                f.box(r+.13,r+.31,-.12,0,z+1.51,z+1.85,'metal','#454640')
                f.box(r+.16,r+.28,-.17,-.12,z+1.56,z+1.78,'lit_glass','#f6dea3')
            else:
                if kind!='fixed':
                    f.box(l+.04,r-.04,.008,.101,z+h*.5-.028,z+h*.5+.028,'wood',trim)
                for j in range(1,int(kind) if kind!='fixed' else 1):
                    v=l+j*w/int(kind)
                    f.box(v-.018,v+.018,.042,.097,z+.01,t-.01,'paint',trim)
        face(last,length,base,height,0,slot,color)
        if not lod:
            for v in (.061,length-.061):
                f.box(v-.06,v+.06,-.044,.012,base,height,'paint',trim,skip="du")
        a.add(f,(x,y,0),math.radians(angle))

    def gable(lo,hi,left,peak,right,eave,ridge,over=.24,turn=0):
        """Ridge along local X, including closed soffits and end returns."""
        q=Mesh()
        slope=(ridge-eave)/(peak-left)
        fall=(ridge-eave)/(right-peak)
        profile=[(left-over,eave-over*slope),(peak,ridge),(right+over,eave-over*fall)]
        q.extrude(profile+[(y,z-.135) for y,z in profile[::-1]],lo-over,hi+over,
                  'roof_asphalt',shingle)
        for y,z in profile[::2]:
            q.box(lo-over+.009,hi+over-.009,y-.053,y+.053,z-.18,z+.012,'paint',trim)
        for end,s in ((lo,-1),(hi,1)):
            q.extrude([(left,eave-.17),(peak,ridge-.13),(right,eave-.17)],
                      end,end-s*.09,'clapboard',siding)
            if not lod:
                profile=[(left-over-.022,eave-over*slope),(peak,ridge),(right+over+.022,eave-over*fall)]
                q.extrude([(y,z+.009) for y,z in profile]+[(y,z-.19) for y,z in profile[::-1]],
                          end+s*(over-.024),end+s*(over+.045),'paint',trim)
        a.add(q,yaw=math.radians(turn))


    # Continuous ridge, steep garage pitch, shallow rear shed for the half floor.
    gable(-9.49,8.78,-4.57,-.36,3.93,3.29,6.02,.26)
    a.extrude([(-4.84,5.62),(-.41,6.01),(-.41,5.88),(-4.84,5.49)],
              -3.67,8.52,'roof_asphalt',shingle)
    for x in (-3.49,8.37):
        a.extrude([(-4.55,3.14),(-.56,5.85),(-4.55,5.53)],x,x+.083,'clapboard',siding)
    wall(-9.49,-4.57,0,18.27,3.15,[(2.25,1,.97,1.31,2),(5.14,1.03,.4,2.1,'door'),
         (7.66,1.05,1,1.36,2),(11.46,1.43,1,1.38,2),(15.19,1.15,.92,1.43,2)])
    wall(-3.49,-4.57,0,11.94,5.52,[(1.42,1,3.75,1.23,2),(4.32,1,3.75,1.23,2),
         (7.52,1,3.75,1.23,2),(10.41,1,3.75,1.23,2)],base=3.15)
    box(-3.7,8.55,-4.88,-4.8,5.44,5.65,'paint',trim)
    box(-5.1,-3.58,-5.58,-4.57,-.51,.34,'concrete','#9e9b8d')
    box(-5.11,-3.57,-5.93,-5.58,-.51,.16,'concrete','#959285')
    wall(-9.49,3.93,-90,8.5,3.15,[(2.68,1.39,1.29,.82,2),(6.64,1.16,1.34,.81,2)])
    wall(8.78,-4.57,90,10.18,3.15,[(2.49,.95,1,1.38,2),(5.04,.95,1,1.38,2),(8.72,1,1,1.38,2)])
    wall(2.09,5.61,-90,1.68,3.15,[(.83,.81,1.1,1.26,2)])
    gable(-5.61,-.52,2.09,5.47,8.78,3.29,5.51,.24,-90)
    wall(8.78,5.61,180,6.69,3.15,[(1.47,1.05,1.09,1.39,2),(3.02,1.05,1.09,1.39,2),(5.37,1.03,.78,2.1,'door')])
    wall(2.09,3.93,180,11.58,3.15,[(1.22,1.03,1.03,1.42,2),(3.7,.94,1.17,1.31,2),(5.51,1,.91,2.08,'door')])
    # White sectional garage door with a narrow black hood.
    box(-8.46,-5.31,3.93,4.035,-.29,2.25,'paint','#c8c9c4')
    box(-8.36,-5.41,4.035,4.07,-.26,2.14,'metal_panel','#d6d7d0')
    a.extrude([(3.92,2.61),(4.4,2.39),(4.4,2.28),(3.92,2.5)],-8.61,-5.16,'roof_asphalt','#383736')
    box(-8.63,-5.14,4.38,4.44,2.23,2.4,'paint',trim)
    if not lod:
        for j in range(4):
            z=.01+j*.54
            for x in (-7.58,-6.19):
                box(x-.64,x+.64,4.07,4.098,z,z+.43,'paint','#eeede7')
    for x,y,h,n in [(-3.42,3.93,.86,4),(3.41,5.61,.73,3)]:
        box(x-.94,x+.94,y,y+1.14,-.51,h,'concrete','#a49e91')
        gable(-y-1.38,-y+.46,x-1,x,x+1,3.29,3.89,.12,-90)
        box(x-1.03,x+1.03,y-.03,y+1.39,3.04,3.17,"paint",trim)
        if not lod:
            for u in (x-.15,x+.15):
                box(u-.018,u+.018,y-.084,y-.056,h+1.01,h+2,"paint",trim)
            box(x-.39,x+.39,y-.083,y-.051,h+1.53,h+1.57,"paint",trim)
        for j in range(n):
            box(x-.77,x+.77,y+1.14+j*.31,y+1.45+j*.31,-.5,h-(j+1)*.172,'concrete','#bbb8aa')
        for s in (-1,1):
            u=x+.78*s
            box(u-.06,u+.06,y+1,y+1.12,h,3.15,'wood',trim)
            end=y+1.19+n*.31
            box(u-.055,u+.055,end-.055,end+.055,h-n*.172,h+.95-n*.172,'wood',trim)
            if not lod:
                box(u-.052,u+.052,y,y+1,h+.86,h+.946,'wood',trim)
                a.tube((u,y+1.08,h+.92),(u,end,h+.91-n*.172),.065,n=4,slot='wood',color=trim)
                for j in range(n*2):
                    v=y+1.24+j*.155
                    z=h-(1+j//2)*.172
                    box(u-.022,u+.022,v,v+.038,z,z+.98,'wood',trim)
                for j in range(6):
                    v=y+.12+j*.15
                    box(u-.022,u+.022,v,v+.036,h,h+.86,'wood',trim)
    for x,s in ((-9.49,-1),(8.78,1)):
        box(x-s*.012,x+s*.08,-.94,.32,3.52,4.85,'paint',trim)
        box(x+s*.08,x+s*.105,-.86,.24,3.6,4.77,'glass',glass)
        box(x+s*.105,x+s*.14,-.86,.24,4.14,4.2,'wood',trim)
    m.add(a,yaw=math.radians(2.5))
