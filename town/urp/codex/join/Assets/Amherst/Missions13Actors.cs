using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using A13=Amherst.Activities;
using Object=UnityEngine.Object;

// The people, vehicles and things of the activities, and the vehicle the player borrows.
// People are the twelve Folk9 bodies, tinted and given hats and bundles to match their
// "look"; things are simple shapes; vehicles are the closest traffic fleet shape.
namespace Amherst
{
    public sealed partial class Homecoming
    {
        sealed class Missions13Body {
            public GameObject root;
            public CastRig rig;
            public Folk9Body skeleton;
            public Folk9Library.Set clips;
            public float clock,phase,move;
            public readonly List<Material> own=new List<Material>();
        }
        sealed class Missions13Actor {
            public bool here,aboard,arrived,down,snap,settled;
            public A13.Stuff kind;
            public string model="",name="";
            public A13.Order order;
            public Missions13Body body;
            public Vector2 at,target;
            public float facing,endFacing,pace=1,speed,wait,stuck,lift,liftIn,travel;
            public List<Vector2> path;
            public int pathAt,trailAt,shape,paint,id;
        }
        readonly Missions13Actor[] missions13Actors=new Missions13Actor[A13.Book.MaxActors];
        readonly List<Missions13Actor> missions13Leaving=new List<Missions13Actor>(32);
        Missions13Actor[] missions13Givers;
        readonly Folk9Pose missions13Pose=new Folk9Pose();
        readonly Vector2[] missions13Trail=new Vector2[256];
        int missions13TrailCount;
        Transform missions13Root;
        readonly Dictionary<int,Material> missions13Inks=new Dictionary<int,Material>();
        Mesh missions13Cube,missions13Ball,missions13Can;
        float missions13Haste=1,missions13GiverClock;

        // The borrowed vehicle: which actor, its Book kind and the fleet shape drawn over the coupe.
        int missions13LoanActor=-1,missions13LoanKind,missions13LoanShape;
        bool missions13Lent,missions13LoanDone;
        Vector2 missions13Own;
        float missions13OwnHeading;
        readonly List<Renderer> missions13Hidden=new List<Renderer>(64);

        void Missions13ActorsStart(){
            missions13Root=new GameObject("Activity cast").transform;
            for(int k=0;k<missions13Actors.Length;k++)missions13Actors[k]=new Missions13Actor{id=k};
            missions13Givers=new Missions13Actor[missions13Book.Activities.Length];
            missions13Cube=Missions13Shape(PrimitiveType.Cube);
            missions13Ball=Missions13Shape(PrimitiveType.Sphere);
            missions13Can=Missions13Shape(PrimitiveType.Cylinder);
        }
        static Mesh Missions13Shape(PrimitiveType type){
            var made=GameObject.CreatePrimitive(type);
            var mesh=made.GetComponent<MeshFilter>().sharedMesh;
            made.GetComponent<Collider>().enabled=false;
            Object.Destroy(made);
            return mesh;
        }
        Material Missions13Ink(Color c,bool glow=false){
            var c32=(Color32)c;
            int key=c32.r|c32.g<<8|c32.b<<16|(glow?1:0)<<24;
            if(missions13Inks.TryGetValue(key,out var m))return m;
            m=Valley.NewMaterial(glow?"LitEmissive":"Lit");
            m.SetColor("_BaseColor",c);m.SetFloat("_Smoothness",.2f);
            if(glow)LitGlow.Set(m,c*900);
            missions13Inks[key]=m;return m;
        }
        // One block of a thing or a piece of clothing, in its parent's own metres.
        Transform Missions13Part(Transform parent,Mesh mesh,Vector3 at,Vector3 size,Color c,bool glow=false,Vector3 turn=default){
            var part=new GameObject("part");
            part.AddComponent<MeshFilter>().sharedMesh=mesh;
            part.AddComponent<MeshRenderer>().sharedMaterial=Missions13Ink(c,glow);
            var t=part.transform;
            t.SetParent(parent,false);t.localPosition=at;t.localScale=size;t.localRotation=Quaternion.Euler(turn);
            return t;
        }

        static readonly Color missions13Straw=new Color(.72f,.56f,.22f),missions13White=new Color(.82f,.82f,.78f),
            missions13Dark=new Color(.05f,.05f,.07f),missions13Orange=new Color(.85f,.3f,.03f),missions13Wood=new Color(.3f,.17f,.07f),
            missions13Red=new Color(.45f,.04f,.04f),missions13GoldLeaf=new Color(.95f,.68f,.15f);

