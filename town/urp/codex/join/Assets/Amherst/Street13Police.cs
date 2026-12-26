using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using static Amherst.WorldData;

// The wanted level made visible: black and white sedans that come by road, chase,
// ram and box in, officers on foot who arrest, and the way out of it all.
namespace Amherst
{
    public sealed partial class Homecoming
    {
        const int Street13CopCount=6,Street13OfficerCount=4,Street13PoliceType=0;
        const float Street13CopLength=4.6f,Street13CopWidth=1.86f;
        sealed class Street13Cop {
            public bool on,sent;
            public Vector2 map,forward,goal;
            public float speed,travel,repath,stuck,rammed;
            public List<Vector2> route;
            public int next;
            public GameObject go;public Rigidbody body;
            public Vector3 at;public Quaternion turn;
        }
        sealed class Street13Officer {
            public bool on;
            public CastRig rig;public Rag10Body rag;
            public Vector2 map;
            public float heading,phase,clock,arrest,cool,down;
            public int cop,hits;
        }
        readonly Street13Cop[] street13Cops=new Street13Cop[Street13CopCount];
        readonly Street13Officer[] street13Officers=new Street13Officer[Street13OfficerCount];
        readonly List<Material> street13Cloth=new List<Material>();
        Transform street13Root;
        Mesh street13Body,street13Black,street13White;
        Material street13Dark,street13Light,street13Red,street13Blue,street13Dim;
        AudioSource street13Siren;AudioClip street13Wail;
        bool street13Seen,street13Searching,street13Changed;
        float street13Hidden,street13Look_,street13Spawn,street13Alert,street13RoofY=1.5f;
        Vector2 street13LastSeen;

