// What must hold for the drivers in every scene, part of the plain test run.
using System;

namespace Amherst
{
    internal static partial class Program
    {
        static void Drivers(int n)
        {
            foreach (var a in Areas)
            {
                var area = Ready(a); var g = Streets(a, area); var sums = new double[2]; string broken = null; long bytes = 0;
                for (int k = 0; k < 2; k++)
                {
                    var c = new People13Core(area, habits, 77, 11.8); Focus(c, 77); var d = new Drivers13Core(g, c.world, area, 77) { people = c, focusX = c.focusX, focusY = c.focusY }; d.Start();
                    for (int t = 0; t < 6000; t++)
                    {
                        c.Step(); c.Plan(120); long b = GC.GetAllocatedBytesForCurrentThread(); d.Step(); bytes += GC.GetAllocatedBytesForCurrentThread() - b;
                        for (int i = 0; i < Drivers13Core.N; i++) if (d.here[i]) { sums[k] = sums[k] * .999 + c.world.now[96 + i].x * 3.1 + c.world.now[96 + i].y + c.world.now[96 + i].heading; if (broken == null && k == 0) { string w = d.Check(i); if (w != null) broken = $"tick {t} slot {i}: {w}"; } } if (broken == null && k == 0 && t % 10 == 0) broken = d.Lost();
                    }
                }
                Test($"{a}: the drivers do the same twice", sums[0] == sums[1], $"{sums[0]:0.000}"); Test("their claims fit their ways", broken == null, broken ?? ""); Test("no memory per step of the drivers", bytes == 0, bytes == 0 ? "" : bytes + " bytes");
                var all = new Judged(); for (int s = 0; s < n; s++) all.Add(Judge(a, 1 + s, true, 6000)); int Count(int k) { all.broken.TryGetValue(Kinds[k], out int m); return m; }
                Test("no red light, stop sign or wrong side, nobody too fast", Count(0) + Count(1) + Count(2) + Count(5) + Count(6) == 0, $"{all.hours:0} car-hours, {all.km:0} km"); Test("no ring of cars that wait for each other for 30 s", all.rings == 0, $"longest {all.ring:0} s");
            }
        }
    }
}