        Missions13Body Missions13Person(string look,string who){
            var body=new Missions13Body{root=new GameObject("Activity "+look)};
            body.root.transform.SetParent(missions13Root,false);
            var t=body.root.transform;
            if(look=="goose"){
                Missions13Part(t,missions13Ball,new Vector3(0,.42f,-.05f),new Vector3(.36f,.34f,.62f),missions13White);
                Missions13Part(t,missions13Can,new Vector3(0,.66f,.18f),new Vector3(.09f,.19f,.09f),missions13White,false,new Vector3(18,0,0));
                Missions13Part(t,missions13Ball,new Vector3(0,.87f,.26f),new Vector3(.15f,.13f,.17f),missions13White);
                Missions13Part(t,missions13Cube,new Vector3(0,.86f,.37f),new Vector3(.06f,.04f,.11f),missions13Orange);
                foreach(float side in new[]{-.08f,.08f})Missions13Part(t,missions13Can,new Vector3(side,.13f,0),new Vector3(.035f,.13f,.035f),missions13Orange);
                return body;
            }
            int hash=0;foreach(char c in who)hash=hash*31+c;hash&=int.MaxValue;
            bool woman=look.StartsWith("old_woman",StringComparison.Ordinal)||look=="teacher_whistle"||look=="professor_tweed"||look=="farmer_hat"||
                !look.StartsWith("old_man",StringComparison.Ordinal)&&!look.StartsWith("man_",StringComparison.Ordinal)&&!look.StartsWith("cook",StringComparison.Ordinal)&&
                look!="driver_cap"&&look!="pumpkin_suit"&&(hash&1)==0;
            if(folk9On&&folk9Library!=null){
                // Even bodies are women, odd are men (Resources/Folk9/people).
                int rig=(hash/2%6)*2+(woman?0:1);
                body.rig=new CastRig(folk9Prefabs[rig],t,rig);
                body.rig.body.gameObject.SetActive(true);
                body.clips=folk9Library.sets[folk9Female[rig]];
                body.skeleton=new Folk9Body(folk9Library,folk9Female[rig],body.rig.body,body.rig.named);
                Color tint=Color.white;
                if(look=="old_woman_raincoat")tint=new Color(1.9f,1.55f,.12f);
                else if(look=="student_overalls")tint=new Color(.45f,.65f,1.25f);
                else if(look=="student_bathrobe")tint=new Color(1.5f,.6f,.65f);
                else if(look=="student_robe")tint=new Color(.55f,.3f,.9f);
                else if(look=="professor_tweed")tint=new Color(.95f,.7f,.45f);
                else if(look=="man_star_coat")tint=new Color(.3f,.35f,.9f);
                else if(look=="cook_white")tint=new Color(1.8f,1.8f,1.75f);
                else if(look=="pumpkin_suit")tint=new Color(1.7f,.7f,.1f);
                if(tint!=Color.white){
                    var skin=body.rig.body.GetComponentInChildren<SkinnedMeshRenderer>(true);
                    var set=skin.sharedMaterials;
                    for(int s=0;s<set.Length;s++){
                        if(!set[s].name.Contains("_body"))continue;
                        var copy=new Material(set[s]);copy.SetColor("_BaseColor",tint);
                        set[s]=copy;body.own.Add(copy);
                    }
                    skin.sharedMaterials=set;
                }
                Missions13Pose(body,0,false,0);
                Missions13Dress(body,look,body.rig.head,body.rig.spine,body.rig.pelvis);
            }else{
                Missions13Part(t,missions13Can,new Vector3(0,.75f,0),new Vector3(.42f,.75f,.3f),Color.HSVToRGB(hash%100/100f,.6f,.45f));
                Missions13Part(t,missions13Ball,new Vector3(0,1.65f,0),new Vector3(.25f,.28f,.25f),new Color(.5f,.3f,.2f));
            }
            return body;
        }
        // Built in world metres beside the posed body, then hung on the bone that carries it.
        void Missions13Wear(Missions13Body body,Transform bone,Mesh mesh,Vector3 at,Vector3 size,Color c,Vector3 turn=default){
            var t=Missions13Part(body.root.transform,mesh,at,size,c,false,turn);
            t.SetParent(bone,true);
        }
        void Missions13Dress(Missions13Body body,string look,Transform head,Transform spine,Transform pelvis){
            var root=body.root.transform;
            Vector3 h=root.InverseTransformPoint(head.position),s=root.InverseTransformPoint(spine.position);
            Vector3 top=h+new Vector3(0,.19f,.02f),front=new Vector3(0,s.y,.16f),back=new Vector3(0,s.y+.05f,-.2f),neck=h+new Vector3(0,.0f,0);
            void Cap(Color c,float wide,float tall){
                Missions13Wear(body,head,missions13Can,top,new Vector3(wide,tall,wide),c);
                Missions13Wear(body,head,missions13Cube,top+new Vector3(0,-tall*.6f,.12f),new Vector3(wide*.7f,.015f,.1f),c);
            }
            switch(look){
                case "farmer_hat":Missions13Wear(body,head,missions13Can,top,new Vector3(.46f,.008f,.46f),missions13Straw);Missions13Wear(body,head,missions13Can,top+Vector3.up*.05f,new Vector3(.22f,.05f,.22f),missions13Straw);break;
                case "old_man_captain":Cap(missions13White,.24f,.04f);break;
                case "driver_cap":Cap(missions13Dark,.24f,.04f);break;
                case "old_man_beret":Missions13Wear(body,head,missions13Ball,top,new Vector3(.3f,.08f,.3f),missions13Dark);break;
                case "cook_white":Missions13Wear(body,head,missions13Can,top+Vector3.up*.09f,new Vector3(.19f,.12f,.19f),missions13White);break;
                case "cook_apron":case "man_big_apron":Missions13Wear(body,spine,missions13Cube,front+Vector3.down*.25f,new Vector3(.34f,.72f,.02f),look=="cook_apron"?missions13White:missions13Wood);break;
                case "judge_sash":Missions13Wear(body,spine,missions13Cube,front,new Vector3(.09f,.68f,.02f),missions13GoldLeaf,new Vector3(0,0,38));break;
                case "old_woman_scarf":case "old_woman_knitting":case "man_scarf_long":
                    Missions13Wear(body,head,missions13Can,neck,new Vector3(.2f,.035f,.2f),missions13Red);
                    Missions13Wear(body,spine,missions13Cube,front,new Vector3(.09f,look=="man_scarf_long"?.8f:.3f,.03f),missions13Red);
                    if(look=="old_woman_knitting")Missions13Wear(body,spine,missions13Ball,front+new Vector3(.1f,-.2f,.06f),Vector3.one*.14f,missions13Orange);
                    break;
                case "student_cape":Missions13Wear(body,spine,missions13Cube,back+Vector3.down*.2f,new Vector3(.52f,.95f,.03f),missions13Red,new Vector3(8,0,0));break;
                case "student_cello":
                    Missions13Wear(body,spine,missions13Ball,back+new Vector3(.1f,-.2f,-.08f),new Vector3(.44f,.8f,.22f),missions13Wood);
                    Missions13Wear(body,spine,missions13Cube,back+new Vector3(.1f,.35f,-.08f),new Vector3(.06f,.5f,.05f),missions13Dark);break;
                case "student_bigbag":Missions13Wear(body,spine,missions13Cube,back+Vector3.down*.08f,new Vector3(.4f,.55f,.26f),new Color(.04f,.16f,.08f));break;
                case "student_folder":Missions13Wear(body,spine,missions13Cube,front+new Vector3(.14f,-.1f,.04f),new Vector3(.24f,.32f,.04f),new Color(.05f,.2f,.55f));break;
                case "student_headphones":foreach(float side in new[]{-.11f,.11f})Missions13Wear(body,head,missions13Ball,h+new Vector3(side,.08f,0),new Vector3(.06f,.11f,.11f),missions13Dark);break;
                case "teacher_whistle":Missions13Wear(body,spine,missions13Ball,front,Vector3.one*.06f,missions13GoldLeaf);break;
                case "student_facepaint":Missions13Wear(body,head,missions13Cube,h+new Vector3(0,.07f,.115f),new Vector3(.12f,.02f,.01f),missions13Red);break;
                case "student_slippers":foreach(float side in new[]{-.11f,.11f})Missions13Wear(body,pelvis,missions13Ball,new Vector3(side,.05f,.06f),new Vector3(.15f,.11f,.3f),new Color(.6f,.2f,.4f));break;
                case "pumpkin_suit":
                    Missions13Wear(body,spine,missions13Ball,new Vector3(0,s.y-.12f,0),new Vector3(.8f,.7f,.7f),missions13Orange);
                    Missions13Wear(body,head,missions13Can,top+Vector3.up*.04f,new Vector3(.05f,.07f,.05f),new Color(.07f,.2f,.03f));break;
            }
        }
        Missions13Body Missions13Thing(string model){
            var body=new Missions13Body{root=new GameObject("Activity "+model)};
            var t=body.root.transform;t.SetParent(missions13Root,false);
            void Box(float x,float y,float z,float w,float h,float d,Color c,bool glow=false)=>Missions13Part(t,missions13Cube,new Vector3(x,y,z),new Vector3(w,h,d),c,glow);
            switch(model){
                case "couch":
                    Box(0,.3f,0,2.1f,.34f,.9f,missions13Red);Box(0,.72f,-.34f,2.1f,.55f,.22f,missions13Red);
                    Box(-.96f,.56f,0,.2f,.3f,.9f,missions13Wood);Box(.96f,.56f,0,.2f,.3f,.9f,missions13Wood);break;
                case "giant_pumpkin":
                    Missions13Part(t,missions13Ball,new Vector3(0,.65f,0),new Vector3(1.8f,1.3f,1.7f),missions13Orange);
                    Missions13Part(t,missions13Can,new Vector3(0,1.38f,0),new Vector3(.18f,.14f,.18f),new Color(.07f,.2f,.03f));break;
                case "tin_box":Box(0,.11f,0,.4f,.22f,.28f,new Color(.3f,.34f,.38f));break;
                case "golden_spoon":
                    Missions13Part(t,missions13Cube,new Vector3(0,.6f,0),new Vector3(.05f,.6f,.03f),missions13GoldLeaf,true);
                    Missions13Part(t,missions13Ball,new Vector3(0,1,0),new Vector3(.18f,.26f,.08f),missions13GoldLeaf,true);break;
                case "long_table":
                    Box(0,.75f,0,1.1f,.07f,7,missions13White);
                    for(int i=-1;i<=1;i++){Box(-.45f,.37f,i*3.2f,.09f,.74f,.09f,missions13Wood);Box(.45f,.37f,i*3.2f,.09f,.74f,.09f,missions13Wood);}
                    break;
                case "lantern_lit":
                    Box(0,.6f,0,.07f,1.2f,.07f,missions13Dark);Box(0,1.35f,0,.24f,.3f,.24f,missions13Straw,true);Box(0,1.53f,0,.3f,.06f,.3f,missions13Dark);break;
                case "paper_stack":for(int i=0;i<5;i++)Box(i%2*.02f,.02f+i*.04f,0,.3f,.035f,.42f,missions13White);break;
                case "board_stack":for(int i=0;i<4;i++)Box(i%2*.05f,.05f+i*.09f,0,.7f,.07f,2.4f,missions13Wood);break;
                case "boards_laid":Box(-.7f,.03f,0,.4f,.05f,2.4f,missions13Wood);Box(.7f,.03f,0,.4f,.05f,2.4f,missions13Wood);break;
                default:Box(0,.3f,0,.6f,.6f,.6f,missions13Wood);break;
            }
            return body;
        }
        static void Missions13Destroy(Missions13Body body){
            if(body==null)return;
            foreach(var m in body.own)Object.Destroy(m);
            if(body.root)Object.Destroy(body.root);
        }
        // Rest, walk, or talk with the hands.
        void Missions13Pose(Missions13Body body,float speed,bool talking,float dt){
            if(body.skeleton==null)return;
            body.clock+=dt;
            body.move=Mathf.MoveTowards(body.move,speed>.15f?1:0,dt*3);
            var walk=body.clips["walk_neutral"];
            float stride=Mathf.Max(.5f,walk.cycle*body.skeleton.ratio);
            body.phase+=speed*dt/stride;
            var rest=body.clips[talking?"gestic_talk_neutral_01":"idle_neutral_01"];
            var pose=missions13Pose;pose.Begin();
            pose.Add(rest,body.clock/rest.length,1-body.move);
            pose.Add(walk,body.phase,body.move);
            pose.Apply(body.skeleton);
        }

