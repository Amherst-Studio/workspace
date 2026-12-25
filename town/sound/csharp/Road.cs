using System;

namespace Amherst.TownSound
{
    public enum Ground{Asphalt,Concrete,Brick,Gravel,Grass,Leaves,Wood,Dirt}

    // Tyres of the player's vehicle on two sides, sliding rubber, and the wind around the head.
    public sealed class RoadVoice
    {
        // Targets. Speed m/s; surface of the left and right wheels; Slip 0 rolling .. 1 locked or spinning, front and rear.
        public float Speed,SlipFront,SlipRear,Wet,Inside,Heavy=1,Gain=1,Wind;     // Wind: 0 none, 1 closed car, 2 open window, 3 on two wheels
        public Ground Left,Right;public bool Grounded=true;
        //                                     rumble  body  hiss  bits bit-Hz knock/m knock
        static readonly float[] table={         -7,     0,  -13,  -40, 3000,   0,  0,       // asphalt
                                                -5,     1,  -10,  -40, 3000, .16f, -2,      // concrete: a joint every six metres
                                                 2,     2,   -9,  -22, 2200, 5.2f, -13,     // brick
                                                 1,    -3,   -7,    2, 2300,   0,  0,       // gravel
                                                 0,    -9,  -13,  -16, 1700,   0,  0,       // grass
                                                -4,    -6,   -7,    -5, 3100,   0,  0,       // leaves
                                                 1,    -1,  -15,  -40, 3000, 3.3f,  0,      // planks of a bridge
                                                 0,    -6,  -14,  -10, 1500,   0,  0};      // dirt
        const int Fields=7;
        struct Side{public Svf low,body,bits,knock;public float rumble,mid,hiss,spray,grain,every,beat,dull,travel,crackle;public Rng r;}
        struct Tyre{public float phase,slip,drift,gate;public Svf rough;public Rng r;}
        Side l=new Side{r=new Rng(5)},r=new Side{r=new Rng(6)};
        Tyre front=new Tyre{r=new Rng(7)},rear=new Tyre{r=new Rng(8)};
        Rng air=new Rng(9),air2=new Rng(10);
        float speed,wet,inside,wind,gain,wl,wl2,wr,wr2,beat,cabL,cabR,buffet;
        public void Render(float[] left,float[] right,int n){
            float dt=(float)n/Dsp.Rate,k=Dsp.Ease(.06f,dt);
            speed+=(Speed-speed)*k;wet+=(Wet-wet)*k;inside+=(Inside-inside)*Dsp.Ease(.12f,dt);wind+=(Wind-wind)*Dsp.Ease(.15f,dt);gain+=(Gain-gain)*k;
            float v=MathF.Abs(speed);
            if(v<.05f&&front.slip<.002f&&rear.slip<.002f||gain<1e-4f)return;
            // 30 dB for ten times the speed, as measured on real roads; the whole is -27 LUFS at 50 km/h outside, 3 m away
            float roll=(Grounded?1:.02f)*Dsp.Db(30*MathF.Log10(MathF.Max(v,.3f)/13.9f))*Dsp.Smooth(v,.05f,.8f)*Heavy;
            Prepare(ref l,Left,roll,v,k);Prepare(ref r,Right,roll,v,k);
            Slide(ref front,SlipFront,v,dt,1.12f);Slide(ref rear,SlipRear,v,dt,1f);
            bool looseF=Loose(Left)&&Loose(Right);
            float gone=Dsp.Smooth(v,1,38),push=MathF.Pow(gone,1.5f);
            float closed=Dsp.Sat(wind)*(1-Dsp.Sat(wind-1)),window=Dsp.Sat(1-MathF.Abs(wind-2)),bike=Dsp.Sat(wind-2);
            float gW=push*(closed*.055f+window*.20f+bike*.34f),aW=Dsp.Coef(closed*330+window*(420+900*gone)+bike*(300+1300*gone)+60);
            float throb=window*.55f;beat+=(13+6*gone)*dt;if(beat>32)beat-=32;
            float aCab=Dsp.Coef(Dsp.Lerp(16000,560,inside)),keep=Dsp.Lerp(1,.62f,inside);
            for(int i=0;i<n;i++){
                float a=One(ref l),b=One(ref r);
                float s=Squeal(ref front,looseF)*.9f,q=Squeal(ref rear,looseF);
                a+=s*.6f+q*.4f;b+=s*.4f+q*.6f;
                cabL+=(a-cabL)*aCab;cabR+=(b-cabR)*aCab;
                a=cabL*keep;b=cabR*keep;
                float x=air.White(),y=air2.White();
                wl+=(x-wl)*aW;wl2+=(wl-wl2)*aW;wr+=(y-wr)*aW;wr2+=(wr-wr2)*aW;
                buffet+=(x-buffet)*.0004f;
                float pulse=1+throb*Dsp.Sin(beat+(float)i/n*(13+6*gone)*dt)+14*buffet*(window+bike);
                a+=(wl2+.25f*wr2)*gW*pulse;b+=(wr2+.25f*wl2)*gW*pulse;
                left[i]+=a*gain;right[i]+=b*gain;
            }
        }
        public static bool Loose(Ground g)=>g==Ground.Gravel||g==Ground.Grass||g==Ground.Leaves||g==Ground.Dirt;
        void Prepare(ref Side s,Ground g,float roll,float v,float k){
            int o=(int)g*Fields;
            float hard=Loose(g)?0:1;
            s.rumble+=(roll*.44f*Dsp.Db(table[o])-s.rumble)*k;s.mid+=(roll*.15f*Dsp.Db(table[o+1])-s.mid)*k;
            s.hiss+=(roll*.085f*(Dsp.Db(table[o+2])+hard*wet*1.5f)-s.hiss)*k;
            s.crackle=MathF.Min(roll,1.15f*Heavy)*.19f*Dsp.Db(table[o+3]);s.dull=roll*2.6f*Dsp.Db(table[o+6]);      // stones do not get louder for ever: they come more often
            // bits per sample: more with speed, and wet leaves lie still
            s.grain=table[o+3]>-30?MathF.Min(.045f,(18+60*v)*(g==Ground.Leaves?1-.7f*wet:1)/Dsp.Rate):0;
            s.every=table[o+5]*v/Dsp.Rate;
            s.low.Set(120+3*v,.8f);s.body.Set(820+5*v,.62f);s.bits.Set(table[o+4],1.3f);s.knock.Set(g==Ground.Wood?150:g==Ground.Concrete?105:210,g==Ground.Wood?4:2.2f);
        }
        static float One(ref Side s){
            float w=s.r.White(),x=s.low.Low(w)*s.rumble+s.body.Band(w)*s.mid;
            s.beat+=(w-s.beat)*.33f;s.spray+=(w-s.beat-s.spray)*.42f;x+=s.spray*s.hiss;
            float hit=s.grain>0&&s.r.Unit()<s.grain?s.crackle*(.3f+1.7f*s.r.Unit()*s.r.Unit())*(w>0?1:-1):0;
            x+=s.bits.Band(hit)*4;
            float knock=0;
            if(s.every>0){s.travel+=s.every;if(s.travel>=1){s.travel-=1+.06f*s.r.White();knock=s.dull*(.6f+.4f*s.r.Unit());}}
            return x+s.knock.Band(knock)*6;
        }
        void Slide(ref Tyre t,float slip,float v,float dt,float tune){
            float want=Dsp.Smooth(slip,.10f,.65f)*Dsp.Smooth(v+slip*4,.8f,5)*(1-.75f*wet);
            t.slip+=(want-t.slip)*Dsp.Ease(want>t.slip?.03f:.07f,dt);
            t.drift+=(t.r.White()-t.drift)*.05f;
            // rubber sings higher when it slides lightly and drops as it digs in
            float hz=(1010-330*t.slip+3*v)*tune*(1+.5f*t.drift);
            t.gate=hz/Dsp.Rate;t.rough.Set(hz*1.02f,5);
        }
        static float Squeal(ref Tyre t,bool loose){
            if(t.slip<.002f)return 0;
            float w=t.r.White(),b=t.rough.Band(w);
            if(loose)return b*.17f*t.slip+w*.012f*t.slip;
            t.phase+=t.gate*(1+.06f*b);if(t.phase>=16)t.phase-=16;
            float a=Dsp.Sin(t.phase)+.5f*Dsp.Sin(2*t.phase+.2f)+.28f*Dsp.Sin(3*t.phase+.5f)+.16f*Dsp.Sin(5*t.phase);
            return (a*.20f*(.45f+2.4f*MathF.Abs(b))+b*.75f)*t.slip*(.4f+.6f*t.slip);
        }
    }
}
