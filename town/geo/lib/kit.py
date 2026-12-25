"""A kit piece file is kit/<name>.py with: NAME, SIZE=(w,h), KIND, def lod0(m), def lod1(m). Run: ./run.sh py lib/kit.py kit/<name>.py"""
import sys,os,importlib.util,json;from mesh import Mesh,save
G=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def module(p):
    s=importlib.util.spec_from_file_location(os.path.basename(p)[:-3],p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def build(p):
    k=module(p);L=[]
    for f in('lod0','lod1'):m=Mesh(k.NAME);getattr(k,f)(m);L.append(m)
    out=f'{G}/out/kit/{k.NAME}.npz';save(out,L,dict(name=k.NAME,kind=k.KIND,size=list(k.SIZE)));return out,[m.tris for m in L]
if __name__=='__main__':
    for p in sys.argv[1:]:print(*build(p))
