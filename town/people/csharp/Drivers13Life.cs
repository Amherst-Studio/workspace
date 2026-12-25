// What drivers do besides driving on: park and get out, get in and drive off, stop for a bus stop, pass a bicycle, make way for a siren; and what kind of driver each one is.
using System;

namespace Amherst
{
    /// One kind of driver. The law layer never reads this: a kind can be slower, later or longer than the law allows, and the only lapses are the numbers here.
    internal struct Manner13
    {
        public string name; public float share;
        public float pace, spread;                                  // share of the highest legal speed; never above it
        public float headway;                                       // times the usual distance
        public float gap;                                           // seconds more than needed before they pull out
        public float roll;                                          // m/s at which they take a stop sign for done (0.12: a full stop). Lapse: 1.3 m/s is 3 mph
        public float signal;                                        // metres before a turn at which they signal; the manual asks for 100 feet (30 m). Lapse: later
        public float astray;                                        // chance at each street that they change their mind about where to go
    }

    internal sealed partial class Drivers13Core
    {
        // invented shares and numbers
        public static readonly Manner13[] Manners =
        {
            new Manner13 { name = "usual", share = .56f, pace = .95f, spread = .05f, headway = 1, gap = 0, roll = .12f, signal = 32 },
            new Manner13 { name = "hurried", share = .16f, pace = 1, spread = 0, headway = .85f, gap = -.3f, roll = 1.3f, signal = 12 },
            new Manner13 { name = "careful", share = .14f, pace = .87f, spread = .04f, headway = 1.25f, gap = 1, roll = .12f, signal = 45 },
            new Manner13 { name = "new licence", share = .06f, pace = .84f, spread = .06f, headway = 1.35f, gap = 1.6f, roll = .12f, signal = 50 },
            new Manner13 { name = "lost", share = .05f, pace = .8f, spread = .06f, headway = 1.1f, gap = .6f, roll = .12f, signal = 10, astray = .12f },
            new Manner13 { name = "at work", share = .03f, pace = .93f, spread = .03f, headway = 1.15f, gap = .3f, roll = .12f, signal = 40 },     // buses, always
        };
        public readonly byte[] manner = new byte[N]; public readonly bool[] siren = new bool[N]; public float parkShare = .3f, sirenShare = .25f;
        public People13Core people;                                 // set it, and who parks walks on, and who drives off has walked there
        public int parked, drivenOff, gotOut, arrived;

