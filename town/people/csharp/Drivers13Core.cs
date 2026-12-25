// Drivers who have somewhere to go and know the law. They live in the same World13 as the people. Plain C# 9, no Unity types.
//
// The law is code (Light, MayEnter, People): it says where a car must stop and when it may enter a junction. What steers below it can only be slower.
// Two cars can not hold each other for good: a car enters a junction only with a claim on its whole way through, up to a place behind the
// junction and its crossing that has room for all of it. Claims are numbered; where two ways touch, the later number waits for the earlier one, never
// the other way round. The earliest claim waits for nobody but people, so it leaves, and then the next one is the earliest.
//
// How to use it and which section of the law is where: ../DRIVERS.md. After Start() nothing here allocates memory.
using System;

namespace Amherst
{
    internal sealed partial class Drivers13Core
    {
        public const int N = World13.Cars, Way = 512, First = World13.People; const float Dt = .1f;
        public readonly Roads13 roads; public readonly World13 world; public readonly Area13 area; public readonly uint seed;
        public float focusX, focusY; public int most = 52; public double clock; public float hourNow = 11.8f; public bool lapses = true; public int Tell = -1;

        // ---- one row per car. s: metres of the front bumper along its present track; the way is a list of tracks, `at` the present one
        public readonly bool[] here = new bool[N], foreign = new bool[N]; public readonly byte[] kindOf = new byte[N]; public readonly int[] id = new int[N], at = new int[N], n = new int[N], claimTo = new int[N];
        public readonly float[] s = new float[N], v = new float[N], acc = new float[N], side = new float[N], sideTo = new float[N], hurry = new float[N], wait = new float[N], still = new float[N], fromStop = new float[N], stopAt = new float[N], goalS = new float[N], age = new float[N], went = new float[N];
        public readonly bool[] stopped = new bool[N], sees = new bool[N], held = new bool[N], yields = new bool[N]; public readonly float[] yieldFor = new float[N], peopleWait = new float[N], roomWait = new float[N]; public readonly int[] goalBay = new int[N], goalOf = new int[N], level = new int[N], why = new int[N], blame = new int[N], who = new int[N], busStop = new int[N]; readonly float[] busWait = new float[N];
        readonly int[] way = new int[N * Way], claim = new int[N * Way]; readonly bool[] begins = new bool[N * Way];
        readonly int[] roomOf = new int[N], asks = new int[N]; int askCount;       // who waits long for room on which street
        readonly int[] signDone = new int[N];      // the last stop sign inside a claim where the car has stood
        int nextClaim = 1, nextId = 1, tick; uint dice;
        // ---- who is on which track
        const int Most = N * 8; int[] trackHead, trackNext = new int[Most], trackCar = new int[Most], touched = new int[Most]; readonly float[] trackFront = new float[Most], trackRear = new float[Most]; int used, touchedCount;
        // ---- who has a claim on which way through a junction, and who wants one
        int[] claimHead, wantHead; const int Claims = N * 24; readonly int[] claimNext = new int[Claims], claimCar = new int[Claims], claimAt = new int[Claims]; int claimFree; readonly int[] wantNext = new int[N], wantWay = new int[N]; readonly float[] wantFar = new float[N];
        // ---- people on and beside the crossings
        const int Per = 10; int[] crossCount; float[] crossU, crossV; byte[] crossDo; readonly int[] street = new int[World13.People]; int streetCount; readonly bool[] onCrossing = new bool[World13.People]; float[] crossWait, crossTurn, crossRest; bool[] crossBusy, crossFull;
        // ---- lamps: 0 left of the main street, 1 main street, 2 left of the side street, 3 side street
        public byte[] lampPhase; public float[] lampTime; byte[] lampNext; float[] lampAsk;
        public int trips, gone, waved, parkedCars; public string[] Why = { "", "car ahead", "light", "sign", "no room behind", "somebody first", "people", "zone", "end", "crossing kept free", "junction ahead" };

        public Drivers13Core(Roads13 roads, World13 world, Area13 area, uint seed)
        {
            this.roads = roads; this.world = world; this.area = area; this.seed = seed; trackHead = new int[roads.tracks]; claimHead = new int[roads.tracks]; wantHead = new int[roads.tracks]; for (int i = 0; i < roads.tracks; i++) trackHead[i] = claimHead[i] = wantHead[i] = -1;
            for (int i = 0; i < Claims; i++) claimNext[i] = i + 1; claimNext[Claims - 1] = -1; for (int i = 0; i < N; i++) wantWay[i] = -1;
            crossCount = new int[roads.cross]; crossU = new float[roads.cross * Per]; crossV = new float[roads.cross * Per]; crossDo = new byte[roads.cross * Per]; crossWait = new float[roads.cross]; crossTurn = new float[roads.cross]; crossRest = new float[roads.cross]; crossBusy = new bool[roads.cross]; crossFull = new bool[roads.cross];
            lampPhase = new byte[roads.lamps]; lampTime = new float[roads.lamps]; lampNext = new byte[roads.lamps]; lampAsk = new float[roads.lamps * 4]; for (int i = 0; i < roads.lamps; i++) { lampPhase[i] = 1; lampTime[i] = (float)Chance() * 20; }
            near = new int[4096]; nearWeight = new float[4096]; bayTaken = new int[roads.bays]; Bays();
        }
        double Chance() { return Dice13.Rnd(seed, 7001, dice++); }

        // ============================================================ ten times a second
        /// After People13Core.Step, on the same world. The owner's own cars (the player's) are set with world.Car before it and marked in `foreign`.
        public void Step()
        {
            clock += Dt; tick++; Array.Copy(world.now, First, world.before, First, N);
            for (int i = 0; i < N; i++) if (foreign[i]) Foreign(i);
            Sirens(); Lamps(); Look(); Register(); Asked();
            for (int i = 0; i < N; i++) if (here[i] && !foreign[i]) Decide(i);
            for (int i = 0; i < N; i++) if (here[i] && !foreign[i]) Move(i);
            for (int i = 0; i < N; i++) if (here[i] && !foreign[i]) Pose(i);
            Trips();
        }

        // ------------------------------------------------------------ people
        /// Which people are on, or wait at, which crossing.
        void Look()
        {
            for (int c = 0; c < crossCount.Length; c++) { crossCount[c] = 0;
                // people and cars take turns where one stream would never end: when cars have stood for people for a while, who still waits at the kerb lets some of them pass
                if (crossTurn[c] > 0) { crossTurn[c] -= crossFull[c] ? .03f : Dt; if (crossTurn[c] <= 0) crossRest[c] = 6; } else if ((crossRest[c] -= Dt) > 0) { } else if (crossBusy[c]) { if ((crossWait[c] += Dt) > Patience) { crossWait[c] = 0; crossTurn[c] = Turn; } } else crossWait[c] = Math.Max(0, crossWait[c] - Dt); crossBusy[c] = crossFull[c] = false; } streetCount = 0;
            for (int i = 0; i < World13.People; i++)
            {
                ref var m = ref world.now[i]; onCrossing[i] = false; if (!m.here) continue; bool street = area.KindAt(m.x, m.y) == Area13.Street; var list = roads.Near(m.x, m.y, out int f, out int l); float ux = (float)Math.Cos(m.heading) * m.speed, uy = (float)Math.Sin(m.heading) * m.speed;
                for (int k = f; k < l; k++)
                {
                    int c = list[k]; float ex = (roads.cbx[c] - roads.cax[c]) / roads.cl[c], ey = (roads.cby[c] - roads.cay[c]) / roads.cl[c], x = m.x - roads.cax[c], y = m.y - roads.cay[c], u = x * ex + y * ey, off = Math.Abs(x * ey - y * ex); if (u < -2.6f || u > roads.cl[c] + 2.6f || off > (street ? 5.6f : 2.4f)) continue;
                    float along = ux * ex + uy * ey; bool waits = !street && m.intent == Intent13.Wait, steps = !street && (m.intent == Intent13.StepOut || m.intent == Intent13.Cross) && (u < roads.cl[c] / 2 ? along > .3f : along < -.3f); if (!street && !waits && !steps) continue;
                    // who waits at the kerb of another crossing, or a step before this one, on ground that counts as street, is not in anybody's way
                    if (street && m.intent == Intent13.Wait) { if (off > 2.4f) continue; waits = true; }
                    if (street && !waits) { onCrossing[i] = true; if (u > 0 && u < roads.cl[c]) crossFull[c] = true; } int at = crossCount[c]; if (at >= Per) continue; crossCount[c]++; crossU[c * Per + at] = u; crossV[c * Per + at] = along; crossDo[c * Per + at] = (byte)(waits ? 0 : street ? 2 : 1);
                }
                if (street) this.street[streetCount++] = i;
            }
        }
        /// Must car i let somebody cross? c. 89 s. 11: people on my half of the street, or within 10 feet (3.05 m) of it. Also those who step out, and, as a
        /// courtesy, those who wait, until the car has stood for them long enough. lit: a green light; who waits then has red.
        /// secs: how long it takes me to be off the crossing again; nobody who walks towards my half may get there before that.
        bool People(int i, int c, float u, bool lit, bool standing, float secs)
        {
            secs = Math.Max(1.2f, Math.Min(secs, 5)); 
            float w = roads.cl[c], lo = 0, hi = w; if (w > 5) { if (u < w / 2) hi = w / 2; else lo = w / 2; }
            for (int k = c * Per; k < c * Per + crossCount[c]; k++)
            {
                float p = crossU[k], q = crossV[k]; if (crossDo[k] == 2) { if (p > lo - .8f && p < hi + .8f) return true; bool nears = p < lo ? q > .15f : q < -.15f; float comes = Math.Max(3.05f + Math.Abs(q) * 1.2f, .8f + Math.Abs(q) * (secs + .8f)); if (nears && p > lo - comes && p < hi + comes) return true; if (Math.Abs(p - u) < 2.1f) return true; }
                else if (crossDo[k] == 1) { if (!(lit && !standing) && crossTurn[c] <= 0) return true; }
                else if (!lit && crossTurn[c] <= 0) return true;
            }
            return false;
        }

