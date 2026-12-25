// Cars that the game moves itself: the player's, one that has broken down, a van that stands in the lane. Drivers see them on every track they cover,
// go round one that never moves, or turn off before a street that is blocked. While a driver is on the other half of the street, those who come there see it.
using System;

namespace Amherst
{
    internal sealed partial class Drivers13Core
    {
        public const float Fair = 6, Courtesy = 25, TurnOffAfter = 25;      // seconds: before a driver goes round; before those who come let it; before it takes another way (invented)
        public int wentRound, turnedOff;

        /// The game's own car in slot i (set with world.Car before each step). `on` false: the slot is free for a driver again.
        public void Own(int i, bool on)
        {
            if (on == foreign[i]) return; if (here[i] && !foreign[i]) Leave(i); foreign[i] = on; here[i] = false; coverCount[i] = 0; coverX[i] = 1e9f; still[i] = 0; id[i] = -1 - i; man[i] = 0; goalBay[i] = -1; round[i] = 0; passing[i] = 0; aside[i] = siren[i] = false; at[i] = 0; claimTo[i] = 0; n[i] = 0;
            if (!on) { world.now[First + i].here = false; return; } float least = 1e9f; for (int k = 0; k < roads.vehicle.Length; k++) { float d = Math.Abs(roads.vehicle[k].length - world.now[First + i].length); if (d < least) { least = d; kindOf[i] = (byte)k; } }
        }

        // ---- the tracks around the player, each in a circle
        const int NearMost = 8000; readonly int[] nearTrack = new int[NearMost]; readonly float[] nearTX = new float[NearMost], nearTY = new float[NearMost], nearTR = new float[NearMost]; int nearTracks;
        void NearTracks()
        {
            nearTracks = 0; for (int t = 0; t < roads.tracks && nearTracks < NearMost; t++)
            {
                int f = roads.first[t], c = roads.count[t]; float x = (roads.px[f] + roads.px[f + c - 1]) / 2, y = (roads.py[f] + roads.py[f + c - 1]) / 2; if (Math.Abs(x - focusX) > 340 + roads.len[t] / 2 || Math.Abs(y - focusY) > 340 + roads.len[t] / 2) continue;
                float r = 0; for (int k = f; k < f + c; k++) r = Math.Max(r, (roads.px[k] - x) * (roads.px[k] - x) + (roads.py[k] - y) * (roads.py[k] - y)); nearTrack[nearTracks] = t; nearTX[nearTracks] = x; nearTY[nearTracks] = y; nearTR[nearTracks++] = (float)Math.Sqrt(r);
            }
        }
        public string Lets(int i) { return $"asks {letLane[i]} {letFrom[i]:0}-{letTo[i]:0} {clock - letAt[i]:0.0}"; } public int g2(int i) { int t = way[i * Way + at[i]], e = roads.a[t]; return roads.kind[t] == Roads13.Lane && roads.twin[e] >= 0 ? roads.lane0[roads.twin[e]] : -1; }
        public string RoundOf(int i) { return round[i] + "/" + roundOn[i] + "/" + roundEnd[i].ToString("0.0"); }
        /// For the tests: one of the tracks around the player.
        public int SomeTrack(int k) { return nearTrack[k % Math.Max(1, nearTracks)]; }
        /// Where a body stands on track t: `on` metres along it, `off` metres to the right, and how much of it lies along (deep) and across (wide), both from its middle. False if it is not on it.
        bool On(int t, float x, float y, float hx, float hy, float length, float width, out float on, out float off, out float deep, out float wide, out float same)
        {
            int f = roads.first[t], c = roads.count[t]; float least = 1e9f; on = off = deep = wide = same = 0;
            for (int k = f; k + 1 < f + c; k++)
            {
                float ux = roads.px[k + 1] - roads.px[k], uy = roads.py[k + 1] - roads.py[k], l = Math.Max((float)Math.Sqrt(ux * ux + uy * uy), 1e-3f); ux /= l; uy /= l; float rx = x - roads.px[k], ry = y - roads.py[k], g = rx * ux + ry * uy, m = -rx * uy + ry * ux, past = g < 0 ? -g : g > l ? g - l : 0, d = m * m + past * past;
                if (d >= least) continue; least = d; bool end = k == f && g < 0 || k + 2 == f + c && g > l; on = roads.ps[k] + (end ? g : Math.Max(0, Math.Min(l, g))); off = m; same = hx * ux + hy * uy; float cos = Math.Abs(same), sin = Math.Abs(hx * uy - hy * ux); deep = (cos * length + sin * width) / 2; wide = (sin * length + cos * width) / 2;
            }
            return on + deep > 0 && on - deep < roads.len[t] && Math.Abs(off) < wide + 2.6f;
        }

