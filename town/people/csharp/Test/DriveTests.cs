// The drivers on their own: how the planner does, what they stand for.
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
                int k = job & 1, seed = 5000 + job / 2; var c = new People13Core(area, habits, (uint)seed, 11.8) { focusX = X, focusY = Y }; Drivers13Core d = null; DriversToday old = null; if (k == 1) { d = new Drivers13Core(g, c.world, area, (uint)seed) { people = c, focusX = X, focusY = Y }; d.Start(); } else { old = new DriversToday(Root + "/test/scene-downtown.bin", area, seed); old.Focus(X, Y, true); }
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
        static int Drive(string[] a)
        {
            var name = a[1]; int seed = int.Parse(a[2]), ticks = int.Parse(a[3]); var area = Ready(name); var sw = System.Diagnostics.Stopwatch.StartNew(); var g = Streets(name, area); Console.WriteLine($"streets ready in {sw.ElapsedMilliseconds} ms"); var c = new People13Core(area, habits, (uint)seed, 11.8); Focus(c, seed); int fx = Array.IndexOf(a, "-at"); if (fx > 0) { c.focusX = float.Parse(a[fx + 1]); c.focusY = float.Parse(a[fx + 2]); } Console.WriteLine($"focus {c.focusX:0} {c.focusY:0}");
            var d = new Drivers13Core(g, c.world, area, (uint)seed) { people = c, focusX = c.focusX, focusY = c.focusY }; d.Start(); int n0 = d.here.Count(q => q); Console.WriteLine($"start {n0} cars, crossings {g.cross}");
            if (a.Contains("-tellall")) d.Tell = int.Parse(a[^1]); for (int t = 0; t < ticks; t++) { c.Step(); c.Plan(120); d.Step(); if (t % 300 == 0) Console.WriteLine($"{t} cars {d.here.Count(q => q)} trips {d.trips} gone {d.gone} parked {d.parked} out {d.gotOut} off {d.drivenOff} arrived {d.arrived} passed {d.passed} manoeuvres {d.Manoeuvres()} | " + string.Join(" ", Enumerable.Range(0, 64).Where(i => d.here[i] && d.still[i] > 5).GroupBy(i => d.Why[d.why[i]]).Select(q => q.Key + ":" + q.Count()))); }
            int fo = Array.IndexOf(a, "-near"); if (fo > 0) { float X = float.Parse(a[fo + 1]), Y = float.Parse(a[fo + 2]), R = float.Parse(a[fo + 3]); for (int t = 0; t < 600; t++) { c.Step(); c.Plan(120); d.Step(); if (t % 10 != 0) continue; string l = ""; for (int q = 0; q < g.lamps; q++) if (Area13.Far(g.lampX[q] - X, g.lampY[q] - Y) < R) l += $"lamp {q} phase {d.lampPhase[q]} {d.lampTime[q]:0}s "; for (int q = 0; q < g.cross; q++) if (Area13.Far(g.cax[q] - X, g.cay[q] - Y) < R) l += d.CrossInfo(q); Console.WriteLine($"-- {t / 10} s {l}"); for (int i = 0; i < 96; i++) if (c.world.now[i].here && Area13.Far(c.world.now[i].x - X, c.world.now[i].y - Y) < R && area.KindAt(c.world.now[i].x, c.world.now[i].y) == Area13.Street) Console.WriteLine($"     person {i} {c.world.now[i].x:0.0} {c.world.now[i].y:0.0} v {c.world.now[i].speed:0.0} halt {c.halt[i]} reason {c.reason[i]} round {c.round[i]:0.0} room {c.room[i]:0.0} stuck {c.stuck[i]:0} pau {c.pau[i]:0} wait {c.waits[i]} {c.world.now[i].intent} {About(c, i)}"); for (int i = 0; i < 64; i++) if (d.here[i]) { ref var m = ref c.world.now[96 + i]; if (Area13.Far(m.x - X, m.y - Y) < R) { int w = d.WayAt(i, d.at[i]); Console.WriteLine($"   {i} {g.vehicle[d.kindOf[i]].name} {m.x:0} {m.y:0} v {m.speed:0.0} on {w}{(g.kind[w] == 0 ? "" : "*")} {d.s[i]:0.0}/{g.bar[w]:0.0} claim {d.claimTo[i] - d.at[i]} {m.intent} {d.Why[d.why[i]]} {d.blame[i]} who {d.who[i]} still {d.still[i]:0} wait {d.wait[i]:0} to {d.WayAt(i, d.at[i] + 2)} {d.WayAt(i, d.at[i] + 4)}"); } } } }
            if (a.Contains("-roots"))
            {
                var tally = new Dictionary<string, int>(); for (int s2 = seed; s2 < seed + 6; s2++)
                {
                    c = new People13Core(area, habits, (uint)s2, 11.8); Focus(c, s2); d = new Drivers13Core(g, c.world, area, (uint)s2) { people = c, focusX = c.focusX, focusY = c.focusY }; d.Start();
                    for (int t = 0; t < ticks; t++)
                    {
                        c.Step(); c.Plan(120); d.Step(); for (int i = 0; i < 64; i++) { string w = d.Check(i); if (w != null && tally.TryAdd("X" + w.Split(new[] { (char)32 })[0] + s2 + "/" + i, 0)) Console.WriteLine($"X seed {s2} t {t} slot {i} {g.vehicle[d.kindOf[i]].name}: {w}"); } if (t % 10 == 0) { string w = d.Lost(); if (w != null && tally.TryAdd("L" + s2 + w.Substring(0, 12), 0)) Console.WriteLine($"L seed {s2} t {t} {w}"); } if (t % 50 != 0 || t < 600) continue;
                        for (int i = 0; i < 64; i++) if (d.here[i] && d.still[i] > 20) { int j = i, n = 0; string way = ""; while (n++ < 40 && d.here[j] && d.still[j] > 3) { int w = d.why[j]; way = d.Why[w]; if (w == 2 || w == 6 || w == 8 || w == 0) break; int b = d.blame[j]; if (b == i || b == j) { way = "ROUND " + way; break; } j = b; } if (n > 39) way = "CYCLE"; if (d.why[j] == 6 && d.still[j] > 40 && !tally.ContainsKey(s2 + "/" + j)) { tally[s2 + "/" + j] = 0; Console.WriteLine($"P seed {s2} t {t} slot {j} still {d.still[j]:0} at {c.world.now[96 + j].x:0} {c.world.now[96 + j].y:0}"); } ref var m = ref c.world.now[96 + j]; string key = $"{way} at {Math.Round(m.x / 8) * 8} {Math.Round(m.y / 8) * 8}"; tally.TryGetValue(key, out int q); tally[key] = q + 1; if (way.StartsWith("ROUND") && q == 0) Console.WriteLine($"{key}: seed {s2} t {t} slot {i}"); }
                    }
                }
                foreach (var q in tally.OrderByDescending(q => q.Value).Take(25)) Console.WriteLine($"{q.Value,6} {q.Key}");
            }
            int te = Array.IndexOf(a, "-tell"); if (te > 0) { d.Tell = int.Parse(a[te + 1]); for (int k = 0; k < 5; k++) { for (int q = 0; q < 20; q++) { d.Tell = -1; c.Step(); d.Step(); } d.Tell = int.Parse(a[te + 1]); c.Step(); d.Step(); } }
            if (a.Contains("-dump")) for (int i = 0; i < 64; i++) if (d.here[i] && d.still[i] > 8) { int t = d.WayAt(i, d.at[i]); ref var m = ref c.world.now[96 + i]; Console.WriteLine($"slot {i} id {d.id[i]} {g.vehicle[d.kindOf[i]].name} at {m.x:0.0} {m.y:0.0} still {d.still[i]:0} wait {d.wait[i]:0} why {d.Why[d.why[i]]} because of {d.blame[i]} track {t} kind {g.kind[t]} s {d.s[i]:0.0}/{g.len[t]:0.0} bar {g.bar[t]:0.0} claimTo {d.claimTo[i] - d.at[i]} rule {g.rule[g.a[g.LaneOf(t)]]} rank {g.rank[g.a[g.LaneOf(t)]]} next {string.Join(" ", Enumerable.Range(1, 4).Select(k => d.WayAt(i, d.at[i] + k)).Where(k => k >= 0).Select(k => $"{k}:{g.kind[k]}:{g.len[k]:0.0}"))}"); }
            return 0;
        }
    }
}
