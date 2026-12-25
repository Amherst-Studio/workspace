using UnityEngine;

namespace Amherst {
    // Carfeel: an engine and an automatic gearbox over the stock torque law. The game still
    // decides how much drive the car has at a given speed; the gearbox shapes it (engine curve,
    // a short cut on each shift, a soft clutch from rest) and replaces the coasting brake with
    // rpm-dependent engine braking. Service brake, handbrake and tyres are left alone.
    public sealed partial class Homecoming {
        sealed class GearSet {
            public float idle,redline,cruiseUp,cut,peak,peakAt,fall,launch;
            public float[] top;   // road speed (m/s) at the redline, per forward gear
            public float reverse;
        }
        // Coupe: six long gears, broad and relaxed. Valley GT: seven closer gears, revvier, quicker shifts.
        static readonly GearSet coupeGears=new GearSet{idle=780,redline=6500,cruiseUp=2500,cut=.17f,
            peak=1.09f,peakAt=.62f,fall=.55f,launch=.82f,top=new[]{16.5f,25f,33f,40f,47f,55f},reverse=13};
        static readonly GearSet gtGears=new GearSet{idle=950,redline=7600,cruiseUp=3000,cut=.11f,
            peak=1.13f,peakAt=.72f,fall=.78f,launch=.80f,top=new[]{16.5f,24.5f,31.5f,37.5f,43f,49f,56f},reverse=13};
        const float ShiftGap=1.5f;
        GearSet Gears=>touring?coupeGears:gtGears;
        int gear=1,shifts;
        float rpm=780,shiftAge=9,shiftCut,demand;
        bool feelReady;
        long feelTicks;int feelFrames;

        static float Curve(GearSet set,float revs){
            float x=revs/set.redline-set.peakAt;
            return Mathf.Max(.8f,set.peak-set.fall*x*x);
        }
        void GearboxStep(float step,float u,float pedal,bool brakes){
            var set=Gears;
            float v=Mathf.Abs(u),press=Mathf.Abs(pedal);
            gear=Mathf.Min(gear,set.top.Length);
            shiftAge+=step;shiftCut=Mathf.Max(0,shiftCut-step);
            // The box listens to a settled pedal, so feathering the key does not make it hunt.
            demand=Mathf.MoveTowards(demand,brakes?0:Mathf.Clamp01(pedal),step*(pedal>demand?1.7f:.9f));
            bool backward=u<-.3f||(v<1&&pedal<-.05f);
            if(backward){gear=-1;}
            else if(v<1||gear<1){
                // At a standstill the box simply waits in first: not a shift.
                if(gear!=1&&v<1)gear=1;
                else if(gear<1)gear=1;
            }else if(shiftAge>=ShiftGap){
                float drive=demand;
                float up=Mathf.Lerp(set.cruiseUp,set.redline*.91f,drive);
                float now=set.redline*v/set.top[gear-1];
                if(!brakes&&pedal>.1f&&gear<set.top.Length&&now>up){
                    gear++;shiftAge=0;shiftCut=set.cut;shifts++;
                }else if(gear>1&&now<(brakes?set.redline*.43f:Mathf.Lerp(set.idle*2.3f,set.redline*.47f,drive))){
                    // Coming down, take as many gears as keep the revs comfortable.
                    int want=gear;
                    float ceiling=Mathf.Lerp(set.redline*.6f,set.redline*.86f,drive);
                    while(want>1&&set.redline*v/set.top[want-2]<ceiling){
                        want--;
                        if(set.redline*v/set.top[want-1]>set.idle*2.6f)break;
                    }
                    if(want!=gear){gear=want;shiftAge=0;shiftCut=set.cut*.7f;shifts++;}
                }
            }
            float ratio=gear<0?set.reverse:set.top[Mathf.Max(1,gear)-1];
            float target=Mathf.Max(set.idle,set.redline*v/ratio);
            // Slipping clutch from rest, and a free rev under handbrake.
            if((gear==1||gear<0)&&!brakes)target=Mathf.Max(target,set.idle+press*(set.redline*.36f-set.idle));
            target=Mathf.Min(target,set.redline);
            rpm=Mathf.Clamp(Mathf.Lerp(rpm,target,1-Mathf.Exp(-step*14)),set.idle,set.redline);
        }
        void PublishEngine(float pedal,bool brakes){
            bool off=walking;
            Valley.Rpm=off?0:rpm;Valley.Gear=off?0:gear;
            Valley.Throttle=off?0:pedal;
            Valley.Load=off||brakes?0:Mathf.Abs(pedal)*(shiftCut>0?.2f:1);
            Valley.Steer=steering;Valley.Braking=braking;
        }

