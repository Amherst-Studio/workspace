// dotnet run -c Release --project town/people/csharp/Test [-- seeds] : checks the core against the recorded case, then 10-minute scenes.
using System;
using System.Collections.Generic;
using System.IO;
using System.Text.Json;

namespace Amherst
{
    internal static partial class Program
    {
        public static string Root; static bool ok = true;
        static void Test(string name, bool good, string more = "") { ok &= good; Console.WriteLine((good ? "ok      " : "FAILED  ") + name + (more == "" ? "" : "  " + more)); }
        static Habits13 habits; public static Habits13 Habits() { using (var f = File.OpenRead(Root + "/out/people-life.bin")) return Habits13.Read(f); }
        public static Area13 Area(string a) { using (var f = File.OpenRead(Root + "/out/people-" + a + ".bin")) return Area13.Read(f, habits); }

        static int Main(string[] args)
        {
            var d = new DirectoryInfo(AppContext.BaseDirectory); while (d != null && !File.Exists(d.FullName + "/PEOPLE.md")) d = d.Parent; Root = d == null ? "town/people" : d.FullName; habits = Habits();
            if (args.Length > 0 && args[0] == "cars") return Cars(args);
            if (args.Length > 0 && args[0] == "drive") return Drive(args);
            if (args.Length > 0 && args[0] == "junction") return Junction(args);
            if (args.Length > 0 && args[0] == "film") return Film(args);
            if (args.Length > 0 && args[0] == "bays") return Bays();
            if (args.Length > 0 && args[0] == "blocked") return Blocked(args);
            if (args.Length > 0 && args[0] == "law") return Laws(args);
            if (args.Length > 0 && args[0] == "lane") { var g = Streets(args[1], Ready(args[1])); foreach (var q in args[2..]) { int t = int.Parse(q), e = g.a[g.LaneOf(t)]; Console.WriteLine($"{t} kind {g.kind[t]} len {g.len[t]:0.0} bar {(g.kind[t] == 0 ? g.bar[t] : 0):0.0} clear {(g.kind[t] == 0 ? g.clearFrom[t] : 0):0.0} street {e} rule {g.rule[e]} inferred {g.inferred[e]} rank {g.rank[e]} lanes {g.lanes[e]} from {g.from[e]} to {g.to[e]} arms {g.arms[g.to[e]]} service {g.service[e]} lamp {g.lamp[e]} axis {g.axis[e]}"); } return 0; }
            Case(); Slices(); Scenes(args.Length > 0 ? int.Parse(args[0]) : 1); Console.WriteLine(ok ? "all passed" : "SOME FAILED"); return ok ? 0 : 1;
        }