        const int Covers = 20; readonly int[] cover = new int[N * Covers], coverCount = new int[N]; readonly float[] coverFront = new float[N * Covers], coverRear = new float[N * Covers], coverSide = new float[N * Covers], coverV = new float[N * Covers], coverX = new float[N], coverY = new float[N], coverH = new float[N];
        void Foreign(int i)
        {
            ref var m = ref world.now[First + i]; here[i] = m.here; if (!m.here) { coverCount[i] = 0; still[i] = 0; coverX[i] = 1e9f; return; }
            v[i] = Math.Abs(m.speed); if (v[i] < .1f) still[i] += Dt; else still[i] = 0; if (Math.Abs(m.x - coverX[i]) + Math.Abs(m.y - coverY[i]) + Math.Abs(m.heading - coverH[i]) < .02f) return; coverX[i] = m.x; coverY[i] = m.y; coverH[i] = m.heading;
            int c = 0, b = i * Covers, main = -1; float hx = (float)Math.Cos(m.heading), hy = (float)Math.Sin(m.heading), best = 1e9f, half = roads.vehicle[kindOf[i]].width / 2;
            for (int k = 0; k < nearTracks && c < Covers; k++)
            {
                float x = m.x - nearTX[k], y = m.y - nearTY[k], r = nearTR[k] + 8; if (x * x + y * y > r * r) continue; int t = nearTrack[k]; if (!On(t, m.x, m.y, hx, hy, m.length, m.width, out float on, out float off, out float deep, out float wide, out float same)) continue;
                cover[b + c] = t; coverFront[b + c] = Math.Min(on + deep, roads.len[t]); coverRear[b + c] = on - deep; coverSide[b + c] = Math.Sign(off) * Math.Max(0, Math.Abs(off) - wide + half); coverV[b + c] = Math.Max(0, m.speed * same);
                float score = Math.Abs(off) + (roads.kind[t] == Roads13.Lane ? 0 : 20) + (same < .3f ? 10 : 0); if (score < best) { best = score; main = c; } c++;
            }
            coverCount[i] = c; at[i] = 0; claimTo[i] = 0; n[i] = main < 0 ? 0 : 1; if (main >= 0) { way[i * Way] = cover[b + main]; claim[i * Way] = 0; s[i] = coverFront[b + main]; side[i] = coverSide[b + main]; }
        }
        void Note(int i, int t, float front, float rear, float off, float speed) { if (used >= Most) return; int e = used++; if (trackHead[t] < 0) touched[touchedCount++] = t; trackNext[e] = trackHead[t]; trackHead[t] = e; trackCar[e] = i; trackFront[e] = front; trackRear[e] = rear; trackSide[e] = off; trackV[e] = speed; }
        readonly float[] trackSide = new float[Most], trackV = new float[Most];
        /// The game's cars, and drivers on the other half of the street.
        void NoteOthers()
        {
            for (int i = 0; i < N; i++)
            {
                if (foreign[i]) { if (here[i]) for (int k = i * Covers; k < i * Covers + coverCount[i]; k++) Note(i, cover[k], coverFront[k], coverRear[k], coverSide[k], coverV[k]); continue; }
                if (!here[i] || man[i] != 0 || roundOn[i] < 0) continue; int u = roundOn[i]; ref var m = ref world.now[First + i]; if (round[i] == 0 && Math.Abs(side[i]) < 1) { roundOn[i] = -1; continue; }
                if (!On(u, m.x, m.y, (float)Math.Cos(m.heading), (float)Math.Sin(m.heading), m.length, m.width, out float on, out float off, out float deep, out _, out float same)) { if (round[i] == 0) roundOn[i] = -1; continue; }
                // who comes towards it sees the whole stretch it still needs, who drives the same way sees it as a car on their lane
                float left = round[i] != 0 ? Math.Max(0, roundEnd[i] - s[i]) : 3; if (same < 0) Note(i, u, on + deep, on - deep - left, 0, 0); else Note(i, u, on + deep, on - deep, 0, v[i]);
            }
        }

