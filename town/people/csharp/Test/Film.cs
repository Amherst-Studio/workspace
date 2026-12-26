// The main downtown junction from above for five minutes, today's drivers and the new ones: written for film.py.
using System;
using System.Collections.Generic;
using System.IO;

namespace Amherst
{
    internal static partial class Program
    {
        /// film <file> [seed] : per picture (0.5 s) and driver code: people (x, y), cars (x, y, heading, length, width, stands for people), lamps of the new code (x, y, 0 green 1 yellow 2 red).
        static int Film(string[] a)
        {
            const float X = -397.4f, Y = 1864.4f; int seed = a.Length > 2 ? int.Parse(a[2]) : 5000; var area = Ready("downtown"); var g = Streets("downtown", area); using var f = new BinaryWriter(File.Create(a[1]));
            for (int k = 0; k < 2; k++)
            {
                var c = new People13Core(area, habits, (uint)seed, 11.8) { focusX = X, focusY = Y }; Drivers13Core d = null; DriversToday old = null;
                if (k == 1) { d = new Drivers13Core(g, c.world, area, (uint)seed) { people = c, focusX = X, focusY = Y }; d.Start(); } else { old = new DriversToday(Root + "/test/scene-downtown.bin", area, seed); old.Focus(X, Y, true); }
                var part = new List<float>();
                for (int t = 0; t < 3600; t++)
                {
                    if (old != null) for (int i = 0; i < World13.Cars; i++) if (i < old.traffic.Count) { var o = old.traffic[i]; c.world.Car(i, o.lane.x, o.lane.y, MathF.Atan2(o.forward.y, o.forward.x), o.speed, Intent13.Go, o.uid); } else c.world.NoCar(i);
                    c.Step(); c.Plan(120); if (d != null) d.Step(); else old.Step(c.world, area, .1f); if (t < 600 || t % 5 != 0) continue;
                    part.Clear(); int n = 0; for (int i = 0; i < 96; i++) { ref var m = ref c.world.now[i]; if (!m.here || Area13.Far(m.x - X, m.y - Y) > 75) continue; part.Add(m.x); part.Add(m.y); n++; } f.Write(n); foreach (var v in part) f.Write(v);
                    part.Clear(); n = 0; for (int i = 96; i < c.world.now.Length; i++) { ref var m = ref c.world.now[i]; if (!m.here || Area13.Far(m.x - X, m.y - Y) > 80) continue; part.Add(m.x); part.Add(m.y); part.Add(m.heading); part.Add(m.length); part.Add(m.width); part.Add(m.speed < .3f ? 1 : 0); n++; } f.Write(n); foreach (var v in part) f.Write(v);
                    part.Clear(); n = 0; if (d != null) for (int e = 0; e < g.lamp.Length; e++) { if (g.lamp[e] < 0) continue; int l = g.lane0[e]; g.At(l, g.bar[l], out float x, out float y, out _, out _); if (Area13.Far(x - X, y - Y) > 70) continue; part.Add(x); part.Add(y); part.Add(d.Light(e, false)); n++; } f.Write(n); foreach (var v in part) f.Write(v);
                }
            }
            return 0;
        }
    }
}
