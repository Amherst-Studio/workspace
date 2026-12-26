using System;

namespace Amherst.TownSound
{
    // Reads the bank's files: FLAC, one channel, 16 bit, 48 kHz. Lossless, so every sample is what src/build.py wrote. Checked against ffmpeg in src/check.py.
    public static class Flac
    {
        ref struct Bits{
            readonly ReadOnlySpan<byte> b;int at;ulong hold;int have;
            public Bits(ReadOnlySpan<byte> b,int at){this.b=b;this.at=at;hold=0;have=0;}
            public int Byte=>at-have/8;                                        // the next whole byte
            void Fill(int n){while(have<n){hold=hold<<8|(at<b.Length?b[at]:(byte)0);at++;have+=8;}}
            public uint Get(int n){if(n==0)return 0;Fill(n);have-=n;return (uint)(hold>>have&((1ul<<n)-1));}
            public int Signed(int n){uint v=Get(n);return (int)(v<<(32-n))>>(32-n);}
            public int Zeros(){int n=0;while(Get(1)==0)if(++n>1<<20)throw new Exception("damaged FLAC file");return n;}
            public void Align(){have-=have%8;}
        }
        public static short[] Read(byte[] file){
            if(file.Length<42||file[0]!='f'||file[1]!='L'||file[2]!='a'||file[3]!='C')throw new Exception("not a FLAC file");
            int at=4;long total=0;bool last=false;
            while(!last){
                last=(file[at]&128)!=0;int kind=file[at]&127,size=file[at+1]<<16|file[at+2]<<8|file[at+3];at+=4;
                if(kind==0){
                    int rate=file[at+10]<<12|file[at+11]<<4|file[at+12]>>4,channels=(file[at+12]>>1&7)+1,bits=((file[at+12]&1)<<4|file[at+13]>>4)+1;
                    total=(long)(file[at+13]&15)<<32|(uint)(file[at+14]<<24|file[at+15]<<16|file[at+16]<<8|file[at+17]);
                    if(rate!=Dsp.Rate||channels!=1||bits!=16||total==0)throw new Exception("not a 48 kHz 16 bit mono file");
                }
                at+=size;
            }
            var o=new short[total];var x=new int[65536];var fir=new int[32];int done=0;
            while(done<total){
                var b=new Bits(file,at);
                if(b.Get(14)!=0x3ffe)throw new Exception("damaged FLAC file");
                b.Get(2);uint block=b.Get(4),rate=b.Get(4);b.Get(8);
                uint first=b.Get(8);if(first>=0xc0)for(uint m=0x40;(first&m)!=0;m>>=1)b.Get(8);         // the number of the frame
                int n=block==1?192:block<6?576<<(int)(block-2):block==6?(int)b.Get(8)+1:block==7?(int)b.Get(16)+1:256<<(int)(block-8);
                if(rate==12)b.Get(8);else if(rate>12)b.Get(16);
                b.Get(8);
                b.Get(1);uint type=b.Get(6);int waste=b.Get(1)==1?b.Zeros()+1:0,wide=16-waste;
                if(type==0){int v=b.Signed(wide);for(int i=0;i<n;i++)x[i]=v;}
                else if(type==1)for(int i=0;i<n;i++)x[i]=b.Signed(wide);
                else{
                    int order=type>=32?(int)type-31:(int)type-8,shift=0;if(order<0||type<32&&order>4)throw new Exception("damaged FLAC file");
                    for(int i=0;i<order;i++)x[i]=b.Signed(wide);
                    if(type>=32){int p=(int)b.Get(4)+1;shift=b.Signed(5);for(int i=0;i<order;i++)fir[i]=b.Signed(p);}
                    else{int[] f=order==1?One:order==2?Two:order==3?Three:Four;for(int i=0;i<order;i++)fir[i]=f[i];}
                    int size=b.Get(2)==1?5:4,parts=1<<(int)b.Get(4),i0=order;
                    for(int p=0;p<parts;p++){
                        int end=n/parts*(p+1),k=(int)b.Get(size);
                        if(k==(1<<size)-1){int raw=(int)b.Get(5);for(;i0<end;i0++)x[i0]=raw==0?0:b.Signed(raw);}
                        else for(;i0<end;i0++){uint v=(uint)b.Zeros()<<k|b.Get(k);x[i0]=(int)(v>>1)^-(int)(v&1);}
                    }
                    for(int i=order;i<n;i++){long s=0;for(int j=0;j<order;j++)s+=(long)fir[j]*x[i-1-j];x[i]+=(int)(s>>shift);}
                }
                for(int i=0;i<n&&done<total;i++)o[done++]=(short)(x[i]<<waste);
                b.Align();b.Get(16);at=b.Byte;
            }
            return o;
        }
        static readonly int[] One={1},Two={2,-1},Three={3,-3,1},Four={4,-6,4,-1};
    }
}
