// People who have somewhere to go: data, distance fields, ways, the day, the steps. Plain C# 9, no Unity types.
// Map metres: x east, y SOUTH. Angles in radians, 0 east, growing towards south; right of a walker is heading + 90 degrees.
// How to use it, the file layouts and the numbers: ../INTEGRATE.md. The same thing in Python: life.py, sim.py, port.py.
// After the constructor nothing here allocates memory. Nothing is static except constants.
using System;
using System.IO;
using System.IO.Compression;
using System.Text;

namespace Amherst
{
    internal enum Role13 : byte { Walker, Driver }
    /// What somebody is about to do, for the others to read.
    internal enum Intent13 : byte { Go, Wait, StepOut, Cross, Yield, TurnLeft, TurnRight, Stop, Park, MyTurn }
    internal enum Pose13 : byte { Walk, Jog, Wait, Chat, Sit, Phone }

    /// One person or one car. Both kinds share this record.
    internal struct Mover13
    {
        public float x, y, heading, speed, length, width;
        public int id;                  // people: party * 4 + member; cars: the owner's number
        public Role13 role;
        public Intent13 intent;
        public bool here;
    }

    /// Everybody who moves: people in 0..95, cars in 96..159. `before` is the last step, `now` the current one; draw between the two.
    internal sealed class World13
    {
        public const int People = 96, Cars = 64, All = People + Cars;
        public readonly Mover13[] now = new Mover13[All], before = new Mover13[All];
        public World13()
        {
            for (int i = 0; i < All; i++) { now[i].role = i < People ? Role13.Walker : Role13.Driver; now[i].length = i < People ? .5f : 4.8f; now[i].width = i < People ? .5f : 1.8f; before[i] = now[i]; }
        }
        /// The owner's cars, before each step. slot 0..63.
        public void Car(int slot, float x, float y, float heading, float speed, Intent13 intent = Intent13.Go, int id = 0)
        {
            int k = People + slot; bool fresh = !now[k].here; before[k] = now[k];
            now[k].x = x; now[k].y = y; now[k].heading = heading; now[k].speed = speed; now[k].intent = intent; now[k].id = id; now[k].here = true;
            if (fresh) before[k] = now[k];
        }
        public void NoCar(int slot) { now[People + slot].here = false; }
    }

    /// Repeatable chance: a hash of a few whole numbers. Hash(Hash(Start, a), b) ... then Chance.
    internal static class Dice13
    {
        public const uint Start = 2166136261;
        public static uint Hash(uint x, uint k) { unchecked { x = (x ^ k) * 16777619; return x ^ (x >> 15); } }
        public static uint Mix(uint x) { unchecked { x *= 2246822519; x ^= x >> 13; x *= 3266489917; return x ^ (x >> 16); } }
        public static double Chance(uint x) { return Mix(x) / 4294967296.0; }
        public static double Rnd(uint a, uint b) { return Chance(Hash(Hash(Start, a), b)); }
        public static double Rnd80(uint key) { return Rnd(key, 80); }
        public static double Rnd(uint a, uint b, uint c) { return Chance(Hash(Hash(Hash(Start, a), b), c)); }
    }

    /// What is the same everywhere: kinds of people and places, the numbers of the rules, the network. Read it on any thread.
    internal sealed class Habits13
    {
        public const int Version = 1;
        public int groups, types, kinds;
        public double[] again; public string[] typeName, kindName; public byte[] group;
        public double[] pace, spread, grass, stop, far, likes;
        public float need, look, bend, creep, gapk, tau, gain, wall, wallk, slow, right, brake;
        public float late, early, line, kerb;
        public int[] sizes; public float[][] weight, bias;
        public int bench, bus, edge, hall, home, dorm, car, office, civic, cafe, shop, bank, library;
        public int student, friends, worker, jogger, dog;

        public static Habits13 Read(Stream stream)
        {
            var r = new BinaryReader(stream); var h = new Habits13();
            if (r.ReadUInt32() != 0x4C333150 || r.ReadInt32() != Version) throw new InvalidDataException("people-life.bin: other version");
            h.groups = r.ReadInt32(); h.again = Area13.Doubles(r, h.groups);
            h.types = r.ReadInt32(); h.typeName = new string[h.types]; h.group = new byte[h.types];
            for (int i = 0; i < h.types; i++) { h.typeName[i] = Text(r); h.group[i] = r.ReadByte(); }
            int n = h.kinds = r.ReadInt32(); h.kindName = new string[n]; h.pace = new double[n]; h.spread = new double[n]; h.grass = new double[n]; h.stop = new double[n]; h.far = new double[n]; h.likes = new double[n * h.types];
            for (int i = 0; i < n; i++)
            {
                h.kindName[i] = Text(r); h.pace[i] = r.ReadDouble(); h.spread[i] = r.ReadDouble(); h.grass[i] = r.ReadDouble(); h.stop[i] = r.ReadDouble(); h.far[i] = r.ReadDouble();
                for (int t = 0; t < h.types; t++) h.likes[i * h.types + t] = r.ReadDouble();
            }
            var f = Area13.Floats(r, r.ReadInt32());
            h.need = f[0]; h.look = f[1]; h.bend = f[2]; h.creep = f[3]; h.gapk = f[4]; h.tau = f[5]; h.gain = f[6]; h.wall = f[7]; h.wallk = f[8]; h.slow = f[9]; h.right = f[10]; h.brake = f[11];
            f = Area13.Floats(r, r.ReadInt32()); h.late = f[0]; h.early = f[1]; h.line = f[2]; h.kerb = f[3];
            h.sizes = new int[r.ReadInt32()]; for (int i = 0; i < h.sizes.Length; i++) h.sizes[i] = r.ReadInt32();
            h.weight = new float[h.sizes.Length - 1][]; h.bias = new float[h.sizes.Length - 1][];
            for (int i = 0; i + 1 < h.sizes.Length; i++) { h.weight[i] = Area13.Floats(r, h.sizes[i] * h.sizes[i + 1]); h.bias[i] = Area13.Floats(r, h.sizes[i + 1]); }
            h.bench = h.Type("bench"); h.bus = h.Type("bus"); h.edge = h.Type("edge"); h.hall = h.Type("hall"); h.home = h.Type("home"); h.dorm = h.Type("dorm"); h.car = h.Type("car"); h.office = h.Type("office"); h.civic = h.Type("civic"); h.cafe = h.Type("cafe"); h.shop = h.Type("shop"); h.bank = h.Type("bank"); h.library = h.Type("library");
            h.student = h.Kind("student"); h.friends = h.Kind("friends"); h.worker = h.Kind("worker"); h.jogger = h.Kind("jogger"); h.dog = h.Kind("dog");
            return h;
        }
        static string Text(BinaryReader r) { return Encoding.ASCII.GetString(r.ReadBytes(r.ReadByte())); }
        int Type(string s) { return Array.IndexOf(typeName, s); }
        int Kind(string s) { return Array.IndexOf(kindName, s); }
    }

    /// One area: ground, distance fields, walking graph, places. Read and Fields may run on any thread; afterwards it is only read.
    internal sealed class Area13
    {
        public const int Walk = 0, Verge = 1, Lot = 2, Cross = 3, Door = 4, Grass = 5;
        public const int Building = 1, Street = 2;
        public int w, h; public float x0, y0; public byte[] kind;           // kind: low 3 bits, 8 = a real walk or path
        public byte[] wallField, streetField;                               // squared distance to the nearest marked cell, in cells, at most 144
        public readonly float[] metres = new float[145];                    // ... and that as metres
        public double[] cost;
        public int nodes, links, points; public double[] nx, ny;
        public int[] linkA, linkB, linkFirst, linkCount; public byte[] linkKind; public float[] linkHalf; public double[] linkLength, bendX, bendY;
        public int[] adjFirst, adjLink;                                     // links at node n: adjLink[adjFirst[n] .. adjFirst[n+1]-1]
        public double[] open, close, pull, stayMin, stayMax;                // per type
        public int places; public byte[] type; public double[] px, py, face, size; public int[] node;
        public int[] byFirst, byType;                                       // places of type t: byType[byFirst[t] .. byFirst[t+1]-1]
        public int mixes; public byte[] mixKind; public double[] mixUpTo;

        public static double[] Doubles(BinaryReader r, int n) { var a = new double[n]; for (int i = 0; i < n; i++) a[i] = r.ReadDouble(); return a; }
        public static float[] Floats(BinaryReader r, int n) { var a = new float[n]; for (int i = 0; i < n; i++) a[i] = r.ReadSingle(); return a; }

        public static Area13 Read(Stream stream, Habits13 habits)
        {
            var r = new BinaryReader(stream); var a = new Area13();
            if (r.ReadUInt32() != 0x41333150 || r.ReadInt32() != Habits13.Version) throw new InvalidDataException("people area: other version");
            a.w = r.ReadInt32(); a.h = r.ReadInt32(); a.x0 = r.ReadSingle(); a.y0 = r.ReadSingle();
            var packed = r.ReadBytes(r.ReadInt32()); a.kind = new byte[a.w * a.h];
            using (var d = new DeflateStream(new MemoryStream(packed), CompressionMode.Decompress)) for (int at = 0; at < a.kind.Length;) { int n = d.Read(a.kind, at, a.kind.Length - at); if (n <= 0) throw new InvalidDataException("people area: short ground"); at += n; }
            for (int i = 0; i < a.metres.Length; i++) a.metres[i] = Math.Min((float)Math.Sqrt(i) * .5f, 6);
            a.cost = Doubles(r, 6);
            a.nodes = r.ReadInt32(); a.nx = new double[a.nodes]; a.ny = new double[a.nodes];
            for (int i = 0; i < a.nodes; i++) { a.nx[i] = r.ReadInt32() / 100.0; a.ny[i] = r.ReadInt32() / 100.0; }
            int m = a.links = r.ReadInt32(); a.linkA = new int[m]; a.linkB = new int[m]; a.linkFirst = new int[m]; a.linkCount = new int[m]; a.linkKind = new byte[m]; a.linkHalf = new float[m]; a.linkLength = new double[m];
            a.bendX = new double[4096]; a.bendY = new double[4096]; a.adjFirst = new int[a.nodes + 1]; a.adjLink = new int[2 * m];
            for (int i = 0; i < m; i++)
            {
                int A = a.linkA[i] = r.ReadInt32(), B = a.linkB[i] = r.ReadInt32(); a.linkKind[i] = r.ReadByte(); a.linkHalf[i] = r.ReadSingle(); int n = a.linkCount[i] = r.ReadInt32(); a.linkFirst[i] = a.points;
                while (a.points + n > a.bendX.Length) { Array.Resize(ref a.bendX, a.bendX.Length * 2); Array.Resize(ref a.bendY, a.bendY.Length * 2); }
                double x = a.nx[A], y = a.ny[A], sum = 0;
                for (int k = 0; k < n; k++) { double u = r.ReadInt32() / 100.0, v = r.ReadInt32() / 100.0; a.bendX[a.points] = u; a.bendY[a.points++] = v; sum += Far(u - x, v - y); x = u; y = v; }
                a.linkLength[i] = sum + Far(a.nx[B] - x, a.ny[B] - y); a.adjFirst[A]++; a.adjFirst[B]++;
            }
            int at0 = 0; for (int i = 0; i <= a.nodes; i++) { int n = a.adjFirst[i]; a.adjFirst[i] = at0; at0 += n; }
            var fill = new int[a.nodes]; for (int i = 0; i < m; i++) { a.adjLink[a.adjFirst[a.linkA[i]] + fill[a.linkA[i]]++] = i; a.adjLink[a.adjFirst[a.linkB[i]] + fill[a.linkB[i]]++] = i; }
            int t = habits.types; a.open = new double[t]; a.close = new double[t]; a.pull = new double[t * 8]; a.stayMin = new double[t]; a.stayMax = new double[t];
            for (int i = 0; i < t; i++) { a.open[i] = r.ReadDouble(); a.close[i] = r.ReadDouble(); for (int k = 0; k < 8; k++) a.pull[i * 8 + k] = r.ReadDouble(); a.stayMin[i] = r.ReadDouble(); a.stayMax[i] = r.ReadDouble(); }
            int p = a.places = r.ReadInt32(); a.type = new byte[p]; a.px = new double[p]; a.py = new double[p]; a.node = new int[p]; a.face = new double[p]; a.size = new double[p];
            for (int i = 0; i < p; i++) { a.type[i] = r.ReadByte(); a.px[i] = r.ReadInt32() / 100.0; a.py[i] = r.ReadInt32() / 100.0; a.node[i] = r.ReadInt32(); a.face[i] = r.ReadDouble(); a.size[i] = r.ReadDouble(); }
            a.byFirst = new int[t + 1]; a.byType = new int[p]; int o = 0; for (int i = 0; i < t; i++) { a.byFirst[i] = o; for (int k = 0; k < p; k++) if (a.type[k] == i) a.byType[o++] = k; }
            a.byFirst[t] = o;
            a.mixes = r.ReadInt32(); a.mixKind = new byte[a.mixes]; a.mixUpTo = new double[a.mixes]; double c = 0;
            for (int i = 0; i < a.mixes; i++) { a.mixKind[i] = r.ReadByte(); a.mixUpTo[i] = c += r.ReadDouble(); }
            return a;
        }
        public static double Far(double x, double y) { return Math.Sqrt(x * x + y * y); }