        // ---------------------------------------------------------------- orders
        static int Missions13ShapeOf(string model)=>model=="pickup"||model=="van"?3:model=="suv"?5:model=="hatchback"?2:model=="roadster"?1:0;
        bool Missions13Free(Vector2 p)=>!town.Blocked(p,.3f)&&!town.InBuilding(p);
        Vector2 Missions13Spot(Vector2 p){
            if(Missions13Free(p))return p;
            for(float r=.7f;r<=2.1f;r+=.7f)for(int i=0;i<8;i++){
                var q=p+WorldData.Direction(i*Mathf.PI/4)*r;
                if(Missions13Free(q))return q;
            }
            return p;
        }
        void Missions13Create(Missions13Actor a,A13.ActorDef def,Vector2 at,float facing){
            Missions13Destroy(a.body);a.body=null;
            a.kind=def.Is;a.model=def.Model;a.here=true;a.aboard=a.arrived=a.down=false;a.path=null;a.liftIn=0;a.travel=0;a.speed=0;a.order=A13.Order.Stand;
            a.name=def.Who>=0?missions13Book.People[def.Who].Name:"";
            a.facing=a.endFacing=facing;
            a.at=a.target=def.Is==A13.Stuff.Vehicle?at:Missions13Spot(at);
            a.settled=town.Tile(at)!=null;
            if(def.Is==A13.Stuff.Person)a.body=Missions13Person(def.Model,missions13Book.People[def.Who].Id);
            else if(def.Is==A13.Stuff.Thing)a.body=Missions13Thing(def.Model);
            else{a.shape=Missions13ShapeOf(def.Model);a.paint=(a.id*5+a.shape*3+1)%12;}
        }
        void Missions13Order(int k,A13.ActorDef def,A13.Told told){
            var a=missions13Actors[k];
            if(told.Order==A13.Order.Gone)return;
            var goal=new Vector2(told.X,told.Y);
            float facing=told.Heading*Mathf.Deg2Rad;
            if(!a.here)Missions13Create(a,def,goal,facing);
            var was=a.order;a.order=told.Order;a.pace=told.Pace;a.arrived=false;a.path=null;a.stuck=0;a.wait=0;
            switch(told.Order){
                case A13.Order.Stand:
                    a.endFacing=facing;
                    if(was==A13.Order.Ride&&a.aboard){a.aboard=false;a.at=Coop16Out(a);}
                    if(told.Place>=0){
                        a.target=a.kind==A13.Stuff.Vehicle?goal:Missions13Spot(goal);
                        a.settled=town.Tile(goal)!=null;
                        if(a.kind!=A13.Stuff.Person){a.at=a.target;a.facing=facing;a.liftIn=0;}
                    }else a.target=a.at;
                    break;
                case A13.Order.Walk:{
                    var path=new List<Vector2>();
                    if(told.Way>=0){var points=missions13Book.Ways[told.Way].Points;for(int i=0;i+1<points.Length;i+=2)path.Add(new Vector2(points[i],points[i+1]));}
                    else if(told.Place>=0){var p=missions13Book.Places[told.Place];path.Add(Missions13Kerb(p));}
                    a.path=path;a.pathAt=0;
                }break;
                case A13.Order.Drive:{
                    var p=missions13Book.Places[told.Place];var end=new Vector2(p.StandX,p.StandY);
                    var path=RouteBetween(a.at,end);path.Add(end);
                    a.path=path;a.pathAt=0;
                }break;
                case A13.Order.Follow:
                    a.trailAt=Mathf.Max(0,missions13TrailCount-1);break;
            }
        }
        void Missions13PutActor(in A13.Event e){
            var a=missions13Actors[e.A];
            Missions13Create(a,missions13.Now.Actors[e.A],new Vector2(e.X,e.Y),e.Heading*Mathf.Deg2Rad);
            a.at=a.target=new Vector2(e.X,e.Y);
            a.aboard=e.B==1;
            a.order=a.aboard?A13.Order.Ride:A13.Order.Stand;
        }
        void Missions13Release(int k){
            var a=missions13Actors[k];
            if(!a.here)return;
            if(k==missions13LoanActor){missions13LoanDone=true;return;}
            a.here=false;
            if(a.kind==A13.Stuff.Thing||a.aboard&&a.kind!=A13.Stuff.Person){Missions13Destroy(a.body);a.body=null;return;}
            // People walk off; they and vehicles go once nobody is looking.
            if(a.aboard){a.at=Coop16Out(a);a.aboard=false;}
            var left=new Missions13Actor{id=a.id+16,kind=a.kind,at=a.at,facing=a.facing,body=a.body,shape=a.shape,paint=a.paint,travel=a.travel,wait=0};
            a.body=null;
            missions13Leaving.Add(left);
        }
        Vector2 Missions13Door(){
            var at=walking?parked:player;
            var side=WorldData.Direction((walking?parkedHeading:heading)+Mathf.PI*.5f)*1.5f;
            return town.Blocked(at+side,.3f)?at-side:at+side;
        }