        // ------------------------------------------------------------ who is where
        void Register()
        {
            for (int k = 0; k < touchedCount; k++) trackHead[touched[k]] = -1; touchedCount = used = 0;
            for (int i = 0; i < N; i++) { if (wantWay[i] >= 0) wantHead[wantWay[i]] = -1; }
            for (int i = 0; i < N; i++)
            {
                if (!here[i] || foreign[i] || man[i] != 0 && Math.Abs(side[i]) > 3.3f) { wantWay[i] = -1; continue; } float front = s[i], L = roads.vehicle[kindOf[i]].length; int b = i * Way;
                for (int k = at[i]; k >= 0 && used < Most; k--)
                {
                    int t = way[b + k]; if (front - L >= roads.len[t]) break; int e = used++; if (trackHead[t] < 0) touched[touchedCount++] = t; trackNext[e] = trackHead[t]; trackHead[t] = e; trackCar[e] = i; trackFront[e] = front; trackRear[e] = front - L; trackSide[e] = side[i]; trackV[e] = v[i]; if (front - L >= 0 || k == 0) break; front += roads.len[way[b + k - 1]];
                }
            }
            NoteOthers();
            for (int i = 0; i < N; i++)
            {
                if (!here[i] || foreign[i] || man[i] != 0) { wantWay[i] = -1; continue; } int b = i * Way;       // the next junction without a claim
                float d = -s[i]; wantWay[i] = -1; for (int k = at[i]; k + 1 < n[i] && d < 95; k++) { int t = way[b + k]; d += roads.len[t]; int c = way[b + k + 1]; if (roads.kind[c] != Roads13.Lane && k + 1 >= claimTo[i] && Real(c)) { wantFar[i] = d; if (Leads(i, k) && !Red(i, c)) wantWay[i] = c; break; } }
            }
            askCount = 0; for (int i = 0; i < N; i++) if (here[i] && !foreign[i] && roomWait[i] > 12) asks[askCount++] = i;
            for (int i = 0; i < N; i++) if (wantWay[i] >= 0) { wantNext[i] = wantHead[wantWay[i]]; wantHead[wantWay[i]] = i; }
        }
        /// Nobody stands or drives before car i on the lane at place k of its way, or on the lanes up to it.
        bool Leads(int i, int k) { int b = i * Way; for (int m = at[i]; m <= k; m++) { int t = way[b + m]; if (roads.kind[t] == Roads13.Lane) for (int q = trackHead[t]; q >= 0; q = trackNext[q]) { int j = trackCar[q]; if (j != i && way[j * Way + at[j]] == t && (m > at[i] || trackFront[q] > s[i] || trackFront[q] == s[i] && id[j] < id[i]) && !(m == k && claimTo[j] > at[j] + 1) && !(i == sirenCar && aside[j] && Beside(i, j)) && !((Rounds(i, j) || foreign[j]) && Math.Abs(side[i] - trackSide[q]) > (roads.vehicle[kindOf[i]].width + roads.vehicle[kindOf[j]].width) / 2 + .15f)) { blame[i] = j; return false; } } } return true; }
        /// Gives a claim back that car i has not used yet, and those of the cars behind it on lane t, who can not go before it does.
        void GiveBack(int i, int t, int k)
        { if (aroundNode[i] != 0 && Math.Abs(side[i]) < .5f) { round[i] = aroundNode[i] = 0; roundOn[i] = -1; sideTo[i] = 0; }
            Drop(i, k); for (int j = 0; j < N; j++) if (j != i && Relies(j, i, t)) GiveBack(j, way[j * Way + at[j]], at[j]);
        }
        /// Car j has a claim that ends on or leads over lane t, behind car i.
        bool Relies(int j, int i, int t) { if (!here[j] || foreign[j]) return false; for (int k = at[j]; k <= claimTo[j] && k < n[j] && claimTo[j] > at[j]; k++) if (way[j * Way + k] == t && (k > at[j] || s[j] < s[i])) return true; return false; }
        /// Nobody who can not stop before a junction any more counts on it that car i goes on from lane t.
        bool Free(int i, int t, int deep)
        {
            if (deep > 6) return false; for (int j = 0; j < N; j++) if (j != i && Relies(j, i, t)) { int u = way[j * Way + at[j]]; if (roads.kind[u] != Roads13.Lane || roads.bar[u] - s[j] <= v[j] * v[j] / 8 + .1f || claimTo[j] > at[j] + 1 && !begins[j * Way + at[j] + 1] || !Free(j, u, deep + 1)) return false; }
            return true;
        }
        /// Somebody has claimed a way on from lane t: nobody may come before that car now.
        bool Promised(int i, int t) { for (int j = 0; j < N; j++) if (j != i && here[j] && !foreign[j]) for (int k = at[j]; k + 1 < claimTo[j]; k++) if (way[j * Way + k] == t) return true; return false; }
        /// For the test: a claim nobody holds.
        public string Lost() { for (int c = 0; c < claimHead.Length; c++) for (int e = claimHead[c]; e >= 0; e = claimNext[e]) { int i = claimCar[e], k = claimAt[e]; if (!here[i] || way[i * Way + k] != c || claim[i * Way + k] == 0 || k >= claimTo[i] && k >= at[i]) return $"way {c} slot {i} at {at[i]} claimAt {k} claimTo {claimTo[i]} number {claim[i * Way + k]} here {here[i]} way there {way[i * Way + k]}"; } return null; }
        void Drop(int i, int k) { int b = i * Way; for (int m = k + 1; m < claimTo[i]; m++) if (claim[b + m] > 0) Unclaim(i, m); if (claimTo[i] > k + 1) claimTo[i] = k + 1; }
        /// Its rank in the order of c. 89 s. 8 and 9, and whether a light stops it: then it takes no part in who goes first.
        bool Red(int i, int c)
        {
            int e = roads.a[roads.a[c]]; Rule13 r = roads.rule[e]; level[i] = r == Rule13.Yield ? 1 : r == Rule13.Stop ? 2 : r == Rule13.Driveway ? 3 : 0; if (r != Rule13.Signal || Light(e, roads.kind[c] == Roads13.Left || roads.kind[c] == Roads13.Round) == 0) return false;
            level[i] = 4; return roads.kind[c] != Roads13.Right || !stopped[i];
        }
        bool Long(int i) { return roads.vehicle[kindOf[i]].length > 7; }
        /// A place where ways meet, not only a joint between two pieces of one street.
        public bool Real(int c) { return roads.touchFirst[c + 1] > roads.touchFirst[c] || roads.rule[roads.a[roads.a[c]]] != Rule13.None; }

        // ------------------------------------------------------------ lamps
        /// 0 green, 1 yellow, 2 red. Left turns have their own green when somebody has waited for one; on the common green they wait for a gap.
        public int Light(int edge, bool left)
        {
            int g = roads.lamp[edge]; if (g < 0) return 0; int ph = lampPhase[g], ax = roads.axis[edge]; float t = lampTime[g]; if (ph >> 1 != ax) return 2; bool lefts = (ph & 1) == 0; if (lefts && !left) return 2; float green = lampNext[g] == 255 ? 999 : 0; return green > 0 ? 0 : t < Yellow ? 1 : 2;
        }
        const float Patience = 9, Turn = 7, Yellow = 3.5f, AllRed = 1.2f;
        void Lamps()
        {
            for (int g = 0; g < roads.lamps; g++)
            {
                float dx = roads.lampX[g] - focusX, dy = roads.lampY[g] - focusY; if (dx * dx + dy * dy > 400 * 400) { lampNext[g] = 255; continue; }
                lampTime[g] += Dt; for (int k = 0; k < 4; k++) lampAsk[g * 4 + k] = Math.Max(0, lampAsk[g * 4 + k] - Dt); int ph = lampPhase[g];
                if (lampNext[g] == 255)
                {
                    // green: at least 7 s, at most 40 (a left turn's own green 5 to 10); it ends early when nobody else comes on it
                    float t = lampTime[g], least = (ph & 1) == 0 ? 5 : 7, most = (ph & 1) == 0 ? 10 : 40; int next = -1; for (int k = 1; k < 4; k++) { int q = (ph + k) & 3; if (lampAsk[g * 4 + q] > 0) { next = q; break; } }
                    if (next < 0 && ph != 1) next = 1; if (next >= 0 && t > least && (t > most || lampAsk[g * 4 + ph] <= 0)) { lampNext[g] = (byte)next; lampTime[g] = 0; }
                }
                else if (lampTime[g] > Yellow + AllRed) { lampPhase[g] = lampNext[g]; lampNext[g] = 255; lampTime[g] = 0; }
            }
            for (int c = 0; c < crossCount.Length; c++)       // somebody on foot who waits asks for the side street's green, too
            {
                int g = roads.crossLamp[c]; if (g < 0) continue; bool w = false; for (int k = c * Per; k < c * Per + crossCount[c]; k++) w |= crossDo[k] == 0; if (w) { lampAsk[g * 4 + 3] = Math.Max(lampAsk[g * 4 + 3], .3f); lampAsk[g * 4 + 1] = Math.Max(lampAsk[g * 4 + 1], .3f); }
            }
        }