        /// The two distance fields. xy: the game's own lamps, trees and benches (x, y, x, y ...). About 0.1 s; do it on a background thread, once.
        public void Fields(float[] xy, int count)
        {
            var mark = new byte[w * h]; streetField = Reach(mark, Street, null, 0); wallField = Reach(mark, Building, xy, count);
        }
        byte[] Reach(byte[] near, int what, float[] xy, int count)
        {
            const int Far13 = 13; var field = new byte[w * h];
            for (int i = 0; i < near.Length; i++) near[i] = (kind[i] & 7) == what ? (byte)0 : (byte)Far13;
            for (int i = 0; i < count; i++) { int c = (int)((xy[2 * i] - x0) * 2), r = (int)((xy[2 * i + 1] - y0) * 2); if (c >= 0 && r >= 0 && c < w && r < h) near[r * w + c] = 0; }
            for (int i = w; i < near.Length; i++) if (near[i - w] + 1 < near[i]) near[i] = (byte)(near[i - w] + 1);
            for (int i = near.Length - 1 - w; i >= 0; i--) if (near[i + w] + 1 < near[i]) near[i] = (byte)(near[i + w] + 1);
            for (int r = 0; r < h; r++)
                for (int c = 0, i = r * w; c < w; c++, i++)
                {
                    int best = near[i] * near[i]; if (near[i] == Far13) best = 144;
                    int lo = Math.Max(-c, -12), hi = Math.Min(w - 1 - c, 12);
                    for (int k = lo; k <= hi; k++) { int n = near[i + k]; if (n < Far13) { n = n * n + k * k; if (n < best) best = n; } }
                    field[i] = (byte)Math.Min(best, 144);
                }
            return field;
        }
        public int Cell(float x, float y)
        {
            int c = (int)((x - x0) * 2), r = (int)((y - y0) * 2);
            if (c < 0) c = 0; else if (c >= w) c = w - 1; if (r < 0) r = 0; else if (r >= h) r = h - 1; return r * w + c;
        }
        public int KindAt(float x, float y) { return kind[Cell(x, y)] & 7; }
        /// A field between the cell centres.
        public float Soft(byte[] field, float x, float y)
        {
            float u = (x - x0) * 2 - .5f, v = (y - y0) * 2 - .5f; int c = (int)Math.Floor(u), r = (int)Math.Floor(v);
            if (c < 0) c = 0; else if (c > w - 2) c = w - 2; if (r < 0) r = 0; else if (r > h - 2) r = h - 2;
            float a = u - c, b = v - r; if (a < 0) a = 0; else if (a > 1) a = 1; if (b < 0) b = 0; else if (b > 1) b = 1; int i = r * w + c;
            return (metres[field[i]] * (1 - a) + metres[field[i + 1]] * a) * (1 - b) + (metres[field[i + w]] * (1 - a) + metres[field[i + w + 1]] * a) * b;
        }
    }

    /// Lists of different lengths for many owners without asking for memory: blocks out of one pool.
    internal sealed class Blocks13
    {
        public readonly int shift, mask, per; public readonly ushort[] table; readonly int[] next; int free; public int left;
        public Blocks13(int owners, int most, int shift, int blocks)
        {
            this.shift = shift; mask = (1 << shift) - 1; per = (most + mask) >> shift; table = new ushort[owners * per]; next = new int[blocks]; left = blocks;
            for (int i = 0; i < blocks; i++) next[i] = i + 1 < blocks ? i + 1 : -1;
        }
        public int At(int owner, int k) { return (table[owner * per + (k >> shift)] << shift) | (k & mask); }
        public int Need(int n) { return (n + mask) >> shift; }
        /// Change the length of an owner's list from `had` to `n`; false if the pool is empty (then the list is empty).
        public bool Size(int owner, int had, int n)
        {
            int a = Need(had), b = Need(n), o = owner * per;
            if (b > a && b - a > left) { for (int i = 0; i < a; i++) Free(table[o + i]); return false; }
            for (int i = b; i < a; i++) Free(table[o + i]);
            for (int i = a; i < b; i++) { table[o + i] = (ushort)free; free = next[free]; left--; }
            return true;
        }
        void Free(int b) { next[b] = free; free = b; left++; }
    }

    internal enum State13 : byte { Inside, Walk, Stay }

    /// One person or a few friends who go together.
    internal struct Party13
    {
        public byte kind, n; public State13 state; public Pose13 note; public bool planning, body, born;
        public double pace, until, pause, chat;
        public uint key; public int home, work, place, goal, then, trip, ver, rn, linkN, seenN;       // goal -1: no way
        public float s; public int b0, b1, b2;                                                       // metres along the way; slots of the bodies
    }

    internal sealed class People13Core
    {
        public const int N = World13.People, Inputs = 76, LongestWay = 2304, WayLimit = 2200;
        const float DT = .1f, Pi = 3.14159265f;
        public readonly World13 world = new World13();
        public readonly Area13 area; public readonly Habits13 habits;
        public bool useNetwork;                                     // off: the simple rules
        public float focusX, focusY, radius = 115;                  // where the player is
        public int tick;

        // ---- the day
        public readonly Party13[] party; readonly double[] last; readonly int[] seen; readonly int[] taken; readonly uint seed;
        public double now;                                          // the town's clock, minutes
        public long second;                                         // real seconds since midnight of the first day
        readonly double[] want, weightOf;
        // ways: a point every metre, for every party that walks
        public readonly Blocks13 wayPool, linkPool; public readonly float[] wx, wy, wh; public readonly byte[] wk; public readonly short[] wcs, wce; readonly ushort[] wl;
        public int trips, plans, lost;

        public People13Core(Area13 area, Habits13 habits, uint seed, double hour, int crowd = 2400)
        {
            this.area = area; this.habits = habits; this.seed = seed; now = hour * 60; second = (long)Math.Round(hour * 3600);
            party = new Party13[crowd]; last = new double[crowd * habits.groups]; seen = new int[crowd * 8]; taken = new int[area.places]; want = new double[habits.types]; weightOf = new double[area.places];
            int blocks = Math.Max(crowd * 5 / 2, 600); wayPool = new Blocks13(crowd, LongestWay, 6, blocks); wx = new float[blocks * 64]; wy = new float[blocks * 64]; wh = new float[blocks * 64]; wk = new byte[blocks * 64]; wcs = new short[blocks * 64]; wce = new short[blocks * 64];
            linkPool = new Blocks13(crowd, 2048, 5, crowd * 4 + 64); wl = new ushort[(crowd * 4 + 64) * 32];
            tag = new int[crowd]; endNode = new int[crowd]; offNode = new int[crowd]; offLink = new int[crowd]; endLink = new int[crowd]; offX = new float[crowd]; offY = new float[crowd]; endX = new float[crowd]; endY = new float[crowd];
            queue = new int[crowd]; askTo = new int[crowd]; askA = new int[crowd]; askVia1 = new int[crowd]; askVia2 = new int[crowd]; askBan = new int[crowd]; askLinks = new int[crowd]; askTurn = new bool[crowd]; askAt = new float[crowd];
            best = new double[area.nodes]; from = new int[area.nodes]; by = new int[area.nodes]; seenAt = new int[area.nodes]; done = new int[area.nodes]; heapF = new double[area.links * 2 + 16]; heapN = new int[area.links * 2 + 16]; linkOld = new int[area.links]; linkUsed = new byte[area.links]; usedList = new int[area.links];
            int m = 0; foreach (int v in habits.sizes) m = Math.Max(m, v); layerA = new float[m]; layerB = new float[m];
            if (habits.sizes[0] != Inputs || habits.sizes[habits.sizes.Length - 1] != 3) throw new InvalidDataException("people-life.bin: other network");
            Start();
        }
        /// Everybody anew at the present `now`. The constructor does it; call it again when the clock jumps by more than some minutes. About 0.3 s.
        public void Start()
        {
            var h = habits; for (int i = 0; i < N; i++) { bodyOf[i] = -1; world.now[i].here = false; pend[i] = false; }
            for (int i = 0; i < taken.Length; i++) taken[i] = -1; Array.Clear(tag, 0, tag.Length); gotInCount = 0;
            queueN = 0; planOf = -1; startAgain = true;
            for (int i = 0; i < party.Length; i++) { if (party[i].rn > 0) wayPool.Size(i, party[i].rn, 0); if (party[i].linkN > 0) linkPool.Size(i, party[i].linkN, 0); party[i] = default; party[i].goal = -1; }
            for (int i = 0; i < party.Length; i++)
            {
                ref var p = ref party[i]; uint u = (uint)i;
                double r = Dice13.Rnd(seed, u, 1) * area.mixUpTo[area.mixes - 1]; int k = 0; while (k < area.mixes - 1 && area.mixUpTo[k] < r) k++;
                p.kind = area.mixKind[k]; k = p.kind; p.n = (byte)(k != h.friends ? 1 : Dice13.Rnd(seed, u, 2) < .3 ? 3 : 2);
                p.pace = h.pace[k] + h.spread[k] * (Dice13.Rnd(seed, u, 3) + Dice13.Rnd(seed, u, 4) + Dice13.Rnd(seed, u, 5) - 1.5) * 2;
                p.then = -1; p.goal = -1; p.chat = -1e9; p.pause = -1; p.key = Dice13.Mix(Dice13.Hash(Dice13.Hash(Dice13.Start, seed), u));
                bool young = k == h.student || k == h.friends;
                p.home = Among(Dice13.Mix(Dice13.Hash(Dice13.Hash(Dice13.Hash(Dice13.Start, seed), u), 6)), young ? h.dorm : h.home, young ? h.home : h.edge, young ? h.edge : h.car);
                p.work = Among(Dice13.Mix(Dice13.Hash(Dice13.Hash(Dice13.Hash(Dice13.Start, seed), u), 7)), h.office, h.civic, h.hall);
                for (int g = 0; g < h.groups; g++) last[i * h.groups + g] = now - h.again[g] * 1.6 * Dice13.Rnd(seed, u, (uint)(20 + g));
                p.place = Pick(i, true, false, 0, 0); p.state = State13.Inside; p.until = now + Stay(i, p.place) * Dice13.Rnd(seed, u, 9);
                if (Dice13.Rnd(seed, u, 10) < .32)
                {
                    Leave(i); Plan(int.MaxValue); p.born = false;
                    if (p.goal >= 0) p.s = (float)(Dice13.Rnd(seed, u, 11) * (p.rn - 2));
                }
            }
        }
        int Among(uint pick, int a, int b, int c)
        {
            var f = area.byFirst; int na = f[a + 1] - f[a], nb = f[b + 1] - f[b], nc = f[c + 1] - f[c], k = (int)(pick % (uint)(na + nb + nc));
            return k < na ? area.byType[f[a] + k] : k < na + nb ? area.byType[f[b] + k - na] : area.byType[f[c] + k - na - nb];
        }
        double Hour { get { double h = now / 60 % 24; return h < 0 ? h + 24 : h; } }

