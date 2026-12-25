// Bicycle, scooter, motorcycle: twin of ../bike.py, on the tyres, ground and gearbox of Vehicle.cs. Floats, no memory per step.
//
// In the game: one Bike per vehicle, Step(...) in FixedUpdate, then place the model at Place, turned by Heading, tipped by Pitch and Lean (radians;
// lean positive to the right, pitch with the nose up), bars by Steer. The core moves the bike itself: let the Rigidbody follow (kinematic), and on a hit
// with a wall or a car change U, V or call Drop. IGround is asked twice a step: one ray per wheel. After a fall: Reset() stands it up again.
using System;
namespace Amherst {
    /// <summary>All numbers of one two-wheeler. Arrays are front, rear.</summary>
    public sealed class BikeTable:VehicleTable {
        public bool Engine;
        public float Wheelbase,Front,FrontFree,Height,Hard,Lock,LeanKey,LeanPush,LeanRate,LeanSpeed,Scrape,FallLean,ScrapeGrip,Walk,Wheelie,WheelieSpeed,Pull,BrakeFront,BrakeRate,Camber,Calm,Settle,Ahead,Help,HelpPush,Hands,EdgeRate,
            PitchDamp,Stand,Rolling,CoastShare,Legs,Sprint,Stamp,Critical,Reserve,Recover,SpinOut,Development;
        public float[] WheelInertia,Sag,Aid,Feet;
    }
    public enum Fall{None,Lean,Slide,Kerb,OverBackwards,OverTheBars}
    public sealed class Bike {
        public const float Dt=.01f;const int Sub=8;const float G=9.81f;
        struct Spot{public float X,Z,Height;public Vec Normal;public Ground Surface;}
        public readonly BikeTable T;public readonly Gearbox Box;public readonly Wheel[] Wheels={new Wheel(),new Wheel()};public IGround Ground;public float Wet;
        public float X,Y,Z,Heading,Lean,Pitch,Steer,U,V,TurnRate,LeanRate,PitchRate,Rise;      // U ahead, V to the right
        public float Stamina=1,Crank,Power,Throttle,Braking,Lateral,Slope;public bool Foot,Scraping;public Fall Down;
        readonly float a,b;readonly Spot[] spot=new Spot[2];float want,still,help,under;bool back,hit;
        public Bike(BikeTable t,IGround ground,float x=0,float z=0,float heading=0){
            T=t;Ground=ground;X=x;Z=z;Heading=heading;if(t.Gears!=null&&t.Gears.Length>0)Box=new Gearbox(t);a=t.Wheelbase*(1-t.Front);b=t.Wheelbase*t.Front;Reset();
        }
        public float Speed=>MathF.Sqrt(U*U+V*V);
        /// <summary>The model's origin: on the ground midway between the axles.</summary>
        public Vec Place{get{float k=(a-b)/2;return new Vec(X+MathF.Sin(Heading)*k,(spot[0].Height+spot[1].Height)/2,Z+MathF.Cos(Heading)*k);}}
        /// <summary>Upright again where it is.</summary>
        public void Reset(float speed=0){
            U=speed;V=TurnRate=LeanRate=PitchRate=Rise=Lean=want=Steer=Throttle=Braking=Power=help=0;Down=Fall.None;hit=back=Scraping=false;Foot=speed==0;still=1;Look();Pitch=Slope;Y=under+T.Height;
            for(int i=0;i<2;i++){var w=Wheels[i];w.Rest();w.Omega=speed/T.Radius[i];w.Force=0;w.Grounded=true;w.Touched=false;}
        }
        public void Drop(Fall why){Down=why;Throttle=Braking=0;}
        void Look(){
            for(int i=0;i<2;i++){float d=i==0?a:-b;ref var s=ref spot[i];s.X=X+MathF.Sin(Heading)*d;s.Z=Z+MathF.Cos(Heading)*d;Ground.At(s.X,s.Z,out s.Height,out s.Normal,out s.Surface);}
            Slope=Num.Clamp((spot[0].Height-spot[1].Height)/T.Wheelbase,-1,1);under=(spot[0].Height*b+spot[1].Height*a)/T.Wheelbase;
        }
        /// <summary>gas and way -1..1 (S and A negative). rear: rear brake alone (Space). push (Shift): lean to the edge, lift the front wheel; on a bicycle stand up and sprint.</summary>
        public void Step(float gas,float way,bool rear,bool push,float dt=Dt){
            if(Down!=Fall.None){Slide(dt);return;}
            Look();float u=U,v=MathF.Abs(u),sn=MathF.Sin(Lean),cs=MathF.Cos(Lean),L=T.Wheelbase,cn=MathF.Max(cs,.3f);Throttle=Num.Toward(Throttle,MathF.Max(0,gas),dt*T.ThrottleRate);
            still=v<.5f?still+dt:0;back=gas<0&&(back||(u<.4f&&still>.405f));Braking=Num.Toward(Braking,gas<0&&!back?-gas:0,dt*T.BrakeRate);var wf=Wheels[0];var wr=Wheels[1];
            Tyre.On(wf.Surface,Wet,T.Shape,out float gripF,out float peakF,out float shapeF,out _);Tyre.On(wr.Surface,Wet,T.Shape,out float gripR,out float peakR,out _,out _);float grip=MathF.Min(gripF,gripR),side=T.GripY[0];
            // how far the key may lean: what this ground holds, less a margin; with push the rider trusts the player
            float most=push&&T.Engine?T.LeanPush*Num.Rad:MathF.Min(T.LeanKey*Num.Rad,MathF.Atan(.66f*grip*side)),bars=T.Lock*Num.Rad,rate=T.LeanRate*Num.Rad;
            float bend=way*MathF.Min(MathF.Tan(bars)/L,G*MathF.Tan(most)/MathF.Max(v*v,.01f)),rush=Num.Clamp((MathF.Atan(v*v*bend/G)-want)*T.LeanSpeed,-rate,rate);
            if(push&&MathF.Abs(want)>T.LeanKey*Num.Rad&&rush*want>0)rush=Num.Clamp(rush,-T.EdgeRate*Num.Rad,T.EdgeRate*Num.Rad);     // over the edge slowly enough to let go
            want=Num.Clamp(want+rush*dt,Lean-T.Ahead*Num.Rad,Lean+T.Ahead*Num.Rad);help=(push&&T.Engine?T.HelpPush:T.Help)*G/T.Height;
            float slow=1-Num.Sat((v-T.Walk)/T.Walk);Foot=v<.5f&&gas<=0;float rest=Foot?-T.Stand*Num.Rad:want;
            // the rider's hands: steer so that the tyres push the wheels under the falling body
            float h=MathF.Max(.2f,(Y-under)/cn),ask=T.Catch*(want-Lean)-T.Calm*(LeanRate-.6f*rush),curve=(G*sn-ask*(h*h+T.Inertia.Z/T.Mass)/h)/cn,W=T.Mass*G;
            float mf=MathF.Max(wf.Load,W*T.Front*.2f)*gripF,mr=MathF.Max(wr.Load,W*T.FrontFree*.2f)*gripR,force=T.Mass*(curve+h*ask)*b/L+T.Inertia.Y*T.Settle*(curve/MathF.Max(v,2)-TurnRate)/a;
            float share=Num.Clamp(force/(mf*side),-.92f,.92f),path=MathF.Atan2(V-h*cs*LeanRate+a*TurnRate,MathF.Max(u,1)),slip=MathF.Tan(MathF.Asin(share)/shapeF)/MathF.Tan(MathF.PI/(2*shapeF))-T.Camber*sn/(gripF*side*2.84f);
            float near=MathF.Max(v,.8f),track=Num.Lerp(G*MathF.Tan(want)/(near*near),bend,Num.Sat((1.6f-v)/.8f));                      // near walking pace the bars follow the lean, not the key
            Steer=Num.Toward(Steer,Num.Clamp(Num.Lerp(path+slip*T.PeakY*peakF,MathF.Atan(L*track),slow),-bars,bars),dt*T.Hands*Num.Rad);
            // engine or legs, wheel torque
            float torque,heave=0,hold=0,RF=T.Radius[0],RR=T.Radius[1];
            if(T.Engine){
                torque=MathF.Min(T.Torque,T.Power*RR/MathF.Max(v,1))*Throttle*Box.Pull(v);if(T.Governor>0)torque*=Num.Sat((T.Governor-v)/.6f);
                if(push&&MathF.Abs(way)<.2f&&v<T.WheelieSpeed&&Throttle>.52f){                                       // weight back, bars up; the throttle hand holds the angle
                    float lift=T.Wheelie*Num.Rad-Pitch;heave=Num.Clamp(lift*5-PitchRate*1.2f,-.6f,1)*W*T.Pull;torque*=Num.Clamp(.75f+lift*4-PitchRate*.8f,0,1);
                }else if(!push)torque=MathF.Min(torque,.8f*W*MathF.Max(.1f,T.Front*L/T.Height-Slope)*RR)*(v>1?Num.Sat((wf.Load/(W*T.Front)-.01f)/.09f):1);    // keeps the front wheel down: no more than leaves a fifth of its weight
            }else torque=Pedal(Throttle,push,v,dt);
            if(back)torque=-T.Mass*RR*.8f*Num.Sat((u+1.2f)/.4f);                                                   // paddling back with the feet
            else if(gas<=0&&v<.5f)hold=W*.35f*RR;
            // the rider brakes and opens the throttle only as far as the bend leaves grip; with push they do as told
            float q=wr.Fy/(mr*side),left=push?1:MathF.Sqrt(1-share*share),leftR=push?1:MathF.Sqrt(MathF.Max(0,1-q*q))*Num.Sat(2-MathF.Abs(wr.SlipY)/(T.PeakY*peakR));
            float stop=Braking*T.Brake*W*RR,front=stop*T.BrakeFront*(push?1:Num.Sat((wr.Load/(W*T.FrontFree)-.05f)/.15f)),rearb=stop*(1-T.BrakeFront);    // eases the front brake before the rear wheel lifts
            if(!push){front=MathF.Min(front,.92f*mf*T.GripX*left*RF);rearb=MathF.Min(rearb,.9f*mr*T.GripX*leftR*RR);torque=MathF.Min(torque,.95f*mr*T.GripX*leftR*RR);}
            if(rear){rearb=MathF.Max(rearb,W*RR*.8f);torque=0;}
            if(hold>0){front=MathF.Max(front,hold);rearb=MathF.Max(rearb,hold);}
            if(Box!=null&&gas<=0&&v>=.5f&&!rear)rearb+=Box.Coast()*T.CoastShare*leftR;
            Lateral=0;for(int j=0;j<Sub;j++)Move(dt/Sub,torque,front,rearb,heave,slow,rest,rear);
            if(Box!=null)Box.Step(dt,U,Throttle,Braking>0);else if(Throttle>0)Crank+=dt*U/T.Development*2*MathF.PI;
            Scraping=MathF.Abs(Lean)*Num.Deg>T.Scrape;float tilt=(Pitch-MathF.Atan(Slope))*Num.Deg;
            if(MathF.Abs(Lean)*Num.Deg>T.FallLean)Drop(Fall.Lean);else if(hit)Drop(Fall.Kerb);else if(tilt>62)Drop(Fall.OverBackwards);else if(tilt<-42)Drop(Fall.OverTheBars);
            else if(U>4&&MathF.Abs(V)>U)Drop(Fall.Slide);
        }
        /// <summary>Legs: a steady power for ever, more of it for a while. Stamina is the work above the steady power that is left.</summary>
        float Pedal(float effort,bool sprint,float v,float dt){
            float easy=T.Legs*(1+.7f*Num.Sat(Slope/.05f)+1.3f*Num.Sat(1-v/5)),P=effort*(sprint?Num.Lerp(easy,T.Sprint,Num.Sat(Stamina/.15f)):easy),slow=MathF.Max(v,.6f);
            float F=MathF.Min(P/slow,(sprint?T.Stamp:T.Stamp*.62f)*effort)*Num.Sat((T.SpinOut-v)/1.5f);Power=F*slow;
            Stamina=Num.Clamp(Stamina-(Power-T.Critical)*dt/T.Reserve*(Power>T.Critical?1:T.Recover),0,1);return F*T.Radius[1];
        }
        void Move(float h,float torque,float front,float rearb,float heave,float slow,float rest,bool rear){
            float m=T.Mass,W=m*G,sn=MathF.Sin(Lean),cs=MathF.Max(.25f,MathF.Cos(Lean)),fx=MathF.Sin(Heading),fz=MathF.Cos(Heading),FX=0,FY=0,NZ=0,MY=0,MP=0,ML=0,g0=Land(0,fx*a,fz*a),g1=Land(1,-fx*b,-fz*b),up=MathF.Max(.2f,Y-(g0*b+g1*a)/T.Wheelbase);
            for(int i=0;i<2;i++){
                var w=Wheels[i];float d=i==0?a:-b,R=T.Radius[i],k=T.Spring[i],far=T.Travel[i],J=T.WheelInertia[i],drive=i==1?torque:0,demand=i==0?front:rearb;w.Surface=spot[i].Surface;Vec n=spot[i].Normal;
                float ext=(Y+d*Pitch-(i==0?g0:g1))/cs,c=T.Height-ext,rate=w.Touched?(w.Ext-ext)/h:0,f=k*(c+T.Sag[i])+T.Damper[i]*Num.Clamp(rate,-3,3);w.Ext=ext;w.Touched=true;
                if(c>far)f+=k*8*(c-far);if(c-far>T.Hard)hit=true;if(c<-T.Sag[i]*1.6f)f=0;f=MathF.Max(0,f);w.Force=f;w.Grounded=f>0;
                float N=MathF.Min(MathF.Max(0,(f-w.Fy*sn)/cs),W*6),e;w.Load=N;
                if(N<=0){w.Omega+=h*drive/J;e=h*demand/J;w.Omega=MathF.Abs(w.Omega)<=e?0:w.Omega-Num.Sign(w.Omega)*e;w.SlipX=w.SlipY=w.Fx=w.Fy=w.Slide=0;continue;}
                float ang=i==0?Steer:0,ca=MathF.Cos(ang),sa=MathF.Sin(ang),side=V-up*LeanRate+d*TurnRate,vx=U*ca+side*sa,vy=side*ca-U*sa;
                Tyre.On(w.Surface,Wet,T.Shape,out float grip,out float peak,out float shape,out float rolling);float loaded=grip*Num.Clamp(1-T.LoadFall*(N/(W*.5f)-1),.8f,1.1f),mux=loaded*T.GripX,muy=loaded*T.GripY[0];
                float camber=T.Camber*MathF.Sin(Lean)/(muy*2.84f)*Num.Sat(MathF.Abs(vx)/2);Tyre.Force(T,vx,vy,w.Omega,R,N,mux,muy,T.PeakX*peak,T.PeakY*peak,shape,ref w.SlipX,ref w.SlipY,h,out float tx,out float ty,camber);
                if(drive>0&&T.TractionControl)drive*=Num.Sat(1-(w.SlipX-T.Traction[0]*peak)/.12f);w.Omega+=h*(drive-R*tx)/J;
                if(T.Abs>0&&!(rear&&i==1)&&MathF.Abs(vx)>2&&w.SlipX*Num.Sign(vx)<-T.Abs*peak)demand=0;e=h*demand/J;w.Omega=MathF.Abs(w.Omega)<=e?0:w.Omega-Num.Sign(w.Omega)*e;
                w.Fx=tx;w.Fy=ty;float over=w.Omega*R-vx;w.Slide=MathF.Sqrt(over*over+vy*vy);w.Power=MathF.Sqrt(tx*tx+ty*ty)*w.Slide;tx-=(rolling-.013f+T.Rolling)*N*Num.Clamp(vx,-1,1);
                float ax=tx*ca-ty*sa,ay=tx*sa+ty*ca,by=ay+N*(n.X*fz-n.Z*fx)/n.Y;FX+=ax+N*(n.X*fx+n.Z*fz)/n.Y;FY+=by;NZ+=N;MY+=d*by;MP+=d*N+ax*up;ML+=N*up*sn/cs-by*up;       // the ground pushes along its normal
            }
            float air=T.Drag*U*MathF.Abs(U),IL=T.Inertia.Z,IY=T.Inertia.Y;MP+=heave*b*2;MY+=FX*up*sn/cs;U+=h*((FX-air)/m+V*TurnRate);V+=h*(FY/m-U*TurnRate);TurnRate+=h*MY/IY;PitchRate+=h*MP/T.Inertia.X;Rise+=h*(NZ/m-G);
            float aid=Num.Clamp(T.Aid[0]*(want-Lean)-T.Aid[1]*LeanRate,-help,help)*(1-slow)*(1+m*up*up/IL)*Num.Sat(NZ/(W*.5f));                 // the rider's body, limited
            LeanRate+=h*(ML/IL*(1-slow)+aid+slow*(T.Feet[0]*(rest-Lean)-T.Feet[1]*LeanRate));TurnRate+=slow*(U*MathF.Tan(Num.Clamp(Steer,-1.2f,1.2f))/T.Wheelbase-TurnRate)*MathF.Min(1,20*h);
            TurnRate*=1-.4f*h;PitchRate*=1-T.PitchDamp*h;Heading+=h*TurnRate;Lean+=h*LeanRate;Pitch+=h*PitchRate;Y+=h*Rise;float low=V-up*LeanRate;X+=h*(U*fx+low*fz);Z+=h*(U*fz-low*fx);Lateral+=FY/m/Sub;
        }
        float Land(int i,float dx,float dz){ref var s=ref spot[i];return s.Height-(s.Normal.X*(X+dx-s.X)+s.Normal.Z*(Z+dz-s.Z))/s.Normal.Y;}
        /// <summary>Lying on its side: scrapes to a halt.</summary>
        void Slide(float dt){
            float k=MathF.Max(0,1-dt*G*T.ScrapeGrip/MathF.Max(Speed,1e-6f));U*=k;V*=k;TurnRate*=MathF.Max(0,1-3*dt);Heading+=dt*TurnRate;float s=MathF.Sin(Heading),c=MathF.Cos(Heading);X+=dt*(U*s+V*c);Z+=dt*(U*c-V*s);
            Lean=Num.Toward(Lean,Num.Sign(Lean)*84*Num.Rad,dt*4);Pitch=Num.Toward(Pitch,0,dt*3);Ground.At(X,Z,out float g,out _,out _);g+=.3f;Y=Y>g?Num.Toward(Y,g,dt*3):g;LeanRate=PitchRate=Rise=0;
        }
    }
}