        // ------------------------------------------------------------ bays
        // a bay is free (0), kept for car n or taken by it (n), or the owner's (-1: a parked car of the game stands there)
        public byte[] bayKind; public float[] bayUntil; byte[] bayDo;                         // 0 nothing, 1 somebody is on the way to it, 2 they are in it
        readonly byte[] man = new byte[N]; readonly float[] manT = new float[N], manWait = new float[N], manYaw = new float[N], manX = new float[N], manY = new float[N], manSide = new float[N]; readonly bool[] manBack = new bool[N];
        int[] myBays; int myBayCount; int[] bayGoal;
        /// The bays of this area that a car can get into and out of on its lane without standing on a crossing.
        void Bays()
        {
            Sides(); bayKind = new byte[roads.bays]; bayUntil = new float[roads.bays]; bayDo = new byte[roads.bays]; bayGoal = new int[roads.bays]; myBays = new int[roads.bays];
            for (int b = 0; b < roads.bays; b++)
            {
                int t = roads.bayLane[b]; bayGoal[b] = -1; for (int g = roads.gates; g < roads.gates + roads.bayGoals; g++) if (roads.goalLane[g] == t) bayGoal[b] = g; if (bayGoal[b] < 0) continue; float s = roads.bayS[b], from = s - (Along(b) ? 16.5f : 9.4f), to = s + (Along(b) ? 16.5f : 3); if (from < .6f || to > roads.bar[t]) continue;
                bool ok = true; for (int k = roads.onFirst[t]; k < roads.onFirst[t + 1]; k++) if (roads.onS[k] > from - Roads13.Broad && roads.onS[k] < to + Roads13.Broad) ok = false; if (ok) myBays[myBayCount++] = b;
            }
        }
        /// A bay beside the lane, one behind the other. Where the next one is nearer than a car is long they lie side by side, and cars drive in nose first.
        bool Along(int b) { return bayAlong[b]; }
        bool[] bayAlong; 
        void Sides()
        {
            bayAlong = new bool[roads.bays]; for (int b = 0; b < roads.bays; b++) { roads.At(roads.bayLane[b], roads.bayS[b], out _, out _, out float dx, out float dy); bool along = Math.Abs((float)Math.Cos(roads.bayH[b]) * dx + (float)Math.Sin(roads.bayH[b]) * dy) > .7f; for (int c = 0; c < roads.bays && along; c++) if (c != b && Area13.Far(roads.bayX[b] - roads.bayX[c], roads.bayY[b] - roads.bayY[c]) < 4) along = false; bayAlong[b] = along; }
        }
        /// The curve between lane and bay b: from (x0, y0) looking (ux, uy) to the bay (x1, y1) looking (wx, wy). `leave`: the one a car beside the lane drives off on, forward.
        void Curve(int b, bool leave, out float x0, out float y0, out float ux, out float uy, out float x1, out float y1, out float wx, out float wy)
        {
            int t = roads.bayLane[b]; bool along = Along(b); float far = along ? 13 : 6.5f; roads.At(t, roads.bayS[b] + (leave ? far : -far), out x0, out y0, out ux, out uy); x1 = roads.bayX[b]; y1 = roads.bayY[b]; wx = (float)Math.Cos(roads.bayH[b]); wy = (float)Math.Sin(roads.bayH[b]); if (!along) { roads.At(t, roads.bayS[b], out _, out _, out float ex, out float ey); if (Math.Abs(wx * ex + wy * ey) > .7f) { wx = -ey; wy = ex; } }
            float turn = along ? wx * ux + wy * uy : (wx * (x1 - x0) + wy * (y1 - y0)); if (turn < 0) { wx = -wx; wy = -wy; }
        }
        static void Bezier(float t, float x0, float y0, float ux, float uy, float x1, float y1, float wx, float wy, out float x, out float y, out float dx, out float dy)
        {
            float d = .5f * (float)Math.Sqrt((x1 - x0) * (x1 - x0) + (y1 - y0) * (y1 - y0)), ax = x0 + ux * d, ay = y0 + uy * d, bx = x1 - wx * d, by = y1 - wy * d, r = 1 - t, a = r * r * r, b = 3 * r * r * t, c = 3 * r * t * t, e = t * t * t;
            x = a * x0 + b * ax + c * bx + e * x1; y = a * y0 + b * ay + c * by + e * y1; dx = 3 * r * r * (ax - x0) + 6 * r * t * (bx - ax) + 3 * t * t * (x1 - bx); dy = 3 * r * r * (ay - y0) + 6 * r * t * (by - ay) + 3 * t * t * (y1 - by);
        }
        /// One step of a car on its way into (man 1) or out of (2) a bay, or standing in it with somebody at the door (3 just parked, 4 about to leave).
        void Manoeuvre(int i)
        {
            int b = goalBay[i], t = roads.bayLane[b]; ref var car = ref roads.vehicle[kindOf[i]]; bool leave = man[i] == 2 && !manBack[i]; still[i] = 0; ref var me = ref world.now[First + i];
            if (man[i] >= 3)
            {
                v[i] = 0; me.intent = Intent13.Stop; manWait[i] -= Dt; if (manWait[i] > 0) { Place(i, 1, false); return; }
                if (man[i] == 3) { float hx = (float)Math.Cos(manYaw[i]), hy = (float)Math.Sin(manYaw[i]); if (people != null && people.FromCar(manX[i] - hy * (car.width / 2 + .5f), manY[i] + hx * (car.width / 2 + .5f))) gotOut++; bayTaken[b] = id[i]; bayKind[b] = kindOf[i]; bayDo[b] = 0; bayUntil[b] = (float)clock + 60 + (float)Chance() * (float)Chance() * 1500; goalBay[i] = -1; parked++; man[i] = 0; Leave(i); return; }
                me.intent = Intent13.TurnLeft; if (!Clear(i, b, t)) { Place(i, 1, false); return; }
                man[i] = 2; manT[i] = 1; manWait[i] = 0; bayTaken[b] = 0; drivenOff++;
            }
            Curve(b, leave, out float x0, out float y0, out float ux, out float uy, out float x1, out float y1, out float wx, out float wy); if (leave) { ux = -ux; uy = -uy; wx = -wx; wy = -wy; }      // drawn from the lane to the bay, driven the other way
            Bezier(manT[i], x0, y0, ux, uy, x1, y1, wx, wy, out float x, out float y, out float dx, out float dy); float slope = Math.Max((float)Math.Sqrt(dx * dx + dy * dy), .5f), to = man[i] == 1 ? 1 : -1, left = (to > 0 ? 1 - manT[i] : manT[i]) * slope, want = Math.Min(man[i] == 1 ? 2.8f : manBack[i] ? 1.5f : 3, to > 0 ? .4f + left * .8f : 3);
            // people first; but where one after another walks past, the car that has stood in their way for 4 s goes on slowly and stops only for who is right before it
            bool some = Someone(i, x, y, dx / slope * to, dy / slope * to, v[i], false); if (!some) manWait[i] = Math.Max(0, manWait[i] - Dt); else if (v[i] < .1f) manWait[i] += Dt; if (some) want = manWait[i] > 4 && !Someone(i, x, y, dx / slope * to, dy / slope * to, v[i], true) ? .7f : 0;
            v[i] += Math.Max(-3 * Dt, Math.Min(1.3f * Dt, want - v[i])); if (v[i] < 0) v[i] = 0; manT[i] += to * v[i] * Dt / slope; me.intent = to > 0 ? roads.baySide[b] > 0 ? Intent13.TurnRight : Intent13.TurnLeft : Intent13.TurnLeft;
            if (to > 0 && manT[i] >= 1) { manT[i] = 1; man[i] = 3; manWait[i] = 2.5f + 3 * (float)Chance(); }
            Place(i, Math.Max(0, Math.Min(1, manT[i])), leave);
            if (to < 0 && manT[i] <= 0) { man[i] = 0; goalBay[i] = -1; manWait[i] = 0; side[i] = sideTo[i] = 0; if (manBack[i]) v[i] = 0; }
        }
        /// Where the car is on the curve, and what of the lane it still covers.
        void Place(int i, float q, bool leave)
        {
            int b = goalBay[i], t = roads.bayLane[b]; ref var car = ref roads.vehicle[kindOf[i]]; Curve(b, leave, out float x0, out float y0, out float ux, out float uy, out float x1, out float y1, out float wx, out float wy); if (leave) { ux = -ux; uy = -uy; wx = -wx; wy = -wy; }
            Bezier(q, x0, y0, ux, uy, x1, y1, wx, wy, out float x, out float y, out float dx, out float dy); if (leave) { dx = -dx; dy = -dy; } float l = Math.Max((float)Math.Sqrt(dx * dx + dy * dy), 1e-3f); dx /= l; dy /= l; if (man[i] == 1) { float o = manSide[i] * (1 - q) * (1 - q); x -= dy * o; y += dx * o; } manX[i] = x; manY[i] = y; manYaw[i] = (float)Math.Atan2(dy, dx);
            roads.At(t, roads.bayS[b], out float ax, out float ay, out float ex, out float ey); float on = (x - ax) * ex + (y - ay) * ey, off = -(x - ax) * ey + (y - ay) * ex, cos = Math.Abs(dx * ex + dy * ey), sin = Math.Abs(dx * ey - dy * ex), wide = (sin * car.length + cos * car.width) / 2, deep = (cos * car.length + sin * car.width) / 2; s[i] = Math.Min(roads.bayS[b] + on - deep + car.length, roads.len[t] - .1f); side[i] = Math.Sign(off) * Math.Max(0, Math.Abs(off) - wide + car.width / 2);
            if (man[i] == 2) { side[i] = 0; if (manBack[i]) s[i] = roads.bayS[b] - 6.5f + car.length / 2; }      // who drives off has the lane, all of what is needed
        }
        /// Is anybody near the car at (x, y) that moves towards (dx, dy), or will be in a second? People go first beside the street and on it.
        bool Someone(int i, float x, float y, float dx, float dy, float speed, bool only)
        {
            ref var car = ref roads.vehicle[kindOf[i]]; float half = car.length / 2, wide = car.width / 2;
            for (int k = 0; k < World13.People; k++)
            {
                ref var p = ref world.now[k]; if (!p.here) continue; float ex = p.x - x, ey = p.y - y; if (ex * ex + ey * ey > 64) continue; float u = ex * dx + ey * dy, l = -ex * dy + ey * dx, c = (float)Math.Cos(p.heading) * p.speed, s = (float)Math.Sin(p.heading) * p.speed, u2 = u + c * dx + s * dy, l2 = l - c * dy + s * dx;
                if (only) { if (u > 0 && u < half + 1 && Math.Abs(l) < wide + .15f) return true; continue; }
                if (u > -half && u < half + .7f + speed * .9f && Math.Abs(l) < wide + .45f || u2 > -half - .3f && u2 < half + 1 + speed && Math.Abs(l2) < wide + .6f && u > -half - .3f) return true;
            }
            return false;
        }
        /// How far to the right the car may go here: up to 0.6 m from the kerb, and not where people cross.
        float Edge(int i, float most)
        {
            int t = way[i * Way + at[i]]; for (int k = roads.onFirst[t]; k < roads.onFirst[t + 1]; k++) if (roads.onS[k] > s[i] - 8 && roads.onS[k] < s[i] + 14) return 0; roads.At(t, Math.Max(0, Math.Min(s[i], roads.len[t])), out float x, out float y, out float dx, out float dy); float r = 0; while (r < 4 && area.KindAt(x - dy * r, y + dx * r) == Area13.Street) r += .2f; return Math.Max(0, Math.Min(most, r - roads.vehicle[kindOf[i]].width / 2 - .6f));
        }
        /// Nobody comes on lane t for whom a car that pulls out of bay b would be in the way (c. 89 s. 8, s. 4A), and nobody has been promised the room.
        bool Clear(int i, int b, int t)
        {
            float L = roads.vehicle[kindOf[i]].length, s0 = roads.bayS[b] - (manBack[i] ? 6.5f : 0) - L / 2, s1 = roads.bayS[b] + (manBack[i] ? 0 : 13) + L / 2; if (Promised(i, t)) return false;
            for (int q = trackHead[t]; q >= 0; q = trackNext[q]) if (foreign[trackCar[q]] && trackRear[q] < s1 + 6 && trackFront[q] > s0 - 2 - trackV[q] * 5.5f && Math.Abs(trackSide[q]) < 2.2f) return false;
            for (int j = 0; j < N; j++)
            {
                if (j == i || !here[j] || foreign[j] || man[j] >= 3) continue; int w = j * Way; float d = -s[j]; for (int k = at[j]; k < n[j] && d < 90; k++) { if (way[w + k] == t) { float front = -d, rear = front - roads.vehicle[kindOf[j]].length; if (front > s0 - 5 - (manWait[i] < -20 ? v[j] * v[j] / 3 + v[j] : v[j] * 5.5f) && rear < s1 + 4) return false; } d += roads.len[way[w + k]]; }
            }
            return true;
        }
        /// Once a second: who gets in, and who walks to their car.
        void BayTimes(int free)
        {
            if (people != null) { for (int k = 0; k < people.gotInCount; k++) { int b = people.gotIn[k]; if (b < roads.bays && bayDo[b] == 1) { bayDo[b] = 2; bayUntil[b] = (float)clock; } } people.gotInCount = 0; }
            for (int k = 0; k < myBayCount; k++)
            {
                int b = myBays[k]; if (bayTaken[b] <= 0 || clock < bayUntil[b] || Reserved(b)) continue; float x = roads.bayX[b] - focusX, y = roads.bayY[b] - focusY, d = x * x + y * y; if (d > 260 * 260) continue;
                if (bayDo[b] == 0 && people != null && d < 100 * 100) { roads.At(roads.bayLane[b], roads.bayS[b], out _, out _, out float ux, out float uy); if (people.ToCar(roads.bayX[b] - uy * 1.7f, roads.bayY[b] + ux * 1.7f, b)) { bayDo[b] = 1; bayUntil[b] = (float)clock + 400; } else bayUntil[b] = (float)clock + 5; continue; }
                if (bayDo[b] != 2 && d < 115 * 115) { bayDo[b] = 0; bayUntil[b] = (float)clock + 30; continue; }      // nobody came: nobody sees a car drive off on its own
                if (free < 0) continue; int g = (int)(Chance() * roads.gates); if (!Trace(free, 0, roads.bayLane[b], g)) continue; Fresh(free, bayKind[b], g, bayTaken[b]); goalBay[free] = b; man[free] = 4; manT[free] = 1; manWait[free] = 2 + 2 * (float)Chance(); manBack[free] = !Along(b); v[free] = 0; bayDo[b] = 0; Place(free, 1, false); Pose(free); trips++; return;
            }
        }
        bool Reserved(int b) { for (int i = 0; i < N; i++) if (here[i] && goalBay[i] == b) return true; return false; }
        /// May a car of this kind stop before bay b without its tail on a crossing or in the junction?
        bool Fits(int b, int kind)
        {
            int t = roads.bayLane[b]; float L = roads.vehicle[kind].length, front = roads.bayS[b] - (Along(b) ? 13 : 6.5f) + L / 2, tail = front - L - 1.4f; if (tail < .5f || !Along(b) && L > 6.2f) return false; for (int k = roads.onFirst[t]; k < roads.onFirst[t + 1]; k++) if (roads.onS[k] < front + 2 + Roads13.Broad && roads.onS[k] > tail - Roads13.Broad) return false; return true;
        }
        /// A free bay for a new trip, -1 if there is none.
        int BayFor() { for (int tries = 0; tries < 6 && myBayCount > 0; tries++) { int b = myBays[(int)(Chance() * myBayCount)]; if (bayTaken[b] != 0 || !Fits(b, pKind)) continue; float x = roads.bayX[b] - focusX, y = roads.bayY[b] - focusY; if (x * x + y * y < 260 * 260) return b; } return -1; }
        /// At the start some bays are taken; their drivers come back in the next 25 minutes.
        void FillBays() { for (int k = 0; k < myBayCount; k++) { int b = myBays[k]; if (bayTaken[b] < 0) continue; bayTaken[b] = 0; bayDo[b] = 0; if (Chance() < .6) { bayTaken[b] = nextId++; bayKind[b] = (byte)(Chance() * 6); if (!Fits(b, bayKind[b])) bayKind[b] = 1; bayUntil[b] = (float)clock + (float)Chance() * 1200; } } }