        /// Next place: need x pull at this hour x size x distance x novelty, then a weighted draw. `near`: something on the way, close to (x, y).
        int Pick(int i, bool start, bool near, double x, double y)
        {
            ref var p = ref party[i]; var h = habits; int kind = p.kind; uint k = (uint)(p.trip + (near ? 500 : 0)); double hour = Hour; int q = (int)(hour / 3) % 8; double f = hour / 3 - Math.Floor(hour / 3);
            for (int t = 0; t < h.types; t++)
            {
                double v = h.likes[kind * h.types + t]; bool open = area.open[t] <= hour && hour < area.close[t] || area.open[t] <= hour + 24 && hour + 24 < area.close[t];
                if (near) { bool ok = t == h.cafe || t == h.shop || (kind == h.worker ? t == h.bank : t == h.bench || t == h.bus); if (!ok) v = 0; }
                if (!open || v == 0) { want[t] = 0; continue; }
                int g = h.group[t]; double need = (now - last[i * h.groups + g]) / h.again[g]; want[t] = v * Math.Min(Math.Max(need, .08), 1.6) * (area.pull[t * 8 + q] * (1 - f) + area.pull[t * 8 + (q + 1) % 8] * f);
            }
            if (!start && !near) { x = area.px[p.place]; y = area.py[p.place]; }
            double far = near ? 40 : h.far[kind], least = near ? 6 : 35;
            for (int j = 0; j < area.places; j++)
            {
                double v = want[area.type[j]]; if (v == 0) { weightOf[j] = 0; continue; }
                v *= Math.Sqrt(area.size[j] + 20);
                if (!start) { double d = Area13.Far(area.px[j] - x, area.py[j] - y); v = d > least && j != p.place ? v * Math.Exp(-d / far) : 0; }
                if (taken[j] >= 0 && taken[j] != i) { ref var o = ref party[taken[j]]; if (o.state == State13.Stay && o.place == j || o.goal == j || o.planning && askTo[taken[j]] == j) v = 0; else taken[j] = -1; }
                if (j == p.home) v *= 6; if (kind == h.worker && j == p.work) v *= 8; weightOf[j] = v;
            }
            for (int j = Math.Max(0, p.seenN - 7); j < p.seenN; j++) weightOf[seen[i * 8 + (j & 7)]] *= .04;
            double sum = 0; for (int j = 0; j < area.places; j++) weightOf[j] = sum += weightOf[j];
            if (sum <= 0) { if (p.home != p.place) return p.home; int e = h.edge; return area.byType[area.byFirst[e] + (int)(Dice13.Mix(Dice13.Hash(Dice13.Hash(Dice13.Start, p.key), k)) % (uint)(area.byFirst[e + 1] - area.byFirst[e]))]; }
            sum *= Dice13.Rnd(p.key, k, 31); int a = 0, b = area.places - 1; while (a < b) { int m = (a + b) >> 1; if (weightOf[m] < sum) a = m + 1; else b = m; }
            return a;
        }
        /// Minutes there. Lectures let out at ten to the hour.
        double Stay(int i, int place)
        {
            ref var p = ref party[i]; int t = area.type[place]; double r = Dice13.Rnd(p.key, (uint)p.trip, 40), m = area.stayMin[t] + (area.stayMax[t] - area.stayMin[t]) * r * r;
            if (t == habits.hall && (p.kind == habits.student || p.kind == habits.friends)) { m = (50 - now) % 60; if (m < 0) m += 60; m += (r > .75 ? 60 : 0) + (Dice13.Rnd(p.key, (uint)p.trip, 41) - .3) * 5; if (m <= 4) m += 60; }
            if (t == habits.edge && p.kind == habits.jogger) m *= .3; return m;
        }

        // ---- choosing a trip and planning the way, a slice at a time
        // Leave() decides where to; the way is then looked for by Plan(). What was not finished within a second is finished at the start of
        // the next one, so the day does not depend on how fast the computer is.
        readonly int[] queue; int queueN; readonly int[] askTo, askA, askVia1, askVia2, askBan, askLinks; readonly bool[] askTurn; readonly float[] askAt;
        void Ask(int i, int a, int to, int via1, int via2, int ban, bool turn, float at, int links)
        {
            askTo[i] = to; askA[i] = a; askVia1[i] = via1; askVia2[i] = via2; askBan[i] = ban; askTurn[i] = turn; askAt[i] = at; askLinks[i] = links; party[i].planning = true; queue[queueN++] = i; if (area.type[to] == habits.bench) taken[to] = i;
        }
        void Leave(int i)
        {
            ref var p = ref party[i]; var h = habits; int to = p.then >= 0 && p.then != p.place ? p.then : Pick(i, false, false, 0, 0), via1 = -1, via2 = -1; p.then = -1; uint trip = (uint)p.trip; double cx = area.px[p.place], cy = area.py[p.place];
            if (p.kind == h.jogger || p.kind == h.dog)
            {
                double R = p.kind == h.jogger ? 330 : 130, w = Dice13.Rnd(p.key, trip, 60) * 6.28;
                for (int j = 0; j < (p.kind == h.jogger ? 2 : 1); j++)
                {
                    w += 1.2 + Dice13.Rnd(p.key, trip, (uint)(61 + j)); double r = R * (.5 + .6 * Dice13.Rnd(p.key, trip, (uint)(64 + j))), gx = cx + r * Math.Cos(w), gy = cy + r * Math.Sin(w), least = 1e18; int n = 0;
                    for (int k = 0; k < area.nodes; k++) { double dx = area.nx[k] - gx, dy = area.ny[k] - gy, d = dx * dx + dy * dy; if (d < least) { least = d; n = k; } }
                    if (j == 0) via1 = n; else via2 = n;
                }
            }
            else if (Dice13.Rnd(p.key, trip, 66) < .22)
            {
                double mx = (cx + area.px[to]) / 2, my = (cy + area.py[to]) / 2; int v = Pick(i, false, true, mx, my);
                if (v != to && Area13.Far(area.px[v] - mx, area.py[v] - my) < 60 && v != p.place) { p.then = to; to = v; }
            }
            if (tag[i] < 0) Ask(i, offNode[i], to, -1, -1, offLink[i], false, 0, 0); else Ask(i, area.node[p.place], to, via1, via2, -1, false, 0, 0);
        }
        /// Someone changes their mind: a new goal from the next junction ahead.
        void Turn(int i)
        {
            ref var p = ref party[i]; if (p.planning || tag[i] != 0 || p.rn - p.s < 25 || p.kind == habits.jogger || p.kind == habits.dog || p.linkN < 1) return;
            int l0 = wl[linkPool.At(i, 0)], A = area.linkA[l0], B = area.linkB[l0], n;
            if (p.linkN > 1) { int l1 = wl[linkPool.At(i, 1)]; n = area.linkA[l1] == B || area.linkB[l1] == B ? A : B; }
            else { int k = wayPool.At(i, 0); n = Area13.Far(area.nx[A] - wx[k], area.ny[A] - wy[k]) < Area13.Far(area.nx[B] - wx[k], area.ny[B] - wy[k]) ? A : B; }
            double q = 0; int at = -1, ban = -1;
            for (int k = 0; k < p.linkN; k++) { int l = wl[linkPool.At(i, k)]; n = n == area.linkA[l] ? area.linkB[l] : area.linkA[l]; q += area.linkLength[l]; if (q > p.s + 4 && area.linkKind[l] != Area13.Cross) { at = k; ban = l; break; } }
            if (at < 0 || q >= p.rn - 2) return;
            int old = p.place, had = p.goal; p.place = had; int to = Pick(i, false, false, 0, 0); p.place = old;
            if (to != had) Ask(i, n, to, -1, -1, ban, true, (float)q, at + 1);
        }

        readonly double[] best, heapF; readonly int[] from, by, seenAt, done, heapN, linkOld, usedList; readonly byte[] linkUsed; int heapSize, usedN, search, planOf = -1, planMark;
        int legFrom, legTo, legNo, legBan, legsN; bool legRetry, direct; double legX, legY; readonly double[] felt = new double[6]; uint planHash; readonly int[] legs = new int[4096], back = new int[4096];
        /// Look for ways for at most `steps` junctions (about 1.5 microseconds each; a way needs some hundreds). True when nothing is left to do.
        /// Someone who changes their mind on the way is left for the second itself, so that nothing depends on the frame rate.
        public bool Plan(int steps)
        {
            while (true)
            {
                if (planOf < 0) { int q = 0; if (steps < int.MaxValue / 2) while (q < queueN && askTurn[queue[q]]) q++; if (q >= queueN) return true; planOf = queue[q]; queueN--; Array.Copy(queue, q + 1, queue, q, queueN - q); direct = false; Begin(); }
                while (steps > 0 && heapSize > 0)
                {
                    steps--; int n = Pop(); if (n == legTo) { heapSize = -1; break; }
                    if (done[n] == search) continue; done[n] = search; double g = best[n];
                    for (int e = area.adjFirst[n]; e < area.adjFirst[n + 1]; e++)
                    {
                        int l = area.adjLink[e], m = area.linkA[l] == n ? area.linkB[l] : area.linkA[l]; if (done[m] == search || l == legBan && n == legFrom) continue;
                        double c = g + Felt(l); if (seenAt[m] != search || c < best[m]) { seenAt[m] = search; best[m] = c; from[m] = n; by[m] = l; Push(c + Area13.Far(area.nx[m] - legX, area.ny[m] - legY), m); }
                    }
                }
                if (heapSize > 0) return false;                       // out of steps
                LegDone(heapSize == -1);
            }
        }
        double Felt(int l)
        {
            int k = area.linkKind[l]; double f = felt[k] * area.linkLength[l] * (1 + .45 * Dice13.Chance(Dice13.Hash(planHash, (uint)l))) + (k == Area13.Cross ? 7 : 0);
            if (linkOld[l] == planMark) f *= 1.7; for (int u = linkUsed[l]; u > 0; u--) f *= 3; return f;
        }
        void Begin()
        {
            int i = planOf; ref var p = ref party[i]; p.trip++; planMark++; for (int k = 0; k < p.linkN; k++) linkOld[wl[linkPool.At(i, k)]] = planMark;
            for (int k = 0; k < 6; k++) felt[k] = area.cost[k]; felt[Area13.Grass] = habits.grass[p.kind]; felt[Area13.Lot] = Math.Min(habits.grass[p.kind], 1.7);
            planHash = Dice13.Hash(Dice13.Hash(Dice13.Hash(Dice13.Start, p.key), (uint)p.trip), 50); legsN = 0; legNo = direct || askVia1[i] < 0 ? 2 : 0; legFrom = askA[i]; legBan = askBan[i]; legRetry = false; Leg();
        }
        void Leg()
        {
            int i = planOf, end = tag[i] > 0 ? endNode[i] : area.node[askTo[i]]; legTo = legNo == 0 ? askVia1[i] : legNo == 1 ? askVia2[i] : end; if (legTo < 0) { legNo = 2; legTo = end; }
            search++; legX = area.nx[legTo]; legY = area.ny[legTo]; heapSize = 0; if (legFrom != legTo) { seenAt[legFrom] = search; best[legFrom] = 0; Push(0, legFrom); } else heapSize = -1;
        }
        void LegDone(bool found)
        {
            int i = planOf;
            if (!found && !legRetry && legBan >= 0) { legRetry = true; legBan = -1; Leg(); return; }
            legRetry = false; if (!found) { Finish(false); return; }
            int m = 0; bool full = false; for (int n = legTo; n != legFrom;) { if (m >= back.Length) { full = true; break; } back[m++] = by[n]; n = from[n]; }
            if (full || legsN + m > legs.Length) { Finish(false); return; }
            legBan = m > 0 ? back[0] : -1; while (m > 0) { int l = back[--m]; legs[legsN++] = l; if (askVia1[i] >= 0 && !direct) { if (linkUsed[l] == 0) usedList[usedN++] = l; if (linkUsed[l] < 9) linkUsed[l]++; } }
            legFrom = legTo; if (legNo < 2) { legNo++; Leg(); } else Finish(legsN > 0);
        }
        void Finish(bool ok)
        {
            int i = planOf; ref var p = ref party[i]; while (usedN > 0) linkUsed[usedList[--usedN]] = 0; bool turn = askTurn[i]; int n = 0;
            if (turn && (p.goal < 0 || p.state != State13.Walk || p.s > askAt[i] - 1)) { planOf = -1; p.planning = false; plans++; return; }      // arrived or walked past in the meantime
            if (ok) { n = Trace(askA[i]); if (tag[i] < 0 && n > 0) n = Spur(offX[i], offY[i], offLink[i], offNode[i], n, true); else if (tag[i] > 0 && n > 0) n = Spur(endX[i], endY[i], endLink[i], endNode[i], n, false); if (n > 0) n = Smooth(n); if (n > 0) Spot(i, askTo[i], n); }
            if (!turn && !direct && ok && (n == 0 || n > WayLimit)) { direct = true; askBan[i] = -1; if (n > 0) KeepLinks(i, 0); Begin(); return; }
            planOf = -1; p.planning = false; plans++; ok &= n > 0 && n < LongestWay;
            if (turn)
            {
                if (!ok) return; int head = (int)askAt[i] + 1; if (head + n > Room) return;
                for (int k = n - 1; k >= 0; k--) { rx[k + head] = rx[k]; ry[k + head] = ry[k]; rh[k + head] = rh[k]; rk[k + head] = rk[k]; }
                for (int k = 0; k < head; k++) { int w = wayPool.At(i, k); rx[k] = wx[w]; ry[k] = wy[w]; rh[k] = wh[w]; rk[k] = wk[w]; }
                n = Smooth(n + head); if (n <= 0 || n >= LongestWay) return; float s = p.s; KeepLinks(i, askLinks[i]); if (!Keep(i, n)) { Lost(i); return; }
                p.goal = askTo[i]; p.s = Math.Min(s, n - 1); p.then = -1; p.ver++; if (p.body) Again(i); return;
            }
            if (ok) { KeepLinks(i, 0); ok = Keep(i, n); }
            if (tag[i] < 0 || !ok) tag[i] = 0;
            if (!ok) { p.state = Outdoor(p.place) ? State13.Stay : State13.Inside; if (p.rn > 0) { wayPool.Size(i, p.rn, 0); p.rn = 0; } p.goal = -1; p.until = now + 2; p.then = -1; return; }
            p.goal = askTo[i]; p.s = 0; p.state = State13.Walk; p.ver++; p.born = true;
        }
        bool Outdoor(int place) { int t = area.type[place]; return t == habits.bench || t == habits.bus; }
        void Lost(int i) { ref var p = ref party[i]; lost++; tag[i] = 0; if (p.body) Drop(i); p.rn = 0; p.goal = -1; p.state = State13.Inside; p.until = now + 2; }
        void KeepLinks(int i, int head) { ref var p = ref party[i]; int n = Math.Min(head + legsN, 2047), had = p.linkN; if (!linkPool.Size(i, had, n)) { p.linkN = 0; return; } p.linkN = n; for (int k = head; k < n; k++) wl[linkPool.At(i, k)] = (ushort)legs[k - head]; }
        bool Keep(int i, int n)
        {
            ref var p = ref party[i]; if (!wayPool.Size(i, p.rn, n)) { p.rn = 0; return false; } p.rn = n;
            for (int k = 0; k < n; k++) { int w = wayPool.At(i, k); wx[w] = (float)rx[k]; wy[w] = (float)ry[k]; wh[w] = (float)rh[k]; wk[w] = rk[k]; }
            Crossings(i, n); return true;
        }
        /// For every point the first and last point of the present or next crossing, -1 if none follows. A run of crossing points that bends
        /// (two streets at a corner, there and back) is cut into straight pieces, for cars are judged along the line from first to last.
        public void Crossings(int i, int n)
        {
            int cs = -1, ce = -1;
            for (int k = 0; k < n;)
            {
                if (wk[wayPool.At(i, k)] != Area13.Cross) { k++; continue; }
                int e = k; while (e + 1 < n && wk[wayPool.At(i, e + 1)] == Area13.Cross && Straight(i, k, e + 1)) e++;
                for (int q = k; q <= e; q++) { int w = wayPool.At(i, q); wcs[w] = (short)k; wce[w] = (short)e; } k = e + 1;
            }
            if (careless) { for (int k = n - 1; k >= 0; k--) { int w = wayPool.At(i, k); if (wk[w] == Area13.Cross) { if (k == n - 1 || wk[wayPool.At(i, k + 1)] != Area13.Cross) { ce = k; cs = k; while (cs > 0 && wk[wayPool.At(i, cs - 1)] == Area13.Cross) cs--; } } wcs[w] = (short)cs; wce[w] = (short)ce; } return; }
            for (int k = n - 1; k >= 0; k--) { int w = wayPool.At(i, k); if (wk[w] == Area13.Cross) { cs = wcs[w]; ce = wce[w]; } else { wcs[w] = (short)cs; wce[w] = (short)ce; } }
        }
        bool Straight(int i, int a, int b)
        {
            int A = wayPool.At(i, a), B = wayPool.At(i, b); float ex = wx[B] - wx[A], ey = wy[B] - wy[A], l = (float)Math.Sqrt(ex * ex + ey * ey); if (b - a > 1 && l < .8f * (b - a)) return false;
            for (int k = a + 1; k < b; k++) { int w = wayPool.At(i, k); if (Math.Abs((wx[w] - wx[A]) * ey - (wy[w] - wy[A]) * ex) > .6f * l) return false; } return true;
        }