        // ------------------------------------------------------------ round a car that never moves
        readonly int[] round = new int[N], roundOn = new int[N]; readonly float[] roundEnd = new float[N], roundNeed = new float[N], sideRate = new float[N]; readonly int[] roundTrack = new int[N];
        bool Rounds(int i, int j) { return round[i] == j + 1; }
        float Room(float x, float y, float dx, float dy) { float r = 0; while (r < 9 && area.KindAt(x + dx * r, y + dy * r) == Area13.Street) r += .25f; return r; }
        // Car j (entry q of track t) has stood in the way of car i for a fair time: past it, if there is room and nobody comes.
        public readonly int[] no = new int[N], noBy = new int[N]; void GoRound(int i, int t, int q, float gap)
        {
            int j = trackCar[q]; if (round[i] != 0 || passing[i] != 0 || !foreign[j] || trackV[q] > .1f || still[j] < Fair || still[i] < Fair || gap < .8f || gap > 14) { no[i] = 1; return; }
            if (goalBay[i] >= 0 && at[i] == n[i] - 1 && goalS[i] < trackFront[q] + roads.vehicle[kindOf[i]].length + 3) { Elsewhere(i, (int)(Chance() * roads.gates)); return; }      // it stands before the bay I want
            float L = roads.vehicle[kindOf[i]].length, W = roads.vehicle[kindOf[i]].width, wj = roads.vehicle[kindOf[j]].width, front = trackFront[q], far = front + L + 2.5f - s[i]; roads.At(t, Math.Max(0, Math.Min(roads.len[t], (trackFront[q] + trackRear[q]) / 2)), out float x, out float y, out float dx, out float dy);
            // the first in the row goes first, and there has to be room to get back in behind it
            float back = 1e9f; for (int w = trackHead[t]; w >= 0; w = trackNext[w]) { int k = trackCar[w]; if (k == i || k == j || foreign[k] && Math.Abs(trackSide[w] - side[i]) > (wj + W) / 2 + .15f) continue; if (trackRear[w] > s[i] - .5f && trackRear[w] < front && !(round[k] != 0 && v[k] > .5f)) { no[i] = 13; noBy[i] = k; return; } if (trackRear[w] > s[i] - .5f && trackRear[w] < front) back = Math.Min(back, roads.bar[t] - roads.vehicle[kindOf[k]].length); if (trackRear[w] >= front && trackRear[w] + v[k] * v[k] / 7 < back) { back = trackRear[w] + v[k] * v[k] / 7; noBy[i] = k; } }
            if (back < front + L + 8) { no[i] = 14; return; }
            // to the right, if there is room between it and the kerb
            float right = trackSide[q] + (wj + W) / 2 + .6f, left = trackSide[q] - (wj + W) / 2 - .6f; if (right < Room(x, y, -dy, dx) - W / 2 - .3f && right < 3) { Begin(i, j, t, -1, right, s[i] + far); { no[i] = 2; return; } }
            if (-left > Room(x, y, dy, -dx) - W / 2 - .2f) { no[i] = 3; return; } int e = roads.a[t]; bool past = front + L + 5.5f > roads.bar[t]; if (past && roads.rule[e] == Rule13.Signal && at[i] + 1 < n[i] && Light(e, roads.kind[way[i * Way + at[i] + 1]] == Roads13.Left) != 0) { no[i] = 4; return; }
            if (still[i] < Courtesy) for (int k = roads.onFirst[t]; k < roads.onFirst[t + 1]; k++) if (roads.onS[k] > s[i] && roads.onS[k] < s[i] + far && crossCount[roads.onCross[k]] > 0) { no[i] = 5; return; }
            int u = roads.b[t] > 0 ? t - 1 : roads.twin[e] >= 0 ? roads.lane0[roads.twin[e]] : -1; bool same = roads.b[t] > 0; float secs = far / 3 + 2.5f; if (u < 0) { Begin(i, j, t, -1, left, s[i] + far); { no[i] = 6; return; } }
            bool asks = still[i] > Courtesy; float from = same ? s[i] * roads.len[u] / Math.Max(1, roads.len[t]) : roads.len[u] - s[i] * roads.len[u] / Math.Max(1, roads.len[t]);
            if (asks && !same) Please(i, u, from - far, from); for (int k = 0; k < N; k++)
            {
                if (k == i || !here[k] || foreign[k] || man[k] >= 3) continue; float d = To2(k, u); if (d > 1e8f) continue; float nose = -d, tail = nose - roads.vehicle[kindOf[k]].length;
                if (same) { if (tail < from + far && nose > from - L - 4 - Math.Max(0, v[k] - 2) * 4) { no[i] = 7; return; } } else if (tail < from + 2 && nose > from - far - (asks ? v[k] * v[k] / 3.2f + .5f : Math.Max(v[k], v[k] < .3f ? 0 : 6) * secs + 6)) { no[i] = 8; noBy[i] = k; return; }
            }
            for (int w = trackHead[u]; w >= 0; w = trackNext[w]) if (foreign[trackCar[w]] && trackCar[w] != j && Math.Abs(trackSide[w]) < 1.6f && (same ? trackFront[w] > from - L && trackRear[w] < from + far : trackFront[w] > from - far && trackRear[w] < from + L)) { no[i] = 9; return; }
            if (Owed(i, u, same ? from - L - 4 : from - far)) { no[i] = 10; return; }
            // past the line on the other half: the junction has to be mine first, or I would meet somebody who comes out of it there
            if (past && !same) { int node = roads.to[e]; if (NodeHeld(node, i)) { no[i] = 11; noBy[i] = blame[i]; return; } aroundNode[i] = node + 1; aroundAsk[i] = (float)clock; if (!Empty(i, node)) { no[i] = 12; noBy[i] = blame[i]; return; } }
            Begin(i, j, t, u, left, s[i] + far);
        }
        // who has stood for long asks those who come towards it to leave the stretch free; for 150 s, then 15 s not, so that nobody waits for ever for one who can not go
        readonly float[] swing = new float[N], claimedAt = new float[N], letFrom = new float[N], letTo = new float[N], letAt = new float[N]; readonly bool[] full = new bool[N]; readonly int[] letLane = new int[N], letBy = new int[N]; int letCount;
        void Please(int i, int u, float from, float to) { if ((still[i] - Courtesy) % 165 > 150) return; letLane[i] = u; letFrom[i] = from; letTo[i] = to; letAt[i] = (float)clock; full[i] = still[i] > Courtesy + 12 && Owed(i, u, from); }       // full: those who are there already do not fit before the stretch; they go through, only nobody else comes
        void Asked() { letCount = 0; for (int i = 0; i < N; i++) if (here[i] && !foreign[i] && letAt[i] > 0 && clock - letAt[i] < .15) letBy[letCount++] = i; }
        /// How far car i may go on lane t, d metres ahead, if it leaves the stretch free that somebody asks for.
        float Lets(int i, int t, float d)
        {
            float stop = 1e9f; for (int k = 0; k < letCount; k++) { int j = letBy[k]; if (j == i || full[j] || letLane[j] != t || round[i] != 0 || letFrom[j] < roads.clearFrom[t] + roads.vehicle[kindOf[i]].length + 3.6f) continue; float f = d + letFrom[j] - 1.4f; if (f > v[i] * v[i] / 6 - .8f) stop = Math.Min(stop, Math.Max(f, 0)); }
            return stop;
        }
        /// Those who are on lane u before `from`, or have been promised room there, would not all fit before it.
        bool Owed(int i, int u, float from)
        {
            float need = roads.clearFrom[u] + 1; bool any = false; for (int j = 0; j < N; j++)
            {
                if (j == i || !here[j] || foreign[j]) continue; int b = j * Way; if (way[b + at[j]] == u) { if (s[j] < from + 1) { need += roads.vehicle[kindOf[j]].length + 2.5f; any |= s[j] - roads.vehicle[kindOf[j]].length < roads.clearFrom[u]; } if (claimTo[j] > at[j] + 1 && s[j] < from) return true; continue; }
                for (int k = at[j]; k <= claimTo[j] && k < n[j] && claimTo[j] > at[j]; k++) if (way[b + k] == u) { if (k < claimTo[j]) return true; need += roads.vehicle[kindOf[j]].length + 2.5f; any = true; }
            }
            return any && need > from;
        }
        void Begin(int i, int j, int t, int u, float to, float end) { aroundWay[i] = -1; swing[i] = .6f; for (int q = trackHead[t]; q >= 0; q = trackNext[q]) if (trackCar[q] == j && !Clears(i, q, trackRear[q] - s[i] - .3f)) swing[i] = 1; round[i] = j + 1; roundOn[i] = u; roundTrack[i] = t; roundEnd[i] = end; sideTo[i] = to; wentRound++; }
        /// Is the car that goes round far enough to the side when it gets there? It moves 0.6 m aside per metre.
        bool Clears(int i, int q, float gap) { int j = trackCar[q]; float need = (roads.vehicle[kindOf[i]].width + roads.vehicle[kindOf[j]].width) / 2 + .2f - Math.Abs(side[i] - trackSide[q]); return gap > need / swing[i] - .9f; }
        void Rounded(int i)
        {
            if (round[i] == 0) return; int j = round[i] - 1, b = i * Way; if (aroundWay[i] == roundTrack[i] && round[i] == aroundCar[i] + 1)
            {
                // round a car in a junction: to the side in time, not before
                float d = -s[i]; for (int k = at[i]; k < Math.Min(n[i], claimTo[i] + 1); k++) { if (way[b + k] == roundTrack[i]) { d += aroundFrom[i]; if (k > at[i] || d > 0) { sideTo[i] = d < Math.Abs(aroundTo[i]) / swing[i] + 1.5f ? aroundTo[i] : 0; return; } break; } d += roads.len[way[b + k]]; }
            }
            bool on = way[b + at[i]] == roundTrack[i]; float went = s[i]; if (!on && at[i] > 0) { for (int k = at[i] - 1; k >= Math.Max(0, at[i] - 6) && !on; k--) { went += roads.len[way[b + k]]; on = way[b + k] == roundTrack[i]; } }
            if (!on || went > roundEnd[i] - 1 || !here[j] || v[j] > 1) { round[i] = 0; sideTo[i] = 0; }
        }

