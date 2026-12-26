"""town/campus/render.py for the pictures of this folder. town/geo/run.sh blender ../streets/render.py <view>|sheet:<a,b,c> [--size 1400x850] [--samples 40] [--out file]"""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); C = D + '/../campus'; sys.path[:0] = [D, C]
s = open(C + '/render.py').read()
for a, b in (("sys.path[:0] = [G + '/lib', D]", "sys.path[:0] = [G + '/lib', D, D + '/../campus']"),
             ("def path(n): return next(p for p in (", "def path(n): return next(p for p in (f'{G}/out/{n}.npz', f'{D}/../campus/out/models/{n}.npz', "),
             ("L = load(f'{G}/out/landmarks/{f}.npz')[1]", "L = load(f'{D}/out/shells/{f}.npz' if os.path.exists(f'{D}/out/shells/{f}.npz') else f'{G}/out/landmarks/{f}.npz')[1]")):
    assert a in s, a; s = s.replace(a, b)
exec(compile(s, C + '/render.py', 'exec'), dict(__file__=D + '/render.py', __name__='__main__'))
