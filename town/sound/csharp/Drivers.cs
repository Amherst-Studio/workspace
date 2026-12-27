using System;

namespace Amherst.TownSound
{
    public enum Honk{Tap,Annoyed,Long}

    // Other people in their cars: what they do with the horn, the brake, the window and the door.
    public sealed partial class Director
    {
        readonly int[,] honks=new int[3,4];readonly int[] music=new int[3];int squeal,chirp,window,oh,sigh,openCar,shutCar;
        void ReadDrivers(){
            string[] kinds={"tap","annoyed","long"},cars={"small","car","big","bus"};
            for(int k=0;k<3;k++)for(int c=0;c<4;c++)honks[k,c]=bank.Id("driver/"+kinds[k]+"_"+cars[c]);
            music[0]=bank.Id("driver/music_a");music[1]=bank.Id("driver/music_b");music[2]=bank.Id("driver/music_c");
            squeal=bank.Id("driver/squeal");chirp=bank.Id("driver/chirp");window=bank.Id("driver/window");oh=bank.Id("driver/oh");sigh=bank.Id("driver/sigh");openCar=bank.Id("car/open_car");shutCar=bank.Id("car/shut_car");
        }
        // Single sounds of a mover go along with it. i: its index in World.Movers.
        void At(int i,int sound,float h,float gain,float wait=0,float rate=1){
            if(waiting==MaxPending){Refused++;return;}ref var m=ref world.Movers[i];
            pending[waiting++]=new Pending{sound=sound,x=m.X,y=m.Y,h=h,gain=gain,wait=wait,rate=rate,car=i+1};
        }
        int Size(int i){var k=world.Movers[i].Kind;return k==EngineKind.Diesel?3:k==EngineKind.Six||k==EngineKind.Eight?2:(i&1)==0?1:0;}
        public void Honk(int i,Honk kind)=>At(i,honks[(int)kind,Size(i)],.8f,0,0,1+.012f*((i*7%5)-2));     // every car keeps its own pitch
        // strength 0..1: a chirp, or the long complaint of locked tyres
        public void Brake(int i,float strength)=>At(i,strength<.45f?chirp:squeal,.2f,-6+8*Dsp.Sat(strength),0,r.Range(.94f,1.06f));
        public void Winder(int i)=>At(i,window,1.1f,0);
        // Two cars have touched. The knock, a startled voice, a long breath, then a door. Nobody is hurt and nobody shouts.
        public void Bumped(int i,float strength){
            At(i,bumps[strength<.35f?0:strength<.75f?1:2],.5f,-4+6*strength);At(i,oh,1.2f,world.Movers[i].Window>.5f?2:-2,.32f,r.Range(.96f,1.04f));
            At(i,sigh,1.2f,0,1.3f);At(i,openCar,1,2,2.2f);At(i,shutCar,1,0,4.1f);
        }
        void CollectMusic(int i,float shift){
            ref var m=ref world.Movers[i];if(m.Music<1||m.Music>3)return;
            Add(MoverKeys+4*i+3,music[m.Music-1],m.X,m.Y,1.1f,-24*(1-Dsp.Sat(m.Window)),shift);       // behind closed glass only the bass is left, 24 dB down
        }
    }

    // What Drivers13 (town/people/csharp) knows about one car this frame. Same names as there, first letter large.
    public struct DriverNow
    {
        public byte Why;                                            // why[i]: 0 nothing, 1 car ahead, 2 light, 3 sign, 4 no room behind, 5 somebody first, 6 people, 7 zone, 8 end, 9 crossing kept free, 10 junction ahead
        public float Still,V,Acc,Dec;                               // seconds stood; m/s; m/s2; car.dec, the braking it is used to
        public int Blame;public byte BlameWhy;public float BlameV;  // blame[i], -1 nobody; why and v of that car
        public bool BlamePlayer;                                    // the one ahead is the player's car (foreign)
        public byte Manner,Man;                                     // manner[i]: 0 usual, 1 hurried, 2 careful, 3 new licence, 4 lost, 5 at work; man[i]: 3 parked with somebody at the door, 4 about to leave
        public bool Waved,GotOut,Siren;
    }