        // ---- heap of (felt metres, node)
        void Push(double f, int n) { if (heapSize >= heapF.Length) return; int i = heapSize++; while (i > 0) { int u = (i - 1) >> 1; if (heapF[u] < f || heapF[u] == f && heapN[u] <= n) break; heapF[i] = heapF[u]; heapN[i] = heapN[u]; i = u; } heapF[i] = f; heapN[i] = n; }
        int Pop()
        {
            int top = heapN[0]; double f = heapF[--heapSize]; int n = heapN[heapSize], i = 0;
            while (true) { int c = 2 * i + 1; if (c >= heapSize) break; if (c + 1 < heapSize && (heapF[c + 1] < heapF[c] || heapF[c + 1] == heapF[c] && heapN[c + 1] < heapN[c])) c++; if (heapF[c] > f || heapF[c] == f && heapN[c] >= n) break; heapF[i] = heapF[c]; heapN[i] = heapN[c]; i = c; }
            heapF[i] = f; heapN[i] = n; return top;
        }

        // ---- from links to a smooth way with a point every metre
        const int Room = 12288;
        readonly double[] rx = new double[Room], ry = new double[Room], rh = new double[Room], ax = new double[Room], ay = new double[Room], ah = new double[Room], sum = new double[Room]; readonly byte[] rk = new byte[Room], ak = new byte[Room]; readonly bool[] fix = new bool[Room];
        int Trace(int node)
        {
            int m = 0; ax[0] = area.nx[node]; ay[0] = area.ny[node]; sum[0] = 0;
            for (int j = 0; j < legsN; j++)
            {
                int l = legs[j], c = area.linkCount[l], f = area.linkFirst[l]; bool fore = area.linkA[l] == node; node = fore ? area.linkB[l] : area.linkA[l]; if (m + c + 2 >= Room) return 0;
                for (int k = 0; k <= c; k++)
                {
                    double x, y; if (k == c) { x = area.nx[node]; y = area.ny[node]; } else { int b = fore ? f + k : f + c - 1 - k; x = area.bendX[b]; y = area.bendY[b]; }
                    ah[m] = area.linkHalf[l]; ak[m] = area.linkKind[l]; m++; ax[m] = x; ay[m] = y; sum[m] = sum[m - 1] + Area13.Far(x - ax[m - 1], y - ay[m - 1]);
                }
            }
            return Resample(m, sum[m] > .05 ? Math.Max(sum[m], .01) : -1, false);
        }
        /// a.. (points 0..m, values per piece) -> r.. with a point every metre up to `to`, and the end point.
        int Resample(int m, double to, bool soft)
        {
            double all = sum[m]; int n = to < 0 ? 1 : (int)Math.Ceiling(to) + 1, j = 0; if (n > Room) return 0;
            for (int k = 0; k < n; k++)
            {
                double u = to < 0 ? 0 : k == n - 1 ? all : k; while (j < m - 1 && sum[j + 1] <= u) j++;
                double d = sum[j + 1] - sum[j], f = d > 0 ? (u - sum[j]) / d : 0; if (f > 1) f = 1; rx[k] = ax[j] + (ax[j + 1] - ax[j]) * f; ry[k] = ay[j] + (ay[j + 1] - ay[j]) * f; rh[k] = soft ? ah[j] + (ah[j + 1] - ah[j]) * f : ah[j]; rk[k] = ak[j];
            }
            return n;
        }
        /// Cut little loops, round the corners (not at crossings), let the width change gently.
        int Smooth(int n)
        {
            if (n <= 4) return n; int m = 0, i = 0;
            while (true)
            {
                ax[m] = rx[i]; ay[m] = ry[i]; ah[m] = rh[i]; ak[m++] = rk[i]; if (i >= n - 1) break; int b = i + 1;
                if (rk[i] != Area13.Cross) for (int j = i + 2; j < Math.Min(i + 13, n); j++) { if (rk[j] == Area13.Cross) break; if (Area13.Far(rx[j] - rx[i], ry[j] - ry[i]) < .62 * (j - i)) b = j; }
                i = b;
            }
            for (int k = 0; k < m; k++) { fix[k] = k == 0 || k == m - 1 || ak[k] == Area13.Cross || ak[k - 1] == Area13.Cross || ak[k + 1] == Area13.Cross; double h = Math.Min(ah[k], 2.6); if (k > 0) h = Math.Min(h, ah[k - 1]); if (k < m - 1) h = Math.Min(h, ah[k + 1]); rh[k] = h; }
            for (int t = 0; t < 6; t++) { double x = ax[0], y = ay[0]; for (int k = 1; k < m - 1; k++) { double u = ax[k], v = ay[k]; if (!fix[k]) { ax[k] = (x + 2 * u + ax[k + 1]) / 4; ay[k] = (y + 2 * v + ay[k + 1]) / 4; } x = u; y = v; } }
            for (int t = 0; t < 8; t++) { double h = rh[0]; for (int k = 1; k < m - 1; k++) { double u = rh[k]; rh[k] = (h + 2 * u + rh[k + 1]) / 4; h = u; } }
            sum[0] = 0; for (int k = 0; k < m; k++) { ah[k] = rh[k]; if (k > 0) sum[k] = sum[k - 1] + Area13.Far(ax[k] - ax[k - 1], ay[k] - ay[k - 1]); }
            return Resample(m - 1, Math.Max(sum[m - 1] - .3, .01), true);
        }
        /// At a bus stop everybody has a spot of their own along the kerb.
        void Spot(int i, int to, int n)
        {
            if (area.type[to] != habits.bus || n <= 6) return; double g = area.face[to], o = (Dice13.Rnd(party[i].key, (uint)party[i].trip, 81) - .5) * 5;
            for (int k = 0; k < 4; k++) { double f = k == 0 ? .25 : k == 1 ? .5 : k == 2 ? .8 : 1; rx[n - 4 + k] -= Math.Sin(g) * o * f; ry[n - 4 + k] += Math.Cos(g) * o * f; }
        }

        /// The day, once a second, for all parties. Those with bodies are moved by the steps; the others slide along their ways.
        void Day()
        {
            Plan(int.MaxValue);                                       // what the slices did not finish
            for (int i = 0; i < party.Length; i++)
            {
                ref var p = ref party[i];
                if (p.state == State13.Walk)
                {
                    if (!p.body) { p.s += (float)(p.pace * .96); if (p.s >= p.rn - 1) Arrive(i); }
                    else if (p.pause < second)
                    {
                        if (Dice13.Rnd(p.key, (uint)second, 70) < .05 / 60) Turn(i);
                        else if (second - p.chat > 60 && Dice13.Rnd(p.key, (uint)second, 71) < habits.stop[p.kind] / 60 && Calm(i)) { double r = Dice13.Rnd(p.key, (uint)second, 72); p.pause = second + 3 + 11 * r * r; p.note = Pose13.Phone; p.chat = second; }
                    }
                }
                else if (now >= p.until && !p.planning && (!p.body || p.state == State13.Stay)) Leave(i);
            }
        }
        void Arrive(int i)
        {
            if (tag[i] > 0) { if (gotInCount < gotIn.Length) gotIn[gotInCount++] = tag[i] - 1; tag[i] = 0; }
            ref var p = ref party[i]; int q = p.place = p.goal, t = area.type[q]; seen[i * 8 + (p.seenN & 7)] = q; p.seenN++; if (p.seenN >= 1 << 20) p.seenN -= 1 << 19; last[i * habits.groups + habits.group[t]] = now; trips++;
            wayPool.Size(i, p.rn, 0); p.rn = 0; p.goal = -1; p.s = 0; p.until = now + Stay(i, q) * (p.then >= 0 ? .35 : 1); p.state = Outdoor(q) ? State13.Stay : State13.Inside;
        }
        /// A place to stand: not at or on a crossing, not in a doorway.
        bool Calm(int i)
        {
            ref var p = ref party[i]; int k = (int)p.s; if (k <= 3 || k >= p.rn - 6) return false; int w = wayPool.At(i, k); if (wh[w] <= .75f || wcs[w] >= 0 && wcs[w] - k <= 5) return false;
            for (int j = Math.Max(0, k - 3); j < k + 4; j++) if (wk[wayPool.At(i, j)] >= Area13.Cross) return false; return true;
        }

