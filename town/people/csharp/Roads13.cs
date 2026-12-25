// The streets as lanes, with the law in them: who has a light, a sign, the right of way. One file for the whole map, only read after loading.
// Map metres: x east, y SOUTH. Layout of out/roads.bin and how it is made: ../DRIVERS.md, ../lanes.py. Plain C# 9, no Unity types.
using System;
using System.IO;
using System.IO.Compression;
using System.Text;

namespace Amherst
{
    internal enum Rule13 : byte { None, Signal, Stop, AllWay, Yield, Driveway }
    /// One kind of vehicle. Mass, power, wheelbase and steering come from town/vehicles/specs.json, the manners are ours.
    internal struct Vehicle13 { public string name; public float length, width, wheelbase, acc, dec, hard, side, power, top, turn, share; }

    internal sealed class Roads13
    {
        public const int Version = 1; public const byte Lane = 0, Ahead = 1, Left = 2, Right = 3, Round = 4;
        // nodes
        public int nodes; public float[] nx, ny; public byte[] arms; public bool[] gate;
        // streets, one for each direction
        public int edges; public int[] from, to, lane0; public byte[] lanes, mph, rank, axis; public Rule13[] rule; public bool[] inferred, ring, school, service, oneWay; public ushort[] name; public short[] lamp; public float[] half; public int[] twin;
        // tracks: lanes, and the ways through the nodes that join them
        public int tracks; public byte[] kind; public int[] a, b, first, count; public float[] len, px, py, ps;      // lane: a street, b number from the middle; way: a lane before, b lane after
        public int[] outFirst, outList, inFirst, inList;                       // the ways that leave a lane, and that come into it
        public int[] bendFirst; public float[] bendS, bendR;                   // where a track bends: metres along it, radius
        // ways that touch: pairs of way c are touchFirst[c] .. touchFirst[c + 1] - 1
        public int[] touchFirst, touchWay; public float[] p0, p1, q0, q1; public bool[] merge, wide;      // wide: they only touch when one of the two is a long vehicle
        public int lamps; public float[] lampX, lampY;
        public int bays; public float[] bayX, bayY, bayH, bayS, baySide; public int[] bayLane;
        public int stops; public int[] stopLane; public float[] stopS; public int[] stopFirst;
        public Vehicle13[] vehicle; public int bus, bicycle, van, ambulance;
        // crossings for people, of one area (Crossings)
        public int cross; public float[] cax, cay, cbx, cby, cl; public short[] crossLamp; public int[] onFirst, onCross; public float[] onS, onU, bar, clearFrom; const int Cell = 16; int gw, gh; float gx, gy; int[] cellFirst, cellList;

