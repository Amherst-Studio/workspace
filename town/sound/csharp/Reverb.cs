using System;
using System.Collections.Generic;

namespace Amherst.TownSound
{
    // One place's answer. Times in ms, gains in dB.
    public sealed class Space
    {
        public string Name;public float Seconds=1,Dull=.5f,Pre=10,Tail=-14,Size=1,LowCut=120;public float[] Taps;   // taps: ms, dB, pan, ms, dB, pan ...
        public static Dictionary<string,Space> Read(string json){
            var all=new Dictionary<string,Space>();
            foreach(var pair in Json.Map(Json.Map(Json.Read(json))["spaces"])){
                var m=Json.Map(pair.Value);
                all[pair.Key]=new Space{Name=pair.Key,Seconds=Json.Num(m,"rt60"),Dull=Json.Num(m,"hf_ratio"),Pre=Json.Num(m,"predelay_ms"),Tail=Json.Num(m,"tail_db"),
                    Size=Json.Num(m,"size"),LowCut=Json.Num(m,"low_cut_hz"),Taps=Json.Nums(m,"taps")};
            }
            return all;
        }
    }

    // Echoes off walls, then eight delay lines that feed each other. One for the whole game; a change of place glides.
    public sealed class Reverb
    {
        const int Lines=8,Long=8192,Early=16384,MaxTaps=8;
        static readonly int[] length={1433,1601,1867,2053,2251,2399,2617,2797};
        readonly float[] line=new float[Lines*Long],early=new float[Early],damp=new float[Lines],back=new float[Lines],y=new float[Lines];
        readonly float[] tapAt=new float[MaxTaps],tapL=new float[MaxTaps],tapR=new float[MaxTaps],wantAt=new float[MaxTaps],wantL=new float[MaxTaps],wantR=new float[MaxTaps];
        readonly float[] diffuse=new float[2*1024];
        int at;float tail,wantTail,seconds=1,wantSeconds=1,dull=.5f,wantDull=.5f,size=1,wantSize=1,pre=480,wantPre=480,cut=.01f,hp,hpIn,quiet;
        public Space Current;
        public void Go(Space s){
            if(s==Current)return;
            Current=s;wantSeconds=s.Seconds;wantDull=s.Dull;wantTail=Dsp.Db(s.Tail);wantSize=s.Size;wantPre=s.Pre*48;
            for(int i=0;i<MaxTaps;i++){
                if(s.Taps!=null&&3*i+2<s.Taps.Length){
                    float g=Dsp.Db(s.Taps[3*i+1]);Dsp.Pan(s.Taps[3*i+2],out float l,out float r);wantAt[i]=s.Taps[3*i]*48;wantL[i]=g*l;wantR[i]=g*r;
                }else wantL[i]=wantR[i]=0;
            }
            cut=6.2831853f*s.LowCut/Dsp.Rate;
        }
        // The walls beside the listener, in metres: their echo comes when it should as one walks (street, alley).
        public void Walls(float leftMetres,float rightMetres){
            wantAt[0]=Dsp.Clamp(leftMetres*2/343*Dsp.Rate,90,Early-900);wantAt[1]=Dsp.Clamp(rightMetres*2/343*Dsp.Rate,90,Early-900);
        }
        public void Render(float[] send,float[] left,float[] right,int n){
            float loud=0;for(int i=0;i<n;i++)loud+=MathF.Abs(send[i]);
            quiet=loud>1e-6f?0:quiet+n;
            if(quiet>Dsp.Rate*6)return;
            float dt=(float)n/Dsp.Rate,k=Dsp.Ease(.35f,dt);
            seconds+=(wantSeconds-seconds)*k;dull+=(wantDull-dull)*k;tail+=(wantTail-tail)*k;pre+=(wantPre-pre)*k;
            // The delay lines change length only while they glide, slowly enough to pass as a shift of the room.
            size+=(wantSize-size)*Dsp.Ease(1.2f,dt);
            Span<float> fb=stackalloc float[Lines],lp=stackalloc float[Lines],d=stackalloc float[Lines];
            for(int j=0;j<Lines;j++){
                d[j]=MathF.Min(Long-8,length[j]*size);float t=d[j]/Dsp.Rate;
                float g=MathF.Pow(10,-3*t/seconds),h=MathF.Pow(10,-3*t/(seconds*dull));     // decay low and high
                fb[j]=g;lp[j]=Dsp.Clamp((g-h)/(g+h+1e-6f),0,.95f);
            }
            for(int j=0;j<MaxTaps;j++){tapL[j]+=(wantL[j]-tapL[j])*k;tapR[j]+=(wantR[j]-tapR[j])*k;if(wantL[j]+wantR[j]>0&&tapL[j]+tapR[j]<1e-3f)tapAt[j]=wantAt[j];}
            float kt=Dsp.Ease(.25f,1f/Dsp.Rate);
            float spread=.35f;
            for(int i=0;i<n;i++){
                float x=send[i],o=x-hpIn+(1-cut)*hp;hpIn=x;hp=o+1e-20f;x=hp;
                early[at&(Early-1)]=x;
                float l=0,r=0;
                for(int j=0;j<MaxTaps;j++){
                    if(tapL[j]+tapR[j]<1e-4f)continue;
                    tapAt[j]+=(wantAt[j]-tapAt[j])*kt;
                    float e=Read(early,0,Early-1,(at&(Early-1))+Early-tapAt[j]);l+=e*tapL[j];r+=e*tapR[j];
                }
                // two all-pass steps blur the way in
                float v=early[(at-(int)pre)&(Early-1)];
                for(int j=0;j<2;j++){int q=(j<<10)+((at-(j==0?347:773))&1023);float z=diffuse[q];int w=(j<<10)+(at&1023);float u=v-.62f*z;diffuse[w]=u;v=z+.62f*u;}
                float sum=0;
                for(int j=0;j<Lines;j++){
                    float z=Read(line,j*Long,Long-1,(at&(Long-1))+Long-d[j]);
                    damp[j]=z*(1-lp[j])+damp[j]*lp[j]+1e-20f;y[j]=damp[j]*fb[j];sum+=y[j];
                }
                sum*=2f/Lines;
                for(int j=0;j<Lines;j++)line[j*Long+(at&(Long-1))]=y[j]-sum+v*((j&1)==0?.35f:-.35f);
                float a=y[0]+y[2]-y[4]+y[6],b=y[1]-y[3]+y[5]+y[7];
                left[i]+=l+(a+spread*b)*tail;right[i]+=r+(b-spread*a)*tail;
                at++;
            }
            if(at>1<<28)at&=(1<<20)-1;
        }
        static float Read(float[] a,int from,int mask,float p){int i=(int)p;float f=p-i;return a[from+(i&mask)]*(1-f)+a[from+((i+1)&mask)]*f;}
    }
}