        void Street13PoliceStart(){
            street13Root=new GameObject("Street13 police").transform;
            for(int i=0;i<Street13CopCount;i++){
                var c=street13Cops[i]=new Street13Cop();
                c.go=new GameObject("Street13 police car "+i);
                c.go.transform.SetParent(street13Root,false);
                c.body=c.go.AddComponent<Rigidbody>();c.body.isKinematic=true;c.body.useGravity=false;
                var box=c.go.AddComponent<BoxCollider>();
                box.size=new Vector3(Street13CopWidth,1.17f,Street13CopLength);box.center=new Vector3(0,.87f,0);
                c.go.SetActive(false);
            }
            street13Dark=Street13Paint(new Color(.012f,.012f,.016f),.85f);
            street13Light=Street13Paint(new Color(.82f,.82f,.8f),.85f);
            street13Red=Street13Glow(new Color(1,.04f,.02f),9000);
            street13Blue=Street13Glow(new Color(.03f,.12f,1),9000);
            street13Dim=Street13Paint(new Color(.06f,.06f,.08f),.8f);
            Street13Livery();
            Street13Uniforms();
            Street13SirenStart();
        }
        static Material Street13Glow(Color color,float nits){
            var m=Valley.NewMaterial("LitEmissive");
            if(m!=null){m.SetColor("_BaseColor",color*.3f);LitGlow.Set(m,color*nits);}
            return m;
        }
        // The fleet's sedan with its paint cut out, and the paint again in two colours:
        // white doors and roof, black nose and tail. The fleet draws the rest of the car.
        void Street13Livery(){
            var shell=town.Street13Shell(Street13PoliceType);
            if(shell==null||!shell.isReadable)return;
            var v=shell.vertices;var uv=shell.uv;var t=shell.triangles;
            street13RoofY=shell.bounds.max.y+.06f;
            float paint=float.MaxValue;
            foreach(var p in uv)paint=Mathf.Min(paint,p.x);
            var rest=new List<int>(t.Length);var black=new List<int>();var white=new List<int>();
            for(int i=0;i<t.Length;i+=3){
                int a=t[i],b=t[i+1],c=t[i+2];
                var list=rest;
                if(uv[a].x<paint+1e-4f){
                    var mid=(v[a]+v[b]+v[c])/3;
                    list=Mathf.Abs(mid.z)<1.02f&&mid.y>.45f?white:black;
                }
                list.Add(a);list.Add(b);list.Add(c);
            }
            Mesh Part(List<int> ids,string name){
                var m=new Mesh{vertexBufferTarget=LitMesh.Vertices,indexBufferTarget=LitMesh.Indices,name=name,vertices=v,normals=shell.normals,uv=uv};
                m.SetTriangles(ids,0);m.RecalculateBounds();
                return m;
            }
            street13Body=Part(rest,"Street13 trim");street13Black=Part(black,"Street13 black");street13White=Part(white,"Street13 white");
        }
        void Street13Uniforms(){
            var navy=new Color(.1f,.13f,.26f);
            for(int i=0;i<Street13OfficerCount;i++){
                var o=street13Officers[i]=new Street13Officer();
                int person=i%travelers.Length;
                o.rig=new CastRig(person,street13Root,travelers[person]);
                var skin=o.rig.body.GetComponentInChildren<SkinnedMeshRenderer>(true);
                var set=skin.sharedMaterials;
                for(int k=0;k<set.Length;k++){
                    if(set[k]==null||set[k].name.Contains("head")||set[k].name.Contains("opacity"))continue;
                    var m=new Material(set[k]);
                    if(m.HasProperty("_BaseColor"))m.SetColor("_BaseColor",navy);
                    street13Cloth.Add(m);set[k]=m;
                }
                skin.sharedMaterials=set;
            }
        }
        // Two tones rising and falling, two seconds that join end to end.
        void Street13SirenStart(){
            const int rate=22050;
            var samples=new float[rate*2];
            double phase=0;
            for(int i=0;i<samples.Length;i++){
                double t=(double)i/rate;
                phase+=(770+150*System.Math.Sin(t*System.Math.PI*2))/rate;
                samples[i]=(float)(System.Math.Sin(phase*System.Math.PI*2)*.7+System.Math.Sin(phase*System.Math.PI*6)*.15)*.5f;
            }
            street13Wail=AudioClip.Create("Street13 siren",samples.Length,1,rate,false);
            street13Wail.SetData(samples,0);
            var go=new GameObject("Street13 siren");go.transform.SetParent(street13Root,false);
            street13Siren=go.AddComponent<AudioSource>();
            street13Siren.clip=street13Wail;street13Siren.loop=true;street13Siren.playOnAwake=false;street13Siren.spatialBlend=0;street13Siren.volume=0;
        }
        void Street13PoliceClear(){
            for(int i=0;i<street13Officers.Length;i++)if(street13Officers[i]!=null)Street13Dismiss(street13Officers[i]);
            for(int i=0;i<street13Cops.Length;i++){
                var c=street13Cops[i];
                if(c==null)continue;
                c.on=c.sent=false;c.route=null;
                if(c.go!=null)c.go.SetActive(false);
            }
            if(street13Siren!=null)street13Siren.Stop();
            street13Seen=false;street13Spawn=0;street13Alert=30;street13Hidden=0;
        }
        void Street13PoliceDispose(){
            Street13PoliceClear();
            if(street13Root)Destroy(street13Root.gameObject);
            foreach(var m in street13Cloth)if(m)Destroy(m);
            street13Cloth.Clear();
            Material[] mine={street13Dark,street13Light,street13Red,street13Blue,street13Dim};
            foreach(var m in mine)if(m)Destroy(m);
            if(street13Body)Destroy(street13Body);
            if(street13Black)Destroy(street13Black);
            if(street13White)Destroy(street13White);
            if(street13Wail)Destroy(street13Wail);
        }