        /// Stands for a reason of its own: at a bus stop, in a bay, at the edge for a siren.
        public bool Rests(int i) { return man[i] >= 3 || aside[i] || kindOf[i] == roads.bus && busWait[i] > 0; }
        public int Manoeuvres() { int c = 0; for (int i = 0; i < N; i++) if (here[i] && man[i] != 0) c++; return c; }

        // ------------------------------------------------------------ bus stops
        /// How far to the stop this bus still has to serve on lane t, which begins d metres ahead; 1e9 if there is none.
        float BusStop(int i, int t, float d)
        {
            for (int q = 0; q < roads.stops; q++)
            {
                if (roads.stopLane[q] != t || busStop[i] == q + 1) continue; float far = d + Math.Min(roads.stopS[q], roads.bar[t] - .5f); if (far < -3) continue; if (still[i] > .5f && far < 16) { if ((busWait[i] += Dt) > 9 + 12 * Dice13.Rnd((uint)id[i], (uint)q, 44)) { busStop[i] = q + 1; busWait[i] = 0; continue; } return Math.Max(far, 0); }
                return Math.Max(far, 0);
            }
            return 1e9f;
        }

        // ------------------------------------------------------------ passing a bicycle
        readonly int[] passing = new int[N]; public int passed;
        /// Room to pass bicycle j on lane t? c. 89 s. 2 and c. 90 s. 14: at least 4 feet between, only where it is safe, and back afterwards; the other half of the street may be used if nobody comes there.
        void Pass(int i, int t, float gap, int j)
        {
            if (passing[i] == id[j] || kindOf[i] == roads.bicycle || v[j] < .5f || gap > 14 || gap < 0 || Long(i) || at[i] >= n[i] - 1 && goalS[i] - s[i] < 80) return; float mine = Math.Min(Free(i, t), v[j] + 6), dv = mine - v[j]; if (dv < 2) return; float secs = (gap + 1.8f + roads.vehicle[kindOf[i]].length + 7) / dv + 1.5f, far = secs * mine; if (s[i] + far > roads.bar[t] - 12) return;
            for (int q = roads.onFirst[t]; q < roads.onFirst[t + 1]; q++) if (roads.onS[q] > s[i] && roads.onS[q] < s[i] + far + 8) return; for (int q = trackHead[t]; q >= 0; q = trackNext[q]) { int k = trackCar[q]; if (k != i && k != j && trackFront[q] > s[i] && trackRear[q] < s[i] + far + 10) return; }
            int e = roads.a[t], o = roads.twin[e]; if (roads.lanes[e] > 1 && roads.b[t] > 0) return; if (o >= 0) { int u = roads.lane0[o]; float from = roads.len[u] - s[i]; for (int k = 0; k < N; k++) { if (k == i || !here[k] || foreign[k]) continue; float d = To2(k, u); if (d > 1e8f) continue; float front = -d; if (front < from + 6 && front > from - far - Math.Max(v[k], 8) * secs - 15) return; } if (Promised(i, u)) return; }
            passing[i] = id[j]; sideTo[i] = side[j] - (roads.vehicle[kindOf[i]].width + roads.vehicle[kindOf[j]].width) / 2 - 1.3f; passed++;
        }
        /// Metres from the front of car k to the beginning of track u, if that is on its way within 200 m; below 0 when it is on it.
        float To2(int k, int u) { float d = -s[k]; int w = k * Way; for (int q = at[k]; q < n[k] && d < 200; q++) { if (way[w + q] == u) return d; d += roads.len[way[w + q]]; } return 1e9f; }
        void Passed(int i)
        {
            if (passing[i] == 0) return; int j = -1; for (int k = 0; k < N; k++) if (here[k] && id[k] == passing[i]) j = k; if (j < 0 || way[j * Way + at[j]] != way[i * Way + at[i]] || s[i] - roads.vehicle[kindOf[i]].length > s[j] + 3 || v[i] < v[j] && s[i] < s[j] - 6) { passing[i] = 0; sideTo[i] = 0; }
        }

