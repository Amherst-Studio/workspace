// How the aluminium boat moves: twin of ../skiff.py without Unity types, floats, no memory per step. C# 9, .NET Standard 2.1.
// Numbers come from SkiffTable.cs, which ../table.py writes. Read ../README.md for the axes (x east/right, y north/forward, z up from the lake) and how to hang it into Unity.
using System;
namespace Amherst.Lake {
    /// <summary>Height of the lake bottom and shore over the water, metres (negative under water). Set Skiff.Bottom to null far from the shore: it saves time.</summary>
    public interface IBottom{float At(double x,double y);}
    /// <summary>Four trains of small waves for a wind over so many metres of open water. Give the same object to the shader's numbers, and the boat sits in the waves one sees.</summary>
    public sealed class Waves {
        public const int N=4;
        public readonly float[] Amp=new float[N],Kx=new float[N],Ky=new float[N],Omega=new float[N],Phase=new float[N];public float Height,Period;public bool Calm=true;
        static readonly float[] share={.50f,.28f,.14f,.08f},stretch={1f,.74f,1.32f,.55f},turn={0f,24f,-17f,-38f},phase={.3f,2.1f,4.4f,1.2f};
        /// <summary>wind m/s, compass way it blows toward, metres of open water.</summary>
        public void Set(float wind,float to,float fetch){
            Calm=wind<.3f;Height=0;Period=1;if(Calm)return;
            float f=9.81f*fetch/(wind*wind);Height=MathF.Min(.0016f*MathF.Sqrt(f),.24f)*wind*wind/9.81f;Period=MathF.Min(.286f*MathF.Pow(f,1/3f),8.1f)*wind/9.81f;
            for(int i=0;i<N;i++){float om=2*MathF.PI/(Period*stretch[i]),k=om*om/9.81f,a=(to+turn[i])*MathF.PI/180;Amp[i]=Height/MathF.Sqrt(8)*MathF.Sqrt(share[i]);Kx[i]=k*MathF.Sin(a);Ky[i]=k*MathF.Cos(a);Omega[i]=om;Phase[i]=phase[i];}
        }
    }
    public struct Controls {
        /// <summary>0 to 1; Gear 1 ahead, 0 neutral, -1 astern; Steer in degrees, positive (tiller to the left) turns right; Tilt 0 down to 68 up.</summary>
        public float Throttle;public int Gear;public float Steer,Tilt;public bool Running;
        /// <summary>-1 to 1 each; Paddle -1 to 1 on PaddleSide 1 right, -1 left; Bail kilograms a second.</summary>
        public float OarLeft,OarRight,Paddle;public int PaddleSide;public float Bail;
        /// <summary>A person pushing at the middle of the boat, newtons; wind over the lake, m/s.</summary>
        public float PushX,PushY,PushZ,WindX,WindY;
    }
    public struct Person {public float Kg,X,Y,Z,ToX,ToY,ToZ,Up;public bool Aboard;}
    public struct Rope {public float X,Y,Z;public double ToX,ToY;public float ToZ,Length,Stiffness,Damping,Pull;public bool Tied;}
    public struct Dock {
        public double X,Y;public float Ux,Uy,HalfLength,HalfWidth,Deck;
        public Dock(double ax,double ay,double bx,double by,float width,float deck){float dx=(float)(bx-ax),dy=(float)(by-ay),l=MathF.Sqrt(dx*dx+dy*dy);X=(ax+bx)/2;Y=(ay+by)/2;Ux=dx/l;Uy=dy/l;HalfLength=l/2;HalfWidth=width/2;Deck=deck;}
    }
    public sealed class Skiff {
        public const float Longest=.005f,Rho=1000,G=9.81f;public const int MaxPeople=5,MaxRopes=4,MaxDocks=8;
        // where it is: the boat's zero (keel, half way along), the turn as quaternion, speeds in the world
        public double X,Y;public float Z=-.07f,Qw=1,Qx,Qy,Qz,Vx,Vy,Vz,Wx,Wy,Wz;public double Time;
        public readonly Person[] People=new Person[MaxPeople];public int Persons;
        public readonly Rope[] Ropes=new Rope[MaxRopes];
        public readonly Dock[] Docks=new Dock[MaxDocks];public int DockCount;
        public Waves Waves=new Waves();public IBottom Bottom;
        // what the game shows or plays
        public float Water,Inside=-9,Rpm,Stroke,Aground,Thrust,Wet,BladeLeft,BladeRight,Mass;public bool Over,PropHit;
        float r0,r1,r2,r3,r4,r5,r6,r7,r8,cx,cy,cz,fx,fy,fz,mx,my,mz;
        readonly float[] rimWater=new float[SkiffTable.Rim.GetLength(0)],rimZ=new float[SkiffTable.Rim.GetLength(0)],ph=new float[Waves.N];

