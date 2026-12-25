// One small network for walkers and drivers, for the soft part only: how close to follow, how briskly to pull away, how softly to brake, how large a gap to
// wait for beyond the least one, how fast to walk and how far to swerve. It scales those numbers within narrow limits. It never sees a lamp or a sign and cannot
// move a line where somebody has to stop: those are code (Drivers13Core.Decide, People13Core.Follow) and apply after it. Plain C# 9, no Unity types.
using System;
using System.IO;

namespace Amherst
{
    internal sealed class Soft13
    {
        public const int In = 14, Hidden = 20, Out = 6, Weights = (In + 1) * Hidden + (Hidden + 1) * Out; const int Magic = 0x53333152, Version = 1;      // "R13S"
        static readonly float[] Range = { .35f, .35f, .3f, .5f, .15f, .5f };        // headway, pulling away, braking, gap | pace, swerving
        public readonly float[] w = new float[Weights], x = new float[In], y = new float[Out]; readonly float[] h = new float[Hidden];

        /// x -> y: factors around 1. With all weights 0 every factor is 1: the rules as they are.
        public void Think()
        {
            int p = 0; for (int j = 0; j < Hidden; j++) { float a = w[p++]; for (int i = 0; i < In; i++) a += x[i] * w[p++]; h[j] = Tanh(a); }
            for (int j = 0; j < Out; j++) { float a = w[p++]; for (int i = 0; i < Hidden; i++) a += h[i] * w[p++]; y[j] = 1 + Range[j] * Tanh(a); }
        }
        static float Tanh(float a) { if (a > 4) return 1; if (a < -4) return -1; float q = a * a; return Math.Max(-1, Math.Min(1, a * (27 + q) / (27 + 9 * q))); }

        /// Little-endian: "R13S", version, number of weights (int32 each), weights (float32).
        public static Soft13 Read(Stream f)
        {
            var r = new BinaryReader(f); if (r.ReadInt32() != Magic || r.ReadInt32() != Version || r.ReadInt32() != Weights) throw new InvalidDataException("not a soft network of version 1"); var s = new Soft13(); for (int i = 0; i < Weights; i++) s.w[i] = r.ReadSingle(); return s;
        }
        public void Write(Stream f) { var b = new BinaryWriter(f); b.Write(Magic); b.Write(Version); b.Write(Weights); foreach (float q in w) b.Write(q); b.Flush(); }
    }
}