        /// Loading on another thread; the same day whether the ways are planned in small slices, in large ones, or not at all between the seconds.
        static void Slices()
        {
            var w = System.Diagnostics.Stopwatch.StartNew(); Area13 area = null; double read = 0, fields = 0, start = 0; People13Core first = null;
            var t = new System.Threading.Thread(() => { area = Area("downtown"); read = w.Elapsed.TotalMilliseconds; area.Fields(new float[0], 0); fields = w.Elapsed.TotalMilliseconds - read; first = new People13Core(area, habits, 5, 11.8); start = w.Elapsed.TotalMilliseconds - read - fields; }); t.Start(); t.Join();
            var sums = new double[3]; for (int k = 0; k < 3; k++) { var c = k == 0 ? first : new People13Core(area, habits, 5, 11.8); c.focusX = -400; c.focusY = 1450; for (int i = 0; i < 6000; i++) { c.Step(); for (int m = 0; m < 96; m++) if (c.world.now[m].here) sums[k] = sums[k] * .999 + c.world.now[m].x * 3.1 + c.world.now[m].y + c.world.now[m].heading; if (i % 10 == 9) foreach (var p in c.party) sums[k] += p.s; if (k > 0) for (int f = 0; f < 6; f++) c.Plan(k == 1 ? 20 : 2000); } }
            Test("loading on a background thread", first != null, $"reading {read:0} ms, distance fields {fields:0} ms, the first day {start:0} ms"); Test("ten minutes are the same however the planning is sliced", sums[0] == sums[1] && sums[1] == sums[2], $"{sums[0]:0.000}");
        }
        static float F(JsonElement e, string k) { return e.GetProperty(k).GetSingle(); }
        static int I(JsonElement e, string k) { return e.GetProperty(k).GetInt32(); }
        /// test/port-case.json: hash, fields, one tick for 14 bodies, 40 parties.
        static void Case()
        {
            var c = JsonDocument.Parse(File.ReadAllText(Root + "/test/port-case.json")).RootElement; var area = Area(c.GetProperty("area").GetString()); bool same = true;
            foreach (var h in c.GetProperty("hash").EnumerateArray()) { uint x = Dice13.Start; foreach (var k in h.GetProperty("keys").EnumerateArray()) x = Dice13.Hash(x, k.GetUInt32()); same &= Dice13.Mix(x) == h.GetProperty("mix").GetUInt32() && Math.Abs(Dice13.Chance(x) - h.GetProperty("rnd").GetDouble()) < 1e-8; }
            Test("hash", same);
            var posts = new List<float>(); foreach (var p in c.GetProperty("posts").EnumerateArray()) { posts.Add(p[0].GetSingle()); posts.Add(p[1].GetSingle()); }
            area.Fields(posts.ToArray(), posts.Count / 2); double worst = 0;
            foreach (var f in c.GetProperty("fields").EnumerateArray()) { float x = f.GetProperty("at")[0].GetSingle(), y = f.GetProperty("at")[1].GetSingle(); worst = Math.Max(worst, Math.Abs(area.Soft(area.wallField, x, y) - F(f, "wall"))); worst = Math.Max(worst, Math.Abs(area.Soft(area.streetField, x, y) - F(f, "street"))); }
            Test("distance fields", worst < 5e-3, $"largest difference {worst:0.00000}");

            var l = c.GetProperty("life"); var core = new People13Core(area, habits, (uint)I(l, "seed"), l.GetProperty("hour").GetDouble(), I(l, "parties")); int n = 0, bad = 0; double far = 0; string first = "";
            foreach (var e in l.GetProperty("expect").EnumerateArray())
            {
                ref var p = ref core.party[n]; int state = (int)p.state; bool good = habits.kindName[p.kind] == e.GetProperty("kind").GetString() && p.n == I(e, "people") && p.key == e.GetProperty("key").GetUInt32() && p.home == I(e, "home") && p.work == I(e, "work") && p.place == I(e, "place") && state == I(e, "state") && p.trip == I(e, "trip") && Math.Abs(p.pace - e.GetProperty("pace").GetDouble()) < 1e-5 && (state == 1 || Math.Abs(p.until - e.GetProperty("until").GetDouble()) < 1e-3);
                if (state == 1 && good)
                {
                    good = p.goal == I(e, "to") && p.rn == I(e, "length") && p.linkN == e.GetProperty("links").GetArrayLength(); for (int k = 0; good && k < p.linkN; k++) good = core.LinkOf(n, k) == e.GetProperty("links")[k].GetInt32();
                    if (good) { int m = core.wayPool.At(n, p.rn / 2); double dx = core.wx[m] - e.GetProperty("middle")[0].GetSingle(), dy = core.wy[m] - e.GetProperty("middle")[1].GetSingle(); far = Math.Max(far, Math.Sqrt(dx * dx + dy * dy)); }
                }
                if (!good) { bad++; if (first == "") first = $"party {n}: state {state} trip {p.trip} place {p.place} goal {p.goal} length {p.rn} links {p.linkN} until {p.until:0.0000}, expected {e}"; } n++;
            }
            Test("the day: 40 parties, their goals and ways", bad == 0 && far < .01, $"{bad} differ, middle of the ways within {far:0.0000} m {first}");

            core = new People13Core(area, habits, 1, 11.8, 128) { useNetwork = true }; Array.Clear(core.world.now, 0, core.world.now.Length); for (int k = 96; k < 160; k++) { core.world.now[k].length = 4.8f; core.world.now[k].width = 1.8f; } int i = 0; for (int k = 0; k < 128; k++) core.party[k].body = false; for (int k = 0; k < 96; k++) core.bodyOf[k] = -1;
            var slotParty = new int[96]; var ways = c.GetProperty("ways"); foreach (var b in c.GetProperty("bodies").EnumerateArray())
            {
                ref var m = ref core.world.now[i]; m.here = b.GetProperty("here").GetBoolean(); m.x = F(b, "x"); m.y = F(b, "y"); m.heading = F(b, "heading"); m.speed = F(b, "speed"); int mem = I(b, "member"), size = I(b, "size"), id = I(b, "party"); core.stand[i] = !b.GetProperty("walking").GetBoolean(); core.pend[i] = false;
                int p = -1; for (int j = 0; j < i; j++) if (slotParty[j] == id && m.here && core.bodyOf[j] >= 0) p = core.bodyOf[j]; slotParty[i] = m.here ? id : -9; if (p < 0) p = i; core.bodyOf[i] = m.here ? p : -1; core.member[i] = mem; ref var q = ref core.party[p]; if (p == i) { q.n = (byte)size; q.b0 = q.b1 = q.b2 = i; } if (mem == 0) q.b0 = i; else if (mem == 1) q.b1 = i; else q.b2 = i;
                core.s[i] = F(b, "s"); core.pace[i] = F(b, "pace"); core.habit[i] = F(b, "habit"); core.pau[i] = F(b, "pause"); core.aside[i] = F(b, "aside"); core.round[i] = F(b, "round"); core.room[i] = F(b, "room"); core.stuck[i] = F(b, "stuck"); core.acc[i] = F(b, "last_acc"); core.turn[i] = F(b, "last_turn"); bool have = ways.TryGetProperty(i.ToString(), out var w); if (!have) { if (p == i) { core.wayPool.Size(p, q.rn, 0); q.rn = 0; } core.stand[i] = true; }
                else if (p == i || q.rn == 0) { int len = w.GetProperty("half").GetArrayLength(); core.wayPool.Size(p, q.rn, len); q.rn = len; for (int k = 0; k < len; k++) { int o = core.wayPool.At(p, k); core.wx[o] = w.GetProperty("points")[k][0].GetSingle(); core.wy[o] = w.GetProperty("points")[k][1].GetSingle(); core.wh[o] = w.GetProperty("half")[k].GetSingle(); core.wk[o] = w.GetProperty("kind")[k].GetByte(); } core.Crossings(p, len); }
                i++;
            }
            i = 0; foreach (var b in c.GetProperty("cars").EnumerateArray()) { if (b.GetProperty("here").GetBoolean()) core.world.Car(i, F(b, "x"), F(b, "y"), F(b, "heading"), F(b, "speed")); i++; }
                        core.StepParts(1); core.See(); double[] big = new double[5]; string where = ""; var want = c.GetProperty("expect");
            void Near(int k, int body, int j, double a, double b) { double v = Math.Abs(a - b); if (v > 5e-3 && where == "") where = $"body {body} part {k} number {j}: {a:0.0000}, expected {b:0.0000}"; big[k] = Math.Max(big[k], v); }
            foreach (var e in want.EnumerateArray()) { int b = I(e, "body"); Near(0, b, 0, core.s[b], F(e, "s")); Near(0, b, 1, core.round[b], F(e, "round")); for (int k = 0; k < 76; k++) Near(1, b, k, core.input[b * 76 + k], e.GetProperty("inputs")[k].GetSingle()); }
            core.useNetwork = false; core.Steer(); foreach (var e in want.EnumerateArray()) { int b = I(e, "body"); var v = e.GetProperty("rules"); Near(2, b, 0, core.goAcc[b], v[0].GetSingle()); Near(2, b, 1, core.goTurn[b], v[1].GetSingle()); Near(2, b, 2, core.goStand[b] ? 1 : 0, v[2].GetSingle()); }
            core.useNetwork = true; core.Steer(); foreach (var e in want.EnumerateArray()) { int b = I(e, "body"); var v = e.GetProperty("network"); Near(3, b, 0, core.goAcc[b], v[0].GetSingle()); Near(3, b, 1, core.goTurn[b], v[1].GetSingle()); Near(3, b, 2, core.goStand[b] ? 1 : 0, v[2].GetSingle()); }
            core.StepParts(2); foreach (var e in want.EnumerateArray()) { int b = I(e, "body"); var v = e.GetProperty("after"); Near(4, b, 0, core.world.now[b].x, v[0].GetSingle()); Near(4, b, 1, core.world.now[b].y, v[1].GetSingle()); Near(4, b, 2, core.world.now[b].heading, v[2].GetSingle()); Near(4, b, 3, core.world.now[b].speed, v[3].GetSingle()); }
            Test("one step of the recorded bodies", big[0] < 5e-3 && big[1] < 5e-3 && big[2] < 5e-3 && big[3] < 5e-3 && big[4] < 5e-3, $"largest difference: way {big[0]:0.00000}, inputs {big[1]:0.00000}, rules {big[2]:0.00000}, network {big[3]:0.00000}, after {big[4]:0.00000} {where}");
        }
    }
}