        // ---- bodies
        public readonly int[] bodyOf = new int[N], member = new int[N]; public readonly float[] s = new float[N], habit = new float[N], pau = new float[N], aside = new float[N], stuck = new float[N], acc = new float[N], turn = new float[N], pace = new float[N], round = new float[N], room = new float[N];
        public readonly bool[] stand = new bool[N], pend = new bool[N], sit = new bool[N], halt = new bool[N], reason = new bool[N], waits = new bool[N], crossing = new bool[N]; bool startAgain = true; float lastX = 1e9f, lastY; int secondTick;
        // ---- out of a car, into a car. Drivers13Core calls these; without it nobody uses them and the day is the same as before.
        readonly int[] tag, endNode; readonly float[] offX, offY, endX, endY; readonly int[] offNode, offLink, endLink; int nextOut;
        /// Bays whose driver has just got in, since the reader last set gotInCount to 0.
        public readonly int[] gotIn = new int[32]; public int gotInCount;
        /// Somebody gets out of a car at (x, y) and walks on into town. False if nobody can.
        public bool FromCar(float x, float y)
        {
            if (!Foot(x, y, out int l, out int a)) return false; int least = -1; double near = 1e18; for (int j = 0; j < area.places; j++) if (area.type[j] == habits.car) { double d = Area13.Far(area.px[j] - x, area.py[j] - y); if (d < near) { near = d; least = j; } } if (least < 0) return false;
            for (int k = 0; k < party.Length; k++)
            {
                int i = nextOut = (nextOut + 1) % party.Length; ref var p = ref party[i]; if (p.state != State13.Inside || p.body || p.planning || tag[i] != 0 || p.kind == habits.jogger || p.kind == habits.dog) continue; int t = area.type[p.place]; if (t != habits.car && t != habits.edge) continue;
                p.place = least; p.then = -1; tag[i] = -1; offX[i] = x; offY[i] = y; offNode[i] = a; offLink[i] = l; Leave(i); return true;
            }
            return false;
        }
        /// Somebody from a house nearby walks to the car at (x, y); gotIn has the bay when they are there. False if nobody can.
        public bool ToCar(float x, float y, int bay)
        {
            if (queueN > 6 || !Foot(x, y, out int l, out int a)) return false; int who = -1, to = -1; double near = 1e18; for (int j = 0; j < area.places; j++) if (area.type[j] == habits.car) { double d = Area13.Far(area.px[j] - x, area.py[j] - y); if (d < near) { near = d; to = j; } } if (to < 0) return false; near = 200;
            for (int i = 0; i < party.Length; i++)
            {
                ref var p = ref party[i]; if (p.state != State13.Inside || p.body || p.planning || tag[i] != 0 || p.kind == habits.jogger || p.kind == habits.dog || p.place == to) continue; int t = area.type[p.place]; if (t == habits.car || t == habits.edge) continue;
                double d = Area13.Far(area.px[p.place] - x, area.py[p.place] - y); if (d < near && d > 15) { near = d; who = i; }
            }
            if (who < 0) return false; party[who].then = -1; tag[who] = bay + 1; endX[who] = x; endY[who] = y; endNode[who] = a; endLink[who] = l; Ask(who, area.node[party[who].place], to, -1, -1, -1, false, 0, 0); return true;
        }
        /// The footway nearest to a car, on its side of the street, and the end of it that is nearer.
        bool Foot(float x, float y, out int link, out int node)
        {
            link = node = -1; double least = 30;
            for (int l = 0; l < area.links; l++)
            {
                if (area.linkKind[l] == Area13.Cross) continue; double ux = area.nx[area.linkA[l]], uy = area.ny[area.linkA[l]]; if (Math.Abs(ux - x) > 220 || Math.Abs(uy - y) > 220) continue; double gone = 0, at = 0, my = 1e9, fx = 0, fy = 0; int c = area.linkCount[l], f = area.linkFirst[l];
                for (int k = 0; k <= c; k++)
                {
                    double vx = k < c ? area.bendX[f + k] : area.nx[area.linkB[l]], vy = k < c ? area.bendY[f + k] : area.ny[area.linkB[l]], ex = vx - ux, ey = vy - uy, e = Math.Sqrt(ex * ex + ey * ey), q = e < .01 ? 0 : Math.Min(1, Math.Max(0, ((x - ux) * ex + (y - uy) * ey) / (e * e))), px = ux + ex * q, py = uy + ey * q, d = Area13.Far(px - x, py - y);
                    if (d < my) { my = d; at = gone + q * e; fx = px; fy = py; } gone += e; ux = vx; uy = vy;
                }
                if (my >= least) continue; int bad = 0; for (int k = 1; k < 8; k++) if (area.KindAt((float)(x + (fx - x) * k / 8), (float)(y + (fy - y) * k / 8)) == Area13.Street) bad++; if (bad > 2) continue; least = my; link = l; node = at < gone / 2 ? area.linkA[l] : area.linkB[l];
            }
            return link >= 0;
        }
        /// From the car to `node` along `link`, a point every metre, in front of the way in rx, ry (fore) or, turned round, behind it. New number of points.
        int Spur(float x, float y, int link, int node, int n, bool fore)
        {
            int c = area.linkCount[link], f = area.linkFirst[link]; bool toA = area.linkA[link] == node; double least = 1e18; int from = 0; double fx = 0, fy = 0;       // corners of the link counted from the far end to `node`
            for (int k = 0; k <= c; k++) { Corner(link, k, toA, c, f, out double ux, out double uy); Corner(link, k + 1, toA, c, f, out double vx, out double vy); double ex = vx - ux, ey = vy - uy, e = ex * ex + ey * ey, q = e < 1e-4 ? 0 : Math.Min(1, Math.Max(0, ((x - ux) * ex + (y - uy) * ey) / e)), px = ux + ex * q, py = uy + ey * q, d = Area13.Far(px - x, py - y); if (d < least) { least = d; from = k; fx = px; fy = py; } }
            int m = 0; ax[0] = x; ay[0] = y; sum[0] = 0; for (int k = from; k <= c + 1; k++) { double vx = fx, vy = fy; if (k > from) Corner(link, k, toA, c, f, out vx, out vy); m++; ax[m] = vx; ay[m] = vy; sum[m] = sum[m - 1] + Area13.Far(vx - ax[m - 1], vy - ay[m - 1]); }
            int add = (int)Math.Ceiling(sum[m]), j = 0; if (add < 1 || add + n >= Room) return n; double half = area.linkHalf[link]; byte kind = area.linkKind[link];
            if (fore) for (int k = n - 1; k >= 0; k--) { rx[k + add] = rx[k]; ry[k + add] = ry[k]; rh[k + add] = rh[k]; rk[k + add] = rk[k]; }
            for (int k = 0; k < add; k++) { double u = k; while (j < m - 1 && sum[j + 1] <= u) j++; double d = sum[j + 1] - sum[j], q = d > 0 ? (u - sum[j]) / d : 0; int w = fore ? k : n + add - 1 - k; rx[w] = ax[j] + (ax[j + 1] - ax[j]) * q; ry[w] = ay[j] + (ay[j + 1] - ay[j]) * q; rh[w] = j == 0 ? .5 : half; rk[w] = kind; }
            return n + add;
        }
        void Corner(int l, int k, bool toA, int c, int f, out double x, out double y) { if (toA) k = c + 1 - k; if (k == 0) { x = area.nx[area.linkA[l]]; y = area.ny[area.linkA[l]]; } else if (k > c) { x = area.nx[area.linkB[l]]; y = area.ny[area.linkB[l]]; } else { x = area.bendX[f + k - 1]; y = area.bendY[f + k - 1]; } }

        public Pose13 Pose(int i)
        {
            if (sit[i]) return Pose13.Sit; if (stand[i] || waits[i] && pau[i] <= 0) return Pose13.Wait; int p = bodyOf[i]; if (p < 0) return Pose13.Walk;
            if (pau[i] > 0 && world.now[i].speed < .2f) return party[p].note; return party[p].kind == habits.jogger ? Pose13.Jog : Pose13.Walk;
        }
        public string KindOf(int i) { return habits.kindName[party[bodyOf[i]].kind]; }
        int Slot(ref Party13 p, int j) { return j == 0 ? p.b0 : j == 1 ? p.b1 : p.b2; }

        /// 10 times a second. Set the cars and the player's position first. clock: the town's clock in minutes, or below 0 to let it run at real speed.
        public void Step(double clock = -1)
        {
            bool jump = Area13.Far(focusX - lastX, focusY - lastY) > 60; lastX = focusX; lastY = focusY; if (startAgain || jump) Fill();
            Array.Copy(world.now, world.before, N); Follow(); See(); Steer(); Move(); tick++; Arrivals();
            if (++secondTick >= 10) { secondTick = 0; second++; now = clock >= 0 ? clock : now + 1 / 60.0; Second(); }
        }
        /// The player is suddenly somewhere else: bodies for whoever is there now.
        void Fill() { startAgain = false; for (int i = 0; i < N; i++) if (bodyOf[i] >= 0) { int p = bodyOf[i]; if (!Near(i, radius + 12)) Drop(p); } Enter(true); }
        bool Near(int i, float r) { return Area13.Far(world.now[i].x - focusX, world.now[i].y - focusY) <= r; }

        /// Metres along the way -> point, direction, half width, index.
        public void OnWay(int p, float q, out float x, out float y, out float dx, out float dy, out float half, out int a)
        {
            int n = party[p].rn; if (q < 0) q = 0; else if (q > n - 1) q = n - 1; a = Math.Min((int)q, Math.Max(n - 2, 0)); float f = q - a; int A = wayPool.At(p, a), B = wayPool.At(p, Math.Min(a + 1, n - 1)), C = wayPool.At(p, Math.Min(a + 2, n - 1)), D = wayPool.At(p, Math.Max(a - 1, 0));
            x = wx[A] * (1 - f) + wx[B] * f; y = wy[A] * (1 - f) + wy[B] * f; dx = wx[C] - wx[D]; dy = wy[C] - wy[D]; float l = (float)Math.Sqrt(dx * dx + dy * dy); if (l > .05f) { dx /= l; dy /= l; } else { dx = 1; dy = 0; }
            half = wh[A];
        }
        /// Metres right of the middle of the way where body i wants to walk.
        float Lane(int i, float half)
        {
            int n = party[bodyOf[i]].n; bool wide = half > .7f + .36f * (n - 1); float side = wide ? (member[i] - (n - 1) / 2f) * .78f : 0, room = Math.Max(half - .4f - (wide ? (n - 1) * .39f : 0), 0);
            float o = room > 1.2f ? Math.Min(room * .85f, 2.6f) * (habit[i] * 1.8f - .75f) : Math.Min(room, .95f) * habit[i]; return side + (aside[i] > 0 ? Math.Max(Math.Min(room, 2), o) : o);
        }
        void Follow()
        {
            for (int i = 0; i < N; i++)
            {
                if (!Moves(i)) continue; int p = bodyOf[i], n = party[p].rn; ref var b = ref world.now[i];
                for (int t = 0; t < 2; t++)
                {
                    float least = 1e18f, to = s[i];
                    for (int o = 0; o < 6; o++)
                    {
                        float q = s[i] + (o == 0 ? -.4f : o == 1 ? 0 : o == 2 ? .15f : o == 3 ? .3f : o == 4 ? .6f : 1.2f); if (q < 0) q = 0; else if (q > n - 1) q = n - 1;
                        int a = (int)q; float f = q - a; int A = wayPool.At(p, a), B = wayPool.At(p, Math.Min(a + 1, n - 1)); float x = wx[A] * (1 - f) + wx[B] * f - b.x, y = wy[A] * (1 - f) + wy[B] * f - b.y, d = x * x + y * y; if (d < least) { least = d; to = q; }
                    }
                    s[i] = to;
                }
                // who walks but gets no farther circles round a sharp turn of the way: go on to what comes after it
                if (s[i] > farS[i] + .1f || s[i] < farS[i] - 3) { farS[i] = s[i]; noGain[i] = 0; } else if (b.speed > .5f && round[i] == 0 && !careless && (noGain[i] += DT) > 2.5f) { s[i] = Math.Min(Math.Max(s[i], farS[i]) + 1.2f, n - 1); noGain[i] = 1.5f; }
            }
        }
        internal bool careless;                                     // for comparison only: look at cars as first delivered (one look at the kerb, 0.36 s)
        /// For the test: 1 only follows the ways, 2 only moves the bodies.
        internal void StepParts(int part) { if (part == 1) Follow(); else Move(); }
        internal int LinkOf(int p, int k) { return wl[linkPool.At(p, k)]; }
        public bool Moves(int i) { return world.now[i].here && !stand[i]; }
        static float Clamp(float v, float a, float b) { return v < a ? a : v > b ? b : v; }
        static float Wrap(float a) { a = (a + Pi) % (2 * Pi); return a < 0 ? a + Pi : a - Pi; }
        static float Sin(float a) { return (float)Math.Sin(a); }
        static float Cos(float a) { return (float)Math.Cos(a); }

