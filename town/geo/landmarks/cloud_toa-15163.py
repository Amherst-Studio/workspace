"""Measured long gable and porch. Amherst assessment 4850 shows brick,
pale vinyl, glazed entry leaves, post rhythm and framed signboards.
The unseen ends, service doors and utility cabinets are designed.
"""
import math
from mesh import Mesh

NAME="pomeroy_office_arcade"
IDS=["toa-15163"]


def build(b,lod,m,pieces):
    a=Mesh()
    box=a.box
    siding,trim,shingle,accent,glass=('#d6d5c9', '#e3e4de', '#817972', '#b5c5cb', '#354957')

    def wall(x,y,angle,length,height,openings,slot='clapboard',color=siding):
        """Opening stations measured from the left as viewed outside."""
        f = Mesh()
        def face(l,r,z,t,depth,material,tint):
            if r-l>.001 and t-z>.001:
                f.poly([(l,depth,z),(r,depth,z),(r,depth,t),(l,depth,t)],material,tint)
        face(0,length,-1.2,.14,0,'concrete','#938e83')
        last=0
        for u,w,z,h,kind in sorted(openings):
            l,r,t=u-w/2,u+w/2,z+h
            assert l>=last and r<=length and t<=height,(u,l,r,last,height)
            face(last,l,.14,height,0,slot,color)
            face(l,r,.14,z,0,slot,color)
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
        face(last,length,.14,height,0,slot,color)
        if not lod:
            for v in (.061,length-.061):
                f.box(v-.06,v+.06,-.044,.012,.14,height,'paint',trim)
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


    gable(-25.45,25.45,-9.35,.03,9.35,4.77,8.26,.36)
    brick='#814c3c'
    # Eight suites, each split into a display light and a narrow glazed entry.
    front=[]
    for j in range(8):
        u=3.18+j*6.36
        front.extend([(u-1.02,2.55,1.01,1.38,'fixed'),(u+1.57,1.04,.21,2.14,'door')])
    wall(25.45,7.79,180,50.9,4.61,front,'brick',brick)
    box(-25.45,25.45,7.79,9.36,-.52,.16,'concrete','#aca99f')
    box(-25.46,25.46,7.76,9.39,3.04,4.62,'clapboard',siding)
    box(-25.5,25.5,9.39,9.5,2.94,3.13,'paint',trim)
    for j in range(17):
        x=(j-8)*3.16-(.46 if j%2 else 0)
        box(x-.079,x+.079,9.04,9.21,.18,3.04,'paint','#cdd7db' if j%2 else trim)
        if not lod:
            box(x-.111,x+.111,9,9.25,.16,.37,'concrete','#96978f')
            box(x-.12,x+.12,8.99,9.26,2.82,3,'paint',trim)
            box(x-.106,x+.106,9.21,9.27,1.36,1.72,'metal_panel','#3c6381')
            box(x-.069,x+.069,9.27,9.29,1.52,1.58,"paint","#d8d9da")
    for j in range(8):
        x=22.26-j*6.36
        box(x-2.54,x+2.54,9.39,9.54,3.39,4.39,'metal_panel','#959c9c')
        tint={0:'#789480',4:'#496981',2:'#d2d9d8'}.get(j,'#d9d8cf')
        box(x-2.43,x+2.43,9.54,9.57,3.48,4.3,'paint',tint)
        if not lod:
            box(x-.26,x+.26,8.29,8.66,2.97,3.04,'lit_glass','#f6eed6')
            box(x-.08,x+.08,9.56,9.74,4.47,4.62,'metal','#595853')
            box(x-.23,x+.23,9.72,9.83,4.41,4.49,'metal','#444844')
            v=x+1.03
            box(v-1.37,v+1.37,7.79,7.96,.91,.963,'stone','#b9b4a4')
    # Lower reverse elevation facing the fenced yard.
    rear=[]
    for j in range(8):
        u=3.18+j*6.36
        rear.append((u-1.43,1.04,.26,2.11,'door'))
        rear.append((u+1.01,1.91,1.03,1.39,2))
        box(u-27.62,u-26.15,-10.19,-9.35,-.36,.21,'concrete','#aaa795')
    wall(-25.45,-9.35,0,50.9,4.61,rear)
    for s in (-1,1):
        wall(s*25.45,-9.35 if s>0 else 7.79,s*90,17.14,4.61,
             [(2.01,1.64,1,1.43,2),(5.31,1.64,1,1.43,2),(8.46,1.05,.22,2.13,'door'),
              (11.81,1.64,1,1.43,2),(15.05,1.64,1,1.43,2)])
        x=25.45*s
        box(x-s*.015,x+s*.1,-1.65,1.65,5.17,6.59,'metal','#565b56')
        if not lod:
            for k in range(10):
                z=5.22+k*.14
                box(x+s*.1,x+s*.2,-1.6,1.6,z,z+.072,'metal',trim)
            box(x,x+s*.82,-1.65,-.13,-.43,.17,'concrete','#a6a89f')
    if not lod:
        for x in (-24.99,-12.49,.04,12.54,25.01):
            box(x-.068,x+.068,-9.51,-9.35,.24,4.36,'metal',trim)
            a.tube((x,-9.43,4.23),(x,-9.7,4.52),.089,n=6,slot='metal',color=trim)
        for x in (-19.3,-6.58,6.14,18.86):
            box(x-.46,x+.46,-9.59,-9.35,.93,1.93,'metal','#808585')
            for v in (x-.23,x+.23):
                a.tube((v,-9.48,-.23),(v,-9.48,.93),.044,n=8,slot='metal',color='#696d70')
                a.tube((v,-9.59,1.57),(v,-9.71,1.57),.133,n=12,slot='glass',color='#52616a')
    m.add(a,yaw=math.radians(-20.15))