        // Traffic stops short of a police car ahead of it (called from DriveCar, TrafficLife.cs).
        float Street13Limit(Neighbor car,float meters){
            foreach(var c in street13Cops){
                if(c==null||!c.on)continue;
                var rel=c.map-car.lane;
                float ahead=Vector2.Dot(rel,car.forward);
                if(ahead<=0||ahead>25||Mathf.Abs(rel.x*car.forward.y-rel.y*car.forward.x)>2.1f)continue;
                float room=Mathf.Max(0,ahead-.5f*(Street13CopLength+BodyLength(car))-1.2f);
                if(room>=meters+car.speed*car.speed/12)continue;
                meters=Mathf.Min(meters,room);car.speed=Mathf.Min(car.speed,Mathf.Sqrt(12*room));car.braking=true;
            }
            return meters;
        }

        bool Street13PoliceWithin(Vector2 at,float metres){
            float r=metres*metres;
            foreach(var c in street13Cops)if(c!=null&&c.on&&(c.map-at).sqrMagnitude<r)return true;
            foreach(var o in street13Officers)if(o!=null&&o.on&&o.rag==null&&(o.map-at).sqrMagnitude<r)return true;
            return false;
        }
        // Nothing but air between, sampled every five metres.
        bool Street13Line(Vector2 from,Vector2 to){
            var d=to-from;
            float length=d.magnitude;
            for(float s=4;s<length-3;s+=5)if(town.InBuilding(from+d*(s/length)))return false;
            return true;
        }
        int Street13Wanted=>street13Stars==0?0:street13Stars<=2?2:street13Stars+1;

