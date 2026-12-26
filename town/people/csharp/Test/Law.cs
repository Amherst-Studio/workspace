// Who breaks the law, and how often: a judge of its own. It sees only where cars and people are and what the lamps show, never what a driver thinks,
// and judges today's drivers and the new ones alike. Sections: Massachusetts General Laws, table in ../DRIVERS.md.
using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading.Tasks;

namespace Amherst
{
    internal static partial class Program
    {
        /// Every lane of an area, to be found by place and heading.
        sealed class LaneFinder
        {
            readonly Dictionary<long, List<(int t, float s)>> cells = new Dictionary<long, List<(int, float)>>(); readonly Roads13 g; const float C = 8;
            static long Key(float x, float y) => ((long)Math.Floor(x / C) << 32) ^ (uint)(int)Math.Floor(y / C);
            public LaneFinder(Roads13 g, Area13 a)
            {
                this.g = g; float x1 = a.x0 + a.w * .5f, y1 = a.y0 + a.h * .5f;
                for (int t = 0; t < g.tracks; t++) if (g.kind[t] == Roads13.Lane) for (float s = 0; s <= g.len[t]; s += 1.5f) { g.At(t, s, out float x, out float y, out _, out _); if (x < a.x0 || y < a.y0 || x > x1 || y > y1) continue; long k = Key(x, y); if (!cells.TryGetValue(k, out var l)) cells[k] = l = new List<(int, float)>(); l.Add((t, s)); }
            }
            /// The lane nearest to a car; with = 1: of those that go its way, -1: of those that come towards it. off: metres to the right of the lane's middle.
            public int Find(in Seen o, int with, out float s, out float off)
            {
                int best = -1; float least = 1e9f; s = off = 0; for (int i = -1; i < 2; i++) for (int j = -1; j < 2; j++) if (cells.TryGetValue(Key(o.x + i * C, o.y + j * C), out var l)) foreach (var (t, u) in l)
                        {
                            g.At(t, u, out float x, out float y, out float dx, out float dy); if ((dx * o.fx + dy * o.fy) * with < .8f) continue; float px = o.x - x, py = o.y - y, along = px * dx + py * dy, right = -px * dy + py * dx; if (Math.Abs(along) > 1.6f || Math.Abs(right) + Math.Abs(along) * .1f >= least) continue;
                            least = Math.Abs(right) + Math.Abs(along) * .1f; best = t; s = u + along; off = right;
                        }
                return best;
            }
        }
        sealed class Judged
        {
            public double hours, km, rows, sharp, moving; public int hard, rings, trips, parked, drivenOff; public float ring; public Dictionary<string, int> broken = new Dictionary<string, int>(); public List<float> side = new List<float>(); public List<string> list = new List<string>();
            public void Add(Judged o) { hours += o.hours; km += o.km; rows += o.rows; sharp += o.sharp; moving += o.moving; hard += o.hard; rings += o.rings; ring = Math.Max(ring, o.ring); trips += o.trips; parked += o.parked; drivenOff += o.drivenOff; side.AddRange(o.side); list.AddRange(o.list); foreach (var q in o.broken) { broken.TryGetValue(q.Key, out int n); broken[q.Key] = n + q.Value; } }
        }
        sealed class CarFile { public int lane = -1, right; public float slow = 99, was, sideWait, wrong, fast, block, close; public bool over, redRun, counted; public readonly float[] v = new float[6]; public int n, hardAt = -99, last; public readonly Dictionary<int, float> cross = new Dictionary<int, float>(); }
        static readonly string[] Kinds = { "drove through a red light (c. 89 s. 9)", "did not stop at a stop sign, over 6 mph (c. 89 s. 9)", "rolled past a stop sign, 3 to 6 mph (c. 89 s. 9)", "did not let a person on the crossing pass (c. 89 s. 11)", "passed a car that stood for people (c. 89 s. 11)", "drove on the wrong side for over a second (c. 89 s. 1, 4)", "over the limit by more than 5 mph (c. 90 s. 17)", "stood in a junction for over 5 s (c. 89 s. 9)", "less than 4 feet from a bicycle (c. 90 s. 14)" };