        public static Roads13 Read(Stream stream)
        {
            var h = new BinaryReader(stream); if (h.ReadUInt32() != 0x4C333152 || h.ReadInt32() != Version) throw new InvalidDataException("roads.bin: other version");
            int size = h.ReadInt32(); var packed = h.ReadBytes(h.ReadInt32()); var all = new byte[size];
            using (var d = new DeflateStream(new MemoryStream(packed), CompressionMode.Decompress)) for (int at = 0; at < size;) { int n = d.Read(all, at, size - at); if (n <= 0) throw new InvalidDataException("roads.bin: cut short"); at += n; }
            var r = new BinaryReader(new MemoryStream(all)); var g = new Roads13();
            int N = g.nodes = r.ReadInt32(); g.nx = new float[N]; g.ny = new float[N]; g.arms = new byte[N]; g.gate = new bool[N];
            for (int i = 0; i < N; i++) { g.nx[i] = r.ReadInt32() * .01f; g.ny[i] = r.ReadInt32() * .01f; g.arms[i] = r.ReadByte(); g.gate[i] = r.ReadByte() != 0; }
            N = g.edges = r.ReadInt32(); g.from = new int[N]; g.to = new int[N]; g.lane0 = new int[N]; g.lanes = new byte[N]; g.mph = new byte[N]; g.rank = new byte[N]; g.axis = new byte[N]; g.rule = new Rule13[N]; g.inferred = new bool[N]; g.ring = new bool[N]; g.school = new bool[N]; g.service = new bool[N]; g.oneWay = new bool[N]; g.name = new ushort[N]; g.lamp = new short[N]; g.half = new float[N]; g.twin = new int[N];
            for (int i = 0; i < N; i++)
            {
                g.from[i] = r.ReadInt32(); g.to[i] = r.ReadInt32(); g.lane0[i] = r.ReadInt32(); g.lanes[i] = r.ReadByte(); g.mph[i] = r.ReadByte(); g.rank[i] = r.ReadByte(); g.rule[i] = (Rule13)r.ReadByte(); g.inferred[i] = r.ReadByte() != 0; g.axis[i] = r.ReadByte();
                int f = r.ReadByte(); g.ring[i] = (f & 1) != 0; g.school[i] = (f & 2) != 0; g.service[i] = (f & 4) != 0; g.oneWay[i] = (f & 8) != 0; g.name[i] = r.ReadUInt16(); g.lamp[i] = (short)(r.ReadUInt16() - 1); g.half[i] = r.ReadUInt16() * .01f; g.twin[i] = -1;
                if (i > 0 && !g.oneWay[i] && !g.oneWay[i - 1] && g.from[i] == g.to[i - 1] && g.to[i] == g.from[i - 1] && g.twin[i - 1] < 0) { g.twin[i] = i - 1; g.twin[i - 1] = i; }
            }
            N = g.tracks = r.ReadInt32(); g.kind = new byte[N]; g.a = new int[N]; g.b = new int[N]; g.first = new int[N]; g.count = new int[N]; g.len = new float[N]; long back = r.BaseStream.Position; int points = 0;
            for (int i = 0; i < N; i++) { g.kind[i] = r.ReadByte(); g.a[i] = r.ReadInt32(); g.b[i] = r.ReadInt32(); g.count[i] = r.ReadUInt16(); g.first[i] = points; points += g.count[i]; r.BaseStream.Position += 8 * g.count[i]; }
            g.px = new float[points]; g.py = new float[points]; g.ps = new float[points]; r.BaseStream.Position = back; g.bendFirst = new int[N + 1]; g.bendS = new float[points]; g.bendR = new float[points]; int bends = 0;
            for (int i = 0; i < N; i++)
            {
                r.BaseStream.Position += 11; int x = r.ReadInt32(), y = r.ReadInt32(), f = g.first[i]; float s = 0; g.px[f] = x * .01f; g.py[f] = y * .01f; g.bendFirst[i] = bends;
                for (int k = 1; k < g.count[i]; k++) { x += r.ReadInt32(); y += r.ReadInt32(); g.px[f + k] = x * .01f; g.py[f + k] = y * .01f; float dx = g.px[f + k] - g.px[f + k - 1], dy = g.py[f + k] - g.py[f + k - 1]; g.ps[f + k] = s += (float)Math.Sqrt(dx * dx + dy * dy); }
                g.len[i] = s;
                for (int k = 1; k + 1 < g.count[i]; k++)
                {
                    float ux = g.px[f + k] - g.px[f + k - 1], uy = g.py[f + k] - g.py[f + k - 1], vx = g.px[f + k + 1] - g.px[f + k], vy = g.py[f + k + 1] - g.py[f + k]; double turn = Math.Abs(Math.Atan2(ux * vy - uy * vx, ux * vx + uy * vy));
                    double way = Math.Max(g.kind[i] == Lane ? 5 : .5, (Math.Sqrt(ux * ux + uy * uy) + Math.Sqrt(vx * vx + vy * vy)) / 2); double radius = way / Math.Max(turn, 1e-4); if (radius < 130) { g.bendS[bends] = g.ps[f + k]; g.bendR[bends++] = (float)Math.Max(radius, g.kind[i] == Lane ? 5 : 6.5); }      // a driver cuts a corner a little: no turn is taken tighter than 6.5 m
                }
            }
            g.bendFirst[N] = bends; Array.Resize(ref g.bendS, bends); Array.Resize(ref g.bendR, bends);
            g.outFirst = new int[N + 1]; g.inFirst = new int[N + 1]; for (int i = 0; i < N; i++) if (g.kind[i] != Lane) { g.outFirst[g.a[i] + 1]++; g.inFirst[g.b[i] + 1]++; } for (int i = 0; i < N; i++) { g.outFirst[i + 1] += g.outFirst[i]; g.inFirst[i + 1] += g.inFirst[i]; }
            g.outList = new int[g.outFirst[N]]; g.inList = new int[g.inFirst[N]]; var o = new int[N]; var q = new int[N]; for (int i = 0; i < N; i++) if (g.kind[i] != Lane) { int A = g.a[i], B = g.b[i]; g.outList[g.outFirst[A] + o[A]++] = i; g.inList[g.inFirst[B] + q[B]++] = i; }
            int P = r.ReadInt32(); back = r.BaseStream.Position; g.touchFirst = new int[N + 1]; for (int i = 0; i < P; i++) { g.touchFirst[r.ReadInt32() + 1]++; g.touchFirst[r.ReadInt32() + 1]++; r.BaseStream.Position += 9; } for (int i = 0; i < N; i++) g.touchFirst[i + 1] += g.touchFirst[i];
            r.BaseStream.Position = back; Array.Clear(o, 0, N); g.touchWay = new int[2 * P]; g.p0 = new float[2 * P]; g.p1 = new float[2 * P]; g.q0 = new float[2 * P]; g.q1 = new float[2 * P]; g.merge = new bool[2 * P]; g.wide = new bool[2 * P];
            for (int i = 0; i < P; i++)
            {
                int c = r.ReadInt32(), d = r.ReadInt32(); float u0 = r.ReadUInt16() * .01f, u1 = r.ReadUInt16() * .01f, v0 = r.ReadUInt16() * .01f, v1 = r.ReadUInt16() * .01f; byte how = r.ReadByte(); bool same = (how & 1) != 0, wide = (how & 2) != 0;
                int k = g.touchFirst[c] + o[c]++; g.touchWay[k] = d; g.p0[k] = u0; g.p1[k] = u1; g.q0[k] = v0; g.q1[k] = v1; g.merge[k] = same; g.wide[k] = wide; k = g.touchFirst[d] + o[d]++; g.touchWay[k] = c; g.p0[k] = v0; g.p1[k] = v1; g.q0[k] = u0; g.q1[k] = u1; g.merge[k] = same; g.wide[k] = wide;
            }
            N = g.lamps = r.ReadInt32(); g.lampX = new float[N]; g.lampY = new float[N]; for (int i = 0; i < N; i++) { g.lampX[i] = r.ReadInt32() * .01f; g.lampY[i] = r.ReadInt32() * .01f; }
            N = g.bays = r.ReadInt32(); g.bayX = new float[N]; g.bayY = new float[N]; g.bayH = new float[N]; g.bayS = new float[N]; g.baySide = new float[N]; g.bayLane = new int[N];
            for (int i = 0; i < N; i++) { g.bayX[i] = r.ReadInt32() * .01f; g.bayY[i] = r.ReadInt32() * .01f; g.bayH[i] = r.ReadInt32() * .0001f; g.bayLane[i] = r.ReadInt32(); g.bayS[i] = r.ReadInt32() * .01f; g.baySide[i] = r.ReadInt32() * .01f; }
            N = g.stops = r.ReadInt32(); g.stopLane = new int[N]; g.stopS = new float[N]; for (int i = 0; i < N; i++) { g.stopLane[i] = r.ReadInt32(); g.stopS[i] = r.ReadInt32() * .01f; }
            N = r.ReadInt32(); g.vehicle = new Vehicle13[N];
            for (int i = 0; i < N; i++)
            {
                ref var v = ref g.vehicle[i]; v.name = Encoding.ASCII.GetString(r.ReadBytes(r.ReadByte())); v.length = r.ReadSingle(); v.width = r.ReadSingle(); v.wheelbase = r.ReadSingle(); v.acc = r.ReadSingle(); v.dec = r.ReadSingle(); v.hard = r.ReadSingle(); v.side = r.ReadSingle(); v.power = r.ReadSingle(); v.top = r.ReadSingle(); v.turn = r.ReadSingle(); v.share = r.ReadSingle();
                if (v.name == "bus") g.bus = i; if (v.name == "bicycle") g.bicycle = i; if (v.name == "van") g.van = i; if (v.name == "ambulance") g.ambulance = i;
            }
            g.bar = new float[g.tracks]; g.clearFrom = new float[g.tracks]; g.onFirst = new int[g.tracks + 1]; g.onCross = new int[0]; g.onS = g.onU = new float[0]; for (int i = 0; i < g.tracks; i++) g.bar[i] = Math.Max(g.len[i] - .5f, g.len[i] * .5f); return g;
        }
        public void At(int t, float s, out float x, out float y, out float dx, out float dy)
        {
            int f = first[t], n = count[t], lo = 0, hi = n - 1; while (hi - lo > 1) { int m = (lo + hi) >> 1; if (ps[f + m] <= s) lo = m; else hi = m; }
            dx = px[f + hi] - px[f + lo]; dy = py[f + hi] - py[f + lo]; float l = Math.Max(ps[f + hi] - ps[f + lo], 1e-4f); dx /= l; dy /= l; float q = s - ps[f + lo]; x = px[f + lo] + dx * q; y = py[f + lo] + dy * q;
        }
        public int LaneOf(int t) { return kind[t] == Lane ? t : b[t]; }

