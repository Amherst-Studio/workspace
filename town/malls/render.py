"""Eye-height pictures of the malls: town/geo/run.sh blender ../malls/render.py <view name> [--size 1400x850] [--samples 40]     The work is done by town/campus/render.py."""
import os, sys; __file__ = os.path.abspath(__file__); _d = os.path.dirname(__file__)
sys.path[:0] = [_d + '/../downtown', _d + '/../campus']
exec(compile(open(_d + '/../campus/render.py').read().replace('campus.json', 'malls.json').replace("(f'{D}/out/models/{n}.npz', f'{DT}/out/models/{n}.npz')", "(f'{D}/out/models/{n}.npz', f'{DT}/out/models/{n}.npz', f'{D}/../campus/out/models/{n}.npz', f'{G}/out/kit/{n[4:]}.npz')"), __file__, 'exec'))
