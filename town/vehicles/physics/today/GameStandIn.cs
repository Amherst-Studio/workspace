// The rest of the game that Handling, Drive10 and Drivetrain ask for, reduced to a dry or wet pad with no map. The test sets the
// surface and rain; nothing here has an effect of its own, except the two lines copied from Crash8 (marked).
using System;
using UnityEngine;

namespace Amherst {
    public static class WorldData {
        public static Vector2 Direction(float a)=>new Vector2(Mathf.Sin(a),-Mathf.Cos(a));
    }
    public static class Valley {
        public enum Ground { Sand,Dirt,Grass }
        public class Store { public bool GetBool(string k)=>false;public void SetBool(string k,bool v){} }
        public static bool Classic,EngineOwned,Braking;public static float Wet,Rpm,Throttle,Load,Steer;public static int Gear;
        public static bool Has(string k)=>false;
    }
    public sealed class Spans { public Vector3 Position(Vector2 p,object floor,float lift)=>new Vector3(p.x,lift,-p.y);public Quaternion Rotation(Vector2 p,float heading,object floor)=>Quaternion.Euler(0,heading*Mathf.Rad2Deg,0); }
    public sealed class Land { public readonly Spans spans=new Spans();public float Height(Vector2 p)=>-1000; }
    public sealed class Tile { public Color32 At(Vector2 p)=>default; }
    public sealed class Town { public Tile Tile(Vector2 p)=>null;public float WalkLift(Vector2 p)=>0;public bool Blocked(Vector2 p,float r)=>false; }

    public sealed partial class Homecoming {
        readonly Land data=new Land();readonly Town town=new Town();readonly object floor=null;readonly Transform[] rims=new Transform[4];
        Vector2 player;float heading,speed,steering,rain,crash8Hot,crash8LastDv,swayHeading;bool walking,cruise,cockpit,touring;
        const bool Crash8On=true;
        static float Angle(float a,float b){float d=(b-a)%(2*Mathf.PI);return d>Mathf.PI?d-2*Mathf.PI:d<-Mathf.PI?d+2*Mathf.PI:d;}
        // The sockets and radii of MotorPool.cs, which also builds the visible car and so is not compiled here.
        static readonly Vector3[] sockets={new Vector3(.829f,.361f,1.324f),new Vector3(-.843f,.358f,1.325f),new Vector3(.824f,.358f,-1.326f),new Vector3(-.821f,.358f,-1.325f)};
        static Vector3 Original(int i)=>new Vector3((i%2==0?1:-1)*.975f,.3837f,i<2?1.4857f:-1.313f);
        Valley.Ground GroundKind(Vector2 p,bool b)=>Valley.Ground.Grass;
        void Crash8PreStep(){                                                    // two lines of Crash8.cs: how the damping moves, and its cap
            var f=chassis.rotation*Vector3.forward;var v=chassis.linearVelocity;float flat=Mathf.Sqrt(v.x*v.x+v.z*v.z);
            int grounded=0;for(int i=0;i<4;i++)if(tires[i].GetGroundHit(out _))grounded++;
            bool loose=grounded<2||(chassis.rotation*Vector3.up).y<.6f||flat>7&&Mathf.Abs(Vector3.Dot(v,f))<flat*.78f;
            chassis.angularDamping=Mathf.MoveTowards(chassis.angularDamping,loose?.22f:1.54f,Step*(loose?30:3));chassis.maxAngularVelocity=9;
        }
        void Crash8PostStep(){} int Crash8Judge(Vector2 a,float b,float c)=>0;
        void TorqueHooks(float gas,float u,bool hand,ref float torque,ref float brake)=>CarFeelTorque(gas,u,hand,ref torque,ref brake);
        void StepHooks()=>CarFeelStep(Step);
        partial void CarFeelTorque(float gas,float forwardSpeed,bool handbrake,ref float torque,ref float brake);
        partial void CarFeelStep(float step);partial void CarFeelStart();partial void CarFeelTick(float dt);partial void CarFeelLate(float dt);
        partial void CarFeelReset();partial void CarFeelDispose();partial void CarFeelLoad(Valley.Store s);partial void CarFeelSave(Valley.Store s);
        bool BridgeBarrier(Vector2 p,float r)=>false;bool DriveBarred(Vector2 a,float b,float c)=>false;bool ImpactHandled(Vector2 a,float b,float c)=>false;
        void Recover(){} void Tell(string s,float t=0){} void Layer(){} void Drive10Mark(){} void Drive10Late(float t){} void Drive10Dispose(){}
        void ViewKeys(){} void Untilt(){} void Tilt(){} void SeatLate(){} void ShowHead(){} void ResetSway(){} void ResetSeat(){} void SwayStep(float a,float b,float c){}

        // ---- what the test uses
        public Homecoming(bool coupe){
            touring=coupe;for(int i=0;i<4;i++)rims[i]=new Transform{localPosition=Original(i)};
            Physics.wheels.Clear();CreateChassis();
            for(int i=0;i<4;i++){tires[i].transform.localPosition=(touring?sockets[i]:Original(i))+Vector3.up*.155f;tires[i].radius=touring?.359f:.3837f;}
            CarFeelStart();speed=0;Engage();
            chassis.position=new Vector3(0,.03f,0);chassis.transform.localPosition=chassis.position;
        }
        public void Keys(float gas,float turn,bool hand,int surface,float wet){
            if(!motoring){motoring=true;}
            drive10Forced=surface;rain=wet;Valley.Wet=wet;bankedTime=0;Motor(Step+1e-9f,gas,turn,hand);
        }
        public void Push(float v){chassis.linearVelocity=chassis.rotation*Vector3.forward*v;Drive10Rest();speed=v;}
        public Rigidbody Body=>chassis;
        public (float steer,int gear,float rpm,float load,float omega,float sx,float sy,float fx,float fy,float throttle) Wheel(int i){
            var w=drive10Wheels[i];return(steerDegrees,gear,rpm,w.load,w.omega,w.slip.x,w.slip.y,w.fx,w.fy,throttle);}
    }
}