        /// Metres to the kerb, from (x, y) towards (dx, dy), at most 4.
        static float Free(Area13 g, float x, float y, float dx, float dy) { float r = 0; while (r < 4 && g.KindAt(x + dx * r, y + dy * r) == Area13.Street) r += .2f; return r; }
        /// The middle of a street in the map is not always the middle of what is paved: lanes that come nearer than 1.5 m to a kerb move away from it, if there is room.
        void Kerbs(Area13 g)
        {
            float x1 = g.x0 + g.w * .5f - 2, y1 = g.y0 + g.h * .5f - 2; var move = new float[4096];
            for (int t = 0; t < tracks; t++)
            {
                int f = first[t], n = count[t], e = a[LaneOf(t)]; if (n > move.Length || service[e]) continue; float cap = lanes[e] == 1 && !oneWay[e] ? .5f : lanes[e] > 1 ? .4f : 1; bool any = false;
                for (int k = 0; k < n; k++)
                {
                    move[k] = 0; float x = px[f + k], y = py[f + k]; if (x < g.x0 + 2 || y < g.y0 + 2 || x > x1 || y > y1) continue; int p = f + Math.Max(k - 1, 0), q = f + Math.Min(k + 1, n - 1); float dx = px[q] - px[p], dy = py[q] - py[p], l = (float)Math.Sqrt(dx * dx + dy * dy); if (l < 1e-3f) continue; dx /= l; dy /= l;
                    float r = Free(g, x, y, -dy, dx), u = Free(g, x, y, dy, -dx); if (r < 1.5f && u > r) move[k] = -Math.Min(Math.Min(1.5f - r, (u - r) / 2), cap); else if (u < 1.5f && r > u) move[k] = Math.Min(Math.Min(1.5f - u, (r - u) / 2), cap); any |= move[k] != 0;
                }
                if (!any) continue; float ox = px[f], oy = py[f];
                for (int k = 0; k < n; k++) { int q = f + Math.Min(k + 1, n - 1); float dx = k + 1 < n ? px[q] - px[f + k] : px[f + k] - ox, dy = k + 1 < n ? py[q] - py[f + k] : py[f + k] - oy, l = Math.Max((float)Math.Sqrt(dx * dx + dy * dy), 1e-3f), m = k > 0 && k + 1 < n ? (move[k - 1] + move[k] + move[k + 1]) / 3 : move[k]; ox = px[f + k]; oy = py[f + k]; px[f + k] += -dy / l * m; py[f + k] += dx / l * m; }
            }
        }

