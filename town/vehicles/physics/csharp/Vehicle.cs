// The driving core without Unity types: twin of ../core.py, floats, no memory per step. C# 9, .NET Standard 2.1.
// Numbers per vehicle come from VehicleTables.cs, which ../to_csharp.py writes out of ../../specs.json.
//
// In the game: fill Body from the Rigidbody and each Wheel (Grounded, Point, Normal, Force, GroundSpeed, Surface) from its
// WheelCollider, call Drive.Step, give Body.Force, Body.Torque and Body.Spin (an angular acceleration) to the Rigidbody, simulate, call Drive.After.
// VehicleSim does the same with its own springs and body: for tests, and for traffic that needs no engine physics.
using System;
namespace Amherst {
    public struct Vec {
        public float X,Y,Z;public Vec(float x,float y,float z){X=x;Y=y;Z=z;}
        public static Vec operator+(Vec a,Vec b)=>new Vec(a.X+b.X,a.Y+b.Y,a.Z+b.Z);
        public static Vec operator-(Vec a,Vec b)=>new Vec(a.X-b.X,a.Y-b.Y,a.Z-b.Z);
        public static Vec operator*(Vec a,float k)=>new Vec(a.X*k,a.Y*k,a.Z*k);
        public static float Dot(Vec a,Vec b)=>a.X*b.X+a.Y*b.Y+a.Z*b.Z;
        public static Vec Cross(Vec a,Vec b)=>new Vec(a.Y*b.Z-a.Z*b.Y,a.Z*b.X-a.X*b.Z,a.X*b.Y-a.Y*b.X);
        public float Length=>MathF.Sqrt(Dot(this,this));
        public Vec Unit{get{float m=Length;return m>1e-5f?new Vec(X/m,Y/m,Z/m):default;}}
    }
    public struct Rot {
        public float X,Y,Z,W;public Rot(float x,float y,float z,float w){X=x;Y=y;Z=z;W=w;}
        public static Rot Yaw(float a)=>new Rot(0,MathF.Sin(a/2),0,MathF.Cos(a/2));
        public Rot Back=>new Rot(-X,-Y,-Z,W);
        public static Rot operator*(Rot a,Rot b)=>new Rot(a.W*b.X+a.X*b.W+a.Y*b.Z-a.Z*b.Y,a.W*b.Y+a.Y*b.W+a.Z*b.X-a.X*b.Z,a.W*b.Z+a.Z*b.W+a.X*b.Y-a.Y*b.X,a.W*b.W-a.X*b.X-a.Y*b.Y-a.Z*b.Z);
        public static Vec operator*(Rot q,Vec v){
            float x=q.X*2,y=q.Y*2,z=q.Z*2,xx=q.X*x,yy=q.Y*y,zz=q.Z*z,xy=q.X*y,xz=q.X*z,yz=q.Y*z,wx=q.W*x,wy=q.W*y,wz=q.W*z;
            return new Vec((1-(yy+zz))*v.X+(xy-wz)*v.Y+(xz+wy)*v.Z,(xy+wz)*v.X+(1-(xx+zz))*v.Y+(yz-wx)*v.Z,(xz-wy)*v.X+(yz+wx)*v.Y+(1-(xx+yy))*v.Z);
        }
    }
    public enum Ground{Asphalt,Gravel,Grass,Sand}
    public interface IGround{void At(float x,float z,out float height,out Vec normal,out Ground surface);}
    static class Num {
        public const float Deg=180f/MathF.PI,Rad=MathF.PI/180f;
        public static float Clamp(float v,float a,float b)=>v<a?a:v>b?b:v;
        public static float Sat(float v)=>v<0?0:v>1?1:v;
        public static float Lerp(float a,float b,float t)=>a+(b-a)*Sat(t);
        public static float Unlerp(float a,float b,float v)=>a!=b?Sat((v-a)/(b-a)):0;
        public static float Sign(float v)=>v>=0?1:-1;
        public static float Toward(float a,float b,float d)=>MathF.Abs(b-a)<=d?b:a+Sign(b-a)*d;
    }
    /// <summary>All numbers of one vehicle. Arrays are per axle, front first; the fields are explained in ../README.md.</summary>
    public class VehicleTable {
        public string Name;public float Mass;public Vec Com,Inertia;public float Damping,SpinDamping,Drag;
        public float[] Spring,Damper,Rest,Travel,Bar,WheelMass,AxleInertia,Drive,BrakeShare,Hand,SteerAxles,GripY,LoadRef,Traction,Coast,Gears,Radius,Rack;
        public float StrutHeight,Torque,ReverseTorque,Fade,ReverseFade,ThrottleRate,Brake,HandAll,Hold,SteerGain,SteerSoft,SteerExtra,SteerMin,SteerMax,Counter,Catch,Spin,GripX,LoadFall,LoadMax,PeakX,PeakY,Shape,RelaxX,RelaxY,
            RestDamping,RestLoad,LatHeight,Abs,ShiftGap,Governor,Power,Stability,Idle,Redline,CruiseUp,ShiftCut,Peak,PeakAt,Fall,Launch,ReverseTop;
        public bool AnalogBrake,TractionControl;public Vec[] Sockets;
    }
    public static class Tyre {
        /// <summary>Grip, width of the slip peak, shape and rolling resistance of a surface.</summary>
        public static void On(Ground surface,float wet,float shape,out float grip,out float peak,out float curve,out float rolling){
            switch(surface){
                case Ground.Gravel:grip=Num.Lerp(.66f,.6f,wet);peak=2.2f;curve=1.22f;rolling=.035f;break;
                case Ground.Grass:grip=Num.Lerp(.56f,.42f,wet);peak=1.9f;curve=1.26f;rolling=.06f;break;
                case Ground.Sand:grip=.55f;peak=2.4f;curve=1.15f;rolling=.11f;break;
                default:grip=Num.Lerp(1,.66f,wet);peak=1;curve=shape;rolling=.013f;break;
            }
        }
        /// <summary>Combined slip on a friction ellipse with relaxation length; sx, sy are carried between steps. camber: pull of a leaning tyre as a share of the slip peak (two wheels only).</summary>
        public static void Force(VehicleTable T,float vx,float vy,float omega,float radius,float load,float mux,float muy,float px,float py,float shape,ref float sx,ref float sy,float h,out float fx,out float fy,float camber=0){
            float slide=omega*radius-vx,transport=MathF.Max(MathF.Abs(vx),MathF.Abs(omega*radius)),carried=MathF.Max(0,transport-.03f);
            sx=(sx+h*slide/T.RelaxX)/(1+h*carried/T.RelaxX);sy=(sy+h*vy/T.RelaxY)/(1+h*carried/T.RelaxY);
            float wide=Num.Sat(transport/6),lx=Num.Lerp(px*1.6f,2.5f,wide),ly=Num.Lerp(py*1.6f,2.5f,wide);sx=Num.Clamp(sx,-lx,lx);sy=Num.Clamp(sy,-ly,ly);
            float nx=sx/px,ny=sy/py-camber,n=MathF.Sqrt(nx*nx+ny*ny);fx=fy=0;
            if(n>1e-6f){float g=MathF.Sin(shape*MathF.Atan(MathF.Tan(MathF.PI/(2*shape))*n))/n;fx=mux*load*g*nx;fy=-muy*load*g*ny;}
            float rest=1-Num.Sat(transport/3);
            if(rest>0){
                float c=T.RestDamping*rest*Num.Sat(load/T.RestLoad);fx+=c*slide;fy-=c*vy;
                float ex=fx/(mux*load+1),ey=fy/(muy*load+1),e=ex*ex+ey*ey;if(e>1){float k=1/MathF.Sqrt(e);fx*=k;fy*=k;}
            }
        }
    }
    public sealed class Gearbox {
        readonly VehicleTable T;public int Gear=1;public float Rpm,Age=9,Cut,Demand;
        public Gearbox(VehicleTable t){T=t;Rpm=t.Idle;}
        public float Pull(float v){
            float x=Rpm/T.Redline-T.PeakAt,p=MathF.Max(.8f,T.Peak-T.Fall*x*x);p*=Num.Lerp(T.Launch,1,v/7);return Cut>0?p*.3f:p;
        }
        public float Coast()=>Num.Lerp(T.Coast[0],T.Coast[1],Num.Unlerp(T.Idle,T.Redline*.85f,Rpm));
        public void Step(float dt,float u,float pedal,bool brakes){
            var top=T.Gears;float red=T.Redline,v=MathF.Abs(u),press=MathF.Abs(pedal);Age+=dt;Cut=MathF.Max(0,Cut-dt);
            Demand=Num.Toward(Demand,brakes?0:Num.Sat(pedal),dt*(pedal>Demand?1.7f:.9f));
            if(u<-.3f||(v<1&&pedal<-.05f))Gear=-1;
            else if(v<1||Gear<1)Gear=1;
            else if(Age>=T.ShiftGap){
                float up=Num.Lerp(T.CruiseUp,red*.91f,Demand),now=red*v/top[Gear-1];
                if(!brakes&&pedal>.1f&&Gear<top.Length&&now>up){Gear++;Age=0;Cut=T.ShiftCut;}
                else if(Gear>1&&now<(brakes?red*.43f:Num.Lerp(T.Idle*2.3f,red*.47f,Demand))){
                    int want=Gear;float ceiling=Num.Lerp(red*.6f,red*.86f,Demand);
                    while(want>1&&red*v/top[want-2]<ceiling){want--;if(red*v/top[want-1]>T.Idle*2.6f)break;}
                    if(want!=Gear){Gear=want;Age=0;Cut=T.ShiftCut*.7f;}
                }
            }
            float target=MathF.Max(T.Idle,red*v/(Gear<0?T.ReverseTop:top[Math.Max(1,Gear)-1]));
            if((Gear==1||Gear<0)&&!brakes)target=MathF.Max(target,T.Idle+press*(red*.36f-T.Idle));
            target=MathF.Min(target,red);Rpm=Num.Clamp(Rpm+(target-Rpm)*Num.Sat(1-MathF.Exp(-dt*14)),T.Idle,red);
        }
    }
    public sealed class Wheel {
        // from the last step of the body
        public bool Grounded;public Vec Point,Normal=new Vec(0,1,0),GroundSpeed;public float Force;public Ground Surface;
        // state and results
        public float Travel,Steer,Omega,Load,SlipX,SlipY,Fx,Fy,Slide,Power;internal float Ext;internal bool Touched;
        public void Rest(){Omega=Load=SlipX=SlipY=Fx=Fy=Slide=Power=0;}
    }
    public sealed class Body {
        public Vec Position,Velocity,Turning,Force,Torque,Spin;public Rot Rotation=new Rot(0,0,0,1);
        public void Clear(){Force=Torque=Spin=default;}
        public void Push(Vec f,Vec point,Vec com){Force+=f;Torque+=Vec.Cross(point-com,f);}
    }
    /// <summary>Keys and wheel contacts in, forces out. gas and way are -1..1 (S and A negative); hand is the handbrake.</summary>
    public sealed class Drive {
        const int Sub=8;public readonly VehicleTable T;public readonly Wheel[] Wheels;public readonly Gearbox Box;
        public float Steering,Throttle,SteerAngle;public bool Braking;readonly float wheelbase,half;float delay,rackWay,rackAge;bool fresh;
        public Drive(VehicleTable t){
            T=t;Wheels=new Wheel[t.Radius.Length*2];for(int i=0;i<Wheels.Length;i++)Wheels[i]=new Wheel();Box=new Gearbox(t);
            var S=t.Sockets;int n=S.Length;wheelbase=.5f*(S[0].Z+S[1].Z-S[n-2].Z-S[n-1].Z);half=.5f*(S[0].X-S[1].X)/wheelbase;Reset();
        }
        public void Reset(){Steering=Throttle=SteerAngle=delay=rackWay=rackAge=0;Braking=false;fresh=true;foreach(var w in Wheels)w.Rest();}
        void Rack(float way,float v,float slide,float dt){
            float command=way==0?0:Num.Sign(way);rackAge=command==rackWay?MathF.Min(.1f,rackAge+dt):dt;rackWay=command;var r=T.Rack;
            float rate=way*Steering<0?r[0]:way==0?Num.Lerp(r[1],r[2],rackAge*10):Num.Lerp(r[3],r[4],rackAge*10);
            Steering=Num.Toward(Steering,way,dt*rate);
            float limit=Num.Clamp(MathF.Atan(wheelbase*T.SteerGain/(v*v+T.SteerSoft))*Num.Deg+T.SteerExtra,T.SteerMin,T.SteerMax),over=MathF.Abs(slide)-4;SteerAngle=limit*Steering;
            if(over>0){
                if(Steering*slide>0)SteerAngle=Steering*MathF.Max(limit,MathF.Min(MathF.Abs(slide)*1.1f,32));
                float m=MathF.Max(37,T.SteerMax+2);SteerAngle=Num.Clamp(SteerAngle+Num.Sign(slide)*MathF.Min(over*T.Counter,24),-m,m);
            }
            float t=MathF.Tan(SteerAngle*Num.Rad),k=half*t;Wheels[0].Steer=MathF.Atan(t/(1-k));Wheels[1].Steer=MathF.Atan(t/(1+k));
            for(int a=1;a<Wheels.Length/2;a++){float f=T.SteerAxles[a];if(f!=0){Wheels[2*a].Steer=Wheels[0].Steer*f;Wheels[2*a+1].Steer=Wheels[1].Steer*f;}}
        }
        public void Step(Body b,float gas,float way,bool hand,float wet,float dt,float gripScale=1){
            Vec com=b.Position+b.Rotation*T.Com,ahead=b.Rotation*new Vec(0,0,1),right=b.Rotation*new Vec(1,0,0),up=b.Rotation*new Vec(0,1,0);
            float u=Vec.Dot(b.Velocity,ahead),v=MathF.Abs(u),slide=u<3?0:MathF.Atan2(Vec.Dot(b.Velocity,right),u)*Num.Deg;
            Rack(way,v,slide,dt);bool opposite=gas*u<-.12f;delay=opposite?.205f:gas==0?0:MathF.Max(0,delay-dt);
            Braking=hand||opposite||delay>0;Throttle=Num.Toward(Throttle,Braking?0:gas,dt*(Braking?22:T.ThrottleRate));
            bool back=Throttle<0;float torque=Throttle*(back?T.ReverseTorque:T.Torque)*Num.Sat(1-v/(back?T.ReverseFade:T.Fade));
            if(T.Power>0){float cap=T.Power*T.Radius[T.Radius.Length-1]/(4*MathF.Max(v,1));torque=Num.Clamp(torque,-cap,cap);}
            float brake=opposite||delay>0?T.Brake*(T.AnalogBrake?MathF.Abs(gas):1):gas==0?(v<.5f?T.Hold:92):0;
            if(hand)brake=MathF.Max(brake,T.HandAll);
            if(torque>0&&Box.Gear>0)torque*=Box.Pull(v);
            if(torque>0&&T.Governor>0)torque*=Num.Sat((T.Governor-v)/.6f);
            if(T.Stability>0&&!hand)torque*=Num.Sat(1-(MathF.Abs(slide)-T.Stability)/6);  // stability control: less engine in a slide
            if(gas==0&&!hand&&v>=.5f)brake=Box.Coast();
            b.Force+=b.Velocity*(-T.Drag*b.Velocity.Length);bool down=false;float h=dt/Sub;
            for(int i=0;i<Wheels.Length;i++){                                        // spring travel for the anti-roll bars: where the body is now over the contact it had
                var w=Wheels[i];float far=T.Travel[i>>1];w.Travel=w.Grounded?(1-Num.Sat((Vec.Dot(up,b.Position+b.Rotation*T.Sockets[i]-w.Point)-T.Radius[i>>1])/far))*far:0;
            }
            for(int i=0;i<Wheels.Length;i++){
                int a=i>>1;var w=Wheels[i];var p=Wheels[i^1];float bar=w.Grounded&&p.Grounded?(w.Travel-p.Travel)*T.Bar[a]:0;
                if(bar!=0)b.Push(up*bar,b.Position+b.Rotation*T.Sockets[i],com);
                float R=T.Radius[a];Vec dir=w.Steer!=0?b.Rotation*new Vec(MathF.Sin(w.Steer),0,MathF.Cos(w.Steer)):ahead;
                if(fresh)w.Omega=Vec.Dot(b.Velocity,dir)/R;
                float drive=Braking?0:torque*T.Drive[a],demand=brake*T.BrakeShare[a];
                if(hand){if(T.Hand[a]>0)demand+=T.Hand[a];else if(!opposite&&v>1)demand=0;}
                float I=.5f*T.WheelMass[a]*R*R+T.AxleInertia[a],stop;
                if(!w.Grounded){
                    w.Omega+=dt*drive/I;stop=dt*demand/I;w.Omega=MathF.Abs(w.Omega)<=stop?0:w.Omega-Num.Sign(w.Omega)*stop;w.Omega=Num.Clamp(w.Omega,-180,180);
                    w.SlipX=w.SlipY=w.Load=w.Fx=w.Fy=w.Slide=w.Power=0;continue;
                }
                down=true;Vec n=w.Normal,f=(dir-n*Vec.Dot(dir,n)).Unit,r=Vec.Cross(n,f);float now=Num.Clamp(w.Force+bar,0,T.LoadMax);w.Load=w.Load<=0?now:Num.Lerp(w.Load,now,.6f);
                Vec pv=b.Velocity+Vec.Cross(b.Turning,w.Point-com)-w.GroundSpeed;float vx=Vec.Dot(pv,f),vy=Vec.Dot(pv,r);
                Tyre.On(w.Surface,wet,T.Shape,out float grip,out float peak,out float shape,out float rolling);
                float loaded=grip*Num.Clamp(1-T.LoadFall*(w.Load/T.LoadRef[a]-1),.75f,1.15f),mux=loaded*T.GripX,muy=loaded*T.GripY[a]*gripScale;
                float px=T.PeakX*peak,py=T.PeakY*peak,allowed=T.Traction[MathF.Abs(way)>.5f&&gas>0?1:0]*peak,sx=0,sy=0;bool locking=hand&&T.Hand[a]>0;
                for(int j=0;j<Sub;j++){
                    Tyre.Force(T,vx,vy,w.Omega,R,w.Load,mux,muy,px,py,shape,ref w.SlipX,ref w.SlipY,h,out float fx,out float fy);sx+=fx;sy+=fy;float engine=drive;
                    if(engine!=0&&!hand&&T.TractionControl){float spin=w.SlipX*Num.Sign(engine);if(spin>allowed)engine*=Num.Sat(1-(spin-allowed)/.12f);}
                    w.Omega+=h*(engine-R*fx)/I;float hold=demand;
                    if(!locking&&hold>200&&MathF.Abs(vx)>2.5f&&T.Abs>0&&w.SlipX*Num.Sign(vx)<-T.Abs*peak)hold=0;
                    stop=h*hold/I;w.Omega=MathF.Abs(w.Omega)<=stop?0:w.Omega-Num.Sign(w.Omega)*stop;
                }
                w.Fx=sx/Sub;w.Fy=sy/Sub;float q=w.Omega*R-vx;w.Slide=MathF.Sqrt(q*q+vy*vy);w.Power=MathF.Sqrt(w.Fx*w.Fx+w.Fy*w.Fy)*w.Slide;
                b.Push(f*(w.Fx-rolling*w.Load*Num.Clamp(vx,-1,1)),w.Point,com);b.Push(r*w.Fy,w.Point+up*T.LatHeight,com);
            }
            fresh=false;slide=MathF.Abs(slide);
            if(!hand&&slide>6&&down){float k=(way==0?T.Catch*Num.Sat((slide-6)/10):0)+T.Spin*Num.Sat((slide-28)/15);if(k>0&&gripScale>=1)b.Spin.Y-=b.Turning.Y*k;}
        }
        public void After(Body b,float dt)=>Box.Step(dt,Vec.Dot(b.Velocity,b.Rotation*new Vec(0,0,1)),Throttle,Braking);
    }
    public sealed class FlatGround:IGround{public Ground Surface;public void At(float x,float z,out float height,out Vec normal,out Ground surface){height=0;normal=new Vec(0,1,0);surface=Surface;}}
    /// <summary>Rigid body with one strut per wheel over any IGround. Semi-implicit Euler, 100 steps a second.</summary>
    public sealed class VehicleSim {
        public const float Dt=.01f;public readonly VehicleTable T;public readonly Drive Drive;public readonly Body Body=new Body();public IGround Ground;public float Wet;
        public VehicleSim(VehicleTable t,IGround ground,Vec position=default,float yaw=0){T=t;Ground=ground;Drive=new Drive(t);Body.Position=position;Body.Rotation=Rot.Yaw(yaw);}
        public void Step(float gas,float way,bool hand,float gripScale=1){Drive.Step(Body,gas,way,hand,Wet,Dt,gripScale);Simulate(Dt);Drive.After(Body,Dt);}
        public void Push(float speed){Body.Velocity=Body.Rotation*new Vec(0,0,1)*speed;Drive.Reset();}
        public void Simulate(float dt){
            var b=Body;Vec up=b.Rotation*new Vec(0,1,0),com=b.Position+b.Rotation*T.Com;
            for(int i=0;i<Drive.Wheels.Length;i++){
                int a=i>>1;var w=Drive.Wheels[i];Vec top=b.Position+b.Rotation*T.Sockets[i];Ground.At(top.X,top.Z,out float height,out Vec n,out Ground surface);
                float along=(top.Y-height)*n.Y/MathF.Max(.05f,Vec.Dot(up,n)),ext=along-T.Radius[a],far=T.Travel[a];
                if(ext>far){w.Grounded=w.Touched=false;w.Force=0;continue;}
                float rate=w.Touched?(w.Ext-ext)/dt:0,f=T.Spring[a]*(T.Rest[a]*far-ext)+T.Damper[a]*rate;w.Ext=ext;w.Touched=true;if(ext<0)f+=T.Spring[a]*9*-ext;
                f=MathF.Max(0,f);w.Grounded=true;w.Point=top-up*along;w.Normal=n;w.Force=f;w.Surface=surface;b.Push(n*f,w.Point+up*T.StrutHeight,com);
            }
            Vec v=b.Velocity+b.Force*(dt/T.Mass);v.Y-=9.81f*dt;b.Velocity=v*MathF.Max(0,1-T.Damping*dt);
            Vec t=b.Rotation.Back*b.Torque;t=b.Rotation*new Vec(t.X/T.Inertia.X,t.Y/T.Inertia.Y,t.Z/T.Inertia.Z);
            b.Turning=(b.Turning+(t+b.Spin)*dt)*MathF.Max(0,1-T.SpinDamping*dt);float m=b.Turning.Length;if(m>9)b.Turning*=9/m;
            com+=b.Velocity*dt;Rot q=b.Rotation,d=new Rot(b.Turning.X*dt,b.Turning.Y*dt,b.Turning.Z*dt,0)*q;q=new Rot(q.X+d.X*.5f,q.Y+d.Y*.5f,q.Z+d.Z*.5f,q.W+d.W*.5f);
            m=MathF.Sqrt(q.X*q.X+q.Y*q.Y+q.Z*q.Z+q.W*q.W);b.Rotation=new Rot(q.X/m,q.Y/m,q.Z/m,q.W/m);b.Position=com-b.Rotation*T.Com;b.Clear();
        }
        public float Speed=>MathF.Sqrt(Body.Velocity.X*Body.Velocity.X+Body.Velocity.Z*Body.Velocity.Z);
    }
}