        // ---- a car that never moves inside a junction: who goes round it has the junction for itself
        readonly int[] aroundCar = new int[N]; readonly float[] aroundEnd = new float[N], aroundTo = new float[N], aroundAsk = new float[N], aroundFrom = new float[N]; readonly int[] aroundNode = new int[N], aroundWay = new int[N], aroundOn = new int[N];
        /// Somebody else goes round a car in this junction, or has asked for it before me.
        bool NodeHeld(int node, int i)
        {
            bool asks = aroundNode[i] == node + 1 && clock - aroundAsk[i] < 1; for (int j = 0; j < N; j++) if (j != i && here[j] && !foreign[j] && aroundNode[j] == node + 1) { bool before = clock - aroundAsk[j] < .5 && (!asks || (Math.Abs(still[j] - still[i]) > .05f ? still[j] > still[i] : id[j] < id[i])); if (before || round[j] != 0 && Inside(j, node)) { blame[i] = j; return true; } }
            return false;
        }
        bool Inside(int j, int node) { int w = j * Way; for (int k = Math.Max(0, at[j] - 2); k < Math.Min(n[j], at[j] + 2); k++) if (way[w + k] == roundTrack[j]) return true; return false; }
        bool Empty(int i, int node)
        {
            for (int j = 0; j < N; j++) { if (j == i || !here[j] || foreign[j]) continue; int w = j * Way; for (int k = Math.Max(0, at[j] - 3); k < Math.Min(n[j], Math.Max(claimTo[j], at[j] + 1)); k++) if (claim[w + k] > 0 && roads.kind[way[w + k]] != Roads13.Lane && roads.to[roads.a[roads.a[way[w + k]]]] == node) { blame[i] = j; return false; } }
            return true;
        }
        /// Is there room beside the car that stands on way c, the first of the junction?
        bool Around(int i, int k, float far, int node)
        {
            int c = way[i * Way + k], j = blame[i]; if (!foreign[j] || still[j] < Fair || still[i] < Fair || round[i] != 0 || far > 3) { no[i] = 21; return false; } float W = roads.vehicle[kindOf[i]].width, wj = roads.vehicle[kindOf[j]].width, L = roads.vehicle[kindOf[i]].length, before = To(i, k);
            for (int q = trackHead[c]; q >= 0; q = trackNext[q])
            {
                if (trackCar[q] != j) continue; float free = still[i] > 45 ? .25f : .5f, right = trackSide[q] + (wj + W) / 2 + free, left = trackSide[q] - (wj + W) / 2 - free, best = 1e9f;
                for (int z = 0; z < 2; z++)
                {
                    float to = z == 0 ? right : left; if (Math.Abs(to) > (still[i] > 45 ? 4.6f : 3.6f) || Math.Abs(to) >= Math.Abs(best)) continue; if (Math.Abs(to) / (still[i] > 45 ? 1 : .6f) - 1 > before + trackRear[q]) continue; bool ok = true;
                    for (float g = Math.Max(0, trackRear[q] - 1); g <= Math.Min(roads.len[c], trackFront[q] + L) && ok; g += 1) { roads.At(c, g, out float x, out float y, out float dx, out float dy); x -= dy * to; y += dx * to; float w = W / 2 + .15f; ok = area.KindAt(x - dy * w, y + dx * w) == Area13.Street && area.KindAt(x + dy * w, y - dx * w) == Area13.Street; for (int f = 0; f < N && ok; f++) if (f != j && foreign[f] && here[f]) { float ex = world.now[First + f].x - x, ey = world.now[First + f].y - y; ok = ex * ex + ey * ey > 12; } }
                    if (ok) best = to;
                }
                if (best > 1e8f) { no[i] = 22; return false; } aroundOn[i] = -1;
                if (roads.kind[c] == Roads13.Lane && best < 0)
                {
                    // right behind the junction, on the other half of the street: nobody may stand or come there
                    int e = roads.a[c], u = roads.b[c] > 0 ? c - 1 : roads.twin[e] >= 0 ? roads.lane0[roads.twin[e]] : -1; float need = trackFront[q] + L + 5; aroundOn[i] = u; bool asks = still[i] > Courtesy; if (asks && u >= 0 && roads.b[c] == 0) Please(i, u, roads.len[u] - need, roads.len[u]);
                    if (u >= 0) for (int f = 0; f < N; f++) { if (f == i || !here[f] || foreign[f] || man[f] >= 3) continue; float d = To2(f, u); if (d > 1e8f) continue; float nose = -d, tail = nose - roads.vehicle[kindOf[f]].length; if (roads.b[c] > 0 ? tail < need : tail < roads.len[u] && nose > roads.len[u] - need - (asks ? v[f] * v[f] / 3.2f + .5f : v[f] * 7)) { blame[i] = f; { no[i] = 23; return false; } } }
                }
                if (aroundOn[i] >= 0 && Owed(i, aroundOn[i], roads.len[aroundOn[i]] - trackFront[q] - L - 5)) { no[i] = 24; return false; }
                swing[i] = still[i] > 45 ? 1 : .6f; aroundCar[i] = j; aroundTo[i] = best; aroundEnd[i] = trackFront[q] + L + 1; aroundFrom[i] = trackRear[q]; aroundWay[i] = c; return true;
            }
            { no[i] = 25; return false; }
        }

