// A small stand-in for the parts of Unity that today's car code uses, so that the unchanged files in ../../reference compile and run
// here. Written for this test only; it is not Unity code. INFERRED, because no source of ours says it: how WheelCollider turns its
// numbers into a spring force, and the order in which the engine integrates the body (see Physics.Simulate).
using System;
using System.Collections.Generic;

namespace UnityEngine {
    public struct Vector2 {
        public float x,y;
        public Vector2(float x,float y){this.x=x;this.y=y;}
        public static Vector2 operator+(Vector2 a,Vector2 b)=>new Vector2(a.x+b.x,a.y+b.y);
        public static Vector2 operator-(Vector2 a,Vector2 b)=>new Vector2(a.x-b.x,a.y-b.y);
        public static Vector2 operator*(Vector2 a,float k)=>new Vector2(a.x*k,a.y*k);
        public float sqrMagnitude=>x*x+y*y;
    }
    public struct Vector3 {
        public float x,y,z;
        public Vector3(float x,float y,float z){this.x=x;this.y=y;this.z=z;}
        public static Vector3 operator+(Vector3 a,Vector3 b)=>new Vector3(a.x+b.x,a.y+b.y,a.z+b.z);
        public static Vector3 operator-(Vector3 a,Vector3 b)=>new Vector3(a.x-b.x,a.y-b.y,a.z-b.z);
        public static Vector3 operator-(Vector3 a)=>new Vector3(-a.x,-a.y,-a.z);
        public static Vector3 operator*(Vector3 a,float k)=>new Vector3(a.x*k,a.y*k,a.z*k);
        public static Vector3 operator*(float k,Vector3 a)=>new Vector3(a.x*k,a.y*k,a.z*k);
        public static Vector3 operator/(Vector3 a,float k)=>new Vector3(a.x/k,a.y/k,a.z/k);
        public static readonly Vector3 zero=default,up=new Vector3(0,1,0),forward=new Vector3(0,0,1),right=new Vector3(1,0,0);
        public static float Dot(Vector3 a,Vector3 b)=>a.x*b.x+a.y*b.y+a.z*b.z;
        public static Vector3 Cross(Vector3 a,Vector3 b)=>new Vector3(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);
        public float sqrMagnitude=>x*x+y*y+z*z;
        public float magnitude=>MathF.Sqrt(x*x+y*y+z*z);
        public Vector3 normalized{get{float m=magnitude;return m>1e-5f?this/m:zero;}}
        public static Vector3 ProjectOnPlane(Vector3 v,Vector3 n){float s=Dot(n,n);if(s<1e-15f)return v;float d=Dot(v,n);return new Vector3(v.x-n.x*d/s,v.y-n.y*d/s,v.z-n.z*d/s);}
    }
    public struct Quaternion {
        public float x,y,z,w;
        public Quaternion(float x,float y,float z,float w){this.x=x;this.y=y;this.z=z;this.w=w;}
        public static readonly Quaternion identity=new Quaternion(0,0,0,1);
        public static Quaternion operator*(Quaternion a,Quaternion b)=>new Quaternion(
            a.w*b.x+a.x*b.w+a.y*b.z-a.z*b.y,a.w*b.y+a.y*b.w+a.z*b.x-a.x*b.z,a.w*b.z+a.z*b.w+a.x*b.y-a.y*b.x,a.w*b.w-a.x*b.x-a.y*b.y-a.z*b.z);
        public static Vector3 operator*(Quaternion q,Vector3 v){
            float x=q.x*2,y=q.y*2,z=q.z*2,xx=q.x*x,yy=q.y*y,zz=q.z*z,xy=q.x*y,xz=q.x*z,yz=q.y*z,wx=q.w*x,wy=q.w*y,wz=q.w*z;
            return new Vector3((1-(yy+zz))*v.x+(xy-wz)*v.y+(xz+wy)*v.z,(xy+wz)*v.x+(1-(xx+zz))*v.y+(yz-wx)*v.z,(xz-wy)*v.x+(yz+wx)*v.y+(1-(xx+yy))*v.z);
        }
        public static Quaternion Inverse(Quaternion q)=>new Quaternion(-q.x,-q.y,-q.z,q.w);
        public static Quaternion AngleAxis(float degrees,Vector3 axis){float h=degrees*Mathf.Deg2Rad*.5f,s=MathF.Sin(h);axis=axis.normalized;return new Quaternion(axis.x*s,axis.y*s,axis.z*s,MathF.Cos(h));}
        public static Quaternion Euler(float x,float y,float z)=>AngleAxis(y,Vector3.up)*AngleAxis(x,Vector3.right)*AngleAxis(z,Vector3.forward);
        public Quaternion Normalized(){float m=MathF.Sqrt(x*x+y*y+z*z+w*w);return new Quaternion(x/m,y/m,z/m,w/m);}
    }
    public static class Mathf {
        public const float PI=(float)Math.PI,Deg2Rad=PI*2f/360f,Rad2Deg=1f/Deg2Rad;
        public static float Abs(float a)=>Math.Abs(a);
        public static float Min(float a,float b)=>a<b?a:b;
        public static float Max(float a,float b)=>a>b?a:b;
        public static int Min(int a,int b)=>a<b?a:b;
        public static int Max(int a,int b)=>a>b?a:b;
        public static float Clamp(float v,float a,float b)=>v<a?a:v>b?b:v;
        public static float Clamp01(float v)=>v<0?0:v>1?1:v;
        public static float Lerp(float a,float b,float t)=>a+(b-a)*Clamp01(t);
        public static float InverseLerp(float a,float b,float v)=>a!=b?Clamp01((v-a)/(b-a)):0;
        public static float SmoothStep(float a,float b,float t){t=Clamp01(t);t=-2*t*t*t+3*t*t;return b*t+a*(1-t);}
        public static float MoveTowards(float a,float b,float d)=>Abs(b-a)<=d?b:a+Sign(b-a)*d;
        public static float Sign(float a)=>a>=0?1:-1;
        public static float Sqrt(float a)=>(float)Math.Sqrt(a);
        public static float Exp(float a)=>(float)Math.Exp(a);
        public static float Sin(float a)=>(float)Math.Sin(a);
        public static float Cos(float a)=>(float)Math.Cos(a);
        public static float Tan(float a)=>(float)Math.Tan(a);
        public static float Atan(float a)=>(float)Math.Atan(a);
        public static float Atan2(float a,float b)=>(float)Math.Atan2(a,b);
    }
    public struct Color32 { public byte r,g,b,a; }
    public static class Debug { public static void Log(object s){} }
    public class Transform {
        public GameObject gameObject;public Transform parent;public Vector3 localPosition;public Quaternion localRotation=Quaternion.identity;
        public void SetParent(Transform p,bool stays){parent=p;}
        public Quaternion rotation=>parent==null?localRotation:parent.rotation*localRotation;
        public Vector3 position=>parent==null?localPosition:parent.position+parent.rotation*localPosition;
        public Vector3 forward=>rotation*Vector3.forward;
        public Vector3 up=>rotation*Vector3.up;
        public void SetPositionAndRotation(Vector3 p,Quaternion q){localPosition=p;localRotation=q;var b=gameObject?.GetComponent<Rigidbody>();if(b!=null){b.position=p;b.rotation=q;}}
        public Vector3 InverseTransformPoint(Vector3 p)=>Quaternion.Inverse(rotation)*(p-position);
    }
    public class Component { public GameObject gameObject;public Transform transform=>gameObject.transform;public T GetComponent<T>() where T:Component=>gameObject.GetComponent<T>(); }
    public class GameObject {
        public readonly Transform transform;readonly List<Component> parts=new List<Component>();
        public GameObject(string name){transform=new Transform{gameObject=this};}
        public T AddComponent<T>() where T:Component,new(){var c=new T{gameObject=this};parts.Add(c);if(c is Rigidbody b)Physics.body=b;if(c is WheelCollider w)Physics.wheels.Add(w);return c;}
        public T GetComponent<T>() where T:Component{foreach(var p in parts)if(p is T t)return t;return null;}
        public void SetActive(bool on){}
    }
    public class Collider:Component { public Rigidbody attachedRigidbody; }
    public class BoxCollider:Collider { public Vector3 center,size; }
    public enum ForceMode { Force,Acceleration }
    public enum SimulationMode { Script }
    public class Rigidbody:Component {
        public bool isKinematic;public float mass,angularDamping,linearDamping,maxAngularVelocity=7;
        public Vector3 centerOfMass,inertiaTensor,linearVelocity,angularVelocity,position,force,torque,spin;public Quaternion rotation=Quaternion.identity;
        public Vector3 worldCenterOfMass=>position+rotation*centerOfMass;
        public Vector3 GetPointVelocity(Vector3 p)=>linearVelocity+Vector3.Cross(angularVelocity,p-worldCenterOfMass);
        public void AddForce(Vector3 f,ForceMode mode=ForceMode.Force){force+=f;}
        public void AddForceAtPosition(Vector3 f,Vector3 p){force+=f;torque+=Vector3.Cross(p-worldCenterOfMass,f);}
        public void AddTorque(Vector3 t,ForceMode mode){if(mode==ForceMode.Acceleration)spin+=t;else torque+=t;}
    }
    public struct JointSpring { public float spring,damper,targetPosition; }
    public struct WheelFrictionCurve { public float extremumSlip,extremumValue,asymptoteSlip,asymptoteValue,stiffness; }
    public struct WheelHit { public Collider collider;public Vector3 point,normal,forwardDir,sidewaysDir;public float force,forwardSlip,sidewaysSlip; }
    public class WheelCollider:Collider {
        public float radius,mass,wheelDampingRate,suspensionDistance,forceAppPointDistance,steerAngle,motorTorque,brakeTorque,rotationSpeed,rpm;
        public JointSpring suspensionSpring;public WheelFrictionCurve forwardFriction,sidewaysFriction;
        internal WheelHit hit;internal bool isGrounded;internal float last=float.NaN;
        public void ConfigureVehicleSubsteps(float s,int below,int above){}
        public bool GetGroundHit(out WheelHit h){h=hit;return isGrounded;}
    }
    public static class Physics {
        public static SimulationMode simulationMode;public static readonly Vector3 gravity=new Vector3(0,-9.81f,0);
        internal static Rigidbody body;internal static readonly List<WheelCollider> wheels=new List<WheelCollider>();
        static readonly Collider road=new Collider();
        public static Func<float,float,(float height,Vector3 normal)> ground=(x,z)=>(0,Vector3.up);
        public static void SyncTransforms(){}
        // Spring force first, from the pose before the step; then velocities; then the pose (semi-implicit Euler, as rigid body
        // engines do it). Rest length = targetPosition x suspensionDistance: with the numbers of the car this puts the wheels .154 m
        // below their sockets, and Handling.cs hangs the sockets .155 m above the wheels.
        public static void Simulate(float dt){
            var b=body;var up=b.rotation*Vector3.up;
            foreach(var w in wheels){
                var top=w.transform.position;
                // Ray down the strut to the plane under the wheel.
                var g=ground(top.x,top.z);var foot=new Vector3(top.x,g.height,top.z);
                float along=Vector3.Dot(top-foot,g.normal)/MathF.Max(.05f,Vector3.Dot(up,g.normal));
                float ext=along-w.radius;
                if(ext>w.suspensionDistance){w.isGrounded=false;w.hit=default;w.last=float.NaN;continue;}
                float speed=float.IsNaN(w.last)?0:(w.last-ext)/dt;w.last=ext;
                float f=w.suspensionSpring.spring*(w.suspensionSpring.targetPosition*w.suspensionDistance-ext)+w.suspensionSpring.damper*speed;
                if(ext<0)f+=w.suspensionSpring.spring*9*-ext;                    // bump stop
                if(f<0)f=0;
                w.isGrounded=true;w.hit=new WheelHit{collider=road,point=top-up*along,normal=g.normal,force=f};
                b.AddForceAtPosition(g.normal*f,w.hit.point+up*w.forceAppPointDistance);
            }
            b.linearVelocity+=(b.force/b.mass+gravity)*dt;b.linearVelocity*=MathF.Max(0,1-b.linearDamping*dt);
            var t=Quaternion.Inverse(b.rotation)*b.torque;t=new Vector3(t.x/b.inertiaTensor.x,t.y/b.inertiaTensor.y,t.z/b.inertiaTensor.z);
            b.angularVelocity+=(b.rotation*t+b.spin)*dt;b.angularVelocity*=MathF.Max(0,1-b.angularDamping*dt);
            float m=b.angularVelocity.magnitude;if(m>b.maxAngularVelocity)b.angularVelocity*=b.maxAngularVelocity/m;
            var c=b.worldCenterOfMass+b.linearVelocity*dt;var s=b.angularVelocity*dt;var q=b.rotation;
            var d=new Quaternion(s.x,s.y,s.z,0)*q;q=new Quaternion(q.x+d.x*.5f,q.y+d.y*.5f,q.z+d.z*.5f,q.w+d.w*.5f).Normalized();
            b.rotation=q;b.position=c-q*b.centerOfMass;b.force=b.torque=b.spin=Vector3.zero;
            b.transform.localPosition=b.position;b.transform.localRotation=q;
        }
    }
}