        // ------------------------------------------------------------ claims
        void Claim(int i, int k) { int e = claimFree; if (e < 0) return; int c = way[i * Way + k]; claimFree = claimNext[e]; claimNext[e] = claimHead[c]; claimHead[c] = e; claimCar[e] = i; claimAt[e] = k; claim[i * Way + k] = nextClaim; }
        void Unclaim(int i, int k)
        {
            int c = way[i * Way + k]; claim[i * Way + k] = 0; int last = -1; for (int e = claimHead[c]; e >= 0; last = e, e = claimNext[e]) if (claimCar[e] == i && claimAt[e] == k) { if (last < 0) claimHead[c] = claimNext[e]; else claimNext[last] = claimNext[e]; claimNext[e] = claimFree; claimFree = e; return; }
        }
        /// Metres from the front of car i to the beginning of track k of its way (below 0: it is on it or past).
        float To(int i, int k) { float d = -s[i]; int b = i * Way; if (k >= at[i]) for (int q = at[i]; q < k; q++) d += roads.len[way[b + q]]; else for (int q = k; q < at[i]; q++) d -= roads.len[way[b + q]]; return d; }
        static float Time(float d, float v, float top, float a) { if (d <= 0) return 0; top = Math.Max(top, v); float far = (top * top - v * v) / (2 * a); return d < far ? ((float)Math.Sqrt(v * v + 2 * a * d) - v) / a : (top - v) / a + (d - far) / top; }
        float Bend(int i, int c) { float r = 99; for (int k = roads.bendFirst[c]; k < roads.bendFirst[c + 1]; k++) r = Math.Min(r, roads.bendR[k]); float q = (float)Math.Sqrt(roads.vehicle[kindOf[i]].side * r); return Math.Min(q, Free(i, roads.b[c])); }
        float Free(int i, int lane)
        {
            int e = roads.a[lane]; float mph = roads.mph[e]; if (roads.school[e] && (hourNow > 7.5f && hourNow < 8.7f || hourNow > 14 && hourNow < 15.5f)) mph = Math.Min(mph, 20); float top = mph * .44704f; if (roads.lanes[e] == 1 && !roads.oneWay[e] && roads.half[e] < 3) top = Math.Min(top, 8); return Math.Min(top * Math.Min(hurry[i], 1), roads.vehicle[kindOf[i]].top);
        }
        /// Three crossings in a row are hardly ever empty at the same moment. Who has waited long and has the turn at all of them starts when the near ones are empty:
        /// at the far one he is there only seconds later, and stops for whoever is still on it.
        bool FarTurn(int i, int c, float d) { return d > 12 && wait[i] > 2 * Patience && crossTurn[c] > 0; }
        /// People on a crossing right behind the junction that begins at place k of the way: who goes in now would stand in the junction, or on its first crossing.
        bool Blocked(int i, int k, float far)
        {
            int b = i * Way; for (int m = k; m < claimTo[i]; m += 2) for (int p = m; p <= m + 1 && p < n[i]; p++) { int t = way[b + p]; for (int q = roads.onFirst[t]; q < roads.onFirst[t + 1]; q++) { if (p > m && roads.onS[q] > 11) break; if (FarTurn(i, roads.onCross[q], To(i, p) + roads.onS[q])) continue; if (People(i, roads.onCross[q], roads.onU[q], false, false, 3)) { why[i] = 6; Asks(roads.onCross[q], i, far); return true; } } }
            return false;
        }
        /// Somebody on the short lane t, or on the way to it, may have to stop there: then car i, which goes right through, has to wait.
        bool Halts(int i, int t)
        {
            for (int q = trackHead[t]; q >= 0; q = trackNext[q]) { int j = trackCar[q]; if (j != i && way[j * Way + at[j]] == t && !Through(j, at[j])) { blame[i] = j; return true; } }
            for (int w = roads.inFirst[t]; w < roads.inFirst[t + 1]; w++) for (int q = claimHead[roads.inList[w]]; q >= 0; q = claimNext[q]) { int j = claimCar[q]; if (j != i && claimAt[q] >= at[j] && !Through(j, claimAt[q] + 1)) { blame[i] = j; return true; } }
            return false;
        }
        /// The claim of car j reaches from the lane at place k of its way to a lane that has room for it. A joint between two pieces of a street is no claim.
        bool Through(int j, int k) { int b = j * Way; for (int m = k + 2; m < n[j]; m += 2) { int c = way[b + m - 1], t = way[b + m]; if (Real(c) && claim[b + m - 1] == 0) return false; if (roads.kind[t] != Roads13.Lane || roads.bar[t] - roads.clearFrom[t] > roads.vehicle[kindOf[j]].length + .8f) return true; } return true; }
        /// Who has waited long for people gets one turn at all crossings of the way through the junction together: they are hardly ever empty at the same moment.
        void Turns(int i, int k)
        {
            int b = i * Way; for (int set = 0; set < 2; set++) for (int m = k - 1; m < n[i]; m++)
                {
                    int t = way[b + m]; bool lane = roads.kind[t] == Roads13.Lane, last = lane && m > k && roads.bar[t] - roads.clearFrom[t] > roads.vehicle[kindOf[i]].length + .8f;
                    for (int q = roads.onFirst[t]; q < roads.onFirst[t + 1]; q++) { if (m < k && roads.onS[q] < roads.bar[t] - 1 || last && roads.onS[q] > 11) continue; int c = roads.onCross[q]; if (set == 1) crossTurn[c] = Turn; else if (crossTurn[c] <= 0 && crossRest[c] > 0) return; }
                    if (last) break;
                }
        }
        /// Is way o, s metres in, still nearer than r to way t, which left the same lane?
        bool Near(int o, int t, float s, float r) { if (s < 3.5f) return true; if (s > 16) return false; roads.At(o, s, out float x, out float y, out _, out _); roads.At(t, Math.Min(s, roads.len[t]), out float u, out float w, out _, out _); return (x - u) * (x - u) + (y - w) * (y - w) < r * r; }
        /// Car j may still have to stop for people before it is past place k of its way and out of car i's.
        bool Hindered(int j, int k)
        {
            int b = j * Way; float d = -s[j]; for (int m = at[j]; m <= k + 1 && m < n[j]; m++) { int t = way[b + m]; for (int q = roads.onFirst[t]; q < roads.onFirst[t + 1]; q++) if (d + roads.onS[q] > -1 && (m <= k || roads.onS[q] < 11) && crossCount[roads.onCross[q]] > 0) return true; d += roads.len[t]; }
            return false;
        }
        /// Somebody at the wheel waits for people at crossing c: that counts for the turns there, and people can see it.
        void Asks(int c, int i, float far) { if (far < 3 && v[i] < .5f) crossBusy[c] = true; if (far < v[i] * 1.5f + 4) sees[i] = true; }
        /// Does car j have the right of way over car i? Both want the same junction. In every pair exactly one has it.
        /// The law speaks of pairs, and three pairs can make a ring (A is right of B, B of C, and C turns left before A). So once two cars have stood for 6 s one single order holds,
        /// who stands longer, then the lower number: whatever ring there is, everybody in it stands, and an order has no rings.
        bool Outranks(int j, int i, int cj, int ci)
        {
            if (level[j] != level[i]) return level[j] < level[i]; if (still[j] > 6 && still[i] > 6) return Math.Abs(still[j] - still[i]) > .05f ? still[j] > still[i] : id[j] < id[i]; int ej = roads.a[roads.a[cj]], ei = roads.a[roads.a[ci]]; int lj = roads.a[cj], li = roads.a[ci], fj = roads.first[lj] + roads.count[lj] - 1, fi = roads.first[li] + roads.count[li] - 1;
            float ax = roads.px[fj] - roads.px[fj - 1], ay = roads.py[fj] - roads.py[fj - 1], bx = roads.px[fi] - roads.px[fi - 1], by = roads.py[fi] - roads.py[fi - 1], dot = (ax * bx + ay * by) / (float)Math.Sqrt((ax * ax + ay * ay) * (bx * bx + by * by) + 1e-9f), cr = bx * ay - by * ax;
            if (dot < -.6f) { bool tj = roads.kind[cj] == Roads13.Left || roads.kind[cj] == Roads13.Round, ti = roads.kind[ci] == Roads13.Left || roads.kind[ci] == Roads13.Round; if (tj != ti) return ti; }      // c. 89 s. 8: a left turn yields to who comes towards it
            // both had to stop: in the order they stopped (manual, four-way stop); no sign at all: who comes from the right goes first (c. 89 s. 8), unless one has waited
            bool sj = stopped[j] || still[j] > 1.5f, si = stopped[i] || still[i] > 1.5f; if (sj && si && Math.Abs(stopAt[j] - stopAt[i]) > .5f) return stopAt[j] < stopAt[i]; if (sj != si && Math.Min(wantFar[i], wantFar[j]) < 12) { float o = sj ? wantFar[i] : wantFar[j], w = sj ? v[i] : v[j]; if (o > w * 2.5f + 4) return sj; }
            if (Math.Abs(dot) < .85f && still[j] < 6 && still[i] < 6) return cr < 0;      // j drives to my left (y south): it comes from my right
            return id[j] < id[i];
        }
        /// May car i go in now, from way k of its list on? Claims the whole way through if so.
        bool MayEnter(int i, int k, float far)
        {
            int b = i * Way, c0 = way[b + k], lane = roads.a[c0], e = roads.a[lane]; float V = v[i]; ref var car = ref roads.vehicle[kindOf[i]]; float stand = V * V / (2 * car.dec), L = car.length; why[i] = 5;
            if (!Leads(i, k - 1)) { why[i] = 1; return false; } if (SirenNear(i, c0)) { why[i] = 5; blame[i] = sirenCar; return false; } int node = roads.to[e]; bool alone = false, mine = round[i] != 0 && aroundNode[i] == node + 1; if (NodeHeld(node, i)) { why[i] = 5; return false; }
            byte turn = roads.kind[c0]; Rule13 r = roads.rule[e]; bool left = turn == Roads13.Left || turn == Roads13.Round;
            if (r == Rule13.Signal)
            {
                int light = Light(e, left); why[i] = 2; if (light == 0) level[i] = 0;
                else if (light == 1) { level[i] = 0; if (far > V * V / 9) return false; }      // yellow: stop, unless that would take more than a firm foot (4.5 m/s2)
                else { level[i] = 4; if (turn != Roads13.Right || !stopped[i] || (int)(Dice13.Rnd((uint)id[i], 41) * 4) == 0) return false; }      // right on red after a full stop (c. 89 s. 8); a quarter of the drivers never do
            }
            else if (r == Rule13.Stop || r == Rule13.AllWay || r == Rule13.Driveway) { level[i] = r == Rule13.AllWay ? 0 : r == Rule13.Stop ? 2 : 3; if (!stopped[i]) { why[i] = 3; return false; } }
            else level[i] = r == Rule13.Yield ? 1 : 0;
            // room behind the junction for all of me (c. 89 s. 9 and s. 11), if need be behind the next junction as well
            int last = k; why[i] = 4;
            for (int m = k; ; m += 2)
            {
                if (Shut(i, way[b + m], 999)) { node = roads.to[roads.a[roads.a[way[b + m]]]]; if (alone || !Around(i, m, far, node) || NodeHeld(node, i)) return false; alone = true; }
                if (m + 1 < n[i] && Shut(i, way[b + m + 1], roads.clearFrom[way[b + m + 1]] + L + 5)) { node = roads.to[roads.a[roads.a[way[b + m]]]]; if (alone || !Around(i, m + 1, far, node) || NodeHeld(node, i)) return false; alone = true; }
                last = m; if (m + 1 >= n[i]) break; int t = way[b + m + 1]; if (roads.kind[t] != Roads13.Lane) break; float zs = roads.clearFrom[t]; for (int q = roads.onFirst[way[b + m]]; q < roads.onFirst[way[b + m] + 1]; q++) zs = Math.Max(zs, roads.onS[q] - roads.len[way[b + m]] + Roads13.Broad); float free = roads.bar[t] - zs, room = 1e9f, booked = 0; bool end = m + 2 >= n[i];
                for (int q = trackHead[t]; q >= 0; q = trackNext[q]) { int j = trackCar[q]; if (j == i) continue; float o = Math.Max(0, trackRear[q]) + v[j] * v[j] / 7; if (o > roads.bar[t] - roads.vehicle[kindOf[j]].length - 1 && way[j * Way + at[j]] == t && !Through(j, at[j])) o = Math.Max(Math.Max(0, trackRear[q]), roads.bar[t] - roads.vehicle[kindOf[j]].length); if (foreign[j]) { if (alone && j == aroundCar[i] || Math.Abs(trackSide[q]) > (car.width + roads.vehicle[kindOf[j]].width) / 2 + .15f) continue; o -= 3.4f; } if (o < room) { room = o; blame[i] = j; } }
                // those who still roll will stand behind the first that stands (or at the line), one after the other
                float lead = roads.bar[t]; for (int q = trackHead[t]; q >= 0; q = trackNext[q]) { int j = trackCar[q]; if (j != i && trackV[q] < .5f && !(alone && j == aroundCar[i]) && !(foreign[j] && Math.Abs(trackSide[q]) > (car.width + roads.vehicle[kindOf[j]].width) / 2 + .15f)) lead = Math.Min(lead, trackRear[q] - (foreign[j] ? 4.2f : 0)); }
                float rolls = lead; int back = -1; for (int q = trackHead[t]; q >= 0; q = trackNext[q]) { int j = trackCar[q]; if (j != i && !foreign[j] && trackV[q] >= .5f && trackRear[q] < lead && way[j * Way + at[j]] == t && !Through(j, at[j])) { rolls -= roads.vehicle[kindOf[j]].length + 2.5f; back = j; } } if (back >= 0 && rolls < room) { room = rolls; blame[i] = back; }
                for (int w = roads.inFirst[t]; w < roads.inFirst[t + 1]; w++) for (int q = claimHead[roads.inList[w]]; q >= 0; q = claimNext[q]) { int j = claimCar[q]; if (j != i && claimAt[q] >= at[j] && !Through(j, claimAt[q] + 1)) { booked += roads.vehicle[kindOf[j]].length + 2.5f; if (room > 1e8f) blame[i] = j; } }
                for (int w = 0; w < letCount; w++) if (letBy[w] != i && letLane[letBy[w]] == t && letFrom[letBy[w]] - 1 < room) { room = letFrom[letBy[w]] - 1; blame[i] = letBy[w]; }
                // taking turns: who has waited long for room on that street gets the next place on it
                roomOf[i] = t; for (int w = 0; w < askCount; w++) { int j = asks[w]; if (roomOf[j] == t && j != i && here[j] && roomWait[j] > roomWait[i] + 6 && way[j * Way + at[j]] != way[b + at[i]]) { blame[i] = j; return false; } }
                if (free < L + .8f && !end && roads.kind[way[b + m + 2]] != Roads13.Lane) { if (m - k >= 40) return false; if (roads.rule[roads.a[t]] == Rule13.Signal && Light(roads.a[t], roads.kind[way[b + m + 2]] == Roads13.Left) != 0) return false; if (Halts(i, t)) return false; continue; }
                if (Math.Min(room - .4f, end ? 1e9f : roads.bar[t]) - zs - booked < L + (end && goalBay[i] < 0 ? -2 : .8f)) return false; break;
            }
            // somebody else first?
            why[i] = 5; float patience = wait[i], margin = Math.Max(.7f, patience > 15 ? .7f : 1.5f + Manners[manner[i]].gap), top = Bend(i, c0), dc = To(i, k), start = Math.Max(V, 0); bool wave = patience > 22 && r != Rule13.Signal;
            for (int m = k; m <= last; m += 2)
            {
                int c = way[b + m]; float d = To(i, m); top = Bend(i, c);
                for (int q = roads.touchFirst[c]; q < roads.touchFirst[c + 1]; q++)
                {
                    int o = roads.touchWay[q]; if (claimHead[o] < 0 && wantHead[o] < 0) continue; float tin = Time(d + roads.p0[q], V, top, car.acc), tout = Time(d + roads.p1[q] + L, V, top, car.acc);
                    for (int w = claimHead[o]; w >= 0; w = claimNext[w])
                    {
                        int j = claimCar[w]; if (j == i || roads.wide[q] && !Long(i) && !Long(j)) continue; ref var other = ref roads.vehicle[kindOf[j]]; float dj = To(j, claimAt[w]), clear = dj + roads.q1[q] + other.length; if (clear <= 0) continue; if (roads.merge[q]) clear = dj + roads.q0[q] + other.length;
                        float tc = v[j] < .5f && dj + roads.q0[q] > 1 && still[j] > .5f ? 9 : Time(clear, v[j], Bend(j, o), other.acc); if (tc + .3f > tin || Hindered(j, claimAt[w])) { blame[i] = j; return false; }
                    }
                    if (!mine) for (int j = wantHead[o]; j >= 0; j = wantNext[j])
                    {
                        if (j == i || held[j] || roads.wide[q] && !Long(i) && !Long(j) || !Outranks(j, i, o, c)) continue; float need = v[j] * v[j] / (2 * 1.6f) + 4, dj = wantFar[j]; if (wave && dj > need) { waved++; continue; }
                        float tj = Time(dj + roads.q0[q], v[j], Math.Max(v[j], Bend(j, o)), roads.vehicle[kindOf[j]].acc), extra = roads.merge[q] ? Math.Max(0, v[j] - 5) * .25f : 0; if (roads.merge[q]) tout = Math.Min(tout, tin + 2); if (tj < tout + margin + extra) { blame[i] = j; return false; }
                    }
                }
                // people on the crossings of the way: do not go and stand in the junction for them, unless I have waited long
                if (m == k) for (int q = roads.onFirst[lane]; q < roads.onFirst[lane + 1]; q++) if (roads.onS[q] > roads.bar[lane] && People(i, roads.onCross[q], roads.onU[q], r == Rule13.Signal, far < 1.5f && V < .3f, Time(far + Roads13.Reach + 1 + L, V, 6, car.acc))) { why[i] = 6; Asks(roads.onCross[q], i, far); return false; }
                for (int p = m; p <= m + 1 && p < n[i]; p++) { int t = way[b + p]; for (int q = roads.onFirst[t]; q < roads.onFirst[t + 1]; q++) { if (p > m && roads.onS[q] > 11) break; if (FarTurn(i, roads.onCross[q], To(i, p) + roads.onS[q])) continue; if (People(i, roads.onCross[q], roads.onU[q], false, false, Time(To(i, p) + roads.onS[q] + 1 + L, V, 6, car.acc))) { why[i] = 6; Asks(roads.onCross[q], i, far); return false; } } }
            }
            if (alone) { aroundNode[i] = node + 1; aroundAsk[i] = (float)clock; if (!Empty(i, node)) { why[i] = 5; return false; } round[i] = aroundCar[i] + 1; roundOn[i] = aroundOn[i]; roundTrack[i] = aroundWay[i]; roundEnd[i] = aroundEnd[i]; wentRound++; }
            nextClaim++; for (int m = k; m <= last; m++) if (roads.kind[way[b + m]] != Roads13.Lane) { Claim(i, m); begins[b + m] = m == k; } claimTo[i] = last + 1; claimedAt[i] = (float)clock; why[i] = 0; return true;
        }