        // ---------------------------------------------------------------- what the engine hears
        void Missions13Report(){
            var w=missions13.In;
            for(int k=0;k<missions13.CastCount;k++){
                var a=missions13Actors[k];
                if(!a.here){w.Actors[k]=default;continue;}
                var at=a.at;float facing=a.facing;
                // From a friend's seat nothing is left behind, and nothing is delivered either.
                if(k==missions13LoanActor){at=aboard14?player:walking?parked:player;facing=walking?parkedHeading:heading;}
                else if(a.aboard){at=walking&&!aboard14?parked:player;}
                Coop16ActorAt(k,a,ref at,ref facing);
                w.Actors[k]=new A13.Seen{Here=true,Aboard=a.aboard&&!aboard14,Arrived=a.arrived,Down=a.down,X=at.x,Y=at.y,Heading=facing*Mathf.Rad2Deg};
            }
        }
        // The person close enough to speak to.
        int Missions13Listener(){
            if(missions13.State!=A13.State.Running||aboard14)return -1;
            // Whoever the step wants spoken to comes before whoever merely stands nearer.
            foreach(var c in missions13.Now.Steps[missions13.StepIndex].Need){
                if(c.Is!=A13.Is.Talk)continue;
                var a=missions13Actors[c.Actor];
                if(a.here&&!a.aboard&&Vector2.Distance(player,a.at)<=4)return c.Actor;
            }
            int best=-1;float near=4;
            for(int k=0;k<missions13.CastCount;k++){
                var a=missions13Actors[k];
                if(!a.here||a.aboard||a.kind!=A13.Stuff.Person)continue;
                float d=Vector2.Distance(player,a.at);
                if(d<=near){near=d;best=k;}
            }
            return best;
        }