        public Skiff(double x=0,double y=0,float heading=0){Place(x,y,heading);}
        public void Place(double x,double y,float heading){float a=-heading*MathF.PI/360;X=x;Y=y;Z=-.07f;Qw=MathF.Cos(a);Qx=Qy=0;Qz=MathF.Sin(a);Vx=Vy=Vz=Wx=Wy=Wz=0;Water=0;Inside=-9;Rpm=0;Over=false;}
        public int Board(float kg,float x,float y,float z,bool standing=false){People[Persons]=new Person{Kg=kg,X=x,Y=y,Z=z,ToX=x,ToY=y,ToZ=z,Up=standing?.35f:.18f,Aboard=true};return Persons++;}
        public float Heading{get{Turn();float h=MathF.Atan2(r1,r4)*180/MathF.PI;return h<0?h+360:h;}}
        /// <summary>Bow up and right side down, degrees.</summary>
        public float Trim{get{Turn();return MathF.Asin(Clamp(r7,-1,1))*180/MathF.PI;}}
        public float Heel{get{Turn();return MathF.Atan2(-r6,r8)*180/MathF.PI;}}
        public float Speed{get{Turn();return Vx*r1+Vy*r4+Vz*r7;}}
        /// <summary>People in the water have turned it back: upright, full to the edge.</summary>
        public void Right(){float a=-Heading*MathF.PI/360;Qw=MathF.Cos(a);Qx=Qy=0;Qz=MathF.Sin(a);Vx=Vy=Vz=Wx=Wy=Wz=0;Z=-.35f;Water=.75f;Inside=0;Over=false;}
        public void Step(float dt,in Controls c){int n=Math.Max(1,(int)MathF.Ceiling(dt/Longest-1e-4f));float h=dt/n;for(int i=0;i<n;i++)Sub(h,c);}