        // ------------------------------------------------------------ one car
        readonly float[] crossFar = new float[24]; readonly int[] crossOf = new int[24]; readonly float[] crossAt = new float[24]; readonly bool[] crossLit = new bool[24];
        void Decide(int i)
        {
            if (man[i] != 0) return;
            int b = i * Way; ref var car = ref roads.vehicle[kindOf[i]]; float V = v[i], L = car.length, look = V * V / 3.4f + 2 * V + 16, signStop = 1e9f, free = Free(i, roads.LaneOf(way[b + at[i]])), a, stop = 1e9f, lead = 9, behind = 1e9f; held[i] = false; int because = 0, last = -1, crossings = 0; bool lit = false;
            float top = free; a = 9; float d = -s[i]; yields[i] = sees[i] = false; bool turnSoon = false, inside = roads.kind[way[b + at[i]]] != Roads13.Lane;
            for (int k = Math.Max(0, at[i] - 1); k < n[i]; k++)
            {
                int t = way[b + k]; if (k < at[i]) { d -= roads.len[t]; } if (d > look) break; bool lane = roads.kind[t] == Roads13.Lane; float len = roads.len[t];
                if (lane) { float f = Free(i, t); if (k >= at[i]) top = Math.Min(top, d <= 0 ? f : (float)Math.Sqrt(f * f + 2 * car.dec * .7f * d)); }
                for (int q = roads.bendFirst[t]; q < roads.bendFirst[t + 1]; q++) { float at_ = d + roads.bendS[q]; if (at_ < -L * .7f) continue; float f = car.side * roads.bendR[q]; top = Math.Min(top, (float)Math.Sqrt(f + (at_ > 0 ? 2 * car.dec * .6f * at_ : 0))); }
                if (k < at[i]) { for (int q = roads.onFirst[t]; q < roads.onFirst[t + 1] && crossings < 24; q++) { float f = d + roads.onS[q]; if (f > -L) AddCross(ref crossings, f, q, t, lit); } d += len; continue; }
                // cars ahead on this track
                for (int q = trackHead[t]; q >= 0; q = trackNext[q])
                {
                    int j = trackCar[q]; if (j == i || k == at[i] && (trackFront[q] < s[i] || trackFront[q] == s[i] && id[j] > id[i])) continue; if (Beside(i, j, q)) continue;
                    float gap = d + trackRear[q], vj = trackV[q]; if (kindOf[j] == roads.bicycle && k == at[i] && lane) Pass(i, t, gap, j);
                    if (foreign[j] && k == at[i] && lane) GoRound(i, t, q, gap); if (Rounds(i, j) && Clears(i, q, gap)) { top = Math.Min(top, 3); continue; }
                    // behind a car that may never move, or one on the wrong half of the street, there has to be room to get out: 5 m, not 1.7
                    if ((foreign[j] || trackV[q] != v[j]) && lane) gap -= Math.Min(3.3f, Math.Max(0, gap - 1.7f)); int bc = because; Follow(i, ref a, gap, vj, ref because); if (because == 1 && bc != 1) blame[i] = j; if (gap > -1 && gap + vj * vj / 7 - .8f < behind) { behind = gap + vj * vj / 7 - .8f; last = j; }
                }
                if (lane) for (int q = roads.onFirst[t]; q < roads.onFirst[t + 1] && crossings < 24; q++) AddCross(ref crossings, d + roads.onS[q], q, t, roads.lamp[roads.a[t]] >= 0 && roads.onS[q] > len - 14 && Light(roads.a[t], k + 1 < n[i] && roads.kind[way[b + k + 1]] == Roads13.Left) == 0);
                else
                {
                    for (int q = roads.onFirst[t]; q < roads.onFirst[t + 1] && crossings < 24; q++) AddCross(ref crossings, d + roads.onS[q], q, t, false);
                    if (d < (lapses ? Manners[manner[i]].signal : 32) && (roads.kind[t] == Roads13.Left || roads.kind[t] == Roads13.Right)) turnSoon = true;
                    // others who leave the same lane another way are before me until they are off it
                    if (claimHead.Length > 0) for (int w = roads.outFirst[roads.a[t]]; w < roads.outFirst[roads.a[t] + 1]; w++) { int o = roads.outList[w]; if (o == t) continue; for (int q = trackHead[o]; q >= 0; q = trackNext[q]) { int j = trackCar[q]; if (j == i || foreign[j] || (k == at[i] && trackFront[q] <= s[i]) || !Near(o, t, trackRear[q], (car.width + roads.vehicle[kindOf[j]].width) / 2 + .3f)) continue; Follow(i, ref a, d + trackRear[q], v[j], ref because); } }
                    int mine = claim[b + k];
                    if (mine > 0) for (int q = roads.touchFirst[t]; q < roads.touchFirst[t + 1]; q++)
                        {
                            float zone = d + roads.p0[q]; if (zone < -.5f && !roads.merge[q] || d + roads.p1[q] < 0) continue;
                            for (int w = claimHead[roads.touchWay[q]]; w >= 0; w = claimNext[w])
                            {
                                int j = claimCar[w]; if (j == i || claim[j * Way + claimAt[w]] >= mine || roads.wide[q] && !Long(i) && !Long(j)) continue; float Lj = roads.vehicle[kindOf[j]].length, dj = To(j, claimAt[w]); if (dj + roads.q1[q] + Lj < 0) continue;
                                if (roads.merge[q]) { float gap = d + roads.p1[q] - (dj + roads.q1[q]) * 1f; if (dj + roads.q0[q] > 2) { blame[i] = j; stop = Less(stop, zone - .8f, 7, ref because); } else Follow(i, ref a, d + roads.p1[q] - (dj + roads.q1[q]) - Lj, v[j], ref because); }
                                else { float tc = Time(dj + roads.q1[q] + Lj, v[j], Bend(j, roads.touchWay[q]), roads.vehicle[kindOf[j]].acc); if (tc + .2f > zone / Math.Max(V, .7f)) blame[i] = j; if (tc + .2f > zone / Math.Max(V, .7f)) stop = Less(stop, zone - .8f, 7, ref because); }
                            }
                        }
                }
                if (letCount > 0 && lane) stop = Less(stop, Lets(i, t, d), 5, ref because);
                if (kindOf[i] == roads.bus && lane) stop = Less(stop, BusStop(i, t, d), 8, ref because);
                if (lane && k + 1 < n[i] && roads.kind[way[b + k + 1]] != Roads13.Lane)
                {
                    int c = way[b + k + 1]; float bar = d + roads.bar[t], sure = V * V / (2 * car.dec);
                    if (k + 1 < claimTo[i])
                    {
                        // a claim is given back before the line when the light changes, or when people hold me here
                        if ((bar > .3f || bar > -.6f && V < .8f) && claim[b + k + 1] > 0 && begins[b + k + 1] && !inside) { int e = roads.a[t]; bool lamp = roads.rule[e] == Rule13.Signal && level[i] == 0 && Light(e, roads.kind[c] == Roads13.Left || roads.kind[c] == Roads13.Round) != 0 && (bar > V * V / 9 || V < .8f) || bar > .3f && still[i] > 8 && clock - claimedAt[i] > 8; if (lamp || bar > sure + .2f && Blocked(i, k + 1, bar)) { if (Free(i, t, 0)) { GiveBack(i, t, k); } else if (lamp) stop = Less(stop, Math.Max(bar - .2f, 0), 2, ref because); } }
                        // a stop sign on a piece too short to wait on: the way through it is mine already, but the full stop is still due (c. 89 s. 9)
                        if (claim[b + k + 1] > 0 && !begins[b + k + 1] && signDone[i] != t && (roads.rule[roads.a[t]] == Rule13.Stop || roads.rule[roads.a[t]] == Rule13.AllWay) && bar > -1.5f) { if (bar < 1.3f && V < (lapses ? Manners[manner[i]].roll : .12f)) signDone[i] = t; else signStop = Math.Min(signStop, Math.Max(bar, 0)); }
                        inside = true;       // the whole of a claim or nothing: what comes after this junction belongs to it
                    }
                    if (k + 1 >= claimTo[i])
                    {
                        if (!Real(c)) claimTo[i] = k + 2;
                        else
                        {
                            Rule13 r = roads.rule[roads.a[t]]; if (bar < 1.3f && V < (lapses && r != Rule13.Signal ? Manners[manner[i]].roll : .12f) && !stopped[i]) { stopped[i] = true; stopAt[i] = (float)clock; }
                            if (r == Rule13.Signal && bar < 45) Ask(roads.a[t], roads.kind[c] == Roads13.Left, i);
                            bool may = bar < sure + V * 1.2f + 6 && MayEnter(i, k + 1, bar);
                            if (!may) { stop = Less(stop, bar, bar < sure + V * 1.2f + 6 ? why[i] : 10, ref because); held[i] = why[i] == 2 || why[i] == 4 || why[i] == 6 && V < 2 || why[i] == 1; if (bar < 4 && V < .5f) { wait[i] += Dt; if (why[i] == 4) { roomWait[i] += Dt; if (roomWait[i] > TurnOffAfter && (v[blame[i]] < .2f && still[blame[i]] > 15)) TurnOff(i, k); } if (why[i] == 6 && wait[i] > Patience) Turns(i, k + 1); } break; }
                            wait[i] = roomWait[i] = 0; stopped[i] = false; inside = true;
                        }
                    }
                }
                if (k == n[i] - 1) stop = Less(stop, d + goalS[i], 8, ref because); d += len;
            }
            Passed(i); Rounded(i); if (goalBay[i] >= 0 && at[i] == n[i] - 1 && goalS[i] - s[i] < .8f && V < 3.5f) { if (round[i] == 0 && side[i] < 1.6f && side[i] > -1.6f) { man[i] = 1; manT[i] = manWait[i] = 0; manSide[i] = side[i]; manBack[i] = false; sideRate[i] = 0; return; } if (still[i] > 2) Elsewhere(i, (int)(Chance() * roads.gates)); }
            // a siren behind: to the edge of the street and stand, but not in a junction or on a crossing
            if (aside[i] && round[i] == 0 && roads.kind[way[b + at[i]]] == Roads13.Lane) { float need = V * V / (2 * car.dec) + 2; if (passing[i] == 0) sideTo[i] = Edge(i, kindOf[i] == roads.bicycle ? 1.2f : .9f); if (s[i] - L > 1 && !inside) { bool on = false; for (int q = 0; q < crossings; q++) on |= crossFar[q] < need + 1.5f && crossFar[q] > need - L - 2; if (!on) stop = Less(stop, need, 8, ref because); } } else if (i == sirenCar && round[i] == 0) { sideTo[i] = Room(i) ? -1.5f : 0; if (side[i] < -.3f) top = Math.Min(top, 6); if (still[i] > 25) siren[i] = false; } else if (passing[i] == 0 && round[i] == 0) sideTo[i] = kindOf[i] == roads.bicycle ? 1.1f : 0;
            // crossings, the far ones first: never stand on one, and let people cross
            bool people = false, turn = false; for (int q = crossings - 1; q >= 0; q--)
            {
                float f = crossFar[q]; int c = crossOf[q]; float line = f - Roads13.Reach; if (f < -L - .5f) continue; bool can = line > V * V / (2 * 5.5f) - .3f;
                float end = Math.Min(stop, behind); if (can && end < f + Roads13.Broad + L + .2f - (still[i] > 25 && inside ? Math.Min(3.2f, still[i] * .04f) : 0) && end > f - Roads13.Broad - .4f) { if (behind < stop && last >= 0) blame[i] = last; stop = Less(stop, line, 9, ref because); }
                if (f < 1f) { if (f > -1.5f && Before(i)) { stop = Math.Min(stop, .1f); who[i] = 2000 + c; } continue; } bool stands = V < .3f && line < 1.5f, tail = false; for (int p = 0; p < q; p++) if (crossFar[p] < f - .5f && crossFar[p] > line - L - Roads13.Broad && crossOf[p] != c) tail = true;      // waiting here I would stand on the crossing behind me: only for people who are in the street
                if (line < V * V / (2 * car.dec) + V * 1f + 5 && People(i, c, crossAt[q], crossLit[q] || tail, stands && !tail, Time(f + 1 + L, V, Math.Max(top, 3), car.acc))) { if (line > V * V / (2 * 6.5f) - .4f) { if (Math.Max(line, 0) < stop) who[i] = 1000 + c; stop = Less(stop, Math.Max(line, 0), 6, ref because); people = true; if (line > -.6f) yields[i] = true; if (V < .5f && line < 3) crossBusy[c] = true; } else if (f - 1.7f > V * V / 11) { stop = Less(stop, f - 1.7f, 6, ref because); people = true; yields[i] = true; } }      // over the line already, but not on the crossing yet
                if (line < 4 && line > -Roads13.Reach && crossTurn[c] > 0) turn = true;
            }
            stop = Less(stop, signStop, 3, ref because);       // a second at the line; the crossing behind me may be under my tail for that long
            if (people) { if (V < .5f) peopleWait[i] += Dt; yieldFor[i] = .4f; } else { yieldFor[i] -= Dt; if (yieldFor[i] > 0 && V < .5f) stop = Math.Min(stop, .05f); else peopleWait[i] = Math.Max(0, peopleWait[i] - 3 * Dt); }
            Someone(i, ref stop, ref because);
            if (i == Tell) { string t = $"slot {i} v {V:0.0} stop {stop:0.0} behind {behind:0.0} a {a:0.0} because {because} at {at[i]} claimTo {claimTo[i]} |"; for (int q = 0; q < crossings; q++) t += $" x{crossOf[q]}@{crossFar[q]:0.0}:{crossCount[crossOf[q]]}"; if (crossings > 0) for (int q = crossOf[0] * Per; q < crossOf[0] * Per + crossCount[crossOf[0]]; q++) t += $" ({crossU[q]:0.0} {crossV[q]:0.0} {crossDo[q]})"; t += $" L {roads.cl[crossOf[0]]:0.0} at {crossAt[0]:0.0} pw {peopleWait[i]:0}"; for (int k = at[i]; k < claimTo[i]; k++) t += $" {way[b + k]}#{claim[b + k]}"; Console.WriteLine(t); }
            if (sees[i]) yields[i] = true;
            // ---- what is left is comfort
            float go = top - V; a = Math.Min(a, go > 0 ? Math.Min(Math.Min(car.acc, car.power * .7f / Math.Max(V, 2)) * Math.Min(1, .35f + go / 3), go / Dt) : Math.Max(-car.dec, go * 1.2f));
            if (stop < 1e8f) { float need = V * V / (2 * Math.Max(stop, .05f)), soft = car.dec * .72f; if (stop <= .15f) a = Math.Min(a, -Math.Max(V * 3f, .4f)); else if (need > soft) a = Math.Min(a, -need * 1.08f); else a = Math.Min(a, ((float)Math.Sqrt(2 * soft * Math.Max(stop - .1f, 0)) - V) / .5f); }
            a = Math.Max(a, -car.hard); float was = acc[i], up = a > -car.dec * 1.2f ? .35f : 3; acc[i] = a > was ? Math.Min(a, was + .4f) : Math.Max(a, was - up); if (V < .2f && a > 0) acc[i] = a; why[i] = V < 1 || a < -.5f ? because : 0;
            int m0 = yields[i] || because == 6 && V < .5f ? 1 : 0;      // who stands for people shows it, or both wait for each other
             ref var me = ref world.now[First + i]; byte next = 0; if (turnSoon) for (int k = at[i]; k < Math.Min(n[i], at[i] + 6); k++) if (roads.kind[way[b + k]] == Roads13.Left || roads.kind[way[b + k]] == Roads13.Right) { next = roads.kind[way[b + k]]; break; }
            me.intent = turn && because != 1 && because != 2 && because != 4 && because != 5 && because != 9 && V < .3f && stop < 1 ? Intent13.MyTurn : m0 == 1 ? Intent13.Yield : next == Roads13.Left ? Intent13.TurnLeft : next == Roads13.Right ? Intent13.TurnRight : V < .1f ? Intent13.Stop : Intent13.Go;
        }
        void AddCross(ref int m, float f, int q, int t, bool lit) { crossFar[m] = f; crossOf[m] = roads.onCross[q]; crossAt[m] = roads.onU[q]; crossLit[m++] = lit; }
        static float Less(float stop, float at, int reason, ref int because) { if (at < stop) { because = reason; return at; } return stop; }
        bool Beside(int i, int j) { return Math.Abs(side[i] - side[j]) > (roads.vehicle[kindOf[i]].width + roads.vehicle[kindOf[j]].width) / 2 + (kindOf[j] == roads.bicycle || kindOf[i] == roads.bicycle ? 1.22f : .15f); }      // 4 feet to a bicycle (c. 90 s. 14)
        bool Beside(int i, int j, int q) { return Math.Abs(side[i] - trackSide[q]) > (roads.vehicle[kindOf[i]].width + roads.vehicle[kindOf[j]].width) / 2 + (foreign[j] && trackV[q] < .3f ? .15f : kindOf[j] == roads.bicycle || kindOf[i] == roads.bicycle ? 1.22f : .15f); }
        void Follow(int i, ref float a, float gap, float w, ref int because)
        {
            float V = v[i]; ref var car = ref roads.vehicle[kindOf[i]]; float want = 1.7f + Math.Max(0, V * 1.1f * Manners[manner[i]].headway + V * (V - w) / (2 * (float)Math.Sqrt(car.acc * car.dec))), g = Math.Max(gap, .3f), q = 1.25f * car.acc * (1 - want * want / (g * g)); if (V > w && gap > .2f) { float need = (V * V - w * w) / (2 * Math.Max(gap - 1, .3f)); if (need > car.dec * 1.3f) q = Math.Min(q, -need); } if (gap < 1.2f && w < .3f) q = Math.Min(q, -3); if (q < a) { a = q; if (q < .3f) because = 1; }
        }
        /// Somebody in the street right before the bumper.
        bool Before(int i) { ref var m = ref world.now[First + i]; float c = (float)Math.Cos(m.heading), q = (float)Math.Sin(m.heading), L = m.length / 2, W = m.width / 2 + .45f; for (int k = 0; k < streetCount; k++) { ref var p = ref world.now[street[k]]; float x = p.x - m.x, y = p.y - m.y, f = x * c + y * q, l = -x * q + y * c; if (f > L - .6f && f < L + 2.2f && Math.Abs(l) < W) return true; } return false; }
        /// People in the street anywhere on the way ahead, also away from the crossings: nobody drives into them, whoever is right.
        void Someone(int i, ref float stop, ref int because)
        {
            if (streetCount == 0) return; ref var m = ref world.now[First + i]; float V = v[i], reach = V * V / 5 + 9, half = m.width / 2; int b = i * Way;
            for (int k = 0; k < streetCount; k++)
            {
                ref var p = ref world.now[street[k]]; float x = p.x - m.x, y = p.y - m.y; if (x * x + y * y > (reach + 6) * (reach + 6)) continue; float hc = (float)Math.Cos(p.heading) * p.speed, hs = (float)Math.Sin(p.heading) * p.speed;
                float d = -s[i]; bool done = false;
                for (int q = at[i]; q < n[i] && !done && d < reach; q++)
                {
                    int t = way[b + q], f = roads.first[t];
                    for (int w = f; w + 1 < f + roads.count[t] && !done; w++)
                    {
                        float l0 = d + roads.ps[w], l1 = d + roads.ps[w + 1]; if (l1 < -1.5f) continue; if (l0 > reach) { done = true; break; } float ux = roads.px[w + 1] - roads.px[w], uy = roads.py[w + 1] - roads.py[w], len = Math.Max(l1 - l0, .01f); ux /= len; uy /= len;
                        float rx = p.x - roads.px[w], ry = p.y - roads.py[w], g = rx * ux + ry * uy; if (g < 0 || g > len) continue; float l = -rx * uy + ry * ux - side[i], far = l0 + g; if (far < -1.5f || Math.Abs(l) > 8) continue; float to = (-hc * uy + hs * ux) * -Math.Sign(l), touch = half + .55f;
                        bool now = Math.Abs(l) < touch, soon = !onCrossing[street[k]] && to > .3f && Math.Abs(l) < Math.Min(7, touch + to * 2.2f) || onCrossing[street[k]] && to > .3f && Math.Abs(l) < touch + .5f;
                        if (now && far > -1.2f || soon && far > .3f) { float at_ = far - (now ? 1.3f : 1.8f); if (soon && !now && V * V / 11 > at_) continue; if (Math.Max(at_, 0) < stop) who[i] = street[k]; stop = Less(stop, Math.Max(at_, 0), 6, ref because); done = true; }
                    }
                    d += roads.len[t];
                }
            }
        }
        void Ask(int e, bool left, int i) { int g = roads.lamp[e]; if (g < 0) return; int p = roads.axis[e] * 2 + 1; lampAsk[g * 4 + p] = 1.5f; if (left && wait[i] > 3) lampAsk[g * 4 + p - 1] = 1.5f; }

