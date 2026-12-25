// Trains the one small network for walkers and drivers (Soft13) in the shared world, by evolution: 24 mirrored pairs of trials per round, each on scenes
// all trials share. learn <file> <minutes>: scenes from seed 100000 on, which no test uses. The rules without a network are the starting point.
using System;
using System.IO;
using System.Threading.Tasks;

namespace Amherst
{
    internal static partial class Program
    {
        public static Soft13 Net; static Soft13 Own() { if (Net == null) return null; var s = new Soft13(); Array.Copy(Net.w, s.w, s.w.Length); return s; }
        /// Reads -soft <file> from the arguments.
        static void Soft(string[] a) { int k = Array.IndexOf(a, "-soft"); if (k < 0) return; using var f = File.OpenRead(a[k + 1]); Net = Soft13.Read(f); }

        /// What a scene is like, per hour of car or person: km/h of cars, hard brakings, roughness, km/h of people, s at the kerb, bumps, swerving; touches.
        static double[] Taste(string name, int seed, Soft13 net, int ticks)
        {
            var area = Ready(name); var g = Streets(name, area); var c = new People13Core(area, habits, (uint)seed, 11.8) { soft = net }; Focus(c, seed); var d = new Drivers13Core(g, c.world, area, (uint)seed) { people = c, focusX = c.focusX, focusY = c.focusY, soft = net }; d.Start();
            double cars = 0, km = 0, hard = 0, rough = 0, men = 0, walked = 0, kerb = 0, bumps = 0, turn = 0, hit = 0; var was = new float[64]; var ids = new int[64]; var w = c.world.now; var close = new bool[N * N]; var hits = new bool[64 * N];
            for (int t = -300; t < ticks; t++)
            {
                c.Step(); c.Plan(120); d.Step(); for (int i = 0; i < 64; i++) { if (!d.here[i]) { ids[i] = -1; continue; } float a = (d.v[i] - was[i]) / .1f; if (ids[i] == d.id[i] && t >= 0) { cars++; km += d.v[i]; rough += a * a; if (a < -3.4f) hard++; } was[i] = d.v[i]; ids[i] = d.id[i]; }
                if (t < 0) continue; for (int i = 0; i < N; i++)
                {
                    if (!c.Moves(i)) continue; men++; walked += w[i].speed; turn += Math.Abs(c.turn[i]); if (c.halt[i]) kerb++;
                    for (int j = i + 1; j < N; j++) { if (!w[j].here) continue; float x = w[j].x - w[i].x, y = w[j].y - w[i].y; bool now = x * x + y * y < .18f; if (now && !close[i * N + j]) bumps++; close[i * N + j] = now; }
                    for (int j = 0; j < 64; j++) { ref var m = ref w[96 + j]; if (!m.here) continue; float x = w[i].x - m.x, y = w[i].y - m.y; bool now = false; if (x * x + y * y < 60 && m.speed > .5f) { float cc = MathF.Cos(m.heading), ss = MathF.Sin(m.heading); now = Math.Abs(x * cc + y * ss) < m.length / 2 && Math.Abs(-x * ss + y * cc) < m.width / 2 + .175f; } if (now && !hits[j * N + i]) hit++; hits[j * N + i] = now; }
                }
            }
            return new[] { 3.6 * km / cars, hard / cars * 1000, Math.Sqrt(rough / cars), 3.6 * walked / men, kerb / men * 1000, bumps / men * 36000, turn / men, hit };
        }
        /// How much better than the rules, on the same scenes; 0 is as good.
        static double Better(double[] a, double[] b)
        {
            double Up(int k) => (a[k] - b[k]) / Math.Max(b[k], 1e-6); double Down(int k, double least) => (b[k] - a[k]) / Math.Max(b[k], least);
            return 2 * Up(0) + .15 * Down(1, 1) + .5 * Down(2, .1) + 2 * Up(3) + .3 * Down(4, 5) + .1 * Down(5, 2) + .2 * Down(6, .05) - .5 * (a[7] - b[7]);
        }
        static int Learn(string[] a)
        {
            const int Pairs = 24, Each = 4, Ticks = 1200; double minutes = double.Parse(a[2]); foreach (var q in Areas) Streets(q, Ready(q)); var watch = System.Diagnostics.Stopwatch.StartNew(); var dice = new Random(7); int n = Soft13.Weights; var w = new double[n]; var m = new double[n]; var s2 = new double[n]; const double Sigma = .06;
            // the first layer starts at random, the last at 0: the rules exactly
            for (int j = 0; j < Soft13.Hidden; j++) for (int i = 1; i <= Soft13.In; i++) w[j * (Soft13.In + 1) + i] = (dice.NextDouble() - .5) * 1.2;
            void Save() { var s = new Soft13(); for (int i = 0; i < n; i++) s.w[i] = (float)w[i]; using var f = File.Create(a[1]); s.Write(f); }
            for (int round = 1; watch.Elapsed.TotalMinutes < minutes; round++)
            {
                var e = new float[Pairs][]; for (int p = 0; p < Pairs; p++) { e[p] = new float[n]; for (int i = 0; i < n; i++) e[p][i] = (float)(Math.Sqrt(-2 * Math.Log(1 - dice.NextDouble())) * Math.Cos(2 * Math.PI * dice.NextDouble())); }
                var plain = new double[Each][]; var got = new double[Pairs * 2, Each]; Parallel.For(0, Each, q => plain[q] = Taste(Areas[q & 1], 100000 + round * Each + q, null, Ticks));
                Parallel.For(0, Pairs * 2 * Each, job => { int p = job / Each / 2, sign = job / Each % 2 == 0 ? 1 : -1, q = job % Each; var s = new Soft13(); for (int i = 0; i < n; i++) s.w[i] = (float)(w[i] + sign * Sigma * e[p][i]); got[p * 2 + (sign > 0 ? 0 : 1), q] = Better(Taste(Areas[q & 1], 100000 + round * Each + q, s, Ticks), plain[q]); });
                // ranks instead of the numbers themselves, so that one lucky scene does not steer; then Adam
                var score = new double[Pairs * 2]; double mean = 0; for (int k = 0; k < score.Length; k++) { for (int q = 0; q < Each; q++) score[k] += got[k, q] / Each; mean += score[k] / score.Length; }
                var order = new int[score.Length]; for (int k = 0; k < order.Length; k++) order[k] = k; Array.Sort((double[])score.Clone(), order); var rank = new double[score.Length]; for (int k = 0; k < order.Length; k++) rank[order[k]] = (double)k / (order.Length - 1) - .5;
                for (int i = 0; i < n; i++) { double gr = 0; for (int p = 0; p < Pairs; p++) gr += (rank[p * 2] - rank[p * 2 + 1]) * e[p][i]; gr = gr / Pairs / Sigma * .5 - .002 * w[i]; m[i] = .9 * m[i] + .1 * gr; s2[i] = .99 * s2[i] + .01 * gr * gr; w[i] += .02 * (m[i] / (1 - Math.Pow(.9, round))) / (Math.Sqrt(s2[i] / (1 - Math.Pow(.99, round))) + 1e-8); }
                if (round % 5 == 0) { Console.WriteLine($"round {round}, {watch.Elapsed.TotalMinutes:0} min: trials {mean:+0.000;-0.000} better than the rules"); Save(); }
            }
            Save(); return 0;
        }
    }
}