        partial void CarFeelStart(){
            Valley.EngineOwned=true;
            rpm=Gears.idle;gear=1;shiftAge=9;shiftCut=0;feelReady=true;
            ResetSway();ResetSeat();
            Debug.Log($"AMHERST carfeel ready: {coupeGears.top.Length} coupe gears, {gtGears.top.Length} GT gears, 3 views, look back Q");
        }
        partial void CarFeelLoad(Valley.Store s){cockpit=s.GetBool("carfeel.cockpit");}
        partial void CarFeelSave(Valley.Store s){s.SetBool("carfeel.cockpit",cockpit);}
        partial void CarFeelTorque(float gas,float forwardSpeed,bool handbrake,ref float torque,ref float brake){
            if(!feelReady)return;
            var set=Gears;
            float v=Mathf.Abs(forwardSpeed);
            if(torque>0&&gear>0){
                float pull=Curve(set,rpm);
                pull*=Mathf.Lerp(set.launch,1,Mathf.Clamp01(v/7));
                if(shiftCut>0)pull*=.3f;
                torque*=pull;
            }
            // Lift-off: the engine holds the car back harder the faster it spins.
            if(gas==0&&!handbrake&&v>=.5f)
                brake=Mathf.Lerp(58,190,Mathf.InverseLerp(set.idle,set.redline*.85f,rpm));
        }
        partial void CarFeelStep(float step){
            if(!feelReady)return;
            long began=System.Diagnostics.Stopwatch.GetTimestamp();
            float u=Vector3.Dot(chassis.linearVelocity,chassis.rotation*Vector3.forward);
            GearboxStep(step,u,throttle,braking);
            PublishEngine(throttle,braking);
            SwayStep(step,u,chassis.angularVelocity.y);
            feelTicks+=System.Diagnostics.Stopwatch.GetTimestamp()-began;
        }
        partial void CarFeelTick(float dt){
            if(!feelReady)return;
            long began=System.Diagnostics.Stopwatch.GetTimestamp();
            ViewKeys();
            Untilt();
            if(!motoring){
                float pedal=cruise&&!walking?.3f:0;
                float u=walking?0:speed;
                GearboxStep(dt,u,pedal,braking&&cruise);
                PublishEngine(pedal,false);
                float turning=0;
                if(dt>0){turning=Angle(swayHeading,heading)/dt;swayHeading=heading;}
                for(float left=dt;left>0;left-=.01f){
                    float s=Mathf.Min(.01f,left);
                    SwayStep(s,u,cruise?Mathf.Clamp(turning,-1.5f,1.5f):0);
                }
            }else swayHeading=heading;
            feelFrames++;
            feelTicks+=System.Diagnostics.Stopwatch.GetTimestamp()-began;
        }
        partial void CarFeelLate(float dt){
            if(!feelReady)return;
            long began=System.Diagnostics.Stopwatch.GetTimestamp();
            Tilt();
            SeatLate();
            Drive10Late(dt);
            feelTicks+=System.Diagnostics.Stopwatch.GetTimestamp()-began;
        }
        partial void CarFeelReset(){
            if(!feelReady)return;
            ResetSway();ResetSeat();
            gear=1;rpm=Gears.idle;shiftAge=9;shiftCut=0;
            PublishEngine(0,false);
        }
        partial void CarFeelDispose(){
            feelReady=false;Valley.EngineOwned=false;
            ShowHead();
            Drive10Dispose();
        }
    }
}