        // ---------------------------------------------------------------- movement
        void Missions13ActorsTick(float dt){
            // Where the player has driven, for those who follow.
            var lead=Coop16Lead(out bool drives);
            if(drives&&(missions13TrailCount==0||(lead-missions13Trail[(missions13TrailCount-1)&255]).sqrMagnitude>4)){
                missions13Trail[missions13TrailCount&255]=lead;missions13TrailCount++;
            }
            for(int k=0;k<missions13.CastCount;k++){
                var a=missions13Actors[k];
                if(!a.here)continue;
                Missions13Act(a,k,dt);
                Missions13Show(a,dt);
            }
            for(int i=missions13Leaving.Count-1;i>=0;i--){
                var a=missions13Leaving[i];a.wait+=dt;
                float far=Vector2.Distance(a.at,player);
                if(a.kind==A13.Stuff.Person&&a.wait<14){
                    var away=a.at-player;a.speed=1.4f;
                    var step=a.at+(away.sqrMagnitude<.1f?Vector2.right:away.normalized)*a.speed*dt;
                    if(Missions13Free(step)){a.at=step;a.facing=WorldData.Heading(away);}else a.speed=0;
                }else a.speed=0;
                bool seen=far<90&&Valley.Visible(data.World(a.at,1),2.5f);
                if(!seen&&(far>12||a.wait>2)||far>150||a.wait>40){Missions13Destroy(a.body);missions13Leaving.RemoveAt(i);continue;}
                Missions13Show(a,dt);
            }
            Missions13GiversTick(dt);
        }
        void Missions13Act(Missions13Actor a,int k,float dt){
            if(k==missions13LoanActor){a.at=walking?parked:player;a.facing=walking?parkedHeading:heading;return;}
            if(Coop16Act(a,k,dt))return;
            a.speed=0;
            // Struck by the player's car.
            if(a.kind==A13.Stuff.Person&&!a.aboard&&!walking&&Mathf.Abs(speed)>4){
                var v=a.at-player;var f=WorldData.Direction(heading);
                if(Mathf.Abs(Vector2.Dot(v,f))<2.2f&&Mathf.Abs(v.x*f.y-v.y*f.x)<1)a.down=true;
            }
            if(a.down)return;
            // Placed where nothing was loaded yet: nothing could say whether that was inside a wall. Ask again.
            if(!a.settled&&a.order==A13.Order.Stand&&a.kind!=A13.Stuff.Vehicle&&town.Tile(a.target)!=null){
                bool there=a.at==a.target;
                a.target=Missions13Spot(a.target);if(there)a.at=a.target;
                a.settled=true;a.liftIn=0;
            }
            switch(a.order){
                case A13.Order.Stand:
                    if(a.kind==A13.Stuff.Person&&(a.target-a.at).sqrMagnitude>.3f){
                        if(Missions13Walk(a,a.target,1.5f,dt))a.facing=a.endFacing;
                    }else if(a.kind==A13.Stuff.Person){
                        // Turn to whoever is close.
                        var v=player-a.at;
                        float want=v.sqrMagnitude<36&&v.sqrMagnitude>.2f?WorldData.Heading(v):a.endFacing;
                        a.facing+=Mathf.Clamp(Angle(a.facing,want),-3*dt,3*dt);
                    }
                    break;
                case A13.Order.Ride:{
                    if(a.aboard){a.at=walking&&!aboard14?parked:player;break;}
                    if(aboard14)break;
                    var car2=walking?parked:player;
                    if((walking||Mathf.Abs(speed)<1)&&(car2-a.at).sqrMagnitude<60*60){
                        a.wait+=dt;
                        var door=Missions13Door();
                        bool there=Missions13Walk(a,door,1.7f,dt);
                        if(there||(a.at-car2).sqrMagnitude<6||a.wait>20/missions13Haste){a.aboard=true;a.at=car2;}
                    }
                }break;
                case A13.Order.Walk:
                    if(a.arrived||a.path==null)break;
                    if(a.pathAt>=a.path.Count){a.arrived=true;break;}
                    if(Missions13Walk(a,a.path[a.pathAt],1.5f*a.pace,dt))a.pathAt++;
                    break;
                case A13.Order.Drive:
                    if(a.arrived||a.path==null)break;
                    Missions13DriveAlong(a,dt);
                    break;
                case A13.Order.Follow:{
                    float behind=Vector2.Distance(a.at,player);
                    if(a.kind==A13.Stuff.Person){if(behind>2.5f)Missions13Walk(a,player,behind>12?3.5f:1.6f,dt);break;}
                    if(behind<11)break;
                    a.trailAt=Mathf.Clamp(a.trailAt,Mathf.Max(0,missions13TrailCount-255),Mathf.Max(0,missions13TrailCount-1));
                    var next=missions13TrailCount>0?missions13Trail[a.trailAt&255]:player;
                    if((next-a.at).sqrMagnitude<9&&a.trailAt<missions13TrailCount-1){a.trailAt++;next=missions13Trail[a.trailAt&255];}
                    a.speed=Mathf.Min(15.2f,2+(behind-11)*.8f);
                    Missions13Roll(a,next,dt);
                }break;
            }
        }
        // One stretch on foot; true when there. Steps round what is in the way.
        bool Missions13Walk(Missions13Actor a,Vector2 to,float pace,float dt){
            var v=to-a.at;float left=v.magnitude;
            if(left<.35f)return true;
            pace*=missions13Haste;
            float step=Mathf.Min(left,pace*dt),want=WorldData.Heading(v);
            for(int i=0;i<5;i++){
                float turn=want+(i==0?0:(i+1)/2*((i&1)==1?.8f:-.8f));
                var next=a.at+WorldData.Direction(turn)*step;
                // Authored ways are trusted; so is anyone long stuck.
                if(a.order==A13.Order.Walk||a.stuck>4||Missions13Free(next)){
                    a.at=next;a.facing+=Mathf.Clamp(Angle(a.facing,turn),-8*dt,8*dt);a.speed=pace;
                    a.stuck=i==0?Mathf.Max(0,a.stuck-dt):a.stuck+dt;
                    return false;
                }
            }
            a.stuck+=dt;return false;
        }
        void Missions13Roll(Missions13Actor a,Vector2 to,float dt){
            var v=to-a.at;float left=v.magnitude;
            if(left<.05f)return;
            float step=Mathf.Min(left,a.speed*dt);
            a.at+=v/left*step;a.travel+=step;
            a.facing+=Mathf.Clamp(Angle(a.facing,WorldData.Heading(v)),-2.5f*dt,2.5f*dt);
        }
        // Along the road route at about the limit, slower for corners, never through the player.
        void Missions13DriveAlong(Missions13Actor a,float dt){
            while(a.pathAt<a.path.Count&&(a.path[a.pathAt]-a.at).sqrMagnitude<4)a.pathAt++;
            if(a.pathAt>=a.path.Count){a.arrived=true;return;}
            var next=a.path[a.pathAt];
            float bend=Mathf.Abs(Angle(a.facing,WorldData.Heading(next-a.at)));
            float want=13.4f*a.pace*(bend>.5f?.45f:1)*missions13Haste;
            var ahead=player-a.at;
            var f=WorldData.Direction(a.facing);
            if(ahead.sqrMagnitude<100&&Vector2.Dot(ahead,f)>0&&Mathf.Abs(ahead.x*f.y-ahead.y*f.x)<2)want=0;
            a.wait=Mathf.MoveTowards(a.wait,want,dt*(want<a.wait?9:3));
            a.speed=a.wait;
            Missions13Roll(a,next,dt);
        }
        void Missions13Show(Missions13Actor a,float dt){
            a.liftIn-=dt;
            if(a.liftIn<=0&&(a.at-player).sqrMagnitude<220*220){
                a.lift=StandingPoint(a.at).y-data.Height(a.at);
                a.liftIn=a.speed>0?.4f:4;
            }
            if(a.body==null)return;
            var root=a.body.root;
            bool near=!a.aboard&&(a.at-player).sqrMagnitude<170*170;
            if(root.activeSelf!=near)root.SetActive(near);
            if(!near)return;
            var at=data.World(a.at,a.lift);
            var turn=Quaternion.Euler(0,a.facing*Mathf.Rad2Deg,0);
            if(a.down)turn*=Quaternion.Euler(-88,0,0);
            root.transform.SetPositionAndRotation(at,turn);
            if(a.kind==A13.Stuff.Person&&(at-Valley.CamPos).sqrMagnitude<90*90)
                Missions13Pose(a.body,a.down?0:a.speed,a.name.Length>0&&Missions13Speaking(a.name),dt);
        }

