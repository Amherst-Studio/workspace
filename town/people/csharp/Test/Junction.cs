// How many cars pass the main downtown junction.
using System;
using System.Collections.Generic;
using System.Linq;

namespace Amherst
{
    internal static partial class Program
    {
        /// The main downtown junction: cars that pass it in an hour, with today's drivers and the new ones; the player stands there.
        static int Junction(string[] a)
        {
            const float X = -397.4f, Y = 1864.4f; int seeds = int.Parse(a[1]); var area = Ready("downtown"); var g = Streets("downtown", area); double[] pass = new double[2], trips = new double[2], speed = new double[2], n = new double[2];
            System.Threading.Tasks.Parallel.For(0, seeds * 2, job =>
            {
                int k = job & 1, seed = 5000 + job / 2; var c = new People13Core(area, habits, (uint)seed, 11.8) { focusX = X, focusY = Y }; Drivers13Core d = null; DriversToday old = null; if (k == 1) { d = new Drivers13Core(g, c.world, area, (uint)seed) { people = c, focusX = X, focusY = Y, soft = c.soft = Own() }; d.Start(); } else { old = new DriversToday(Root + "/test/scene-downtown.bin", area, seed); old.Focus(X, Y, true); }
                var near = new HashSet<int>(); var seen = new List<Seen>(); double count = 0, v = 0, m = 0;
                for (int t = 0; t < 6600; t++)
                {
                    if (old != null) for (int i = 0; i < World13.Cars; i++) if (i < old.traffic.Count) { var o = old.traffic[i]; c.world.Car(i, o.lane.x, o.lane.y, MathF.Atan2(o.forward.y, o.forward.x), o.speed, Intent13.Go, o.uid); } else c.world.NoCar(i);
                    c.Step(); c.Plan(120); if (d != null) d.Step(); else old.Step(c.world, area, .1f); if (t < 600) continue; Look(old, d, seen); foreach (var o in seen) { bool on = Area13.Far(o.x - X, o.y - Y) < 9; if (on && near.Add(o.uid)) count++; v += o.speed; m++; }
                }
                lock (pass) { pass[k] += count; speed[k] += v; n[k] += m; }
            });
            for (int k = 0; k < 2; k++) Console.WriteLine($"main junction, {(k == 0 ? "today's drivers" : "new drivers")}: {pass[k] / seeds * 6:0} cars an hour, {3.6 * speed[k] / n[k]:0.0} km/h around it, {n[k] / seeds / 6000:0} cars"); return 0;
        }
    }
}
