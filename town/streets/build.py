"""town/campus/build.py for the makers in this folder -> out/models.   town/geo/run.sh py ../streets/build.py [name ...]"""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); src = open(D + '/../campus/build.py').read()
exec(compile(src, D + '/build.py', 'exec'))