        // What everybody sees, in raw metres for the rules and as 76 numbers for the network.
        public readonly float[] input = new float[N * Inputs]; public readonly float[] nearX = new float[N], nearY = new float[N], wish = new float[N], kerb = new float[N], left = new float[N], danger = new float[N];
        readonly float[] ring = new float[N * 12], pd = new float[N * 6], pkey = new float[N * 6], ppx = new float[N * 6], ppy = new float[N * 6], pux = new float[N * 6], puy = new float[N * 6]; readonly bool[] pfr = new bool[N * 6]; readonly float[] cosH = new float[N], sinH = new float[N];
        readonly float[] ringC = MakeRing(true), ringS = MakeRing(false); float[] layerA, layerB;
        static float[] MakeRing(bool cos) { var d = new[] { 0, 18, -18, 40, -40, 65, -65, 95, -95, 130, -130, 180 }; var r = new float[12]; for (int i = 0; i < 12; i++) r[i] = (float)(cos ? Math.Cos(d[i] * Math.PI / 180) : Math.Sin(d[i] * Math.PI / 180)); return r; }

        void Aim(int i, float ahead, out float fore, out float side)
        {
            int p = bodyOf[i], n = party[p].rn; float q = s[i] + ahead; OnWay(p, q, out var x, out var y, out var dx, out var dy, out var w, out _); if (!careless && (Math.Abs(round[i]) > .01f || aslant[i]) && Math.Abs(latNow - Lane(i, halfNow) - round[i]) > .5f) { q = s[i] + Clamp(room[i] - 1.75f, -1, .3f); OnWay(p, q, out x, out y, out dx, out dy, out w, out _); }      // first sideways, then on
            float o = (Lane(i, Math.Min(w, halfNow + .3f)) + round[i]) * Math.Max(Clamp((n - 1 - q) / 1.6f, 0, 1), party[p].n > 1 ? .8f : .25f);
            x = x - dy * o - world.now[i].x; y = y + dx * o - world.now[i].y; fore = x * cosH[i] + y * sinH[i]; side = -x * sinH[i] + y * cosH[i];
        }
        readonly bool[] aslant = new bool[N];      // my line is free, but something stands between it and me: sideways first
        readonly float[] farS = new float[N], noGain = new float[N];      // the farthest place on the way, and how long nobody got beyond it
        float halfNow, latNow; readonly float[] lo = new float[8], hi = new float[8];
        public void See()
        {
            for (int i = 0; i < N; i++) { cosH[i] = Cos(world.now[i].heading); sinH[i] = Sin(world.now[i].heading); halt[i] = reason[i] = crossing[i] = false; danger[i] = 6; }
            for (int k = World13.People; k < World13.All; k++) { ref var o = ref world.now[k]; float a = o.here ? Clamp((o.speed - before[k]) / DT, 0, 2.5f) : 0; gains[k] = o.here ? gains[k] + (a - gains[k]) * .5f : 0; before[k] = o.speed; }
            if (useNetwork) Array.Clear(input, 0, input.Length);
            for (int i = 0; i < N; i++) if (Moves(i)) See(i);
            for (int i = 0; i < N; i++) { aside[i] = Math.Max(aside[i] - DT, 0); pau[i] = Math.Max(pau[i] - DT, 0); }
        }
        /// Seconds until car k has driven d metres. Everybody sees when one speeds up, because it has just set off or comes out of a turn.
        float Until(float d, float v, int k)
        {
            if (d <= 0) return 0; v = Math.Max(v, .5f); float a = careless ? 0 : gains[k]; if (a < .3f || d > 20) return d / v; return (-v + (float)Math.Sqrt(v * v + 2 * a * d)) / a;
        }
        readonly float[] before = new float[World13.All], gains = new float[World13.All];      // speed of each car a tick ago, and how fast it gains speed
        void See(int i)
        {
            ref var b = ref world.now[i]; int p = bodyOf[i], n = party[p].n; float v = b.speed, c = cosH[i], sn = sinH[i]; var g = area;
            OnWay(p, s[i], out var ox, out var oy, out var dx, out var dy, out var half, out var ia); int iw = wayPool.At(p, ia), cs = wcs[iw], ce = wce[iw]; bool cross = wk[iw] == Area13.Cross; float dk = cs < 0 ? 99 : Math.Max(cs - ia, 0); left[i] = party[p].rn - 1 - s[i]; halfNow = half; crossing[i] = cross;
            float off = (b.x - ox) * -dy + (b.y - oy) * dx - Lane(i, half) - round[i]; latNow = off + Lane(i, half) + round[i]; Aim(i, 1.5f + .8f * v, out nearX[i], out nearY[i]); float fx = 0, fy = 0; if (useNetwork) Aim(i, 5 + 1.5f * v, out fx, out fy);
            // wished speed: own pace, level with friends, slower at the very end, nothing while standing about
            float w = pace[i];
            if (n > 1)
            {
                float mean = 0, own = 0; int m = 0;
                for (int j = 0; j < n; j++) { int k = Slot(ref party[p], j); if (bodyOf[k] != p || !Moves(k)) continue; float q = Math.Min(Math.Max(s[k], 0), party[p].rn - 1), h = wh[wayPool.At(p, Math.Min((int)q, Math.Max(party[p].rn - 2, 0)))]; q = s[k] + (h <= .7f + .36f * (n - 1) ? member[k] * .95f : 0); mean += q; m++; if (k == i) own = q; }
                w *= Clamp(1 + .45f * (mean / m - own), .45f, 1.28f);
            }
            w *= Clamp(.45f + left[i] / 3, .4f, 1); if (pau[i] > 0) w = Math.Abs(off) > .3f && pau[i] > 2 ? .5f * pace[i] : 0; if (!careless && round[i] != 0 && Math.Abs(off) > .5f) { float f = c * dx + sn * dy; if (f > .2f) w = Math.Min(w, .25f + (float)Math.Sqrt(5 * Math.Max(room[i] - 1.7f, 0)) / f); }      // not into the car I walk round
            wish[i] = w;
            // free way in 12 directions: walls, and streets for those who are not crossing
            for (int k = 0; k < 12; k++)
            {
                float a = c * ringC[k] - sn * ringS[k], e = sn * ringC[k] + c * ringS[k], t = .05f;
                for (int j = 0; j < 7 && t < 5; j++) { int q = g.Cell(b.x + a * t, b.y + e * t); float d = g.metres[g.wallField[q]]; if (!cross) d = Math.Min(d, g.metres[g.streetField[q]]); if (d <= .25f) break; t = Math.Min(t + d - .25f, 5); }
                ring[i * 12 + k] = t;
            }
            // the nearest six people; those behind count as farther off (8 m behind like 13.6 m)
            int o6 = i * 6, found = 0; for (int k = 0; k < 6; k++) { pkey[o6 + k] = 99; pd[o6 + k] = 99; pfr[o6 + k] = false; ppx[o6 + k] = ppy[o6 + k] = pux[o6 + k] = puy[o6 + k] = 0; }
            for (int k = 0; k < N; k++)
            {
                if (k == i || !world.now[k].here) continue; float x = world.now[k].x - b.x, y = world.now[k].y - b.y, d = x * x + y * y; if (d > 190) continue; d = (float)Math.Sqrt(d); float key = x * c + y * sn < -.2f ? d * 1.7f : d; if (found == 6 && key >= pkey[o6 + 5]) continue;
                int at = Math.Min(found, 5); while (at > 0 && pkey[o6 + at - 1] > key) { int f = o6 + at; pkey[f] = pkey[f - 1]; pd[f] = pd[f - 1]; ppx[f] = ppx[f - 1]; ppy[f] = ppy[f - 1]; pux[f] = pux[f - 1]; puy[f] = puy[f - 1]; pfr[f] = pfr[f - 1]; at--; }
                float ux = world.now[k].speed * cosH[k] - v * c, uy = world.now[k].speed * sinH[k] - v * sn; at += o6; pkey[at] = key; pd[at] = d; ppx[at] = x * c + y * sn; ppy[at] = -x * sn + y * c; pux[at] = ux * c + uy * sn; puy[at] = -ux * sn + uy * c; pfr[at] = bodyOf[k] == p; if (found < 6) found++;
            }
            // cars
            int blocks = 0; float space = 9, lane = Lane(i, half), line = cross && round[i] == 0 ? latNow : lane + round[i];      // the line I really walk, metres right of the middle
            if (careless) line = 0;
            float key1 = 1e6f, key2 = 1e6f, gap1 = 6, gap2 = 6; int car1 = -1, car2 = -1; bool bad1 = false, bad2 = false, inside = false, pinned = false, stop = false, near = ce >= 0 && dk < 9;
            if (near || useNetwork)
            {
                float ex = 0, ey = 0, el = 1, ax = 0, ay = 0, me = 0; if (near) { int A = wayPool.At(p, cs), B = wayPool.At(p, ce); ax = wx[A]; ay = wy[A]; ex = wx[B] - ax; ey = wy[B] - ay; el = Math.Max((float)Math.Sqrt(ex * ex + ey * ey), .5f); ex /= el; ey /= el; me = !cross ? -dk : careless ? s[i] - cs : (b.x - ax) * ex + (b.y - ay) * ey; ax -= ey * line; ay += ex * line; }
                float walk = Math.Max(pace[i], .8f), brake = v * v / 7;
                for (int k = World13.People; k < World13.All; k++)
                {
                    ref var o = ref world.now[k]; if (!o.here) continue; float x = o.x - b.x, y = o.y - b.y, d = x * x + y * y; if (d > 100 * 100) continue; bool hit = false, bad = false; float gap = 6, tta = 0;
                    if (near)
                    {
                        float cc = Cos(o.heading), cn = Sin(o.heading), det = cc * ey - cn * ex;
                        if (Math.Abs(det) >= .25f)
                        {
                            float qx = ax - o.x, qy = ay - o.y, u = (qx * ey - qy * ex) / det, m = (qx * cn - qy * cc) / det, cv = o.speed, nose = (float)(o.length * .5 - .2), tail = nose + .4f;        // u: metres of the car to my line; m: where on it
                            if (u < 80 && m - me > -1.2f && u > -nose - 11.8f)
                            {
                                // a car that stands across my line: which lines are shut (3.1 m each way of its middle)
                                if (cv < .3f && blocks < 8 && m > -1.5f && m < el + 1.5f && m - me < 3.6f && u < 14) { float p1 = line + (u - nose - .9f) * det, p2 = line + (u + nose + .9f) * det; lo[blocks] = Math.Min(p1, p2); hi[blocks++] = Math.Max(p1, p2); if (m - me > 0) space = Math.Min(space, m - me); }
                                tta = cv < .6f && u > nose ? o.intent == Intent13.MyTurn && !cross && u < nose + 7 ? 1 : 25 : Until(u - nose, cv, k);
                                if (m > -1.5f && m < el + 1.5f && u > .1f - tail) { hit = true; gap = Clamp(tta - Math.Max(m - me - 1.2f, 0) / walk, -6, 6); bad = gap > -1.3f && tta < 14; }
                                // on the way back to my line after going round a car: the whole strip between here and there counts
                                float u1 = u, u2 = u, back = cross && round[i] == 0 && !careless ? lane - latNow : 0; if (Math.Abs(back) > .5f) { float e = u - Clamp(back, -3, 3) / det; u1 = Math.Min(u, e); u2 = Math.Max(u, e); if (u1 < nose && u2 > -tail || cv >= .6f) tta = Until(u1 - nose, cv, k); }
                                float wide = 1.5f + Clamp(.15f * u, 0, 5);
                                if (m > -wide && m < el + wide && u2 > -tail && tta < 14 && !((o.intent == Intent13.Yield || o.intent == Intent13.MyTurn && cross) && (u1 > nose || !careless && cross && cv < .3f)))
                                {
                                    float din = m - me - 1.2f, tin = Math.Max(din, 0) / walk, tout = (m - me + 1.2f) / walk, rear = (u2 + tail) / Math.Max(cv, .5f);
                                    if (tta < tout + habits.late && rear > tin - habits.early) { bool beside = u1 < nose + .7f && m - me > .9f; if (din <= 0 && !beside) inside = true; if (beside) pinned = true; if (din < habits.line + brake || !cross && dk < habits.kerb + brake) stop = true; }
                                }
                            }
                        }
                    }
                    if (bad && gap < danger[i]) danger[i] = gap;
                    if (!useNetwork) continue;
                    d = (float)Math.Sqrt(d); float key = (bad ? gap : hit ? 20 + tta : 60 + d) + d * .001f;
                    if (key < key1) { key2 = key1; car2 = car1; gap2 = gap1; bad2 = bad1; key1 = key; car1 = k; gap1 = bad ? gap : 6; bad1 = bad; } else if (key < key2) { key2 = key; car2 = k; gap2 = bad ? gap : 6; bad2 = bad; }
                }
            }
            float goal = 0; room[i] = space; bool free = true;
            if (blocks > 0 && !careless && (cross || dk < 2.6f))
            {
                // my own line is free and nothing stands between here and there: back to it. Otherwise the nearest free line.
                bool open = true; free = false; float from = Math.Min(latNow, lane), upto = Math.Max(latNow, lane); for (int j = 0; j < blocks && open; j++) open = hi[j] < from + .3f || lo[j] > upto - .3f || hi[j] <= lane && hi[j] < latNow + .5f || lo[j] >= lane && lo[j] > latNow - .5f; for (int j = 0; j < blocks && open; j++) open = !(lane > lo[j] + .01f && lane < hi[j] - .01f);
                free = open; float least = 1e9f; if (!open) for (int k = -1; k < 2 * blocks; k++) { float to = k < 0 ? lane : (k & 1) == 0 ? lo[k >> 1] : hi[k >> 1]; bool shut = Math.Abs(to) > 5.5f; for (int j = 0; j < blocks && !shut; j++) shut = to > lo[j] + .01f && to < hi[j] - .01f; float d = Math.Abs(to - latNow) + .3f * Math.Abs(to); if (!shut && d < least) { least = d; goal = to - lane; } }
            }
            round[i] = goal; aslant[i] = blocks > 0 && !free;
            kerb[i] = cross || ce < 0 ? 9 : dk; halt[i] = careless ? kerb[i] < 1.4f && danger[i] < .36f : stop && (pinned || !inside); reason[i] = halt[i] || kerb[i] < 2.6f && danger[i] < 5;
            if (!useNetwork) return;
            int z = i * Inputs; var I = input;
            I[z] = 1; I[z + 1] = nearX[i] / 3; I[z + 2] = nearY[i] / 3; I[z + 3] = fx / 8; I[z + 4] = fy / 8; I[z + 5] = v / 2; I[z + 6] = w / 2; I[z + 7] = Clamp(off / 2, -1.5f, 1.5f); I[z + 8] = Math.Min(half, 4) / 4; I[z + 9] = acc[i] / 3; I[z + 10] = turn[i] / 3; I[z + 11] = Clamp(1 - kerb[i] / 6, 0, 1); I[z + 12] = cross ? 1 : 0; I[z + 13] = cross ? Clamp((ce - s[i]) / 14, 0, 1) : 0; I[z + 14] = Clamp(1 - left[i] / 6, 0, 1); I[z + 15] = Math.Min(stuck[i] / 4, 1);
            for (int k = 0; k < 12; k++) I[z + 16 + k] = 1 - ring[i * 12 + k] / 5;
            for (int k = 0; k < 6; k++) { int f = o6 + k, q = z + 28 + 6 * k; if (pd[f] >= 8) continue; I[q] = ppx[f] / 4; I[q + 1] = ppy[f] / 4; I[q + 2] = pux[f] / 2; I[q + 3] = puy[f] / 2; I[q + 4] = Clamp(1 - pd[f] / 4, 0, 1); I[q + 5] = pfr[f] ? 1 : 0; }
            CarInput(i, z + 64, car1, gap1, bad1); CarInput(i, z + 70, car2, gap2, bad2); for (int k = z; k < z + Inputs; k++) I[k] = Clamp(I[k], -3, 3);
        }
        void CarInput(int i, int z, int k, float gap, bool bad)
        {
            if (k < 0) return; ref var o = ref world.now[k]; float x = o.x - world.now[i].x, y = o.y - world.now[i].y; if (x * x + y * y >= 45 * 45) return; float c = cosH[i], s = sinH[i], u = o.speed * Cos(o.heading), v = o.speed * Sin(o.heading);
            input[z] = (x * c + y * s) / 20; input[z + 1] = (-x * s + y * c) / 20; input[z + 2] = (u * c + v * s) / 10; input[z + 3] = (-u * s + v * c) / 10; input[z + 4] = gap / 6; input[z + 5] = bad ? 1 : 0;
        }