        void Move(int i)
        {
            if (man[i] != 0) { Manoeuvre(i); if (at[i] > 0) for (int k = at[i] - 1; k >= Math.Max(0, at[i] - 14); k--) if (claim[i * Way + k] > 0) Unclaim(i, k); return; }
            float V = v[i], w = Math.Max(0, V + acc[i] * Dt), d = (V + w) / 2 * Dt; if (w < .03f && acc[i] <= 0) { w = 0; } v[i] = w; s[i] += d; went[i] += d; age[i] += Dt; if (w < .1f) still[i] += Dt; else if (w > .8f) still[i] = 0; int b = i * Way;
            while (s[i] > roads.len[way[b + at[i]]] && at[i] + 1 < n[i]) { s[i] -= roads.len[way[b + at[i]]]; at[i]++; }
            float L = roads.vehicle[kindOf[i]].length, back = s[i] - L; for (int k = at[i]; k >= Math.Max(0, at[i] - 14); k--) { if (k < at[i]) back += roads.len[way[b + k]]; if (k < at[i] && back > roads.len[way[b + k]] && claim[b + k] > 0) Unclaim(i, k); }
            float was = side[i], most = round[i] != 0 ? .1f * swing[i] * w : .1f * Math.Min(1, w / 3); if (round[i] == 0 && still[i] > 10 && roundOn[i] >= 0) most = .02f; side[i] += Math.Max(-most, Math.Min(most, sideTo[i] - side[i])); if (d > .005f) sideRate[i] += (Math.Max(-.6f, Math.Min(.6f, (side[i] - was) / d)) - sideRate[i]) * Math.Min(1, d * .5f); Change(i);
        }
        /// Onto the lane beside, when the way asks for it and there is room.
        void Change(int i)
        {
            int b = i * Way, k = at[i]; if (k + 1 >= n[i] || roads.kind[way[b + k]] != Roads13.Lane || roads.kind[way[b + k + 1]] != Roads13.Lane) return; int t = way[b + k], o = way[b + k + 1]; float L = roads.vehicle[kindOf[i]].length, q = s[i] * roads.len[o] / Math.Max(roads.len[t], 1); if (s[i] < L + 2 || Promised(i, o)) return;
            for (int e = trackHead[o]; e >= 0; e = trackNext[e]) { int j = trackCar[e]; float ahead = trackRear[e] - q, behind = q - L - trackFront[e]; if (ahead > -L - (trackFront[e] - trackRear[e]) && ahead < 2 + Math.Max(0, v[i] - v[j]) * 2 && behind < 2 + Math.Max(0, v[j] - v[i]) * 2.5f) return; if (behind > 0 && behind < 2 + v[j] * .6f + Math.Max(0, v[j] - v[i]) * 2) return; }
            side[i] += (roads.b[t] - roads.b[o]) * 3.3f; for (int m = k; m > 0 && m > k - 6; m--) { way[b + m + 1 - 1] = way[b + m - 1]; } way[b + Math.Max(0, k - 6)] = way[b + Math.Max(0, k - 6)]; at[i] = k + 1; s[i] = q; if (claimTo[i] < at[i]) claimTo[i] = at[i];
        }
        void Back(int i, float d, out float x, out float y, out float dx, out float dy) { int b = i * Way, k = at[i]; float q = s[i] - d; while (q < 0 && k > 0) { k--; q += roads.len[way[b + k]]; } roads.At(way[b + k], q, out x, out y, out dx, out dy); x -= dy * side[i]; y += dx * side[i]; }
        void Pose(int i)
        {
            if (!here[i]) return; if (man[i] != 0) { ref var z = ref roads.vehicle[kindOf[i]]; ref var o = ref world.now[First + i]; o.x = manX[i]; o.y = manY[i]; o.heading = manYaw[i]; o.speed = manBack[i] && man[i] == 2 ? -v[i] : v[i]; o.length = z.length; o.width = z.width; o.id = id[i]; o.role = Role13.Driver; if (!o.here) { o.here = true; world.before[First + i] = o; } return; }
            ref var c = ref roads.vehicle[kindOf[i]]; float over = (c.length - c.wheelbase) / 2; Back(i, over, out float ax, out float ay, out _, out _); Back(i, over + c.wheelbase, out float bx, out float by, out float ex, out float ey); ref var m = ref world.now[First + i];
            m.x = (ax + bx) / 2; m.y = (ay + by) / 2; float dx = ax - bx, dy = ay - by; if (dx * dx + dy * dy < .01f) { dx = ex; dy = ey; } m.heading = (float)Math.Atan2(dy, dx) + sideRate[i] * .8f; m.speed = v[i]; m.length = c.length; m.width = c.width; m.id = id[i]; m.role = Role13.Driver; if (!m.here) { m.here = true; world.before[First + i] = m; }
        }

