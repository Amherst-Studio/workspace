// Ten simulated minutes with 96 people and the game's cars: the measures of check.py, and every touch of a car and a person.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Linq;
using System.Threading.Tasks;

namespace Amherst
{
    internal sealed class Touch { public string where, kind, last; public float carSpeed, personSpeed, onStreet; public bool side, service, waited, halted; public int seed, tick; public float x, y; }
    internal sealed class Result
    {
        public double km, hours, bumps, near, walls, street, idle, stuck, kerbWait, streetWait, trips, onWalk, crossings, stepMs, stepMax, secondMs, secondMax, bytes, cars, carKm, carStill, jams, cleared, through, throughOff, steps, seconds, turning, planned; public List<float> times = new List<float>(), turns = new List<float>(); public List<Touch> touches = new List<Touch>(); public List<double> waits = new List<double>();
        public void Add(Result r) { foreach (var f in typeof(Result).GetFields()) if (f.FieldType == typeof(double)) { double a = (double)f.GetValue(this), b = (double)f.GetValue(r); f.SetValue(this, f.Name.EndsWith("Max") ? Math.Max(a, b) : a + b); } turns.AddRange(r.turns); times.AddRange(r.times); touches.AddRange(r.touches); waits.AddRange(r.waits); }
    }
    internal static partial class Program
    {
        static bool Clear = true;      // -jam: leave cars that hold each other for good
        static double[] Watch = new double[0];
        static readonly string[] Areas = { "downtown", "umass-core" }; const int N = 96, Back = 80;
        static Area13 Ready(string a) { var area = Area(a); var cars = new DriversToday(Root + "/test/scene-" + a + ".bin", area, 1); area.Fields(cars.posts, cars.posts.Length / 2); return area; }
        /// The busiest places, as in the Python simulator.
        static void Focus(People13Core c, int seed)
        {
            var g = c.area; var at = new List<(double x, double y)>(); for (int i = 0; i < c.party.Length; i++) if (c.party[i].state == State13.Walk) { int w = c.wayPool.At(i, (int)c.party[i].s); double x = c.wx[w], y = c.wy[w]; if (x > g.x0 + 130 && y > g.y0 + 130 && x < g.x0 + g.w * .5 - 130 && y < g.y0 + g.h * .5 - 130) at.Add((x, y)); }
            var best = at.Select(p => (n: at.Count(q => Area13.Far(p.x - q.x, p.y - q.y) < 100), p)).OrderByDescending(p => p.n).Take(Math.Max(1, at.Count / 40)).ToList(); var f = best[(int)(Dice13.Mix(Dice13.Hash(Dice13.Hash(Dice13.Start, (uint)seed), 99)) % (uint)best.Count)].p; c.focusX = (float)f.x; c.focusY = (float)f.y;
        }
        static Result Scene(Area13 area, string name, int seed, bool network, bool careless, int ticks = 6000)
        {
            var c = new People13Core(area, habits, (uint)seed, 11.8) { useNetwork = network, careless = careless }; if (careless) for (int i = 0; i < c.party.Length; i++) if (c.party[i].rn > 0) c.Crossings(i, c.party[i].rn); Focus(c, seed); var cars = new DriversToday(Root + "/test/scene-" + name + ".bin", area, seed); cars.Focus(c.focusX, c.focusY, true); cars.clear = Clear; var r = new Result(); var w = c.world.now; var z = cars.zebra;
            var hist = new (float x, float y, float v, int id)[Back, N]; var carHist = new Dictionary<int, (float x, float y, float v, float went)>[Back]; for (int i = 0; i < Back; i++) carHist[i] = new Dictionary<int, (float, float, float, float)>(); var touching = new HashSet<long>(); var through = new HashSet<long>(); bool[] onStreet = new bool[N], offStreet = new bool[N], wall = new bool[N]; var entered = new int[N]; var pairs = new HashSet<int>(); var closeBy = new HashSet<int>(); var waited = new float[N]; var haltedBefore = new bool[N]; var heads = new float[6, N]; var headId = new int[6, N]; var still = new Dictionary<int, float>(); var wasId = new int[N];
            var watch = new Stopwatch(); int trips0 = 0;
            for (int t = -100; t < ticks; t++)
            {
                for (int i = 0; i < World13.Cars; i++) if (i < cars.traffic.Count) { var o = cars.traffic[i]; c.world.Car(i, o.lane.x, o.lane.y, MathF.Atan2(o.forward.y, o.forward.x), o.speed, Intent13.Go, o.uid); } else c.world.NoCar(i);
                long bytes = GC.GetAllocatedBytesForCurrentThread(); bool sec = (t + 101) % 10 == 0; watch.Restart(); c.Step(); double ms = watch.Elapsed.TotalMilliseconds; bytes = GC.GetAllocatedBytesForCurrentThread() - bytes; watch.Restart(); c.Plan(120); double plan = watch.Elapsed.TotalMilliseconds; cars.Step(c.world, area, .1f); if (t < 0) { trips0 = c.trips; for (int i = 0; i < N; i++) wasId[i] = w[i].id; continue; }
                r.bytes += bytes; if (sec) { r.secondMs += ms; r.seconds++; r.secondMax = Math.Max(r.secondMax, ms); } else { r.stepMs += ms; r.steps++; r.stepMax = Math.Max(r.stepMax, ms); } r.planned += plan; if (t >= 100) r.times.Add((float)(ms + plan));
                int h = t % Back; carHist[h].Clear(); foreach (var o in cars.traffic) { carHist[h][o.uid] = (o.lane.x, o.lane.y, o.speed, o.traveled); r.carKm += o.speed * .1 / 1000; if (o.speed < .3f) { r.carStill += .1 / 3600; still.TryGetValue(o.uid, out float q); still[o.uid] = q + .1f; if (q < 60 && q + .1f >= 60) r.jams++; } else still[o.uid] = 0; r.cars += .1 / 3600; }
                for (int i = 0; i < N; i++)
                {
                    bool m = c.Moves(i); hist[h, i] = (w[i].x, w[i].y, w[i].speed, m ? w[i].id : -1); if (w[i].id != wasId[i]) { onStreet[i] = offStreet[i] = false; waited[i] = 0; haltedBefore[i] = false; } wasId[i] = w[i].id; if (!m) { onStreet[i] = false; continue; }
                    float v = w[i].speed; r.km += v * .1 / 1000; r.hours += .1 / 3600; int kind = area.kind[area.Cell(w[i].x, w[i].y)]; bool street = (kind & 7) == Area13.Street, cross = street && Zebra(z, w[i].x, w[i].y); if ((kind & 8) != 0 || cross) r.onWalk += v * .1 / 1000;
                    if (street && !onStreet[i]) { entered[i] = t; if (cross) r.crossings++; if (waited[i] > 0) r.waits.Add(waited[i]); waited[i] = 0; } onStreet[i] = street; bool off = street && !cross && v > .1f; if (off && !offStreet[i]) r.street++; offStreet[i] = off || street && offStreet[i];
                    if (c.touch[i] && !wall[i]) r.walls++; wall[i] = c.touch[i]; bool why = c.reason[i]; if (v < .15f && c.pau[i] <= 0 && c.aside[i] <= 0) { if (why) { if (street) r.streetWait += .1; else r.kerbWait += .1; } else r.idle += .1; } if (!street && c.halt[i]) { waited[i] += .1f; haltedBefore[i] = true; } if (c.stuck[i] > 8 && c.stuck[i] <= 8.1f) r.stuck++;
                    r.turning += Math.Abs(c.turn[i]) * .1; int five = t % 6; float was = heads[five, i]; if (t >= 6 && headId[five, i] == w[i].id && v > .3f) { double d = Math.Abs(w[i].heading - was); if (d > Math.PI) d = 2 * Math.PI - d; if (r.turns.Count < 2000000) r.turns.Add((float)(d * 180 / Math.PI)); } heads[five, i] = w[i].heading; headId[five, i] = v > .3f ? w[i].id : -1;
                }
                for (int i = 0; i < N; i++) if (w[i].here) for (int j = i + 1; j < N; j++)
                {
                    int k = i * N + j; float x = w[j].x - w[i].x, y = w[j].y - w[i].y, d = x * x + y * y; if (!w[j].here || d > 1) { pairs.Remove(k); closeBy.Remove(k); continue; } d = MathF.Sqrt(d); if (d < .42f && pairs.Add(k)) r.bumps++; else if (d >= .5f) pairs.Remove(k);
                    float ux = w[j].speed * MathF.Cos(w[j].heading) - w[i].speed * MathF.Cos(w[i].heading), uy = w[j].speed * MathF.Sin(w[j].heading) - w[i].speed * MathF.Sin(w[i].heading); if (d < .6f && c.bodyOf[i] != c.bodyOf[j] && ux * ux + uy * uy > .64f && closeBy.Add(k)) r.near++; else if (d >= .9f) closeBy.Remove(k);
                }
                if (Watch.Length > 0 && seed == (int)Watch[0] && t > Watch[1] - 45 && t <= Watch[1] + 2 && (t % 3 == 0 || t > Watch[1] - 12)) { for (int i = 0; i < N; i++) if (c.Moves(i) && Area13.Far(w[i].x - Watch[2], w[i].y - Watch[3]) < 3.5) Console.WriteLine($"{t} person {i} {w[i].x:0.0} {w[i].y:0.0} h {w[i].heading * 57.3:0} v {w[i].speed:0.0} halt {c.halt[i]} round {c.round[i]:0.0} s {c.s[i]:0.0} {About(c, i)}"); foreach (var o in cars.traffic) if (Area13.Far(o.lane.x - Watch[2], o.lane.y - Watch[3]) < 11) Console.WriteLine($"{t}    car {o.uid} {o.lane.x:0.0} {o.lane.y:0.0} h {MathF.Atan2(o.forward.y, o.forward.x) * 57.3:0} v {o.speed:0.0} {o.why}"); }
                foreach (var o in cars.traffic) for (int i = 0; i < N; i++)
                {
                    long k = o.uid * 100L + i; float x = w[i].x - o.lane.x, y = w[i].y - o.lane.y; if (!c.Moves(i) || x * x + y * y > 50) { touching.Remove(k); continue; } float a = x * o.forward.x + y * o.forward.y, l = -x * o.forward.y + y * o.forward.x; if (!(Math.Abs(a) < 2.4f && Math.Abs(l) < 1.1f)) { if (Math.Abs(a) > 4 || Math.Abs(l) > 2) touching.Remove(k); continue; } if (o.speed <= .5f) { if (w[i].speed > .3f && Math.Abs(a) < 2.2f && Math.Abs(l) < .85f && through.Add(k)) { r.through++; if (!c.crossing[i]) r.throughOff++; if (Watch.Length == 1) Console.WriteLine($"T {seed} {t} {w[i].x:0.0} {w[i].y:0.0} a {a:0.0} l {l:0.0} car {o.speed:0.0} {o.why} {o.stuck:0} halt {c.halt[i]} round {c.round[i]:0.0} stuck {c.stuck[i]:0} street {(onStreet[i] ? (t - entered[i]) * .1f : -1):0.0} {About(c, i)}"); } continue; } if (!touching.Add(k)) continue;
                    // last chance: the last moment at which braking (car 6 m/s2, person 3.5 m/s2) would still have prevented it
                    float car = -1, person = -1; for (int q = 0; q < Back && q <= t; q++) { int b = (t - q) % Back; if (!carHist[b].TryGetValue(o.uid, out var cb) || hist[b, i].id != w[i].id) break; float ahead = o.traveled - cb.went + a - 2.4f, lat = -(hist[b, i].x - o.lane.x) * o.forward.y + (hist[b, i].y - o.lane.y) * o.forward.x; if (car < 0 && cb.v * cb.v / 12 < ahead) car = q * .1f; if (person < 0 && Math.Abs(lat) - hist[b, i].v * hist[b, i].v / 7 > 1.1f) person = q * .1f; if (car >= 0 && person >= 0) break; }
                    bool st = onStreet[i], zb = st && Zebra(z, w[i].x, w[i].y); r.touches.Add(new Touch { where = zb ? "on a crossing" : st ? "on the street elsewhere" : "beside the street", kind = o.curving ? o.turnKind == 1 ? "turning left" : o.turnKind == 2 ? "turning right" : "through a junction" : "straight on", carSpeed = o.speed, personSpeed = w[i].speed, onStreet = st ? (t - entered[i]) * .1f : -1, side = a < 1.7f, service = o.road.service || o.exit != null && o.exit.service, halted = c.halt[i], last = car < 0 && person < 0 ? "nobody within 8 s" : person >= 0 && (car < 0 || person < car) ? "the person" : "the driver", seed = seed, tick = t, x = w[i].x, y = w[i].y });
                }
            }
            r.trips = c.trips - trips0; r.cleared = cars.cleared; return r;
        }
        static string About(People13Core c, int i) { int b = c.bodyOf[i], n = c.party[b].rn, k = (int)c.s[i]; string t = ""; for (int j = Math.Max(0, k - 3); j < Math.Min(n, k + 9); j++) { int w = c.wayPool.At(b, j); t += c.wk[w]; } int q = c.wayPool.At(b, Math.Min(k, n - 1)); return $"kinds {t} cs {c.wcs[q]} ce {c.wce[q]} kerb {c.kerb[i]:0.0} danger {c.danger[i]:0.0} ground {c.area.KindAt(c.world.now[i].x, c.world.now[i].y)}"; }
        static bool Zebra(float[] z, float x, float y)
        {
            for (int i = 0; i < z.Length; i += 4) { float ex = z[i + 2] - z[i], ey = z[i + 3] - z[i + 1], px = x - z[i], py = y - z[i + 1]; if (px * px + py * py > 1600) continue; float f = Math.Clamp((px * ex + py * ey) / Math.Max(ex * ex + ey * ey, .01f), 0, 1); px -= ex * f; py -= ey * f; if (px * px + py * py < 2.75f * 2.75f) return true; } return false;
        }
        static Result Many(string a, int first, int n, bool network, bool careless) { var area = Ready(a); var sum = new Result(); var all = new Result[n]; Parallel.For(0, n, new ParallelOptions { MaxDegreeOfParallelism = 4 }, i => all[i] = Scene(area, a, first + i, network, careless)); foreach (var r in all) sum.Add(r); return sum; }
        static string Share(IEnumerable<string> of) => string.Join(", ", of.GroupBy(k => k).OrderByDescending(g => g.Count()).Select(g => g.Key + " " + g.Count()));
        /// cars [first seed] [seeds] [rules|network] [now|before]
        static int Cars(string[] args)
        {
            int first = args.Length > 1 ? int.Parse(args[1]) : 711, n = args.Length > 2 ? int.Parse(args[2]) : 4; bool net = args.Length > 3 && args[3] == "network", before = args.Length > 4 && args[4] == "before";
            // -w seed tick x y: what happened around there in the last seconds
            Clear = !args.Contains("-jam"); int wa = Array.IndexOf(args, "-w"); if (wa > 0) Watch = args.Skip(wa + 1).Take(4).Select(double.Parse).ToArray();
            foreach (var q in args) { int e = q.IndexOf('='); if (e > 0) { var f = typeof(Habits13).GetField(q.Substring(0, e)); f.SetValue(habits, float.Parse(q.Substring(e + 1))); } }      // line=.5 and so on
            foreach (var a in Areas)
            {
                var r = Many(a, first, n, net, before); var t = r.touches; Console.WriteLine($"{a}, {n} x 10 minutes, {(net ? "network" : "rules")}, people {(before ? "as first delivered" : "now")}: {t.Count} touches in {r.crossings:0} crossings = {1000 * t.Count / Math.Max(r.crossings, 1):0.0} per 1000, {t.Count / r.hours:0.00} per person-hour");
                Console.WriteLine("  where: " + Share(t.Select(q => q.where)) + " | car: " + Share(t.Select(q => q.kind)) + " | lot or drive " + t.Count(q => q.service)); Console.WriteLine("  car speed: " + Share(t.Select(q => q.carSpeed < 2 ? "0.5-2 m/s" : q.carSpeed < 5 ? "2-5 m/s" : "over 5 m/s")) + " | person " + Share(t.Select(q => q.personSpeed < .2f ? "stands" : "walks")) + " | " + Share(t.Select(q => q.side ? "side of the car" : "front of the car"))); Console.WriteLine("  on the street for: " + Share(t.Select(q => q.onStreet < 0 ? "not on it" : q.onStreet < 1 ? "under 1 s" : q.onStreet < 3 ? "1-3 s" : "longer")) + " | last chance: " + Share(t.Select(q => q.last)));
                r.waits.Sort(); Console.WriteLine($"  waiting at the kerb {r.kerbWait / r.hours:0} s, in the street {r.streetWait / r.hours:0} s per person-hour; waits median {(r.waits.Count > 0 ? r.waits[r.waits.Count / 2] : 0):0.0} s, worst {(r.waits.Count > 0 ? r.waits[^1] : 0):0} s; trips {r.trips:0}, {1000 * r.km / r.hours / 3600:0.00} m/s; cars {r.cars / (n / 6.0):0} on the map, {r.carKm / r.cars:0.0} km/h, standing {100 * r.carStill / r.cars:0} %, stood over a minute {r.jams:0}, taken away {r.cleared:0}; walked through a standing car {r.through:0} ({r.throughOff:0} away from a crossing of their way)");
                if (args.Contains("-v")) foreach (var q in t.Take(40)) Console.WriteLine($"    seed {q.seed} t {q.tick} at {q.x:0.0} {q.y:0.0} {q.where}, car {q.kind} {q.carSpeed:0.0} m/s, person {q.personSpeed:0.0} m/s, on street {q.onStreet:0.0} s, {(q.side ? "side" : "front")}, last chance {q.last}, halted {q.halted}");
            }
            return 0;
        }
        static float Part(List<float> v, double part) { v.Sort(); return v[Math.Min(v.Count - 1, (int)(v.Count * part))]; }
        static void Scenes(int n)
        {
            foreach (var a in Areas) foreach (var net in new[] { false, true })
            {
                var r = new Result(); if (n == 1) { var area = Ready(a); r = Scene(area, a, 1, net, false); } else r = Many(a, 1, n, net, false); r.turns.Sort(); r.waits.Sort();
                Console.WriteLine($"\n{a}, {n} x 10 minutes, 96 people, today's cars, {(net ? "network" : "simple rules")}\n  bumps {r.bumps / r.hours:0.00}, near misses {r.near / r.hours:0.00}, touched by a car {r.touches.Count / r.hours:0.00} per person-hour ({1000 * r.touches.Count / Math.Max(r.crossings, 1):0.0} per 1000 crossings); walls {r.walls / r.km:0.00}, street away from a crossing {r.street / r.km:0.00} per km");
                Console.WriteLine($"  standing without a reason {r.idle / r.hours:0.0} s, waiting for cars {(r.kerbWait + r.streetWait) / r.hours:0} s per person-hour; stuck {r.stuck:0}; trips {r.trips:0}; on walks {100 * r.onWalk / r.km:0} %; sharpest turns {r.turns[(int)(r.turns.Count * .999)]:0} degrees; {1000 * r.km / r.hours / 3600:0.00} m/s");
                Console.WriteLine($"  time per step {r.stepMs / r.steps:0.000} ms, once a second {r.secondMs / r.seconds:0.000} ms, planning {r.planned / (r.steps + r.seconds):0.000} ms; step and planning together: 99 % under {Part(r.times, .99):0.00}, 99.9 % under {Part(r.times, .999):0.00}, worst {Part(r.times, 1):0.00} ms; memory asked for {r.bytes:0} bytes"); Test("no memory per step", r.bytes == 0); if (net) Console.WriteLine("        (the network is an option; no limits set for it)"); else Test("under 4 bumps and 12 s of idle standing per person-hour, nobody stuck", r.bumps / r.hours < 4 && r.idle / r.hours < 12 && r.stuck == 0);
            }
        }
    }
}