        // ------------------------------------------------------------ sirens
        int sirenCar = -1;
        /// c. 89 s. 7A: when an emergency vehicle comes with its siren on, drive to the right-hand edge, not into a junction, and stand until it has passed. s. 7: it goes first.
        void Sirens()
        {
            sirenCar = -1; for (int i = 0; i < N; i++) if (here[i] && !foreign[i] && siren[i] && man[i] == 0) sirenCar = i; for (int i = 0; i < N; i++) aside[i] = false; if (sirenCar < 0) return; int w = sirenCar * Way; float d = -s[sirenCar];
            for (int k = at[sirenCar]; k < n[sirenCar] && d < 75; k++) { int t = way[w + k]; for (int q = trackHead[t]; q >= 0; q = trackNext[q]) { int j = trackCar[q]; if (j == sirenCar || d + trackRear[q] < -2 || d + trackRear[q] > 70 || roads.kind[t] != Roads13.Lane || man[j] != 0) continue; aside[j] = true; } if (roads.kind[t] == Roads13.Lane) { int u = roads.twin[roads.a[t]]; if (u >= 0) { u = roads.lane0[u]; for (int q = trackHead[u]; q >= 0; q = trackNext[q]) { int j = trackCar[q]; float on = d + roads.len[t] - trackFront[q]; if (on > -6 && on < 80 && man[j] == 0) aside[j] = true; } } int g = roads.lamp[roads.a[t]]; if (g >= 0) { int p = roads.axis[roads.a[t]] * 2 + 1; lampAsk[g * 4 + p] = 3; if (lampPhase[g] != p) for (int z = 0; z < 4; z++) if (z != p) lampAsk[g * 4 + z] = 0; } } d += roads.len[t]; }
        }
        /// May the siren use the other half of the street? Only while everybody who comes there stands at the edge, or nobody comes.
        bool Room(int i)
        {
            int w = i * Way, t = way[w + at[i]]; if (roads.kind[t] != Roads13.Lane || roads.lanes[roads.a[t]] > 1 || s[i] < 3 || roads.bar[t] - s[i] < 12) return false; int u = roads.twin[roads.a[t]]; bool some = false; for (int q = trackHead[t]; q >= 0; q = trackNext[q]) { int j = trackCar[q]; if (j != i && trackFront[q] > s[i]) { if (side[j] < .8f || v[j] > 1) return Math.Abs(side[i]) > 1 && trackRear[q] - s[i] > 12; some = true; } }
            if (!some) return false; if (u >= 0) { u = roads.lane0[u]; float me = roads.len[u] - s[i]; for (int j = 0; j < N; j++) { if (j == i || !here[j] || foreign[j]) continue; float d = To2(j, u); if (d < 1e8f && -d < me + 8 && -d > me - 60 && side[j] < .8f) return false; } } return true;
        }
        readonly bool[] aside = new bool[N];
        /// Does the siren want through the junction of way c soon?
        bool SirenNear(int i, int c) { if (sirenCar < 0 || i == sirenCar) return false; int w = sirenCar * Way; float d = -s[sirenCar]; int node = roads.to[roads.a[roads.a[c]]]; for (int k = at[sirenCar]; k < n[sirenCar] && d < 80; k++) { int t = way[w + k]; if (roads.kind[t] != Roads13.Lane && roads.to[roads.a[roads.a[t]]] == node) return true; d += roads.len[t]; } return false; }

