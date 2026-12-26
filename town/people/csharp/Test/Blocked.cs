// Cars that never move: put into a scene, in the middle of a lane, at its line, or inside a junction. How do the drivers get past?
using System;using System.Collections.Generic;using System.Linq;
namespace Amherst
{
    internal static partial class Program
    {
        /// Puts car k of the game somewhere near the player, for good. mode 0 the middle of a lane, 1 at the line of a junction, 2 in a junction.
        static bool Stand(Drivers13Core d, Random r, int k, int mode, out int track, out float at)
        {
            var g = d.roads; track = 0; at = 0; for (int tries = 0; tries < 5000; tries++)
            {
                int t = d.SomeTrack(r.Next(1 << 20)); if (g.kind[t] != Roads13.Lane || g.service[g.a[t]] || g.len[t] < 34) continue; float s = mode == 0 ? 14 + (float)r.NextDouble() * (g.bar[t] - 30) : g.bar[t] - 3.4f; if (mode == 2) { int o = g.outFirst[t] + r.Next(g.outFirst[t + 1] - g.outFirst[t]); if (!d.Real(g.outList[o])) continue; t = g.outList[o]; s = g.len[t] / 2; }
                g.At(t, s, out float x, out float y, out float dx, out float dy); float X = x - d.focusX, Y = y - d.focusY; if (X * X + Y * Y > 120 * 120) continue; if (mode != 2) { bool on = false; for (int q = g.onFirst[t]; q < g.onFirst[t + 1]; q++) on |= Math.Abs(g.onS[q] - s) < 7; if (on) continue; }
                for (int i = 0; i < Drivers13Core.N; i++) if (d.here[i] && i != Drivers13Core.N - 1 - k) { var m = d.world.now[96 + i]; if ((m.x - x) * (m.x - x) + (m.y - y) * (m.y - y) < 100) goto next; }
                int slot = Drivers13Core.N - 1 - k; ref var o1 = ref d.world.now[96 + slot]; d.Own(slot, false); o1.length = 4.8f; o1.width = 1.9f; d.Own(slot, true); d.world.Car(slot, x, y, MathF.Atan2(dy, dx), 0, Intent13.Stop, 900000 + k); track = t; at = s; return true; next:;
            }
            return false;
        }
        static int Blocked(string[] a)
        {
            int n = a.Length > 1 ? int.Parse(a[1]) : 20, first = a.Length > 2 ? int.Parse(a[2]) : 4000; bool list = a.Contains("-list"); bool ok = true;
            foreach (var name in new[] { "downtown", "umass-core" }) foreach (int mode in new[] { 0, 1, 2 })
            {
                var area = Ready(name); var g = Streets(name, area); int round = 0, off = 0, placed = 0, behind = 0; float worst = 0; var lines = new List<string>(); var firsts = new List<float>(); long left = 0; object gate = new object();
                System.Threading.Tasks.Parallel.For(0, n, z =>
                {
                    int seed = first + z; var c = new People13Core(area, habits, (uint)seed, 11.8); Focus(c, seed); var d = new Drivers13Core(g, c.world, area, (uint)seed) { people = c, focusX = c.focusX, focusY = c.focusY }; d.Start(); var r = new Random(seed); if (!Stand(d, r, 0, mode, out int t0, out float s0)) return; var wait = new Dictionary<int, float>(); var o = d.world.now[96 + Drivers13Core.N - 1]; float w = 0; string l = ""; int past = 0;
                    for (int t = 0; t < 6000; t++)
                    {
                        c.Step(); c.Plan(120); d.Step(); for (int i = 0; i < Drivers13Core.N; i++) if (d.here[i] && !d.foreign[i] && d.blame[i] == Drivers13Core.N - 1 && d.still[i] > 1 && d.v[i] < .1f && d.why[i] != 2 && d.why[i] != 0) { wait.TryGetValue(d.id[i], out float q); wait[d.id[i]] = q + .1f; if (q > w) { w = q; l = $"{name} mode {mode} seed {seed} car {d.id[i]} slot {i} at {d.world.now[96 + i].x:0.0} {d.world.now[96 + i].y:0.0} stands {q:0} s, {Drivers13Core.Why[d.why[i]]}, side {d.side[i]:0.00} to {d.sideTo[i]:0.00}, tick {t}; the car that never moves: {o.x:0.0} {o.y:0.0} track {t0} at {s0:0}/{g.bar[t0]:0} twin {g.twin[g.a[g.LaneOf(t0)]]} lanes {g.lanes[g.a[g.LaneOf(t0)]]}"; } }
                    }
                    int still = 0; for (int i = 0; i < Drivers13Core.N; i++) if (d.here[i] && !d.foreign[i] && d.still[i] > 90) { still++; }
                    lock (gate) { placed++; round += d.wentRound; off += d.turnedOff; behind += wait.Count; worst = Math.Max(worst, w); firsts.AddRange(wait.Values); left += still; if (w > 60 || still > 0) lines.Add($"  {l}; at the end {still} stand over 90 s"); }
                });
                firsts.Sort(); Console.WriteLine($"{name}, a car that never moves {(mode == 0 ? "in the middle of a lane" : mode == 1 ? "at the line of a junction" : "in a junction")}, {placed} x 10 minutes: {behind} drivers held up by it, {round} went round it, {off} turned off; held up median {(firsts.Count > 0 ? firsts[firsts.Count / 2] : 0):0} s, 9 of 10 under {(firsts.Count > 0 ? firsts[firsts.Count * 9 / 10] : 0):0} s, longest {worst:0} s; standing over 90 s at the end {left}"); if (list) foreach (var q in lines) Console.WriteLine(q);
            }
            return ok ? 0 : 1;
        }
    }
}