        static float Sat(float v)=>v<0?0:v>1?1:v;
        static float Clamp(float v,float a,float b)=>v<a?a:v>b?b:v;
        void Turn(){float w=Qw,x=Qx,y=Qy,z=Qz;r0=1-2*(y*y+z*z);r1=2*(x*y-w*z);r2=2*(x*z+w*y);r3=2*(x*y+w*z);r4=1-2*(x*x+z*z);r5=2*(y*z-w*x);r6=2*(x*z-w*y);r7=2*(y*z+w*x);r8=1-2*(x*x+y*y);}
        void Push(float ax,float ay,float az,float rx,float ry,float rz){fx+=ax;fy+=ay;fz+=az;rx-=cx;ry-=cy;rz-=cz;mx+=ry*az-rz*ay;my+=rz*ax-rx*az;mz+=rx*ay-ry*ax;}
        /// <summary>Water height at a place given from the boat's zero.</summary>
        float Level(float rx,float ry){if(Waves.Calm)return 0;float h=0;var w=Waves;for(int i=0;i<Waves.N;i++)h+=w.Amp[i]*MathF.Sin(w.Kx[i]*rx+w.Ky[i]*ry+ph[i]);return h;}
        float Level(float rx,float ry,out float sx,out float sy,out float up){
            sx=sy=up=0;if(Waves.Calm)return 0;float h=0;var w=Waves;
            for(int i=0;i<Waves.N;i++){float f=w.Kx[i]*rx+w.Ky[i]*ry+ph[i],c=w.Amp[i]*MathF.Cos(f);h+=w.Amp[i]*MathF.Sin(f);sx+=w.Kx[i]*c;sy+=w.Ky[i]*c;up-=w.Omega[i]*c;}
            return h;
        }
        void Sub(float dt,in Controls c){
            Turn();float pz=Z,vx=Vx,vy=Vy,vz=Vz,wx=Wx,wy=Wy,wz=Wz;float x,y,z,rx,ry,rz,ux,uy,uz,un,k,d,a,b;
            if(!Waves.Calm)for(int i=0;i<Waves.N;i++)ph[i]=(float)Math.IEEERemainder(Waves.Kx[i]*X+Waves.Ky[i]*Y-Waves.Omega[i]*Time+Waves.Phase[i],2*Math.PI);
            // masses
            float m=0,sx=0,sy=0,sz=0;var Ms=SkiffTable.Mass;int nm=Ms.GetLength(0);
            for(int i=0;i<nm;i++){k=Ms[i,0];m+=k;sx+=k*Ms[i,1];sy+=k*Ms[i,2];sz+=k*Ms[i,3];}
            for(int i=0;i<Persons;i++){ref Person q=ref People[i];if(!q.Aboard)continue;k=.8f*dt;q.X+=Clamp(q.ToX-q.X,-k,k);q.Y+=Clamp(q.ToY-q.Y,-k,k);q.Z+=Clamp(q.ToZ-q.Z,-k,k);m+=q.Kg;sx+=q.Kg*q.X;sy+=q.Kg*q.Y;sz+=q.Kg*(q.Z+q.Up);}
            float gx=sx/m,gy=sy/m,gz=sz/m;Mass=m;float ix=Ms[0,0]*SkiffTable.HullSpin[0],iy=Ms[0,0]*SkiffTable.HullSpin[1],iz=Ms[0,0]*SkiffTable.HullSpin[2];
            for(int i=0;i<nm;i++){k=Ms[i,0];a=Ms[i,1]-gx;b=Ms[i,2]-gy;d=Ms[i,3]-gz;ix+=k*(b*b+d*d);iy+=k*(a*a+d*d);iz+=k*(a*a+b*b);}
            for(int i=0;i<Persons;i++){ref Person q=ref People[i];if(!q.Aboard)continue;a=q.X-gx;b=q.Y-gy;d=q.Z+q.Up-gz;const float own=.8f*.8f/12;ix+=q.Kg*(b*b+d*d+own);iy+=q.Kg*(a*a+d*d+own);iz+=q.Kg*(a*a+b*b);}
            cx=r0*gx+r1*gy+r2*gz;cy=r3*gx+r4*gy+r5*gz;cz=r6*gx+r7*gy+r8*gz;fx=fy=mx=my=mz=0;fz=-m*G;
            float ahead=vx*r1+vy*r4+vz*r7,speed=MathF.Sqrt(vx*vx+vy*vy+vz*vz),g=Sat((speed-SkiffTable.VPlane[0])/(SkiffTable.VPlane[1]-SkiffTable.VPlane[0])),c1=SkiffTable.CLow+(SkiffTable.CPlane-SkiffTable.CLow)*g*g*(3-2*g);
            // water inside: how high it stands
            var Pt=SkiffTable.Points;int np=Pt.GetLength(0);bool free=r8<.2f;
            if(free)Inside=9;
            else if(Water>1e-4f){
                z=Inside<5?MathF.Max(Inside,-2):pz+.3f;
                for(int j=0;j<5;j++){float V=0,A=0;for(int i=0;i<np;i++){d=z-(pz+r6*Pt[i,0]+r7*Pt[i,1]+r8*Pt[i,2]);if(d>0){a=-Pt[i,3]*(r6*Pt[i,4]+r7*Pt[i,5]+r8*Pt[i,6]);V+=a*d;A+=a;}}z+=Clamp((Water-V)/MathF.Max(A,.6f),-.15f,.15f);}
                Inside=z;
            }else Inside=-9;
            // the skin
            float wet=0,area=0;
            for(int i=0;i<np;i++){
                x=Pt[i,0];y=Pt[i,1];z=Pt[i,2];float A=Pt[i,3];rx=r0*x+r1*y+r2*z;ry=r3*x+r4*y+r5*z;rz=r6*x+r7*y+r8*z;area+=A;d=Level(rx,ry,out float hx,out float hy,out float hu)-pz-rz;
                a=Pt[i,4];b=Pt[i,5];k=Pt[i,6];float nx=r0*a+r1*b+r2*k,ny=r3*a+r4*b+r5*k,nz=r6*a+r7*b+r8*k,P=0;k=Pt[i,7]*MathF.Sqrt(MathF.Max(0,1-nz*nz))+1e-4f;d=d>k?d:d>-k?(d+k)*(d+k)/(4*k):0;
                if(d>0){
                    float e=Sat(d/.05f);wet+=A*e;ux=vx+wy*rz-wz*ry;uy=vy+wz*rx-wx*rz;uz=vz+wx*ry-wy*rx-hu;float u=MathF.Sqrt(ux*ux+uy*uy+uz*uz);un=ux*nx+uy*ny+uz*nz;
                    P=MathF.Max(e*.5f*Rho*(c1*u*un+SkiffTable.CDamp*(un-vx*nx-vy*ny)),-Rho*G*d);
                    if(!free){k=-Rho*G*d*A*nz;Push(-k*hx,-k*hy,k,rx,ry,rz);}
                    k=.5f*Rho*SkiffTable.Cf*u*A*e;Push(-k*(ux-un*nx),-k*(uy-un*ny),-k*(uz-un*nz),rx,ry,rz);
                }
                if(!free&&Inside>pz+rz)Push(0,0,Rho*G*(Inside-pz-rz)*A*nz,rx,ry,rz);
                if(P!=0){P*=A;Push(-P*nx,-P*ny,-P*nz,rx,ry,rz);}
            }
            Wet=wet/area;float W=Sat(Wet/.35f);
            var Fo=SkiffTable.Foam;
            for(int i=0;i<Fo.GetLength(0);i++){x=Fo[i,1];y=Fo[i,2];z=Fo[i,3];rx=r0*x+r1*y+r2*z;ry=r3*x+r4*y+r5*z;rz=r6*x+r7*y+r8*z;Push(0,0,Sat(((free?Level(rx,ry):Inside)-pz-rz+.12f)/.24f)*(Fo[i,0]+(free?.008f:.004f))*Rho*G,rx,ry,rz);}
            if(Inside>=-1||free)for(int i=0;i<Persons;i++){ref Person q=ref People[i];if(!q.Aboard)continue;rx=r0*q.X+r1*q.Y+r2*q.Z;ry=r3*q.X+r4*q.Y+r5*q.Z;rz=r6*q.X+r7*q.Y+r8*q.Z;k=Sat(((free?Level(rx,ry):Inside)-pz-rz)/.5f);if(k>0)Push(0,0,k*.95f*q.Kg*G,rx,ry,rz);}
            if(speed>.3f&&W>0){a=(speed-SkiffTable.VHump)/SkiffTable.WHump;a=m*G*W*MathF.Exp(-a*a);k=SkiffTable.HumpBow*a*Sat(ahead/speed);mx+=k*r0;my+=k*r3;mz+=k*r6;k=-SkiffTable.Hump*a/speed;Push(k*vx,k*vy,0,cx,cy,cz);}
            if(free&&Wet>0){k=-(60+180*speed);Push(k*vx,k*vy,k*vz,cx,cy,cz);}
            var Ke=SkiffTable.Keel;
            for(int i=0;i<Ke.GetLength(0);i++){x=Ke[i,0];y=Ke[i,1];z=Ke[i,2];rx=r0*x+r1*y+r2*z;ry=r3*x+r4*y+r5*z;rz=r6*x+r7*y+r8*z;if(Level(rx,ry)<pz+rz)continue;a=(vx+wy*rz-wz*ry)*r0+(vy+wz*rx-wx*rz)*r3+(vz+wx*ry-wy*rx)*r6;k=-.5f*Rho*SkiffTable.KeelArea*(SkiffTable.KeelLift*MathF.Abs(ahead)+SkiffTable.KeelDrag*MathF.Abs(a))*a;Push(k*r0,k*r3,k*r6,rx,ry,rz);}
            // water over the edge, and bailing
            if(!free){
                var E=SkiffTable.Rim;int ne=rimZ.Length;float flow=0;
                for(int i=0;i<ne;i++){x=E[i,0];y=E[i,1];z=E[i,2];rimWater[i]=Level(r0*x+r1*y+r2*z,r3*x+r4*y+r5*z);rimZ[i]=pz+r6*x+r7*y+r8*z;}
                for(int i=0;i<ne;i++){int j=i+1==ne?0:i+1;z=(rimZ[i]+rimZ[j])/2;float o=(rimWater[i]+rimWater[j])/2;bool inward=o>Inside;float hi=inward?o:Inside,lo=inward?Inside:o;d=hi-z;if(d<=0)continue;a=E[i,0]-E[j,0];b=E[i,1]-E[j,1];k=MathF.Sqrt(a*a+b*b)*1.7f*d*MathF.Sqrt(d)*Sat((hi-MathF.Max(lo,z))/d*3);flow+=inward?k:-k;}
                Water=MathF.Max(0,Water+dt*(flow-c.Bail/Rho));Over=false;
            }else{Over=true;Water=1.2f;for(int i=0;i<Persons;i++)People[i].Aboard=false;}
            Water=MathF.Min(Water,1.2f);
            Motor(dt,c);Oars(dt,c);
            // wind, a pushing person
            a=(c.WindX-vx)*r0+(c.WindY-vy)*r3;b=(c.WindX-vx)*r1+(c.WindY-vy)*r4;ux=c.WindX-vx;uy=c.WindY-vy;k=.6f*SkiffTable.WindCd*MathF.Sqrt(ux*ux+uy*uy)*(1-.7f*Sat(Water/.8f));a*=k*SkiffTable.WindSide;b*=k*SkiffTable.WindFront;Push(a*r0+b*r1,a*r3+b*r4,0,r2*.45f+r1*.15f,r5*.45f+r4*.15f,r8*.45f+r7*.15f);
            fx+=c.PushX;fy+=c.PushY;fz+=c.PushZ;
            Shore(dt,c,m);
            // the push of all this: water carried along makes the boat heavier, differently each way
            float[] ad=SkiffTable.Added,az=SkiffTable.AddedSpin;float fl=Rho*MathF.Min(Water,.9f),m0=m*(1+ad[0]*W)+fl,m1=m*(1+ad[1]*W)+fl*.6f,m2=m*(1+ad[2]*W)+fl;ix=ix*(1+az[0]*W)+fl;iy=iy*(1+az[1]*W)+fl*.12f;iz=iz*(1+az[2]*W)+fl;
            a=(fx*r0+fy*r3+fz*r6)/m0;b=(fx*r1+fy*r4+fz*r7)/m1;d=(fx*r2+fy*r5+fz*r8)/m2;float ax=r0*a+r1*b+r2*d,ay=r3*a+r4*b+r5*d,aw=r6*a+r7*b+r8*d;
            a=(mx*r0+my*r3+mz*r6)/ix;b=(mx*r1+my*r4+mz*r7)/iy;d=(mx*r2+my*r5+mz*r8)/iz;float bx=r0*a+r1*b+r2*d,by=r3*a+r4*b+r5*d,bz=r6*a+r7*b+r8*d;
            ux=vx+wy*cz-wz*cy+ax*dt;uy=vy+wz*cx-wx*cz+ay*dt;uz=vz+wx*cy-wy*cx+aw*dt;k=1-dt*.05f;wx=(wx+bx*dt)*k;wy=(wy+by*dt)*k;wz=(wz+bz*dt)*k;
            Wx=wx;Wy=wy;Wz=wz;Vx=ux-(wy*cz-wz*cy);Vy=uy-(wz*cx-wx*cz);Vz=uz-(wx*cy-wy*cx);X+=Vx*dt;Y+=Vy*dt;Z=pz+Vz*dt;
            k=dt/2;float w0=Qw,x0=Qx,y0=Qy,z0=Qz,w1=w0+k*(-wx*x0-wy*y0-wz*z0),x1=x0+k*(wx*w0+wy*z0-wz*y0),y1=y0+k*(wy*w0+wz*x0-wx*z0),z1=z0+k*(wz*w0+wx*y0-wy*x0),l=1/MathF.Sqrt(w1*w1+x1*x1+y1*y1+z1*z1);Qw=w1*l;Qx=x1*l;Qy=y1*l;Qz=z1*l;Time+=dt;
        }
        void Motor(float dt,in Controls c){
            float tilt=Clamp(c.Tilt,0,68)*MathF.PI/180,st=Clamp(c.Steer,-45,45)*MathF.PI/180,ss=MathF.Sin(st),cs=MathF.Cos(st);float[] p=SkiffTable.Pivot,q=SkiffTable.Prop,h=SkiffTable.TiltPivot;
            float dy=q[1]-p[1],x=p[0]-dy*ss,y=p[1]+dy*cs-h[1],z=q[2]-h[2],ct=MathF.Cos(tilt),sn=-MathF.Sin(tilt),y1=h[1]+y*ct-z*sn;z=h[2]+y*sn+z*ct;y=y1;
            float rx=r0*x+r1*y+r2*z,ry=r3*x+r4*y+r5*z,rz=r6*x+r7*y+r8*z,e=Sat((Level(rx,ry)-Z-rz+.02f)/.14f),ux=Vx+Wy*rz-Wz*ry,uy=Vy+Wz*rx-Wx*rz,uz=Vz+Wx*ry-Wy*rx;
            float ax=-r0*ss+r1*cs,ay=-r3*ss+r4*cs,az=-r6*ss+r7*cs,sx=r0*cs+r1*ss,sy=r3*cs+r4*ss,sz=r6*cs+r7*ss;Thrust=0;
            if(c.Running&&!Over){
                if(Rpm<300)Rpm=SkiffTable.Idle;
                var K=SkiffTable.Torque;int i=0;while(i<K.GetLength(0)-2&&Rpm>K[i+1,0])i++;
                float full=MathF.Max(0,K[i,1]+(K[i+1,1]-K[i,1])*(Rpm-K[i,0])/(K[i+1,0]-K[i,0])),th=Sat(c.Throttle)*(c.Gear>0?1:c.Gear<0?.6f:.35f),Q=full*th-(1-th)*1.6f*Rpm/3000+7*Sat((SkiffTable.Idle+150-Rpm)/300),n=Rpm/60/SkiffTable.Gear,D=SkiffTable.PropD,slope=0;
                if(c.Gear!=0&&e>0){
                    float J=(ux*ax+uy*ay+uz*az)*(c.Gear>0?1:-1)/(MathF.Max(n,1)*D),kt=Clamp(SkiffTable.Kt0*(1-J/SkiffTable.J0),-.25f,.5f),kq=Clamp(SkiffTable.Kq0*(1-J/SkiffTable.Jq),.004f,.07f),d4=D*D*D*D,load=Rho*kq*n*n*d4*D*e/(SkiffTable.Gear*SkiffTable.GearEff);
                    Q-=load;slope=2*load/MathF.Max(Rpm*MathF.PI/30,30);Thrust=tilt<.5f?Rho*kt*n*n*d4*e*(c.Gear>0?1:-.62f):0;
                }
                Rpm=Clamp(Rpm+dt*Q/(SkiffTable.Inertia+dt*slope)*30/MathF.PI,0,6400);
            }else Rpm=MathF.Max(0,Rpm-4000*dt);
            if(Thrust!=0)Push(Thrust*ax,Thrust*ay,Thrust*az,rx,ry,rz);
            if(e>0){float us=ux*sx+uy*sy+uz*sz,uf=ux*ax+uy*ay+uz*az,k=-.5f*Rho*SkiffTable.Skeg*e*SkiffTable.SkegLift*MathF.Sqrt(us*us+uf*uf)*us,j=-.5f*Rho*SkiffTable.LegDrag*e*MathF.Abs(uf)*uf;Push(k*sx+j*ax,k*sy+j*ay,k*sz+j*az,rx,ry,rz);}
        }
        void Oars(float dt,in Controls c){
            BladeLeft=BladeRight=0;float big=MathF.Max(MathF.Abs(c.OarLeft),MathF.Abs(c.OarRight)),pd=MathF.Abs(c.Paddle);if(big<=.02f&&pd<=.02f)return;
            Stroke+=dt*(big>.02f?SkiffTable.OarRate[0]+SkiffTable.OarRate[1]*big:SkiffTable.PaddleRate[0]+SkiffTable.PaddleRate[1]*pd);Stroke-=MathF.Floor(Stroke);float f=Stroke/SkiffTable.OarDrive,pull=f<1?MathF.Sin(MathF.PI*f):0;if(pull<=0)return;
            if(big>.02f){BladeLeft=Oar(1,c.OarLeft,pull);BladeRight=Oar(0,c.OarRight,pull);return;}
            float x=.82f*c.PaddleSide,y=.1f,z=.2f,s=c.Paddle>0?1:-1,sl=SkiffTable.PaddleV*pull*pd-(Vx*r1+Vy*r4)*s;if(sl<=0)return;
            float k=MathF.Min(.5f*Rho*1.3f*SkiffTable.PaddleArea*sl*sl,SkiffTable.PaddleF*pd*1.35f)*s;Push(k*r1,k*r4,0,r0*x+r1*y+r2*z,r3*x+r4*y+r5*z,r6*x+r7*y+r8*z);if(c.PaddleSide<0)BladeLeft=k;else BladeRight=k;
        }
        float Oar(int i,float eff,float pull){
            float m=MathF.Abs(eff);if(m<.02f)return 0;float x=SkiffTable.Oar[i,0],y=SkiffTable.Oar[i,1],z=SkiffTable.Oar[i,2],rx=r0*x+r1*y+r2*z,ry=r3*x+r4*y+r5*z,rz=r6*x+r7*y+r8*z,s=eff>0?1:-1,sl=SkiffTable.OarV*pull*m-((Vx+Wy*rz-Wz*ry)*r1+(Vy+Wz*rx-Wx*rz)*r4)*s;if(sl<=0)return 0;
            float k=MathF.Min(.5f*Rho*SkiffTable.OarCd*SkiffTable.OarArea*sl*sl,SkiffTable.OarF*m*1.35f)*s;Push(k*r1,k*r4,0,rx,ry,rz);return k;
        }
        void Shore(float dt,in Controls c,float m){
            float x,y,z,rx,ry,rz,ux,uy,uz,un,u,k,j,d;Aground=0;PropHit=false;
            if(Bottom!=null){
                var C=SkiffTable.Contact;int n=C.GetLength(0);
                for(int i=0;i<=n;i++){
                    if(i<n){x=C[i,0];y=C[i,1];z=C[i,2];}else{if(c.Tilt>.7f*180/MathF.PI)continue;x=0;y=-2.45f;z=-.27f;}
                    rx=r0*x+r1*y+r2*z;ry=r3*x+r4*y+r5*z;rz=r6*x+r7*y+r8*z;double px=X+rx,py=Y+ry;d=Bottom.At(px,py)-Z-rz;if(d<=0)continue;
                    float nx=Bottom.At(px-.3,py)-Bottom.At(px+.3,py),ny=Bottom.At(px,py-.3)-Bottom.At(px,py+.3),l=1/MathF.Sqrt(nx*nx+ny*ny+.36f),nz=.6f*l;nx*=l;ny*=l;
                    ux=Vx+Wy*rz-Wz*ry;uy=Vy+Wz*rx-Wx*rz;uz=Vz+Wx*ry-Wy*rx;un=ux*nx+uy*ny+uz*nz;k=MathF.Max(0,(i<n?22000f:5000f)*d*nz-900*un);ux-=un*nx;uy-=un*ny;uz-=un*nz;u=MathF.Sqrt(ux*ux+uy*uy+uz*uz);j=-.45f*k/MathF.Max(u,MathF.Max(2.25f*k*dt/m,1e-3f));
                    Push(k*nx+j*ux,k*ny+j*uy,k*nz+j*uz,rx,ry,rz);Aground+=k;if(i==n)PropHit=true;
                }
            }
            for(int q=0;q<DockCount;q++){
                ref Dock D=ref Docks[q];float ox=(float)(X-D.X),oy=(float)(Y-D.Y);if(MathF.Abs(ox)+MathF.Abs(oy)>D.HalfLength+5)continue;var E=SkiffTable.Rim;
                for(int i=0;i<rimZ.Length;i++){
                    x=E[i,0];y=E[i,1];z=E[i,2];rz=r6*x+r7*y+r8*z;if(Z+rz<D.Deck-.35f||Z+rz>D.Deck+.75f)continue;
                    rx=r0*x+r1*y+r2*z;ry=r3*x+r4*y+r5*z;float gx=ox+rx,gy=oy+ry,a=gx*D.Ux+gy*D.Uy,b=-gx*D.Uy+gy*D.Ux,da=D.HalfLength-MathF.Abs(a),db=D.HalfWidth-MathF.Abs(b),nx,ny;if(da<=0||db<=0)continue;
                    if(db<da){k=b>0?1:-1;nx=-D.Uy*k;ny=D.Ux*k;d=db;}else{k=a>0?1:-1;nx=D.Ux*k;ny=D.Uy*k;d=da;}
                    ux=Vx+Wy*rz-Wz*ry;uy=Vy+Wz*rx-Wx*rz;un=ux*nx+uy*ny;k=MathF.Max(0,9000*d-700*un);ux-=un*nx;uy-=un*ny;j=-.25f*k/MathF.Max(MathF.Sqrt(ux*ux+uy*uy),.1f);Push(k*nx+j*ux,k*ny+j*uy,0,rx,ry,rz);
                }
            }
            for(int q=0;q<MaxRopes;q++){
                ref Rope L=ref Ropes[q];L.Pull=0;if(!L.Tied)continue;rx=r0*L.X+r1*L.Y+r2*L.Z;ry=r3*L.X+r4*L.Y+r5*L.Z;rz=r6*L.X+r7*L.Y+r8*L.Z;float dx=(float)(L.ToX-X)-rx,dy=(float)(L.ToY-Y)-ry,dz=L.ToZ-Z-rz,l=MathF.Sqrt(dx*dx+dy*dy+dz*dz);if(l<=L.Length)continue;
                dx/=l;dy/=l;dz/=l;un=(Vx+Wy*rz-Wz*ry)*dx+(Vy+Wz*rx-Wx*rz)*dy+(Vz+Wx*ry-Wy*rx)*dz;L.Pull=MathF.Max(0,L.Stiffness*(l-L.Length)-L.Damping*un);Push(L.Pull*dx,L.Pull*dy,L.Pull*dz,rx,ry,rz);
            }
        }
    }
}