    // From the state of a driver to a sound. One for the whole town. This is a small friendly place: a horn is rare, short, and after ten at night there is none.
    public sealed class Tempers
    {
        struct Mind{public float rest,brake,open;public bool tapped,annoyed,longed,waved,out_;public byte man;}
        readonly Mind[] mind;readonly Director d;float quiet;Rng r=new Rng(77);
        public int Taps,Annoyeds,Longs,Squeals;
        public Tempers(Director director){d=director;mind=new Mind[director.world.Movers.Length];}
        // Once a frame before the cars.
        public void Step(float dt)=>quiet-=dt;
        // Seconds a driver waits behind a car that could go: the usual one taps after 3 and is annoyed after 14.
        static float Patience(byte manner)=>manner==1?.55f:manner==2?2.2f:manner==3?1.8f:manner==4?1.5f:1;
        // i: index in World.Movers; n: its driver.
        public void Drive(int i,in DriverNow n,float dt){
            ref var m=ref d.world.Movers[i];ref var q=ref mind[i];if(!m.Live){q=default;return;}
            q.rest-=dt;q.brake-=dt;
            float p=Patience(n.Manner);bool night=d.world.Hour>=22||d.world.Hour<6.5f;
            // the one ahead stands although nothing holds it: the light is green, the crossing free
            bool sleepy=n.Why==1&&(n.BlamePlayer||n.Blame>=0&&n.BlameWhy==0)&&n.BlameV<.3f&&n.V<.3f;
            if(!sleepy){q.open=0;if(n.V>2)q.tapped=q.annoyed=q.longed=false;}
            else{
                q.open+=dt;
                if(!q.tapped&&q.open>3*p&&Free(ref q,night,4)){q.tapped=true;d.Honk(i,Honk.Tap);Taps++;}
                else if(q.tapped&&!q.annoyed&&q.open>14*p&&n.Manner!=2&&Free(ref q,night,5)){q.annoyed=true;d.Honk(i,Honk.Annoyed);Annoyeds++;}
                else if(q.annoyed&&!q.longed&&q.open>32*p&&Free(ref q,night,9)){q.longed=true;d.Honk(i,Honk.Long);Longs++;}
            }
            // stood on the brake: tyres, and if somebody pulled out in front (5) or stopped dead (1), a firm horn
            float hard=n.Acc<0&&n.Dec>0?-n.Acc/n.Dec:0;
            if(n.V>3&&n.Acc<-4.5f&&hard>1.2f&&q.brake<=0){
                q.brake=2.5f;d.Brake(i,Dsp.Sat((-n.Acc-4)/4)*(1-.5f*d.world.Wet));Squeals++;
                if(n.Acc<-6&&(n.Why==1||n.Why==5)&&n.Manner!=2){q.rest=20;quiet=4;d.Honk(i,n.Acc<-7.5f?Honk.Long:Honk.Annoyed);}
            }
            // thanks for being let through: one in four taps instead of only raising a hand
            if(n.Waved&&!q.waved&&r.Unit()<.25f&&Free(ref q,night,6))d.Honk(i,Honk.Tap);
            q.waved=n.Waved;
            // stood for long on a mild day: the engine goes off, the window down, and whoever has music on is heard. Closed again on the road.
            bool likes=i%3==1&&!n.Siren&&m.Kind!=EngineKind.Diesel;if(likes&&m.Music==0)m.Music=(byte)(1+i/3%3);
            float to=m.Window>.5f?(n.V>9||d.world.Rain>.1f?0:1):n.Still>12&&d.world.Rain<.05f&&d.world.Hour>8&&d.world.Hour<21&&likes?1:0;
            if(to!=m.Window){if(m.Window==0||m.Window==1)d.Winder(i);m.Window=Dsp.Clamp(m.Window+(to>m.Window?dt:-dt)/1.1f,0,1);}
            // parking: man 3 with somebody at the door; the door opens, and shuts behind them
            if(n.Man==3&&q.man!=3)d.Once("car/open_car",m.X,m.Y,1);
            if(n.GotOut&&!q.out_)d.Once("car/shut_car",m.X,m.Y,1,0,.6f);
            if(n.Man==4&&q.man!=4)d.Once("car/shut_car",m.X,m.Y,1);
            q.man=n.Man;q.out_=n.GotOut;
        }
        // Not two horns at once in the street, and nobody who has just pressed theirs.
        bool Free(ref Mind q,bool night,float gap){if(night||quiet>0||q.rest>0)return false;quiet=gap;q.rest=6;return true;}
    }
}