        // The givers wait at their start points between activities.
        void Missions13GiversTick(float dt){
            missions13GiverClock-=dt;
            if(missions13GiverClock<=0){
                missions13GiverClock=.5f;
                for(int i=0;i<missions13Givers.Length;i++){
                    var a=missions13Givers[i];
                    bool want=missions13HasStart[i]&&Missions13Waiting(i)&&(missions13Starts[i]-player).sqrMagnitude<150*150;
                    // Two activities of one giver at one spot share the body.
                    for(int j=0;j<i&&want;j++)if(missions13Givers[j]!=null&&(missions13Starts[j]-missions13Starts[i]).sqrMagnitude<4)want=false;
                    if(want&&a==null){
                        var def=missions13Book.Activities[i];var person=missions13Book.People[def.Giver];
                        var at=Missions13Spot(missions13Starts[i]);
                        missions13Givers[i]=new Missions13Actor{kind=A13.Stuff.Person,here=true,at=at,target=at,name=person.Name,body=Missions13Person(person.Look,person.Id),order=A13.Order.Stand};
                    }else if(!want&&a!=null){Missions13Destroy(a.body);missions13Givers[i]=null;}
                }
            }
            for(int i=0;i<missions13Givers.Length;i++){
                var a=missions13Givers[i];
                if(a==null)continue;
                var v=player-a.at;
                if(v.sqrMagnitude<64&&v.sqrMagnitude>.2f)a.facing+=Mathf.Clamp(Angle(a.facing,WorldData.Heading(v)),-3*dt,3*dt);
                Missions13Show(a,dt);
            }
        }
        void Missions13ClearGivers(){
            for(int i=0;i<missions13Givers.Length;i++)if(missions13Givers[i]!=null){Missions13Destroy(missions13Givers[i].body);missions13Givers[i]=null;}
            missions13GiverClock=0;
        }

