# Wide shed dormer with three six-over-six sashes, for a roof falling toward -Y. Origin as dormer_gable.
import os,importlib.util
_s=importlib.util.spec_from_file_location('dormer_gable',os.path.join(os.path.dirname(os.path.abspath(__file__)),'dormer_gable.py'));g=importlib.util.module_from_spec(_s);_s.loader.exec_module(g)
NAME='dormer_shed';SIZE=(3.6,1.95);KIND='dormer'
HW,H,S,T,OV,FY=1.8,1.42,.22,.10,.13,-.22
XS=(-1.12,0,1.12)
def roof(m,detail):
    xe=HW+OV;z=lambda y:H+T+S*y;yb=(H+T)/(g.BACK-S)+.10
    top=[(-xe,FY,z(FY)),(xe,FY,z(FY)),(xe,yb,z(yb)),(-xe,yb,z(yb))]
    m.poly(top,'roof_asphalt',g.ROOF);low=[(a,b,c-T) for a,b,c in top];m.poly(low[::-1],'paint','trim')
    m.poly([low[0],low[1],top[1],top[0]],'paint','trim')                    # front fascia
    m.poly([low[1],low[2],top[2],top[1]],'paint','trim');m.poly([low[3],low[0],top[0],top[3]],'paint','trim')
    if detail:m.box(-xe-.012,xe+.012,FY-.018,FY,z(FY)-.012,z(FY)+.022,'roof_asphalt',g.ROOF,skip='b')
def face(m):m.poly([(-HW,0,-.15),(HW,0,-.15),(HW,0,H),(-HW,0,H)],'clapboard','trim')
def lod0(m):
    face(m);g.cheeks(m,HW,H,S);g.corners(m,HW,H-.10)
    m.box(-HW-.035,HW+.035,-.04,0,H-.10,H-.008,'paint','trim',skip='b')
    for x in XS:g.window(m,x,.17)
    for s in(-1,1):m.box(s*.56-.05,s*.56+.05,-.022,0,.0,H-.10,'paint','trim',skip='bdu')   # boards between sashes
    roof(m,True)
def lod1(m):
    face(m);g.cheeks(m,HW,H,S);roof(m,False)
    for x in XS:g.window_far(m,x,.17)