        void Street13PoliceTick(float dt){
            if(coop16On&&Coop16Police(dt))return;
            if(street13Stars==0){street13Alert=30;return;}
            int out_=0;
            foreach(var c in street13Cops)if(c.on){
                out_++;
                if((c.map-player).sqrMagnitude>330*330&&!Valley.Visible(c.at,3)){c.on=c.sent=false;c.go.SetActive(false);}
            }
            street13Spawn-=dt;
            if(street13Spawn<=0&&out_<Street13Wanted){street13Spawn=Street13SpawnCop()?1.5f:.25f;}
            Street13Evasion(dt);
            if(street13Stars==0)return;
            bool moved=false,planned=false;
            for(int i=0;i<street13Cops.Length;i++){
                var c=street13Cops[i];
                if(!c.on)continue;
                Street13Drive(c,i,dt,ref planned);
                moved|=c.go.activeSelf;
            }
            Street13PoliceSubmit();
            if(moved)Physics.SyncTransforms();
            for(int i=0;i<street13Officers.Length;i++)if(street13Officers[i].on)Street13Walk(street13Officers[i],dt);
        }
        // Wheels, glass and trim are drawn by the fleet; the two-colour paint in PlayLate.
        void Street13PoliceSubmit(){
            foreach(var c in street13Cops)if(c.on)
                town.passing.Add(new Neighborhood.PassingCar{type=Street13PoliceType,paint=0,travel=c.travel,dent=street13Body,
                    pose=Matrix4x4.TRS(c.at,c.turn,Vector3.one)});
        }
        void Street13Evasion(float dt){
            street13Alert-=dt;
            if((street13Look_-=dt)>0)return;
            const float step=.25f;street13Look_=step;
            bool seen=false,near=false;
            foreach(var c in street13Cops){
                if(!c.on||(c.map-player).sqrMagnitude>Street13Sight*Street13Sight)continue;
                near=true;
                if(Street13Line(c.map,player)){seen=true;break;}
            }
            if(!seen)foreach(var o in street13Officers)
                if(o.on&&o.rag==null&&(o.map-player).sqrMagnitude<60*60&&Street13Line(o.map,player)){seen=true;break;}
            street13Seen=seen;
            if(seen){street13LastSeen=player;street13Searching=false;street13Hidden=0;street13Alert=0;return;}
            bool parkedHidden=!Feet13&&Mathf.Abs(Pace13)<.5f;
            // Until somebody has had a look, give them time to get here.
            if(street13Alert<=0&&(!near||parkedHidden))street13Searching=true;
            if(!street13Searching)return;
            street13Hidden+=step*(parkedHidden?2:1);
            float need=(Street13SearchBase+Street13SearchPerStar*street13Stars)*(street13Changed?.5f:1);
            if(street13Hidden<need)return;
            street13Hidden=0;
            street13Stars--;street13Heat=street13Stars;
            if(street13Stars==0){street13Searching=false;street13Changed=false;Street13PoliceClear();Tell("They lost you",3);}
        }
        // Anywhere on a road, not only at its corners: a long rural road has no node for hundreds of metres.
        // Police need no streamed cell (roads and heights are always loaded), so residency is not asked.
        int street13Dry,street13FarOff,street13Indoors,street13InView,street13Crowded;
        float street13LogAt;
        bool Street13SpawnCop(){
            Street13Cop free=null;
            foreach(var c in street13Cops)if(!c.on){free=c;break;}
            if(free==null){Street13SpawnNote("no free car");return false;}
            // Out of sight 120-250 m away. After three seconds without such a place, look wider,
            // and take one in plain view if it is far enough to pass.
            bool wide=street13Dry>=12;
            float least=street13Searching?160:wide?100:Street13SpawnLeast,most=wide?330:Street13SpawnMost;
            for(int attempt=0;attempt<6;attempt++){
                int serial=++street13Serial;
                var p=player+Direction(Valley.Hash01(serial,613)*Mathf.PI*2)*Mathf.Lerp(least+10,most-20,Valley.Hash01(serial,617));
                var q=data.Pin(p,"Street13").position;
                float d=(q-player).magnitude;
                if(d<least||d>most){street13FarOff++;continue;}
                if(town.InBuilding(q)){street13Indoors++;continue;}
                if((!wide||d<180)&&Valley.Visible(data.World(q,1),3)&&Street13Line(player,q)){street13InView++;continue;}
                bool taken=false;
                foreach(var c in street13Cops)if(c.on&&(c.map-q).sqrMagnitude<100)taken=true;
                if(taken){street13Crowded++;continue;}
                street13Dry=0;
                free.on=true;free.sent=false;free.map=q;free.speed=8;free.travel=free.stuck=free.rammed=free.repath=0;free.route=null;
                free.goal=street13LastSeen;
                free.forward=(player-q).normalized;
                Street13Plan(free);
                if(free.route!=null&&free.route.Count>1&&(free.route[1]-q).sqrMagnitude>.01f)free.forward=(free.route[1]-q).normalized;
                Street13Place(free);
                return true;
            }
            street13Dry++;
            Street13SpawnNote("no place");
            return false;
        }
        // Probe runs only, at most one line in five seconds: why nothing was spawned.
        void Street13SpawnNote(string why){
            if(!street13Probing||Time.unscaledTime<street13LogAt)return;
            street13LogAt=Time.unscaledTime+5;
            Debug.Log($"AMHERST street13 spawn failed: {why}; distance {street13FarOff}, building {street13Indoors}, in view {street13InView}, taken {street13Crowded}; player ({player.x:F0},{player.y:F0})");
            street13FarOff=street13Indoors=street13InView=street13Crowded=0;
        }
        void Street13Plan(Street13Cop c){
            c.repath=2.5f+Valley.Hash01(++street13Serial,619);
            c.route=data.Route(c.map,data.Pin(c.goal,"Street13"));
            c.next=0;
        }
        void Street13Place(Street13Cop c){
            float facing=Heading(c.forward);
            c.at=data.spans.Position(c.map,null,.012f);
            c.turn=data.spans.Rotation(c.map,facing,null);
            bool close=(c.map-player).sqrMagnitude<45*45;
            c.go.transform.SetPositionAndRotation(c.at,c.turn);
            if(c.go.activeSelf!=close)c.go.SetActive(close);
            if(close){c.body.position=c.at;c.body.rotation=c.turn;}
        }
        void Street13Drive(Street13Cop c,int index,float dt,ref bool planned){
            float d=(player-c.map).magnitude;
            if(street13Searching){
                // Looking: to where they were last seen, then round about it.
                if((c.goal-c.map).sqrMagnitude<20*20||(c.goal-street13LastSeen).sqrMagnitude>150*150){
                    int serial=++street13Serial;
                    c.goal=street13LastSeen+Direction(Valley.Hash01(serial,631)*Mathf.PI*2)*(30+90*Valley.Hash01(serial,641));
                    c.repath=0;
                }
            }else c.goal=street13Seen?player:street13LastSeen;
            c.repath-=dt;c.rammed-=dt;
            if(c.repath<=0&&!planned){planned=true;Street13Plan(c);}
            while(c.route!=null&&c.next<c.route.Count&&(c.route[c.next]-c.map).sqrMagnitude<5*5)c.next++;
            bool direct=!street13Searching&&d<(c.route==null||c.next>=c.route.Count?60:28)&&Street13Line(c.map,player);
            bool ram=direct&&!Feet13&&street13Stars>=3;
            var target=direct?player:c.route!=null&&c.next<c.route.Count?c.route[c.next]:c.goal;
            var ahead=Direction(heading);
            if(ram&&d>7){
                // Each takes a side, so that together they close the way.
                var side=new Vector2(-ahead.y,ahead.x);
                target+=(index%4==0?-ahead*4:index%4==1?ahead*8:index%4==2?side*4:-side*4)+ahead*Mathf.Clamp(Pace13*.6f,-4,12);
            }
            float want=Street13CopSpeed+Street13CopSpeedPerStar*street13Stars;
            if(street13Searching)want*=.6f;
            else if(direct&&!ram)want=Mathf.Min(want,Mathf.Max(0,(d-(Feet13?11:9))*.9f));
            if(c.sent)want=0;
            var to=target-c.map;
            float facing=Heading(c.forward),turn=to.sqrMagnitude>.04f?Angle(facing,Heading(to)):0;
            if(Mathf.Abs(turn)>.8f)want=Mathf.Min(want,6);
            c.speed=Mathf.MoveTowards(c.speed,want,(want<c.speed?24:9)*dt);
            if(c.speed>.3f){float rate=Mathf.Lerp(3.6f,1.8f,c.speed/28)*dt;facing+=Mathf.Clamp(turn,-rate,rate);}
            c.forward=Direction(facing);
            // Not through each other.
            foreach(var o in street13Cops){
                if(o==c||!o.on)continue;
                var rel=o.map-c.map;
                if(rel.sqrMagnitude<30&&Vector2.Dot(rel,c.forward)>0&&Mathf.Abs(rel.x*c.forward.y-rel.y*c.forward.x)<1.9f)
                    c.speed=Mathf.Min(c.speed,o.speed*.7f);
            }
            if(!Feet13){
                var box=chassis.GetComponent<BoxCollider>();
                float gap=BoxGap(c.map,c.forward,Street13CopLength,Street13CopWidth,player,ahead,box.size.z,box.size.x,out var normal);
                if(gap<.2f){
                    // Driving into them is a crime; their driving into us is not.
                    if(Vector2.Dot(ahead*Pace13,-normal)>4&&c.rammed<=0){c.rammed=3;Street13Crime(Street13HeatRam,2);}
                    if(gap<-.05f)c.speed=Mathf.Min(c.speed,1);
                }
            }else if(d<3.2f&&Vector2.Dot(player-c.map,c.forward)>0)c.speed=0;
            var next=c.map+c.forward*(c.speed*dt);
            if(c.speed>.1f&&town.InBuilding(next+c.forward*2.4f)){c.speed=0;next=c.map-c.forward*(2*dt);c.repath=Mathf.Min(c.repath,.3f);}
            c.travel+=(next-c.map).magnitude;
            c.map=next;
            c.stuck=c.speed<.5f&&d>30&&!c.sent?c.stuck+dt:0;
            if(c.stuck>5&&!Valley.Visible(c.at,3)){c.on=false;c.go.SetActive(false);return;}
            Street13Place(c);
            if(!c.sent&&Feet13&&c.speed<2&&d<Street13ExitReach&&!street13Searching)Street13Deploy(c,index);
        }
        void Street13Deploy(Street13Cop c,int index){
            foreach(var o in street13Officers){
                if(o.on)continue;
                var side=new Vector2(-c.forward.y,c.forward.x);
                var at=c.map-side*1.7f;
                if(town.InBuilding(at))at=c.map+side*1.7f;
                o.on=true;o.cop=index;o.map=at;o.heading=Heading(player-at);o.phase=o.clock=o.arrest=o.cool=o.down=0;o.hits=0;
                o.rig.body.gameObject.SetActive(true);
                c.sent=true;
                Street13Stand(o,0);
                return;
            }
        }
        void Street13Dismiss(Street13Officer o){
            if(!o.on)return;
            if(o.rag!=null){Rag10End(o.rag);o.rag=null;}
            o.on=false;
            if(o.rig!=null&&o.rig.body!=null)o.rig.body.gameObject.SetActive(false);
            var c=street13Cops[o.cop];
            if(c!=null)c.sent=false;
        }
        void Street13Stand(Street13Officer o,float moved){
            var rig=o.rig;
            rig.body.localScale=Vector3.one;
            rig.body.SetPositionAndRotation(data.spans.Position(o.map,null,town.WalkLift(o.map)+.009f),Quaternion.Euler(0,o.heading*Mathf.Rad2Deg,0));
            if(moved>0){o.phase=Mathf.Repeat(o.phase+moved/2.4f,1);rig.run.Apply(rig.joints,o.phase);}
            else rig.idle.Apply(rig.joints,o.clock/rig.idle.duration);
        }
        void Street13Walk(Street13Officer o,float dt){
            o.clock+=dt;o.cool-=dt;
            if(o.rag!=null){
                o.down+=dt;o.arrest=0;
                if(!o.rag.used){o.rag=null;return;}
                var hips=o.rag.rising?o.rag.doll.hips.position:o.rag.doll.now[0];
                o.map=new Vector2(hips.x,-hips.z);
                if(!o.rag.rising&&o.down>5)Rag10Rise(o.rag);
                else if(o.rag.rising&&Rag10Risen(o.rag)){o.heading=o.rag.yaw*Mathf.Deg2Rad;Rag10End(o.rag);o.rag=null;o.hits=0;}
                return;
            }
            var to=player-o.map;
            float d=to.magnitude,moved=0;
            if(!Feet13&&d<2.4f&&Mathf.Abs(Pace13)>4){
                Street13Floor(o,Valley.PlayerForward*Pace13);
                Street13Crime(Street13HeatOfficer,2);
                return;
            }
            if(d>40||!Feet13&&d>20){Street13Dismiss(o);return;}
            if(d>.01f)o.heading=FolkTurn(o.heading,Heading(to),8*dt);
            if(d>1.1f){
                float step=Mathf.Min(d-1.05f,Street13OfficerRun*dt);
                var dir=to/d;
                var next=o.map+dir*step;
                // Round a corner of whatever is in the way.
                for(int k=1;k<4&&town.InBuilding(next);k++)next=o.map+Direction(Heading(dir)+(k==1?1.1f:k==2?-1.1f:1.9f))*step;
                if(!town.InBuilding(next)){moved=(next-o.map).magnitude;o.map=next;}
            }
            Street13Stand(o,moved);
            if(Feet13&&d<=Street13ArrestReach){
                o.arrest+=dt;
                if(street13Stars>=3&&o.cool<=0&&!Move10Limp){o.cool=1.5f;Street13Hurt(Street13OfficerPunch);}
                if(o.arrest>=Street13ArrestTime)Street13Begin(2);
            }else o.arrest=0;
        }
        bool Street13PunchOfficer(Vector2 dir,bool finisher){
            float reach=Street13PunchReach+(street13Bat?.4f:0);
            foreach(var o in street13Officers){
                if(o==null||!o.on||o.rag!=null)continue;
                var rel=o.map-player;
                if(rel.sqrMagnitude>reach*reach||Vector2.Dot(rel.normalized,dir)<.2f)continue;
                o.hits++;o.arrest=0;
                Street13Thump(o.map);
                if(finisher||o.hits>=3)Street13Floor(o,new Vector3(dir.x,0,-dir.y)*3);
                Street13Crime(Street13HeatOfficer,2);
                return true;
            }
            return false;
        }
        void Street13Floor(Street13Officer o,Vector3 push){
            if(!Rag10On)return;
            int female=System.Array.IndexOf(street13Officers,o)%travelers.Length==1?1:0;
            o.rag=Rag10Start(o.rig,female,push+Vector3.up,default,default);
            o.down=0;
        }

