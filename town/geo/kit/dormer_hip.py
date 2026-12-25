# Hip-roofed dormer with a boxed eave and one six-over-six sash. Origin as dormer_gable.
import os,importlib.util
_s=importlib.util.spec_from_file_location('dormer_gable',os.path.join(os.path.dirname(os.path.abspath(__file__)),'dormer_gable.py'));g=importlib.util.module_from_spec(_s);_s.loader.exec_module(g)
NAME='dormer_hip';SIZE=(1.5,2.13);KIND='dormer'
HW,H,S,OV=.75,1.42,.66,.16
def roof(m):
    xe,fy=HW+OV,-OV;ze=H+.11;zr=ze+xe*S;yf=fy+xe;yb=lambda z:z/g.BACK+.08
    A,B=(-xe,fy,ze),(xe,fy,ze);P,Q=(0,yf,zr),(0,yb(zr),zr);L,R=(-xe,yb(ze),ze),(xe,yb(ze),ze)
    for p in([A,B,P],[L,A,P,Q],[B,R,Q,P]):m.poly(p,'roof_asphalt',g.ROOF)
    d=lambda p:(p[0],p[1],H)
    for a,b in((A,B),(B,R),(L,A)):m.poly([d(a),d(b),b,a],'paint','trim')
    m.poly([d(A),d(L),d(R),d(B)],'paint','trim')
def face(m):m.poly([(-HW,0,-.15),(HW,0,-.15),(HW,0,H),(-HW,0,H)],'clapboard','trim')
def lod0(m):
    face(m);g.cheeks(m,HW,H);g.corners(m,HW,H-.10)
    m.box(-HW-.035,HW+.035,-.04,0,H-.10,H,'paint','trim',skip='bu')
    g.window(m,0,.17);roof(m)
    for s in(-1,1):m.tube((s*(HW+OV),-OV,H+.11),(0,-OV+HW+OV,H+.11+(HW+OV)*S),.022,n=4,slot='roof_asphalt',color='#3c3b3f',caps=False)   # hip caps
def lod1(m):
    face(m);g.cheeks(m,HW,H);roof(m);g.window_far(m,0,.17)