        // ============================================================ where they go
        int[] near; float[] nearWeight; int nearCount; float nearX = 1e9f, nearY; float total; public int[] bayTaken;
        void Around()
        {
            float dx = focusX - nearX, dy = focusY - nearY; if (dx * dx + dy * dy < 30 * 30) return; nearX = focusX; nearY = focusY; nearCount = 0; total = 0; NearTracks();
            for (int e = 0; e < roads.edges && nearCount < near.Length; e++)
            {
                int t = roads.lane0[e], f = roads.first[t], m = roads.count[t] / 2; bool hit = false; for (int k = f; k < f + roads.count[t] && !hit; k++) { float x = roads.px[k] - focusX, y = roads.py[k] - focusY; hit = x * x + y * y < 280 * 280; } if (!hit || roads.len[t] < 14) continue;
                float w = roads.rank[e] == 0 ? .12f : roads.rank[e] <= 4 ? 1 : roads.rank[e] <= 6 ? 2.5f : roads.rank[e] <= 8 ? 5 : 6; near[nearCount] = e; nearWeight[nearCount++] = w * roads.len[t];
            }
        }
        int pLane, pKind, pGoalNo, pBay; float pS;
        /// Writes the way to a goal into the list of car i, from place k on. False if there is none.
        bool Trace(int i, int k, int lane, int goal)
        {
            int b = i * Way, t = lane, end = roads.goalLane[goal]; var sign = roads.sign[goal]; for (int m = k; m < Way; m++) { way[b + m] = t; claim[b + m] = 0; n[i] = m + 1; if (t == end) return true; byte q = sign[t]; if (q == Roads13.NoWay) return false; if (q == Roads13.ToLeft) t--; else if (q == Roads13.ToRight) t++; else { if (m + 2 >= Way) return true; int c = roads.outList[roads.outFirst[t] + q]; m++; way[b + m] = c; claim[b + m] = 0; t = roads.b[c]; } }
            return true;
        }
        /// Somebody drives in from out of sight, or away for good.
        void Trips()
        {
            int count = 0, slot = -1; for (int i = 0; i < N; i++) { if (!here[i]) { slot = i; continue; } if (foreign[i]) continue; ref var m = ref world.now[First + i]; float dx = m.x - focusX, dy = m.y - focusY; bool end = man[i] == 0 && goalBay[i] < 0 && at[i] == n[i] - 1 && v[i] < .2f && goalS[i] - s[i] < 1.5f; if (man[i] == 0 && dx * dx + dy * dy > 300 * 300 || end && dx * dx + dy * dy > 120 * 120) { if (end) arrived++; Leave(i); slot = i; } else count++; if (end && here[i]) Elsewhere(i, (int)(Chance() * roads.gates)); }
            if (tick % 10 == 0) BayTimes(count < most + 6 ? slot : -1); if (slot >= 0 && here[slot]) { slot = -1; count++; for (int i = 0; i < N; i++) if (!here[i]) slot = i; }
            Around(); for (int tries = 0; tries < 2 && count < most && slot >= 0; tries++) if (Draw(slot, 140, 260) && Appear(slot, true)) { slot = -1; }
        }
        /// All cars at once, for a new place. Not between two steps of the same second that somebody watches.
        public void Start() { for (int i = 0; i < N; i++) if (here[i] && !foreign[i]) Leave(i); Around(); FillBays(); Look(); Register(); int slot = 0, count = 0; for (int i = 0; i < N; i++) if (here[i]) count++; for (int tries = 0; tries < 6000 && count < most; tries++) { while (slot < N && here[slot]) slot++; if (slot >= N) break; if (Draw(slot, 0, 260) && Appear(slot, false)) { count++; Register(); } } }
        public void Leave(int i) { int b = i * Way; for (int k = Math.Max(0, at[i] - 14); k < Math.Min(n[i], claimTo[i]); k++) if (claim[b + k] > 0) Unclaim(i, k); here[i] = false; man[i] = 0; if (goalBay[i] >= 0 && bayTaken[goalBay[i]] == id[i]) bayTaken[goalBay[i]] = 0; goalBay[i] = -1; world.now[First + i].here = false; if (wantWay[i] >= 0) { wantHead[wantWay[i]] = -1; wantWay[i] = -1; for (int j = 0; j < N; j++) if (wantWay[j] >= 0) wantHead[wantWay[j]] = -1; for (int j = 0; j < N; j++) if (wantWay[j] >= 0) { wantNext[j] = wantHead[wantWay[j]]; wantHead[wantWay[j]] = j; } } gone++; }
        /// A lane, a place on it, a kind of vehicle and somewhere to go. Most of those who come pass near the player.
        bool Draw(int i, float lo, float hi)
        {
            float sum = 0; for (int k = 0; k < nearCount; k++) sum += nearWeight[k]; if (sum <= 0) return false; float pick = (float)Chance() * sum; int e = near[nearCount - 1]; for (int k = 0; k < nearCount; k++) if ((pick -= nearWeight[k]) <= 0) { e = near[k]; break; }
            int t = roads.lane0[e] + (int)(Chance() * roads.lanes[e]); float q = 8 + (float)Chance() * (roads.bar[t] - 10); if (q > roads.bar[t] - 1 || q < 6) return false; roads.At(t, q, out float x, out float y, out _, out _); float d = (float)Area13.Far(x - focusX, y - focusY); if (d < lo || d > hi) return false; pLane = t; pS = q;
            double w = Chance(); pKind = 0; for (int k = 0; k < roads.vehicle.Length; k++) if ((w -= roads.vehicle[k].share) < 0) { pKind = k; break; } if (pKind == roads.bus && (roads.service[e] || roads.len[t] < 30)) pKind = 0; if (roads.rank[e] >= 13 && pKind == roads.bicycle) pKind = 0;
            pBay = -1; if (pKind != roads.bus && pKind != roads.bicycle && !Emergency(pKind) && Chance() < parkShare && (pBay = BayFor()) >= 0) { pGoalNo = bayGoal[pBay]; if (roads.goalLane[pGoalNo] == t || !Trace(i, 0, t, pGoalNo)) return false; return true; }
            int far = roads.goals - roads.gates - roads.bayGoals; double c = Chance(); int g = c < .55 || pKind == roads.bus ? (int)(Chance() * roads.gates) : roads.gates + roads.bayGoals + (int)(Chance() * far); if (g >= roads.goals) return false; pGoalNo = g; if (roads.goalLane[g] == t || !Trace(i, 0, t, g)) return false;
            if (lo <= 0) return true; float near_ = 1e9f, gone = 0; for (int k = 1; k < n[i] && gone < 700; k++) { int u = way[i * Way + k], m = roads.first[u] + roads.count[u] - 1; gone += roads.len[u]; near_ = Math.Min(near_, (float)Area13.Far(roads.px[m] - focusX, roads.py[m] - focusY)); } return near_ < 90 || Chance() < (near_ < 160 ? .5 : .12);
        }
        bool Appear(int i, bool quiet)
        {
            roads.At(pLane, pS, out float x, out float y, out _, out _); float L = roads.vehicle[pKind].length; if (quiet && Area13.Far(x - focusX, y - focusY) < 135) return false; for (int j = 0; j < N; j++) if (here[j]) { ref var m = ref world.now[First + j]; if (Area13.Far(m.x - x, m.y - y) < 11 + (L + m.length) / 2) return false; } for (int j = 0; j < World13.People; j++) if (world.now[j].here && Area13.Far(world.now[j].x - x, world.now[j].y - y) < 12) return false;
            for (int k = roads.onFirst[pLane]; k < roads.onFirst[pLane + 1]; k++) if (pS > roads.onS[k] - Roads13.Reach && pS < roads.onS[k] + Roads13.Broad + L) return false; if (pS < Math.Min(L + 1, roads.len[pLane] * .5f) || Promised(i, pLane)) return false;
            Fresh(i, pKind, pGoalNo, nextId++); s[i] = pS; if (pBay >= 0) { goalBay[i] = pBay; bayTaken[pBay] = id[i]; goalS[i] = roads.bayS[pBay] - (Along(pBay) ? 13 : 6.5f) + L / 2; } v[i] = quiet ? Free(i, pLane) * .7f : Free(i, pLane) * .5f; if (roads.bar[pLane] - pS < v[i] * v[i] / 4) v[i] = (float)Math.Sqrt(Math.Max(0, roads.bar[pLane] - pS) * 3);
            Pose(i); trips++; return true;
        }
        public string CrossInfo(int c) { string t = $"x{c} wait {crossWait[c]:0} turn {crossTurn[c]:0} n"; for (int k = c * Per; k < c * Per + crossCount[c]; k++) t += $" {crossDo[k]}:{crossU[k]:0}"; return t + $" [{roads.cax[c]:0.0} {roads.cay[c]:0.0} {roads.cbx[c]:0.0} {roads.cby[c]:0.0}]; "; }
        public string Info() { return $"near {nearCount} goals {roads.gates} {roads.bayGoals} {roads.goals}"; }
        /// For the test: whether the claims fit the ways they are for.
        public string Check(int i) { if (!here[i]) return null; int b = i * Way; if (claimTo[i] > at[i] && claimTo[i] < n[i] && roads.kind[way[b + claimTo[i] - 1]] == Roads13.Lane && claimTo[i] > at[i] + 1) return $"claimTo {claimTo[i]} at {at[i]} ends on a lane"; for (int k = at[i]; k < n[i]; k++) { bool w = roads.kind[way[b + k]] != Roads13.Lane, c = claim[b + k] > 0; if (c && (!w || k >= claimTo[i])) return $"claim at {k} of {claimTo[i]}, at {at[i]}"; if (w && !c && k < claimTo[i] && Real(way[b + k])) return $"no claim at {k} of {claimTo[i]}, at {at[i]}"; if (k > at[i] && k + 1 < n[i] && w && roads.b[way[b + k]] != way[b + k + 1]) return "broken way"; } return null; }
        public int WayAt(int i, int k) { return k < n[i] ? way[i * Way + k] : -1; }
        public int ClaimAt(int i, int k) { return k < n[i] ? claim[i * Way + k] : 0; }
    }
}
