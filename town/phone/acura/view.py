"""Pictures of the Acura with Blender: ../../../_worktrees/geo/run.sh blender view.py OUTDIR name[,name..] [options as in ../highlander/view.py]. The same picture script with this car's file, white pearl instead of red flakes, and its own places to look from."""
import os
H = os.path.dirname(os.path.abspath(__file__)); f = os.path.join(H, '../highlander/view.py'); s = open(f).read()
def swap(a, b):
    global s
    assert s.count(a) == 1, a; s = s.replace(a, b)
swap("os.path.join(os.path.dirname(os.path.abspath(__file__)), 'highlander.npz')", repr(os.path.join(H, 'acura.npz')))
swap("I['Metallic'].default_value = .72; I['Roughness'].default_value = .36", "I['Metallic'].default_value = .10; I['Roughness'].default_value = .42")
swap("bpy.ops.wm.read_factory_settings(use_empty=True)", """V |= {'front': ((0, 11, 1.0), (0, 0, .66), 26), 'back': ((0, -11, 1.1), (0, 0, .68), 26), 'right': ((13, 0, .9), (0, -.09, .66), 25), 'left': ((-13, 0, .9), (0, -.09, .66), 25), 'front_right': ((3.9, 5.6, 1.25), (0, .1, .62), 42), 'rear_right': ((3.6, -5.6, 1.45), (0, -.1, .62), 42), 'rear_left': ((-3.6, -5.6, 1.45), (0, -.1, .62), 42),
 'driver': ((-.37, -.20, 1.14), (-.27, .9, .86), 82), 'mid_back': ((.03, -1.02, 1.13), (.0, .8, .90), 82), 'back_right': ((.42, -1.12, 1.12), (-.05, .7, .82), 80), 'rearward': ((0, .42, 1.13), (0, -1.0, .80), 80), 'open_front': ((-3.2, 5.0, 1.85), (0, .2, .70), 44), 'open_rear': ((2.7, -4.7, 1.9), (0, -.6, .72), 44), 'lamp': ((1.35, 3.55, .95), (.42, 2.05, .60), 36), 'tail': ((1.5, -4.0, 1.15), (.35, -2.35, .72), 40), 'wheel': ((2.4, 2.0, .60), (.80, 1.3725, .34), 32)}
bpy.ops.wm.read_factory_settings(use_empty=True)""")
swap("sc.render.filepath = os.path.abspath(", "lamp.hide_render = not inside; lamp.location = e + mathutils.Vector((0, 0, -.02)) - (t - e).normalized() * .06; sc.render.filepath = os.path.abspath(")
swap("for n in names:\n", "lamp = bpy.data.objects.new('lamp', bpy.data.lights.new('lamp', 'POINT')); lamp.data.energy = 11.; lamp.data.shadow_soft_size = .15; sc.collection.objects.link(lamp)     # a dark cabin: a soft lamp at the eye, for the picture only\nfor n in names:\n")
exec(compile(s, f, 'exec'))