        // ---- what they do
        public readonly float[] goAcc = new float[N], goTurn = new float[N]; public readonly bool[] goStand = new bool[N];
        public void Steer() { for (int i = 0; i < N; i++) if (Moves(i)) { if (useNetwork) Network(i); else Rules(i); } }
        public Soft13 soft;      // optional: one small network for walkers and drivers, for pace and swerving only
        void Rules(int i)
        {
            var k = habits; float v = world.now[i].speed, want = (float)Math.Atan2(nearY[i], nearX[i]), bend = 0, top = 0, lead = 9, w = wish[i]; bool soon = false, stop = false;
            for (int f = i * 6; f < i * 6 + 6; f++)
            {
                float x = ppx[f], y = ppy[f], ux = pux[f], uy = puy[f], t = Clamp(-(x * ux + y * uy) / Math.Max(ux * ux + uy * uy, 1e-3f), 0, k.look); if (t < 1.2f) soon = true; if (pd[f] >= 8) continue;
                float mx = x + ux * t, my = y + uy * t, need = pfr[f] ? .52f : k.need, risk = x > -.25f ? Clamp((need - (float)Math.Sqrt(mx * mx + my * my)) / need, 0, 1) * Clamp(1.2f - t / k.look, 0, 1) : 0;
                float side = Math.Abs(my) < k.right ? (ux < -.6f * v - .3f ? 1 : y > 0 ? -1 : 1) : my > 0 ? -1 : 1; bend += risk * side; if (risk > top) top = risk;
                if (x > 0 && x < 2 && Math.Abs(y) < .42f) { if (ux + v > .25f) lead = Math.Min(lead, Math.Max(ux + v, 0) + (x - .8f) * k.gapk); else if (x < .62f) stop = true; }
            }
            float bendBy = 1; if (soft != null && !halt[i])
            {
                var q = soft.x; q[0] = 0; q[1] = v / 2; q[2] = w / 2; q[3] = Math.Min(lead, 3) / 3; q[4] = crossing[i] ? 1 : 0; q[5] = soon ? 1 : 0; q[6] = top; q[7] = Math.Min(stuck[i], 3) / 3; q[8] = Math.Min(kerb[i], 10) / 10; q[9] = acc[i] / 3; q[10] = Math.Min(ring[i * 12], 5) / 5; q[11] = Clamp(bend, -1, 1); q[12] = Clamp(want, -1, 1); q[13] = member[i] == 0 ? 0 : 1;
                soft.Think(); if (!crossing[i]) w *= soft.y[4]; bendBy = soft.y[5];
            }
            bend *= k.bend * bendBy; w *= 1 - k.brake * Math.Min(soon ? top : 0, 1); w = Math.Min(w, Math.Max(lead, 0)); if (stop) w = Math.Min(w, .25f);
            int r = i * 12; float lf = Math.Min(Math.Min(ring[r + 2], ring[r + 4]), ring[r + 6] * 1.3f), rt = Math.Min(Math.Min(ring[r + 1], ring[r + 3]), ring[r + 5] * 1.3f); bend += (lf < rt ? 1 : -1) * Clamp(1 - Math.Min(lf, rt) / k.wall, 0, 1) * k.wallk; if (ring[r] < .6f) w = Math.Min(w, .5f);
            if (stuck[i] > 2.5f) w = Math.Max(w, .55f); bool go = wish[i] > .05f; if (go) w = Math.Max(w * Clamp(1.15f - Math.Abs(want) * k.slow, .25f, 1), lead > .2f ? Math.Min(k.creep, wish[i]) : 0);
            goAcc[i] = Clamp((w - v) / k.tau, -3.5f, 1.8f); goTurn[i] = Clamp(k.gain * Wrap(want + Clamp(bend, -1.2f, 1.2f)), -3, 3); goStand[i] = halt[i] || !go;
        }
        void Network(int i)
        {
            float[] a = layerA, b = layerB; Array.Copy(input, i * Inputs, a, 0, Inputs); var z = habits.sizes;
            for (int l = 0; l + 1 < z.Length; l++)
            {
                int n = z[l], m = z[l + 1]; var w = habits.weight[l]; Array.Copy(habits.bias[l], b, m);
                for (int j = 0; j < n; j++) { float x = a[j]; if (x == 0) continue; int o = j * m; for (int k = 0; k < m; k++) b[k] += x * w[o + k]; }
                if (l + 2 < z.Length) for (int k = 0; k < m; k++) if (b[k] < 0) b[k] = 0; var t = a; a = b; b = t;
            }
            goAcc[i] = a[0] * 3; goTurn[i] = a[1] * 3; goStand[i] = a[2] > 0 || halt[i];
        }