        void Street13PoliceLate(float dt){
            float nearest=1e9f;
            bool flash=Mathf.Repeat(Valley.Time*3.2f,1)<.5f;
            foreach(var c in street13Cops){
                if(c==null||!c.on)continue;
                nearest=Mathf.Min(nearest,(c.map-player).magnitude);
                if(!Valley.Visible(c.at+Vector3.up,3.5f))continue;
                var pose=Matrix4x4.TRS(c.at,c.turn,Vector3.one);
                Street13Put(street13Black,street13Dark,pose);
                Street13Put(street13White,street13Light,pose);
                Street13Put(street13BoxMesh,street13Dim,pose*Matrix4x4.TRS(new Vector3(0,street13RoofY,-.1f),Quaternion.identity,new Vector3(1.1f,.06f,.3f)));
                Street13Put(street13BoxMesh,flash?street13Red:street13Dim,pose*Matrix4x4.TRS(new Vector3(-.32f,street13RoofY+.09f,-.1f),Quaternion.identity,new Vector3(.42f,.12f,.24f)));
                Street13Put(street13BoxMesh,flash?street13Dim:street13Blue,pose*Matrix4x4.TRS(new Vector3(.32f,street13RoofY+.09f,-.1f),Quaternion.identity,new Vector3(.42f,.12f,.24f)));
            }
            // Caps.
            foreach(var o in street13Officers){
                if(o==null||!o.on||o.rag!=null)continue;
                var head=o.rig.head.position;
                if(!Valley.Visible(head,.5f))continue;
                var look=Quaternion.Euler(0,o.heading*Mathf.Rad2Deg,0);
                Street13Put(street13BoxMesh,street13Dark,Matrix4x4.TRS(head+Vector3.up*.19f,look,new Vector3(.19f,.08f,.21f)));
                Street13Put(street13BoxMesh,street13Dark,Matrix4x4.TRS(head+Vector3.up*.16f+look*Vector3.forward*.13f,look,new Vector3(.16f,.015f,.09f)));
            }
            if(street13Siren==null)return;
            float loud=Valley.Muted||nearest>250||street13Outcome!=0?0:.32f/(1+nearest/35);
            street13Siren.volume=loud*MixBus.AmbienceVolume;
            if(loud>0&&!street13Siren.isPlaying)street13Siren.Play();
            else if(loud<=0&&street13Siren.isPlaying)street13Siren.Stop();
        }
        static void Street13Put(Mesh mesh,Material material,Matrix4x4 pose){
            if(mesh==null||material==null)return;
            Graphics.RenderMesh(new RenderParams(material){receiveShadows=true,shadowCastingMode=ShadowCastingMode.On},mesh,0,pose);
        }
    }
}