        // ------------------------------------------------------------ somebody new at the wheel
        void Fresh(int i, int kind, int goal, int number)
        { signDone[i] = -1;
            kindOf[i] = (byte)kind; id[i] = number; at[i] = 0; claimTo[i] = 0; goalOf[i] = goal; goalS[i] = roads.goalS[goal]; goalBay[i] = -1; float pick = (float)Dice13.Rnd((uint)number, 39, seed); byte m = 0; for (byte k = 0; k < Manners.Length; k++) if ((pick -= Manners[k].share) < 0) { m = k; break; } if (kind == roads.bus) m = 5; manner[i] = m; siren[i] = Emergency(kind) && Dice13.Rnd((uint)number, 38, seed) < sirenShare; if (Emergency(kind)) manner[i] = 0;
            hurry[i] = Manners[manner[i]].pace + Manners[manner[i]].spread * (float)(2 * Dice13.Rnd((uint)number, 40, seed) - 1); acc[i] = side[i] = sideTo[i] = wait[i] = still[i] = stopAt[i] = age[i] = went[i] = yieldFor[i] = peopleWait[i] = roomWait[i] = busWait[i] = 0; busStop[i] = passing[i] = round[i] = aroundNode[i] = 0; roundOn[i] = -1; sideRate[i] = 0; turnedAt[i] = -99; man[i] = 0; stopped[i] = held[i] = yields[i] = false; level[i] = why[i] = 0; here[i] = true; foreign[i] = false; if (kind == roads.bicycle) side[i] = sideTo[i] = 1.1f; world.now[First + i].here = false; world.now[First + i].intent = Intent13.Go;
        }
        bool Emergency(int kind) { string q = roads.vehicle[kind].name; return q == "police" || q == "ambulance" || q == "fire_engine"; }
        /// A new goal from the lane they are on: for those who have come to the end of their way in sight, and for those who are lost. The claims they have stay.
        bool Elsewhere(int i, int goal)
        {
            int b = i * Way, k = Math.Max(claimTo[i], at[i]); while (k < n[i] && roads.kind[way[b + k]] != Roads13.Lane) k++; if (k >= n[i] || k > Way - 60) return false; int lane = way[b + k], old = goalOf[i], had = n[i]; if (roads.sign[goal][lane] == Roads13.NoWay) return false; if (!Trace(i, k, lane, goal)) { Trace(i, k, lane, old); return false; }
            goalOf[i] = goal; goalS[i] = roads.goalS[goal]; goalBay[i] = -1; return true;
        }
    }
}