        // ------------------------------------------------------------ another way
        readonly float[] turnedAt = new float[N];
        /// The street behind the junction at place k + 1 of its way does not empty: another way out of the junction, if the lane allows one and it leads there too.
        void TurnOff(int i, int k)
        {
            if (clock - turnedAt[i] < 15) return; turnedAt[i] = (float)clock; int b = i * Way, t = way[b + k], old = way[b + k + 1], shut = k + 2 < n[i] ? way[b + k + 2] : -1, goal = goalOf[i], best = -1, bestGoal = goal; float most = -1e9f;
            for (int turn = 0; turn < 3 && best < 0; turn++)
            {
                int g = turn == 0 ? goal : (int)(Chance() * roads.gates); if (turn > 0 && goalBay[i] >= 0 && still[i] < 60) break; var sign = roads.sign[g];
                for (int w = roads.outFirst[t]; w < roads.outFirst[t + 1]; w++)
                {
                    int c = roads.outList[w], u = roads.b[c]; if (c == old || u == shut || sign[u] == Roads13.NoWay && u != roads.goalLane[g]) continue; float room = roads.bar[u]; for (int q = trackHead[u]; q >= 0; q = trackNext[q]) room = Math.Min(room, trackRear[q]); if (room < roads.clearFrom[u] + roads.vehicle[kindOf[i]].length + 1) continue;
                    way[b + k + 1] = c; claim[b + k + 1] = 0; if (!Trace(i, k + 2, u, g)) continue; bool again = false; for (int m = k + 2; m < Math.Min(n[i], k + 30); m++) again |= way[b + m] == shut; float score = (again ? -1000 : 0) - n[i] + room * .2f - (roads.kind[c] == Roads13.Round ? 200 : 0); if (score > most) { most = score; best = c; bestGoal = g; }
                }
            }
            if (best < 0) { way[b + k + 1] = old; claim[b + k + 1] = 0; if (shut >= 0) Trace(i, k + 2, shut, goal); return; }
            way[b + k + 1] = best; claim[b + k + 1] = 0; Trace(i, k + 2, roads.b[best], bestGoal); if (bestGoal != goal) { if (goalBay[i] >= 0 && bayTaken[goalBay[i]] == id[i]) bayTaken[goalBay[i]] = 0; goalBay[i] = -1; goalOf[i] = bestGoal; goalS[i] = roads.goalS[bestGoal]; } roomWait[i] = 0; turnedOff++;
        }
        /// A car of the game stands on way or lane t, `upto` metres in, so that car i can not get past.
        bool Shut(int i, int t, float upto) { for (int q = trackHead[t]; q >= 0; q = trackNext[q]) { int j = trackCar[q]; if (foreign[j] && v[j] < .3f && trackRear[q] < upto && trackFront[q] > 0 && Math.Abs(trackSide[q]) < (roads.vehicle[kindOf[i]].width + roads.vehicle[kindOf[j]].width) / 2 + .15f) { blame[i] = j; return true; } } return false; }
    }
}