        // ---------------------------------------------------------------- vehicles on the road
        // Ours carry a paint number above 12000 so that they can be taken out again.
        void Missions13Cars(){
            var list=town.passing;
            for(int i=list.Count-1;i>=0;i--)if(list[i].paint>=12000)list.RemoveAt(i);
            for(int k=0;k<missions13.CastCount;k++){
                var a=missions13Actors[k];
                if(a.here&&!a.aboard&&a.kind==A13.Stuff.Vehicle&&k!=missions13LoanActor&&!Coop16Loaned(k))Missions13Car(a);
            }
            foreach(var a in missions13Leaving)if(a.kind==A13.Stuff.Vehicle)Missions13Car(a);
            if(missions13LoanActor>=0&&car!=null)
                list.Add(new Neighborhood.PassingCar{type=missions13LoanShape,paint=12000+3,parked=true,
                    pose=Matrix4x4.TRS(car.position,car.rotation,Vector3.one)});
        }
        void Missions13Car(Missions13Actor a){
            if((a.at-player).sqrMagnitude>500*500)return;
            town.passing.Add(new Neighborhood.PassingCar{type=a.shape,paint=12000+a.paint,parked=a.speed<=0,travel=a.travel,
                pose=Matrix4x4.TRS(data.World(a.at,-.012f),Quaternion.Euler(0,a.facing*Mathf.Rad2Deg,0),Vector3.one)});
        }
        partial void MissionsWalkBlocked(Vector2 from,Vector2 to,ref bool blocked){
            if(missions13==null)return;
            for(int k=0;k<missions13.CastCount;k++){
                var a=missions13Actors[k];
                if(!a.here||a.kind==A13.Stuff.Person||k==missions13LoanActor)continue;
                float r=a.kind==A13.Stuff.Vehicle?1.5f:a.model=="couch"||a.model=="giant_pumpkin"?.9f:0;
                float d=(to-a.at).sqrMagnitude;
                if(d<r*r&&d<(from-a.at).sqrMagnitude)blocked=true;
            }
        }

