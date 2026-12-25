# Gable dormer for a roof falling toward -Y (designed for 40 deg; cheeks and roof run back far enough for 35-50).
# Origin: z=0, y=0 where the face wall meets the main roof. Face looks -Y. Also holds the window helpers of the other dormers.
import math
NAME='dormer_gable';SIZE=(1.5,2.07);KIND='dormer'
ROOF='#4b4a4e';GLASS='#26313a'
BACK=math.tan(math.radians(35))      # parts behind the face are cut to this pitch, so they stay buried
HW,H,S,T,OV,FY=.75,1.42,.75,.09,.12,-.16   # half width, wall height, roof slope, roof thickness, eave and rake overhang

def window(m,x,z0,w=.78,h=1.02):
    """Six over six with casing, drip cap and sloped sill; glazed opening w x h centred on x, bottom at z0."""
    a,b,c,z1=x-w/2,x+w/2,.08,z0+h
    for p,q in((a-c,a),(b,b+c)):m.box(p,q,-.045,0,z0-.02,z1,'paint','trim',skip='bdu')
    m.box(a-c-.015,b+c+.015,-.055,0,z1,z1+.11,'paint','trim',skip='b')
    m.extrude([(0,z0-.085),(-.07,z0-.085),(-.09,z0-.045),(0,z0-.015)],a-c-.03,b+c+.03,'paint','trim')
    mid=z0+h/2
    for s0,s1,y in((mid-.02,z1,-.036),(z0,mid+.02,-.014)):
        e=.042
        for p,q,r,t,k in((a,a+e,s0,s1,'bdu'),(b-e,b,s0,s1,'bdu'),(a+e,b-e,s0,s0+e*1.3,'blr'),(a+e,b-e,s1-e,s1,'blr')):m.box(p,q,y-.01,y+.008,r,t,'paint','sash',skip=k)
        m.poly([(a+e,y,s0+e),(b-e,y,s0+e),(b-e,y,s1-e),(a+e,y,s1-e)],'glass',GLASS)
        for i in(1,2):u=a+e+(w-2*e)*i/3;m.box(u-.009,u+.009,y-.009,y,s0+e,s1-e,'paint','sash',skip='bdu')
        v=(s0+s1)/2;m.box(a+e,b-e,y-.005,y,v-.009,v+.009,'paint','sash',skip='blr')

def window_far(m,x,z0,w=.78,h=1.02):
    def q(x0,x1,y,a,b,slot,col):m.poly([(x0,y,a),(x1,y,a),(x1,y,b),(x0,y,b)],slot,col)
    q(x-w/2-.08,x+w/2+.08,-.02,z0-.08,z0+h+.11,'paint','trim');q(x-w/2+.04,x+w/2-.04,-.03,z0+.04,z0+h-.04,'glass',GLASS)

def cheeks(m,hw,top,slope=0.):
    """Side walls: face at y=0, top z=top+slope*y, bottom buried under the main roof."""
    y=(top+.15)/(BACK-slope)
    for s in(-1,1):
        p=[(s*hw,0,-.15),(s*hw,y,top+slope*y),(s*hw,0,top)]
        m.poly(p if s>0 else p[::-1],'clapboard','trim')

def corners(m,hw,top):
    for s in(-1,1):
        m.box(s*(hw-.10),s*(hw+.022),-.022,0,-.15,top,'paint','trim',skip='bd')
        m.box(s*hw,s*(hw+.022),0,.10,-.15,top,'paint','trim',skip='fd'+('l' if s>0 else 'r'))

def roof(m,detail):
    zr=H+T+HW*S;xe=HW+OV;ze=zr-xe*S;yb=lambda z:z/BACK+.08
    for s in(-1,1):
        fo,fr,br,bo=(s*xe,FY,ze),(0,FY,zr),(0,yb(zr),zr),(s*xe,yb(ze),ze)
        top=[fo,fr,br,bo];m.poly(top if s<0 else top[::-1],'roof_asphalt',ROOF)
        low=[(x,y,z-T) for x,y,z in top];m.poly(low[::-1] if s<0 else low,'paint','trim')
        rake=[(s*xe,FY,ze-T),(0,FY,zr-T),fr,fo];m.poly(rake if s<0 else rake[::-1],'paint','trim')
        eave=[(s*xe,yb(ze),ze-T),(s*xe,FY,ze-T),fo,bo];m.poly(eave if s<0 else eave[::-1],'paint','trim')
        if detail:   # dark drip edge and frieze board under the rake
            q=[(s*(xe+.012),FY-.012,ze-.012*S),(0,FY-.012,zr),(0,FY-.012,zr+.022),(s*(xe+.012),FY-.012,ze+.022-.012*S)]
            m.poly(q if s<0 else q[::-1],'roof_asphalt',ROOF)
            f=[(s*HW,-.024,H-.10),(0,-.024,H+HW*S-.10),(0,-.024,H+HW*S),(s*HW,-.024,H)]
            m.poly(f if s<0 else f[::-1],'paint','trim')

def face(m):
    m.poly([(-HW,0,-.15),(HW,0,-.15),(HW,0,H),(0,0,H+HW*S),(-HW,0,H)],'clapboard','trim')

def lod0(m):
    face(m);cheeks(m,HW,H);corners(m,HW,H-.10)
    m.box(-HW-.035,HW+.035,-.04,0,H-.10,H-.005,'paint','trim',skip='b')   # eave band across the gable
    window(m,0,.17);roof(m,True)
def lod1(m):
    face(m);cheeks(m,HW,H);roof(m,False);window_far(m,0,.17)