        static Judged Judge(string name, int seed, bool now, int ticks)
        {
            var area = Ready(name); var g = Streets(name, area); LaneFinder find; lock (finders) { if (!finders.TryGetValue(name, out find)) finders[name] = find = new LaneFinder(g, area); } var r = new Judged();
            var c = new People13Core(area, habits, (uint)seed, 11.8); Focus(c, seed); Drivers13Core d = null; DriversToday old = null; if (now) { d = new Drivers13Core(g, c.world, area, (uint)seed) { people = c, focusX = c.focusX, focusY = c.focusY, soft = c.soft = Own() }; d.Start(); } else { old = new DriversToday(Root + "/test/scene-" + name + ".bin", area, seed); old.Focus(c.focusX, c.focusY, true); }
            var seen = new List<Seen>(); var files = new Dictionary<int, CarFile>(); var since = new float[N]; var on = new int[N]; int reds = 0; string whom = ""; var ringAt = new Dictionary<int, float>();
            void Broke(int kind, in Seen o, int t) { r.broken.TryGetValue(Kinds[kind], out int n); r.broken[Kinds[kind]] = n + 1; r.list.Add($"{kind} seed {seed} t {t} car {o.uid} slot {o.slot} kind {o.kind} at {o.x:0.0} {o.y:0.0} v {o.speed:0.0} {o.why} {(kind == 3 || kind == 0 ? whom : "")}judged lane {files[o.uid].lane} drives {(d == null ? 0 : d.WayAt(o.slot, d.at[o.slot]))} before {(d == null || d.at[o.slot] == 0 ? 0 : d.WayAt(o.slot, d.at[o.slot] - 1))} was {(d == null || d.at[o.slot] < 2 ? 0 : d.WayAt(o.slot, d.at[o.slot] - 2))}"); }
            for (int t = -300; t < ticks; t++)
            {
                if (old != null) for (int i = 0; i < World13.Cars; i++) if (i < old.traffic.Count) { var o = old.traffic[i]; c.world.Car(i, o.lane.x, o.lane.y, MathF.Atan2(o.forward.y, o.forward.x), o.speed, Intent13.Go, o.uid); } else c.world.NoCar(i);
                c.Step(); c.Plan(120); if (d != null) d.Step(); else old.Step(c.world, area, .1f); Look(old, d, seen); if (t == 0) { reds = old == null ? 0 : old.ranRed; if (d != null) { r.trips = -d.trips; r.parked = -d.parked; r.drivenOff = -d.drivenOff; } }
                // who has been on which crossing for how long
                for (int i = 0; i < N; i++) { ref var m = ref c.world.now[i]; int k = -1; if (m.here && area.KindAt(m.x, m.y) == Area13.Street) for (int q = 0; q < g.cross; q++) { float ex = (g.cbx[q] - g.cax[q]) / g.cl[q], ey = (g.cby[q] - g.cay[q]) / g.cl[q], x = m.x - g.cax[q], y = m.y - g.cay[q], u = x * ex + y * ey; if (u > -.5f && u < g.cl[q] + .5f && Math.Abs(x * ey - y * ex) < 1.6f) { k = q; break; } } if (k != on[i] - 1 || k < 0) { on[i] = k + 1; since[i] = t; } }
                foreach (var o in seen)
                {
                    if (!files.TryGetValue(o.uid, out var f)) files[o.uid] = f = new CarFile(); float v = o.speed; bool count = t >= 0; f.last = t; int lane = find.Find(o, 1, out float s, out float off); if (Math.Abs(off) > 2.2f) lane = -1; if (count) { r.hours += .1 / 3600; r.km += v * .1 / 1000; }
                    // ---- lights and signs: at the line, and until the car has left its lane
                    if (lane != f.lane) { if (f.lane >= 0 && f.over && count) { var rule = g.rule[g.a[f.lane]]; if (rule == Rule13.Stop || rule == Rule13.AllWay) { if (f.slow > 2.7f) Broke(1, o, t); else if (f.slow > 1.45f) Broke(2, o, t); } } if (f.sideWait > 0 && count) r.side.Add(f.sideWait); f.lane = lane; f.slow = 99; f.over = false; f.was = 99; f.sideWait = 0; }
                    if (lane >= 0)
                    {
                        float far = g.bar[lane] - s - o.half; int e = g.a[lane]; if (far < 12) f.slow = Math.Min(f.slow, v);
                        if (far < 0 && f.was >= 0 && f.was < 90) { f.over = true; if (d != null && g.rule[e] == Rule13.Signal && v > .5f && count) { int t0 = d.WayAt(o.slot, d.at[o.slot]), w = g.kind[t0] == Roads13.Lane ? d.WayAt(o.slot, d.at[o.slot] + 1) : t0; bool left = w >= 0 && (g.kind[w] == Roads13.Left || g.kind[w] == Roads13.Round); if (d.Light(e, left) == 2 && !(w >= 0 && g.kind[w] == Roads13.Right && f.slow < .6f) && !d.siren[o.slot]) { whom = $"lamp phase {d.lampPhase[g.lamp[e]]} time {d.lampTime[g.lamp[e]]:0.0} axis {g.axis[e]} left {left} slowest {f.slow:0.0} way {w} kind {g.kind[w]} claims +{d.claimTo[o.slot] - d.at[o.slot]} level {d.level[o.slot]} "; Broke(0, o, t); } } } f.was = far;
                        if (far > -1 && far < 4 && v < .3f && (g.rule[e] == Rule13.Stop || g.rule[e] == Rule13.Yield || g.rule[e] == Rule13.Driveway)) f.sideWait += .1f;
                        if (v > g.mph[e] * .44704f + 2.24f && !(d != null && d.siren[o.slot])) { f.fast += .1f; if (f.fast >= 1 && f.fast < 1.1f && count) Broke(6, o, t); } else f.fast = 0;
                    }
                    else if (!o.curving && !o.service && v > .5f) { int to = find.Find(o, -1, out _, out float away); if (to >= 0 && Math.Abs(away) < 1 && !g.oneWay[g.a[to]] && !(d != null && d.siren[o.slot])) { f.wrong += .1f; if (f.wrong >= 1 && f.wrong < 1.1f && count) Broke(5, o, t); } else f.wrong = 0; }
                    // ---- people: the front comes onto a crossing while somebody is on this half of it, or within 10 feet, and has been long enough to brake for
                    float fx = o.x + o.fx * o.half, fy = o.y + o.fy * o.half; for (int q = 0; q < g.cross; q++)
                    {
                        float ex = (g.cbx[q] - g.cax[q]) / g.cl[q], ey = (g.cby[q] - g.cay[q]) / g.cl[q], x = fx - g.cax[q], y = fy - g.cay[q]; if (x * x + y * y > 1200) { continue; } float u = x * ex + y * ey, h = (x * ey - y * ex), dir = o.fx * ey - o.fy * ex, gone = dir > 0 ? h : -h; f.cross.TryGetValue(q, out float before); f.cross[q] = gone; if (!(before < -1.5f && gone >= -1.5f && gone < 0) || u < 0 || u > g.cl[q] || Math.Abs(dir) < .5f || v < 1) continue;
                        float w = g.cl[q], lo = 0, hi = w; if (w > 5) { if (u < w / 2) hi = w / 2; else lo = w / 2; } whom = ""; bool some = false, mine = false; for (int i = 0; i < N; i++) if (on[i] == q + 1) { ref var m = ref c.world.now[i]; float p = (m.x - g.cax[q]) * ex + (m.y - g.cay[q]) * ey, walks = m.speed * MathF.Cos(m.heading) * ex + m.speed * MathF.Sin(m.heading) * ey; some = true; if (m.intent == Intent13.Wait && (p < 2.6f || p > w - 2.6f)) continue; bool half = p > lo && p < hi, comes = p <= lo ? p > lo - 3.05f && walks > .2f : p >= hi && p < hi + 3.05f && walks < -.2f, leaves = p > u ? p - u > 1.6f && walks > .2f : u - p > 1.6f && walks < -.2f; if ((half && !leaves || comes) && (t - since[i]) * .1f > 1 + v / 3.5f) { mine = true; whom = $"person {i} p {p:0.0} of {w:0.0} walks {walks:0.0} since {(t - since[i]) * .1f:0.0} intent {m.intent} car at {u:0.0} "; } }
                        if (mine && count) Broke(3, o, t); if (some && count && v > 2) foreach (var z in seen) if (z.uid != o.uid && z.speed < .3f && z.fx * o.fx + z.fy * o.fy > .8f) { float zx = z.x + z.fx * z.half - fx, zy = z.y + z.fy * z.half - fy, a = zx * o.fx + zy * o.fy, l = Math.Abs(-zx * o.fy + zy * o.fx); if (a > -4 && a < 1 && l > 1.8f && l < 4.5f) { Broke(4, o, t); break; } }
                    }
                    // ---- standing in a junction
                    bool inside = false; if (v < .3f) for (int k = 0; k < g.nodes && !inside; k++) if (g.arms[k] > 2 && Math.Abs(g.nx[k] - o.x) < 4 && Math.Abs(g.ny[k] - o.y) < 4 && lane < 0) inside = true; if (inside) { f.block += .1f; if (f.block >= 5 && f.block < 5.1f && count) Broke(7, o, t); } else f.block = 0;
                    // ---- bicycles
                    if (d != null && o.kind != g.bicycle) foreach (var z in seen) if (z.kind == g.bicycle && z.uid != o.uid && v > z.speed + .8f) { float x = z.x - o.x, y = z.y - o.y, a = x * o.fx + y * o.fy, l = Math.Abs(-x * o.fy + y * o.fx); if (Math.Abs(a) < o.half + z.half && z.fx * o.fx + z.fy * o.fy > .8f && l < o.wide - .175f + z.wide - .175f + 1.17f && l > 1) { if (t - f.close > 30 && count) Broke(8, o, t); f.close = t; } }
                    // ---- comfort
                    f.v[f.n++ % 6] = v; if (f.n > 6 && count) { float a = (v - f.v[f.n % 6]) / .5f; if (v > .5f || a < -.5f) { r.moving++; r.sharp += a * a; } if (a < -3.4f && t - f.hardAt > 20) { r.hard++; f.hardAt = t; } }
                }
                // ---- rings: cars that all stand and wait for each other
                if (d != null && t % 10 == 0) for (int i = 0; i < Drivers13Core.N; i++) if (!d.here[i] || d.still[i] <= 10) ringAt.Remove(i); else { int j = i, n = 0; bool ring = false; while (n++ < 40 && d.here[j] && d.still[j] > 10) { int w = d.why[j]; if (w == 2 || w == 6 || w == 7 || w == 8 || w == 0 || w == 3) break; int b = d.blame[j]; if (b == j) break; j = b; if (j == i) { ring = true; break; } } if (ring) { ringAt.TryGetValue(i, out float so); so++; ringAt[i] = so; if (so == 30) { r.rings++; int z = i; string l = $"9 seed {seed} t {t} ring"; do { ref var m = ref c.world.now[96 + z]; l += $" | slot {z} at {m.x:0.0} {m.y:0.0} {Drivers13Core.Why[d.why[z]]} still {d.still[z]:0} on {d.WayAt(z, d.at[z])} s {d.s[z]:0.0} claims +{d.claimTo[z] - d.at[z]} next {d.WayAt(z, d.at[z] + 1)}"; z = d.blame[z]; } while (z != i && l.Length < 900); r.list.Add(l); } r.ring = Math.Max(r.ring, so); } else ringAt.Remove(i); }
            }
            if (old != null && old.ranRed > reds) r.broken[Kinds[0]] = old.ranRed - reds; if (d != null) { r.trips += d.trips; r.parked += d.parked; r.drivenOff += d.drivenOff; } foreach (var f in files.Values) if (f.sideWait > 0) r.side.Add(f.sideWait); return r;
        }
        static readonly Dictionary<string, LaneFinder> finders = new Dictionary<string, LaneFinder>();
        /// law [first seed] [seeds] [-list]
        static int Laws(string[] a)
        {
            int first = int.Parse(a[1]), n = int.Parse(a[2]), ticks = a.Contains("-hour") ? 36000 : 6000; bool only = a.Contains("-new"); foreach (var name in Areas)
            {
                Ready(name); Streets(name, Ready(name)); var both = new Judged[2]; for (int k = only ? 1 : 0; k < 2; k++) { var all = new Judged[n]; int kk = k; Parallel.For(0, n, new ParallelOptions { MaxDegreeOfParallelism = 4 }, i => all[i] = Judge(name, first + i, kk == 1, ticks)); both[k] = new Judged(); foreach (var q in all) both[k].Add(q); }
                Console.WriteLine($"{name}, {n} x {ticks / 600} minutes{(only ? "" : ": today's drivers | new drivers")}"); string Row(Func<Judged, string> f) => only ? f(both[1]) : $"{f(both[0]),10} | {f(both[1]),10}";
                foreach (var k in Kinds) Console.WriteLine($"  {Row(q => { q.broken.TryGetValue(k, out int m); return (m / q.hours).ToString("0.00") + " (" + m + ")"; })}  per car-hour {k}");
                Console.WriteLine($"  {Row(q => (q.hard / q.km).ToString("0.00"))}  hard brakings (over 3.4 m/s2) per km\n  {Row(q => Math.Sqrt(q.sharp / q.moving).ToString("0.00"))}  m/s2, usual speeding up and slowing down");
                Console.WriteLine($"  {Row(q => { var s = q.side.OrderBy(x => x).ToList(); return s.Count == 0 ? "-" : $"{s[s.Count / 2]:0}/{s[(int)(s.Count * .95)]:0}/{s[^1]:0}"; })}  s wait at the line of a side street: median / 19 of 20 / worst"); var w = both[1]; Console.WriteLine($"  new drivers: {w.trips} trips begun in {w.hours:0} car-hours, {w.parked} parked, {w.drivenOff} drove off from a bay; rings of cars that wait for each other for 30 s: {w.rings}, longest {w.ring:0} s");
                if (a.Contains("-list")) foreach (var l in w.list.OrderBy(x => x)) Console.WriteLine("L " + l);
            }
            return 0;
        }
    }
}