        // ---------------------------------------------------------------- the borrowed vehicle
        // A vehicle some step asks the player to be in is theirs to take. A rival or a stuck car is not.
        bool Missions13Borrowable(int k){
            if(!missions13Actors[k].here||missions13.Now.Actors[k].Is!=A13.Stuff.Vehicle)return false;
            foreach(var step in missions13.Now.Steps)foreach(var c in step.Need)if(c.Is==A13.Is.In&&c.Actor==k)return true;
            return false;
        }
        // The player's car becomes the borrowed one, where that one stands. Only on foot.
        void Missions13LendAt(int k){
            var a=missions13Actors[k];
            if(!missions13Lent){missions13Own=parked;missions13OwnHeading=parkedHeading;}
            missions13Lent=true;missions13LoanDone=false;
            missions13LoanActor=k;missions13LoanKind=A13.Book.Vehicle(a.model);missions13LoanShape=a.shape;
            parked=a.at;parkedHeading=a.facing;parkFloor=null;
            car.GetComponentsInChildren(true,missions13Hidden);
            foreach(var r in missions13Hidden)r.forceRenderingOff=true;
        }
        // Put the player behind its wheel after a retry.
        void Missions13TakeWheel(int k){
            if(!Missions13Borrowable(k))return;
            var a=missions13Actors[k];
            a.at=player;a.facing=heading;
            Missions13LendAt(k);
            parked=player;parkedHeading=heading;
        }
        // The coupe is the coupe again, parked where it was left.
        void Missions13DropLoan(){
            if(!missions13Lent)return;
            foreach(var r in missions13Hidden)if(r)r.forceRenderingOff=false;
            missions13Hidden.Clear();
            missions13Lent=missions13LoanDone=false;missions13LoanActor=-1;
            parked=missions13Own;parkedHeading=missions13OwnHeading;parkFloor=null;
        }
        void Missions13Loaning(float dt){
            if(aboard14){missions13WasWalking=walking;return;}
            // F beside a borrowable vehicle gets into it.
            if(missions13.State==A13.State.Running&&missions13LoanActor<0&&Tap(missions13CarKey)){
                for(int k=0;k<missions13.CastCount;k++){
                    if(!Missions13Borrowable(k)||Coop16Loaned(k))continue;
                    var at=missions13Actors[k].at;
                    if(Vector2.Distance(player,at)>5)continue;
                    // The coupe may have answered the same key: the nearer one wins.
                    if(!walking){
                        if(!missions13WasWalking||Vector2.Distance(player,at)>3)break;
                        Missions13StepOut();
                    }
                    Missions13LendAt(k);
                    if(walking)ToggleCar();
                    Tell("You have the borrowed "+missions13Actors[k].model);
                    break;
                }
            }
            missions13WasWalking=walking;
            // Given back: out first, then it drives itself away once unseen.
            if(missions13LoanActor>=0&&missions13LoanDone&&(walking||Mathf.Abs(speed)<1))Missions13GiveBack();
            if(missions13Wrapping&&missions13LoanActor<0){
                missions13Wrapping=false;
                // Nobody is left to walk two miles to their own car.
                if(walking&&Vector2.Distance(player,parked)>200)Missions13FetchCar();
            }
        }
        void Missions13GiveBack(){
            if(missions13LoanActor<0)return;
            Missions13StepOut();
            var a=missions13Actors[missions13LoanActor];
            var left=new Missions13Actor{kind=A13.Stuff.Vehicle,at=parked,facing=parkedHeading,shape=a.shape,paint=a.paint};
            a.here=false;
            Missions13DropLoan();
            missions13Leaving.Add(left);
        }
        const UnityEngine.InputSystem.Key missions13CarKey=UnityEngine.InputSystem.Key.F;
        void Missions13FetchCar(){
            if(!LaneNear(player,player+WorldData.Direction(heading)*10,out var lane,out float bearing)){lane=data.Snap(player);bearing=heading;}
            parked=lane;parkedHeading=bearing;parkFloor=null;
            Tell("Your car has been brought round");
        }

        void Missions13ActorsDispose(){
            if(missions13Lent){
                foreach(var r in missions13Hidden)if(r)r.forceRenderingOff=false;
                missions13Hidden.Clear();missions13Lent=false;missions13LoanActor=-1;
            }
            foreach(var a in missions13Actors)if(a!=null)Missions13Destroy(a.body);
            foreach(var a in missions13Leaving)Missions13Destroy(a.body);
            if(missions13Givers!=null)foreach(var a in missions13Givers)if(a!=null)Missions13Destroy(a.body);
            missions13Leaving.Clear();
            foreach(var m in missions13Inks.Values)Object.Destroy(m);
            missions13Inks.Clear();
            if(missions13Root)Object.Destroy(missions13Root.gameObject);
        }
    }
}