        /// The crossings of the area the player is in: where each lane passes one, and where cars wait in front of it. On a background thread, once.
        public void Crossings(Area13 g)
        {
            Kerbs(g);
            int n = 0; for (int i = 0; i < g.links; i++) if (g.linkKind[i] == Area13.Cross) n += g.linkCount[i] + 1; cross = n; cax = new float[n]; cay = new float[n]; cbx = new float[n]; cby = new float[n]; cl = new float[n]; crossLamp = new short[n]; n = 0;
            for (int i = 0; i < g.links; i++)
            {
                if (g.linkKind[i] != Area13.Cross) continue; double x = g.nx[g.linkA[i]], y = g.ny[g.linkA[i]];
                for (int k = 0; k <= g.linkCount[i]; k++) { double u = k < g.linkCount[i] ? g.bendX[g.linkFirst[i] + k] : g.nx[g.linkB[i]], v = k < g.linkCount[i] ? g.bendY[g.linkFirst[i] + k] : g.ny[g.linkB[i]]; cax[n] = (float)x; cay[n] = (float)y; cbx[n] = (float)u; cby[n] = (float)v; crossLamp[n] = -1; cl[n++] = Math.Max((float)Area13.Far(u - x, v - y), .1f); x = u; y = v; }
            }
            gx = g.x0 - 40; gy = g.y0 - 40; gw = (int)((g.w * .5f + 80) / Cell) + 1; gh = (int)((g.h * .5f + 80) / Cell) + 1; var fill = new int[gw * gh + 1];
            for (int pass = 0; pass < 2; pass++)
            {
                if (pass == 1) { for (int i = 0; i < gw * gh; i++) fill[i + 1] += fill[i]; cellFirst = (int[])fill.Clone(); cellList = new int[fill[gw * gh]]; }
                for (int c = 0; c < cross; c++) for (int j = (int)((Math.Min(cay[c], cby[c]) - 4 - gy) / Cell); j <= (int)((Math.Max(cay[c], cby[c]) + 4 - gy) / Cell); j++) for (int i = (int)((Math.Min(cax[c], cbx[c]) - 4 - gx) / Cell); i <= (int)((Math.Max(cax[c], cbx[c]) + 4 - gx) / Cell); i++)
                        { if (i < 0 || j < 0 || i >= gw || j >= gh) continue; int q = j * gw + i; if (pass == 0) fill[q + 1]++; else cellList[fill[q]++] = c; }
            }
            onFirst = new int[tracks + 1]; int m = 0; int[] oc = new int[4096]; float[] os = new float[4096], ou = new float[4096];
            for (int t = 0; t < tracks; t++)
            {
                onFirst[t] = m; int start = m;
                for (int k = first[t]; k + 1 < first[t] + count[t]; k++)
                {
                    float x0 = px[k], y0 = py[k], dx = px[k + 1] - x0, dy = py[k + 1] - y0; if (Math.Max(x0, px[k + 1]) < gx || Math.Min(x0, px[k + 1]) > gx + gw * Cell || Math.Max(y0, py[k + 1]) < gy || Math.Min(y0, py[k + 1]) > gy + gh * Cell) continue;
                    for (int c = 0; c < cross; c++)
                    {
                        float ex = cbx[c] - cax[c], ey = cby[c] - cay[c], det = dx * ey - dy * ex, qx = cax[c] - x0, qy = cay[c] - y0; if (Math.Abs(det) < 1e-5f) continue; float f = (qx * ey - qy * ex) / det, u = (qx * dy - qy * dx) / det; if (f < 0 || f >= 1 || u < -.02f || u > 1.02f) continue;
                        float sin = Math.Abs(det) / ((float)Math.Sqrt(dx * dx + dy * dy) * cl[c]); if (sin < .35f) continue;
                        if (m == oc.Length) { Array.Resize(ref oc, 2 * m); Array.Resize(ref os, 2 * m); Array.Resize(ref ou, 2 * m); } int at = m++; float s = ps[k] + f * (ps[k + 1] - ps[k]); while (at > start && os[at - 1] > s) { os[at] = os[at - 1]; oc[at] = oc[at - 1]; ou[at] = ou[at - 1]; at--; } os[at] = s; oc[at] = c; ou[at] = u * cl[c];
                    }
                }
            }
            onFirst[tracks] = m; onCross = oc; onS = os; onU = ou;
            // cars wait 1.2 m before the crossing (c. 89 s. 9: at the line, or before the crosswalk), also when it lies just inside the junction
            for (int t = 0; t < tracks; t++)
            {
                if (kind[t] != Lane) continue; float line = Math.Max(len[t] - .5f, len[t] * .5f); for (int k = onFirst[t]; k < onFirst[t + 1]; k++) if (onS[k] > len[t] - 9 && onS[k] - Reach < line) { line = onS[k] - Reach; }
                for (int k = outFirst[t]; k < outFirst[t + 1]; k++) { int w = outList[k]; if (onFirst[w] < onFirst[w + 1] && onS[onFirst[w]] < 2.6f) line = Math.Min(line, len[t] + onS[onFirst[w]] - Reach); }
                bar[t] = Math.Max(line, Math.Min(len[t] * .3f, 2)); clearFrom[t] = 0; for (int k = onFirst[t]; k < onFirst[t + 1]; k++) if (onS[k] < 11 && onS[k] < bar[t]) clearFrom[t] = onS[k] + Broad;
                int e = a[t]; if (lamp[e] >= 0) for (int k = onFirst[t]; k < onFirst[t + 1]; k++) if (onS[k] > len[t] - 14) crossLamp[onCross[k]] = lamp[e];
            }
        }
        // ---- signposts: for each goal, which way to take out of every lane. A driver reads one byte at each junction instead of searching for a way.
        public int goals; public int[] goalLane, goalBay; public float[] goalS; public byte[][] sign; public int gates, bayGoals; public const byte NoWay = 255, ToLeft = 254, ToRight = 253;
        /// Goals: every way out of the map, every street with bays in the area, and `far` places all over town. About a second; on a background thread, once.
        public void Signposts(Area13 g, uint seed = 1, int far = 48)
        {
            var lane = new int[edges]; var bay = new int[edges]; var at = new float[edges]; int n = 0; for (int e = 0; e < edges; e++) if (gate[to[e]]) { int t = lane0[e] + lanes[e] - 1; lane[n] = t; at[n] = len[t] - 1; bay[n++] = -1; }
            gates = n; for (int b = 0; b < bays; b++) { if (bayX[b] < g.x0 || bayY[b] < g.y0 || bayX[b] > g.x0 + g.w * .5f || bayY[b] > g.y0 + g.h * .5f) continue; bool had = false; for (int k = gates; k < n; k++) had |= lane[k] == bayLane[b]; if (had) continue; lane[n] = bayLane[b]; at[n] = bayS[b]; bay[n++] = b; }
            bayGoals = n - gates; for (uint tries = 0; tries < 4000 && far > 0; tries++) { int e = (int)(Dice13.Rnd(seed, 77, tries) * edges); if (rank[e] > 4 || rank[e] == 0 && Dice13.Rnd(seed, 78, tries) < .8 || len[lane0[e]] < 25) continue; int t = lane0[e] + lanes[e] - 1; lane[n] = t; at[n] = len[t] * .6f; bay[n++] = -1; far--; }
            goals = n; goalLane = new int[n]; goalS = new float[n]; goalBay = new int[n]; sign = new byte[n][]; int last = 0; for (int t = 0; t < tracks; t++) if (kind[t] == Lane) last = t + 1; var time = new float[last]; var heapF = new float[1 << 18]; var heapT = new int[1 << 18];
            for (int q = 0; q < n; q++)
            {
                goalLane[q] = lane[q]; goalS[q] = at[q]; goalBay[q] = bay[q]; var next = sign[q] = new byte[last]; for (int t = 0; t < last; t++) { next[t] = NoWay; time[t] = 1e9f; } int heap = 0; time[lane[q]] = 0; Push(heapF, heapT, ref heap, 0, lane[q]);
                while (heap > 0)
                {
                    float now = heapF[0]; int u = Pop(heapF, heapT, ref heap); if (now > time[u]) continue; int f = a[u]; float drive = len[u] / Math.Max(2, Math.Min(mph[f] * .447f, 25) * .9f);
                    for (int k = inFirst[u]; k < inFirst[u + 1]; k++)
                    {
                        int c = inList[k], t = a[c], e = a[t]; byte turn = kind[c]; Rule13 r = rule[e]; float w = now + drive + (turn == Left ? 5 : turn == Right ? 2 : turn == Round ? 45 : 0); if (touchFirst[c + 1] > touchFirst[c]) w += r == Rule13.Signal ? 12 : r == Rule13.Stop || r == Rule13.AllWay ? 6 : r == Rule13.Driveway ? 7 : r == Rule13.Yield ? 3 : .5f; if (service[f] && !service[e]) w += 12;
                        if (w >= time[t]) continue; time[t] = w; int o = outFirst[t]; while (outList[o] != c) o++; next[t] = (byte)(o - outFirst[t]); Push(heapF, heapT, ref heap, w, t);
                    }
                    if (lanes[f] > 1 && len[u] > 32) for (int side = -1; side <= 1; side += 2) { int o = b[u] + side; if (o < 0 || o >= lanes[f] || now + 2.5f >= time[u + side]) continue; time[u + side] = now + 2.5f; next[u + side] = side < 0 ? ToRight : ToLeft; Push(heapF, heapT, ref heap, now + 2.5f, u + side); }
                }
            }
        }
        static void Push(float[] F, int[] T, ref int heap, float f, int t) { if (heap >= F.Length) return; int i = heap++; while (i > 0) { int p = (i - 1) >> 1; if (F[p] <= f) break; F[i] = F[p]; T[i] = T[p]; i = p; } F[i] = f; T[i] = t; }
        static int Pop(float[] F, int[] T, ref int heap) { int top = T[0]; heap--; if (heap > 0) { float f = F[heap]; int t = T[heap], i = 0; while (true) { int c = 2 * i + 1; if (c >= heap) break; if (c + 1 < heap && F[c + 1] < F[c]) c++; if (F[c] >= f) break; F[i] = F[c]; T[i] = T[c]; i = c; } F[i] = f; T[i] = t; } return top; }
        public const float Broad = 1.6f, Reach = 2.8f;                         // half a crossing; the bumper's place before its middle
        /// Crossings near a point: list[first .. last - 1].
        public int[] Near(float x, float y, out int f, out int l) { int i = (int)((x - gx) / Cell), j = (int)((y - gy) / Cell); if (cellFirst == null || x < gx || y < gy || i >= gw || j >= gh) { f = l = 0; return onCross; } f = cellFirst[j * gw + i]; l = cellFirst[j * gw + i + 1]; return cellList; }
    }
}