        readonly float[] pushX = new float[N], pushY = new float[N]; public readonly bool[] touch = new bool[N];
        readonly sbyte[] roundWay = new sbyte[N]; readonly int[] roundAt = new int[N], roundFrom = new int[N];      // round a standing car: which way, last touched, since when
        void Move()
        {
            var g = area;
            for (int i = 0; i < N; i++)
            {
                pushX[i] = pushY[i] = 0; touch[i] = false; if (!Moves(i)) { acc[i] = turn[i] = 0; waits[i] = false; continue; }
                ref var b = ref world.now[i]; float a = goStand[i] ? -Math.Min(b.speed / DT, 3.5f) : Clamp(goAcc[i], -3.5f, 1.8f); b.speed = Clamp(b.speed + a * DT, 0, 3.6f); float m = 1.1f + 1.7f / Math.Max(b.speed, .45f), w = Clamp(goTurn[i], -m, m); if (b.speed < .05f) w = Clamp(w, -1.5f, 1.5f);
                acc[i] = a; turn[i] = w; b.heading = Wrap(b.heading + w * DT); waits[i] = goStand[i]; b.x += b.speed * Cos(b.heading) * DT; b.y += b.speed * Sin(b.heading) * DT;
                float d = g.Soft(g.wallField, b.x, b.y) - .25f; touch[i] = d < .2f;
                if (d < .18f) { float x = g.Soft(g.wallField, b.x + .3f, b.y) - g.Soft(g.wallField, b.x - .3f, b.y), y = g.Soft(g.wallField, b.x, b.y + .3f) - g.Soft(g.wallField, b.x, b.y - .3f), l = Math.Max((float)Math.Sqrt(x * x + y * y), .05f), k = Math.Min(.18f - d, .15f); b.x += x / l * k; b.y += y / l * k; }
                if (!careless) for (int k = World13.People; k < World13.All; k++)      // a standing car is a wall
                {
                    ref var o = ref world.now[k]; if (!o.here) continue; float x = b.x - o.x, y = b.y - o.y; if (x * x + y * y > 90) continue;
                    if (Math.Abs(o.speed) > (crossing[i] ? .3f : .9f))      // one that drives past too close: a step back from it
                    {
                        float co = Cos(o.heading), si = Sin(o.heading), on = (x * co + y * si) * Math.Sign(o.speed), off = y * co - x * si, gap = Math.Abs(off) - o.width / 2; if (on < -o.length / 2 - .3f || on > o.length / 2 + .3f + Math.Min(Math.Abs(o.speed), 8) * .5f || gap > .55f) continue;
                        float to = off < 0 ? -1 : 1, mine = b.speed * (Sin(b.heading) * co - Cos(b.heading) * si) * to, step = Math.Min(.11f, .55f - gap) - Math.Min(mine, 0) * DT; float nx = b.x - si * to * step, ny = b.y + co * to * step; if (g.Soft(g.wallField, nx, ny) > .3f) { b.x = nx; b.y = ny; } continue;
                    } float c = Cos(o.heading), e = Sin(o.heading), u = x * c + y * e, l = y * c - x * e, p = o.length / 2 + .2f - Math.Abs(u), q = o.width / 2 + .2f - Math.Abs(l); if (p <= 0 || q <= 0) continue;
                    // who walks against it goes round it: first to the nearer corner, and then on the same way round (the other way after 10 s)
                    float along = Cos(b.heading) * c + Sin(b.heading) * e, across = Sin(b.heading) * c - Cos(b.heading) * e, slip = 0; bool flank = q < p; if (b.speed > .3f && (flank ? across * l : along * u) < 0)
                    {
                        if (tick - roundAt[i] > 25) { roundWay[i] = (sbyte)((flank ? -1 : 1) * (u < 0 ? -1 : 1) * (l < 0 ? -1 : 1)); roundFrom[i] = tick; } else if (tick - roundFrom[i] > 100) { roundWay[i] = (sbyte)-roundWay[i]; roundFrom[i] = tick; }
                        roundAt[i] = tick; if (!crossing[i] && kerb[i] > 2 || tick - roundFrom[i] > 20) slip = (flank ? -.7f * roundWay[i] * (l < 0 ? -1 : 1) - along * b.speed : .7f * roundWay[i] * (u < 0 ? -1 : 1) - across * b.speed) * DT;
                    }
                    if (flank) { q = Math.Min(q, .15f) * Math.Sign(l); b.x += -e * q + c * slip; b.y += c * q + e * slip; } else { p = Math.Min(p, .15f) * Math.Sign(u); b.x += c * p - e * slip; b.y += e * p + c * slip; }
                }
                stuck[i] = b.speed < .25f && pau[i] <= 0 && !reason[i] ? stuck[i] + DT : Math.Max(stuck[i] - 3 * DT, 0);
                b.intent = crossing[i] ? Intent13.Cross : goStand[i] ? Intent13.Wait : kerb[i] < 2 ? Intent13.StepOut : Intent13.Go;
            }
            for (int i = 0; i < N; i++) if (world.now[i].here) for (int j = i + 1; j < N; j++)
            {
                if (!world.now[j].here) continue; float x = world.now[j].x - world.now[i].x, y = world.now[j].y - world.now[i].y, d = x * x + y * y; if (d >= .36f * .36f) continue; d = (float)Math.Sqrt(d); d = (d - .36f) / 2 / Math.Max(d, .05f); pushX[i] += x * d; pushY[i] += y * d; pushX[j] -= x * d; pushY[j] -= y * d;
            }
            for (int i = 0; i < N; i++) if (Moves(i)) { world.now[i].x += pushX[i]; world.now[i].y += pushY[i]; }
            for (int i = 0; i < N; i++)                               // the next friend steps out when the door is free
            {
                if (!pend[i]) continue; int p = bodyOf[i]; ref var b = ref world.now[i]; bool free = true, alone = true;
                for (int j = 0; j < N && free; j++) if (world.now[j].here) { float x = world.now[j].x - b.x, y = world.now[j].y - b.y, d = x * x + y * y; if (d < .95f * .95f || bodyOf[j] != p && d < 1.7f * 1.7f) free = false; }
                for (int j = 0; j < party[p].n; j++) { int k = Slot(ref party[p], j); if (bodyOf[k] == p && world.now[k].here) alone = false; }
                if (free || alone) { b.here = true; pend[i] = false; if (free) b.speed = .6f; world.before[i] = b; }
            }
        }
        void Arrivals()
        {
            for (int i = 0; i < N; i++)
            {
                if (!Moves(i)) continue; int p = bodyOf[i]; ref var q = ref party[p]; float l = q.rn - 1 - s[i]; if (l >= 2.4f) continue; int e = wayPool.At(p, q.rn - 1); float d = (float)Area13.Far(wx[e] - world.now[i].x, wy[e] - world.now[i].y); if (!(d < 1.05f || l < .9f && d < 1.8f)) continue;
                bool all = true;
                if (Outdoor(q.goal))
                {
                    stand[i] = true; world.now[i].speed = 0; world.now[i].intent = Intent13.Stop; Seat(i, q.goal, area.type[q.goal] == habits.bus);
                    for (int j = 0; j < q.n; j++) { int k = Slot(ref q, j); if (bodyOf[k] == p && !stand[k] && (world.now[k].here || pend[k])) all = false; }
                }
                else { Free(i); for (int j = 0; j < q.n; j++) if (bodyOf[Slot(ref q, j)] == p) all = false; if (all) q.body = false; }
                if (all) Arrive(p);
            }
        }
        void Free(int i) { world.now[i].here = false; bodyOf[i] = -1; stand[i] = sit[i] = pend[i] = false; }
        void Drop(int p) { ref var q = ref party[p]; for (int j = 0; j < q.n; j++) { int k = Slot(ref q, j); if (bodyOf[k] == p) Free(k); } q.body = false; }
        void Seat(int i, int place, bool turnOnly)
        {
            ref var p = ref party[bodyOf[i]]; bool bench = area.type[place] == habits.bench; double f = area.face[place], o = (member[i] - (p.n - 1) / 2.0) * .65 + (bench ? 0 : (Dice13.Rnd(p.key, (uint)p.trip, 81) - .5) * 4); float x = (float)(area.px[place] - Math.Sin(f) * o), y = (float)(area.py[place] + Math.Cos(f) * o);
            if (!bench && area.Soft(area.wallField, x, y) < .6f) { x = (float)area.px[place]; y = (float)area.py[place]; }
            if (!turnOnly) { world.now[i].x = x; world.now[i].y = y; } world.now[i].heading = (float)f; sit[i] = bench;
        }

        void Second()
        {
            for (int i = 0; i < N; i++) { int p = bodyOf[i]; if (p >= 0 && Moves(i) && party[p].state == State13.Walk && (member[i] == 0 || bodyOf[party[p].b0] != p || !world.now[party[p].b0].here)) party[p].s = s[i]; }
            Day();
            for (int i = 0; i < N; i++) { int p = bodyOf[i]; if (p >= 0 && party[p].born && world.now[i].here) { stand[i] = sit[i] = false; s[i] = 0; world.now[i].speed = .3f; } }      // up from the bench
            for (int i = 0; i < N; i++)
            {
                int p = bodyOf[i]; if (p < 0) continue; ref var q = ref party[p];
                if (q.state == State13.Walk)
                {
                    if (q.pause > second && pau[i] <= 0) { pau[i] = (float)(q.pause - second); aside[i] = pau[i]; }
                    if (i == q.b0 && world.now[i].here && q.kind != habits.jogger && second - q.chat > 240 && q.pause < second) Meet(i, p);
                }
                if (!Near(i, radius + 12)) Drop(p);
            }
            Enter(false); for (int i = 0; i < party.Length; i++) party[i].born = false;
        }
        /// Someone they know: both stop for a chat.
        void Meet(int i, int p)
        {
            for (int j = 0; j < N; j++)
            {
                int o = bodyOf[j]; if (o < 0 || o == p || !world.now[j].here) continue; float x = world.now[j].x - world.now[i].x, y = world.now[j].y - world.now[i].y; if (x * x + y * y >= 3.2f * 3.2f) continue;
                ref var a = ref party[p]; ref var b = ref party[o]; if (b.kind == habits.jogger || b.state != State13.Walk || second - b.chat < 240 || b.pause > second || Dice13.Rnd(a.key, b.key, 90) >= .05 || !Calm(p) || !Calm(o)) continue;
                a.pause = b.pause = second + 10 + 35 * Dice13.Rnd(a.key, b.key, 91); a.note = b.note = Pose13.Chat; a.chat = b.chat = second; return;
            }
        }
        /// The way of a party changed under its bodies: find their places on it.
        void Again(int p)
        {
            for (int j = 0; j < party[p].n; j++)
            {
                int i = Slot(ref party[p], j); if (bodyOf[i] != p || stand[i]) continue; int q = (int)s[i], a = Math.Max(0, q - 14), b = Math.Min(party[p].rn, q + 8); float least = 1e18f; s[i] = Math.Min(s[i], party[p].rn - 1);
                for (int k = a; k < b; k++) { int w = wayPool.At(p, k); float x = wx[w] - world.now[i].x, y = wy[w] - world.now[i].y, d = x * x + y * y; if (d < least) { least = d; s[i] = k; } }
            }
        }
        /// Bodies for the nearest at the start, later for those who come out of a door or walk in from far off.
        void Enter(bool start)
        {
            int free = 0; for (int i = 0; i < N; i++) if (bodyOf[i] < 0) free++;
            double after = -1; int afterId = -1;
            while (free > 0)
            {
                int pick = -1; double least = 1e18;                   // the next in order of distance
                for (int i = 0; i < party.Length; i++)
                {
                    ref var p = ref party[i]; if (p.body || p.state == State13.Inside || p.state == State13.Walk && p.rn < 2) continue; Where(i, out var x, out var y); double d = Area13.Far(x - focusX, y - focusY); if (d >= radius || !(start || d > radius - 25 || p.born || p.state == State13.Walk && p.s < 3)) continue;
                    if (!start && p.born) d = 0; if (d < after || d == after && i <= afterId || d >= least) continue; least = d; pick = i;
                }
                if (pick < 0) return; after = least; afterId = pick; ref var q = ref party[pick]; Where(pick, out var qx, out var qy); float room = tick > 0 && !start ? 1.7f : .9f; bool ok = true;
                for (int j = 0; j < N && ok; j++) if (world.now[j].here) { double x = world.now[j].x - qx, y = world.now[j].y - qy; if (x * x + y * y < room * room) ok = false; }
                if (!ok) { if (q.state == State13.Walk && q.born) q.s = 0; continue; }
                if (q.state == State13.Walk) { int w = wayPool.At(pick, (int)q.s); if (wcs[w] >= 0 && wcs[w] - (int)q.s < 1.5f) continue; }      // nobody appears on a crossing
                if (q.n > free) continue; Put(pick, start || q.s > 3); free -= q.n;
            }
        }
        void Where(int i, out double x, out double y) { ref var p = ref party[i]; if (p.state == State13.Walk) { int w = wayPool.At(i, (int)p.s); x = wx[w]; y = wy[w]; } else { x = area.px[p.place]; y = area.py[p.place]; } }
        void Put(int p, bool snap)
        {
            ref var q = ref party[p]; q.body = true; int i = -1;
            for (int j = 0; j < q.n; j++)
            {
                i++; while (bodyOf[i] >= 0) i++; if (j == 0) q.b0 = i; else if (j == 1) q.b1 = i; else q.b2 = i; bool walk = q.state == State13.Walk, late = j > 0 && !snap && walk; ref var b = ref world.now[i];
                bodyOf[i] = p; member[i] = j; b.id = p * 4 + j; b.here = !late; pend[i] = late; pace[i] = (float)q.pace; habit[i] = (float)(.45 + .55 * Dice13.Rnd80(q.key)); stand[i] = !walk; sit[i] = false; acc[i] = turn[i] = stuck[i] = pau[i] = aside[i] = round[i] = 0; room[i] = 9; waits[i] = false; b.speed = 0; b.intent = Intent13.Go;
                if (walk)
                {
                    float at = 0; if (snap) { at = q.s - (wh[wayPool.At(p, (int)q.s)] <= .7f + .36f * (q.n - 1) ? .95f * j : 0); at = Math.Min(Math.Max(at, 0), q.rn - 1.01f); }
                    s[i] = at; OnWay(p, at, out var x, out var y, out var dx, out var dy, out var half, out _); float o = Lane(i, half); b.x = x - dy * o; b.y = y + dx * o; b.heading = (float)Math.Atan2(dy, dx); b.speed = snap ? pace[i] : .6f;
                }
                else Seat(i, q.place, false);
                world.before[i] = b;
            }
        }
    }
}
