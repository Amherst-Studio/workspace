"""Echo Village Apartments.
MEASURED municipal ring and 2015 USGS lidar in metres relative to local median ground.
FOUND Apartments.com listing and https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer
INFERRED mixed shingle slopes, white gables and parking-side approach.
MADE UP siding, windows, entry placement and hardware.
"""
import math
from mesh import Mesh

NAME = 'codex_echo'
IDS = ['toa-16573']
ANGLE = math.atan2(5,12)
ROOF = '#7e865a'
TRIM = '#e2e1d6'


def build(b,lod,m,pieces):
    roof = Mesh()
    # Interlocking long ridges. The middle south pitch breaks twice.
    def ridge(start,end,profile,turn=False,hip=0):
        def pt(x,y,z):
            return (-y,x,z) if turn else (x,y,z)
        for (y,z),(v,t) in zip(profile,profile[1:]):
            h,k = min(hip,(z-profile[0][1])*2),min(hip,(t-profile[0][1])*2)
            roof.poly([pt(start+h,y,z),pt(end-h,y,z),pt(end-k,v,t),pt(start+k,v,t)],'roof_asphalt',ROOF)
        for x,s in [(start,1),(end,-1)]:
            cap = [pt(x+s*min(hip,(z-profile[0][1])*2),y,z) for y,z in profile]
            if s<0:
                cap.reverse()
            if hip: roof.poly(cap,'roof_asphalt' if hip else 'clapboard',ROOF if hip else TRIM)
            if not hip:
                for a,c in zip(cap,cap[1:]):
                    roof.poly([a,c,(c[0],c[1],3.48),(a[0],a[1],3.48)],"clapboard",TRIM)
                for a,c in zip(cap,cap[1:]):
                    roof.tube(a,c,.095,n=6,slot="wood",color=TRIM)
    ridge(2.65,33,[(9.8,6.12),(16.2,9.83),(22.55,6.12)])
    ridge(-15.93,16.2,[(-29,6.04),(-21.7,10.24),(-14.46,6.04)],True)
    ridge(-9.76,21.8,[(-13.02,3.7),(-11.18,6.5),(-3.4,9.04),(-.2,11.16),(8.24,6.06)])
    ridge(-19.6,.02,[(26.48,6.24),(33,9.5),(39.52,6.24)],True,6.52)
    ridge(-33,-8.78,[(-15.4,3.8),(-13,6.1),(-11.6,6.15),(-5.2,9.76),(1.37,6.01)])
    ridge(.7,9.64,[ (11.1,3.91),(15.2,4.54),(18.8,6.75),(22.3,4.14),(27.6,3.92)],True)
    roof.box(-29,-26.6,-21,-19.28,3.25,3.48,'roof_membrane',ROOF)
    m.add(roof,yaw=ANGLE)

    ring=b['ring']
    for i,(a,c) in enumerate(zip(ring,ring[1:]+ring[:1])):
        f=Mesh()
        L=math.dist(a,c)
        angle=math.atan2(c[1]-a[1],c[0]-a[0])
        low=i in (0,1,2,3,4,5,6,7,9,10,11,25,26,27,28,29,30)
        h=3.77 if low else 6.24
        if i in (0,1): h=3.27
        n=max(1,round(L/3.25))
        ground=.93 if i in (3,5,7,9) else -.52 if i in (13,14,31,32,33) else 0
        def panel(l,r,z,t,slot,col,d=0):
            f.poly([(l,d,z),(r,d,z),(r,d,t),(l,d,t)],slot,col)
        panel(0,L,-1.35,ground,'concrete','#88847b')
        for j in range(n):
            x=(j+.5)*L/n
            left,right=j*L/n,(j+1)*L/n
            door=(i,j) in [(5,0),(9,3),(14,2),(17,4),(32,2),(25,1)]
            col=('#cfc9ba','#ccc7ba','#c7c2b6')[(j+i)%3]
            floors=1 if low else 2
            for k in range(floors):
                base=3.12 if k else ground
                top=h if k==floors-1 else 3.12
                entry=door and not k
                if L<2.5 or i in (4,6,10,11,12,19,20,22,23,24,28,29):
                    panel(left,right,base,top,'clapboard',col)
                    continue
                w=.55 if entry else (.76 if i%3 else .59)
                l,r=x-w,x+w
                z=base+(.08 if entry else .78)
                t=base+(2.18 if entry else 2.05)
                panel(left,l,base,top,'clapboard',col)
                panel(r,right,base,top,'clapboard',col)
                panel(l,r,base,z,'clapboard',col)
                panel(l,r,t,top,'clapboard',col)
                panel(l,r,z,t,'wood' if entry else 'glass','#414f4b' if entry else '#425666',0 if lod else .16)
                if lod: continue
                for u in (l,r-.08):
                    f.box(u,u+.08,-.04,.17,z,t,'wood',TRIM,skip='bud')
                for v in (z,t-.08):
                    f.box(l,r,-.045,.17,v,v+.08,'wood',TRIM,skip='blr')
                if not entry:
                    f.box(x-.027,x+.027,.06,.16,z+.08,t-.08,'wood',TRIM)
                # DETAIL
                if k:
                    continue
                if entry:
                    metal='#424945'
                    f.box(l+.14,r-.14,.09,.15,z+1,z+1.89,'glass','#3b5059')
                    for u in (l+.115,r-.165):
                        f.box(u,u+.05,.055,.145,z+1.01,z+1.86,'wood',TRIM)
                    for v in (.94,1.87):
                        f.box(l+.12,r-.12,.048,.136,z+v,z+v+.06,'wood',TRIM)
                    f.box(l+.12,r-.12,.08,.14,z+.18,z+.79,'wood','#526358')
                    f.box(r-.21,r-.13,.01,.15,z+.79,z+.92,'metal','#aa976f')
                    f.box(l+.17,l+.48,.035,.155,t-.17,t-.09,'metal',metal)
                    f.box(l-.035,r+.035,-.125,.135,z-.04,z+.06,'metal','#a9a595')
                    f.box(x-.92,x+.92,-1.38,0,-1.25,z-.045,'concrete','#a29c90')
                    f.box(x-1,x+1,-1.5,0,t+.21,t+.35,'wood',TRIM)
                    f.box(x-1.04,x+1.04,-1.55,0,t+.35,t+.46,'roof_asphalt',ROOF)
                    f.box(l-.34,l-.17,-.17,0,z+1.59,z+1.91,'metal',metal)
                    f.box(l-.32,l-.19,-.19,-.17,z+1.63,z+1.86,'lit_glass','#f6dfac')
                    if ground>0:
                        for step in range(5):
                            d=1.38+step*.31
                            f.box(x-.9,x+.9,-d-.31,-d,-.45,z-.21-step*.17,'concrete','#a39a8e')
                        for u in (x-.84,x+.84):
                            for d,v in ((.18,z),(1.32,z),(2.86,z-.85)):
                                f.tube((u,-d,v-.24),(u,-d,v+.91),.035,slot='metal',color=metal)
                            for hrail in (.47,.91):
                                f.tube((u,-.18,z+hrail),(u,-1.32,z+hrail),.032,slot='metal',color=metal)
                                f.tube((u,-1.32,z+hrail),(u,-2.91,z+hrail-.85),.032,slot='metal',color=metal)
                else:
                    f.box(l-.07,r+.07,-.12,.01,z-.08,z,'wood',TRIM)
                    f.box(l+.08,r-.08,.03,.145,z+.61,z+.657,'wood',TRIM)
                    if not j:
                        f.box(.1,.19,-.13,0,ground+.12,h-.16,'metal',TRIM)
                        for v in (.5,2.3):
                            f.box(.09,.2,-.15,-.13,ground+v,ground+v+.04,'metal','#686869')
        f.box(0,L,-.17,.01,h-.16,h,'wood',TRIM,skip='blr')
        m.add(f,(*a,0),angle)
