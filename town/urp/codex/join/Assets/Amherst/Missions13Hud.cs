using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Rendering;
using A13=Amherst.Activities;
using Object=UnityEngine.Object;

// Everything seen: goal, distance, timer, subtitles, questions, cards, the list page
// (I, or Valley.PageMissions), map icons and route, and the soft columns in the world.
// Laid out on the 1280x720 canvas; the top right corner is left alone.
namespace Amherst
{
    public sealed partial class Homecoming
    {
        static readonly Color missions13Shade=new Color(.018f,.03f,.044f,.88f);
        Mesh missions13Tube;
        Texture2D missions13Fall;
        Material missions13Warm,missions13Cool,missions13Faint;
        List<Vector2> missions13Route=new List<Vector2>();
        Vector2 missions13RouteTo;
        float missions13SaidLeft,missions13SignLeft,missions13CardLeft,missions13FadeLeft,missions13DistanceClock;
        string missions13Said1="",missions13Speaker="",missions13Heading1="",missions13SignText="";
        // Cached so that the screen allocates only when a number changes.
        string missions13Distance="",missions13Clocked="",missions13Counted="",missions13Kicker="";
        int missions13DistanceWas=-1,missions13SecondsWas=-1,missions13CountWas=-1;
        float missions13ArrowAngle;
        bool missions13Aiming;
        // Offer and cards.
        string missions13OfferBody="",missions13OfferWho="",missions13Yes="",missions13No="";
        string missions13CardTitle="",missions13CardTime="",missions13CardMoney="",missions13Unlocks="",missions13Why="";
        int missions13CardStars;
        bool missions13DoneUp;
        readonly List<string> missions13CardLines=new List<string>(4);
        string missions13Prompt="";
        int missions13PromptFor=-1;
        string[] missions13Rows,missions13Bests,missions13States;

        void Missions13HudStart(){
            int n=missions13Book.Activities.Length;
            missions13Rows=new string[n];missions13Bests=new string[n];missions13States=new string[n];
            const int Sides=24;
            var v=new Vector3[(Sides+1)*2];var uv=new Vector2[v.Length];var tri=new int[Sides*12];
            for(int i=0;i<=Sides;i++){
                float a=i*Mathf.PI*2/Sides;var p=new Vector3(Mathf.Sin(a),0,Mathf.Cos(a));
                v[i*2]=p;v[i*2+1]=p+Vector3.up;uv[i*2]=new Vector2(0,0);uv[i*2+1]=new Vector2(0,1);
            }
            for(int i=0;i<Sides;i++){
                int b=i*2,t=i*12;
                // Both faces, so it reads from inside too.
                int[] quad={b,b+1,b+2,b+2,b+1,b+3,b,b+2,b+1,b+2,b+3,b+1};
                quad.CopyTo(tri,t);
            }
            missions13Tube=new Mesh{vertexBufferTarget=LitMesh.Vertices,indexBufferTarget=LitMesh.Indices,name="Activity column",vertices=v,uv=uv,triangles=tri};
            missions13Fall=new Texture2D(1,32,TextureFormat.RGBA32,false){wrapMode=TextureWrapMode.Clamp};
            for(int y=0;y<32;y++){float f=Mathf.Pow(1-y/31f,1.6f);missions13Fall.SetPixel(0,y,new Color(f,f,f,f));}
            missions13Fall.Apply();
            Material Column(Color c){
                var m=Valley.NewMaterial("UnlitAdditive");
                m.SetColor("_BaseColor",c);m.SetTexture("_BaseMap",missions13Fall);
                return m;
            }
            missions13Warm=Column(new Color(.5f,.34f,.08f));
            missions13Cool=Column(new Color(.08f,.44f,.36f));
            missions13Faint=Column(new Color(.14f,.14f,.16f));
        }
        void Missions13HudDispose(){
            Object.Destroy(missions13Tube);Object.Destroy(missions13Fall);
            Object.Destroy(missions13Warm);Object.Destroy(missions13Cool);Object.Destroy(missions13Faint);
        }

        // ---------------------------------------------------------------- what happens
        void Missions13Said(string who,string text,float seconds){
            bool near=false;
            for(int k=0;k<missions13.CastCount;k++){
                var a=missions13Actors[k];
                if(a.here&&a.name==who&&(a.aboard||(a.at-player).sqrMagnitude<25*25))near=true;
            }
            missions13Speaker=who;missions13Said1=text;missions13SaidLeft=seconds;
            missions13Heading1=near?who:who+"   /   on the phone";
        }
        bool Missions13Speaking(string name)=>missions13SaidLeft>0&&missions13Speaker==name;
        void Missions13Sign(string text){missions13SignText=text;missions13SignLeft=2.5f;}
        void Missions13Fade(){missions13FadeLeft=1.2f;}
        void Missions13OfferText(string body,string who,string yes,string no){
            missions13OfferBody=body;missions13OfferWho=who;missions13Yes="1     "+yes;missions13No="2     "+no;
        }
        void Missions13GoalChanged(){
            missions13CountWas=-1;
            missions13Kicker=missions13.Now!=null?missions13.Now.Texts[missions13.Now.Title].ToUpperInvariant():"";
        }
        void Missions13ClearCard(){missions13DoneUp=false;missions13CardLines.Clear();missions13Unlocks="";missions13CardMoney="";missions13Why="";}
        void Missions13FailCard(string why){missions13DoneUp=false;missions13Why=why;}
        void Missions13CardStar(string text){if(!missions13DoneUp)missions13CardLines.Add(text);}
        void Missions13DoneCard(string title,int stars,float seconds){
            missions13DoneUp=true;missions13CardLeft=14;missions13CardTitle=title;missions13CardStars=stars;
            missions13CardTime="Time   "+Missions13Minutes(seconds);missions13SignLeft=0;
        }
        void Missions13CardCash(int cash,int total){missions13CardMoney="$"+cash+" earned     /     $"+total+" from activities";}
        void Missions13CardUnlock(string word){
            missions13Unlocks=(missions13Unlocks.Length==0?"Yours now:   ":missions13Unlocks+",  ")+word.Replace('_',' ');
        }
        static string Missions13Minutes(float seconds){
            int s=Mathf.CeilToInt(seconds);
            return (s/60)+":"+(s%60).ToString("00");
        }

        // ---------------------------------------------------------------- every frame
        partial void MissionsLate(float dt){
            if(missions13==null)return;
            var e=missions13;
            // Before the town draws, and after the car has its pose for this frame.
            Missions13Cars();
            if(!typing&&!cleanFrame&&(page==0||page==Valley.PageMissions)&&Tap(missions13ListKey)){
                if(page==0){Missions13FillList();page=Valley.PageMissions;}else page=0;
            }
            missions13SaidLeft-=dt;missions13SignLeft-=dt;missions13FadeLeft-=dt;
            if(missions13DoneUp){missions13CardLeft-=dt;if(missions13CardLeft<=0)missions13DoneUp=false;}
            if(page!=0||cleanFrame)return;

            // The one place to make for.
            Vector2 goal=default;missions13Aiming=false;
            if(e.State==A13.State.Running&&e.MarkerCount>0){goal=new Vector2(e.Markers[0].X,e.Markers[0].Y);missions13Aiming=true;}
            else if(e.State==A13.State.Idle&&missions13Tracked>=0){goal=missions13Starts[missions13Tracked];missions13Aiming=true;}
            missions13DistanceClock-=dt;
            if(missions13RouteDirty||missions13Aiming&&missions13Route.Count==0&&missions13DistanceClock<=0){
                if(dt>0){
                    missions13RouteDirty=false;missions13Route.Clear();
                    if(missions13Aiming){missions13Route=RouteBetween(player,goal);missions13RouteTo=goal;}
                }
            }
            if(!missions13Aiming)missions13Route.Clear();
            if(missions13DistanceClock<=0)missions13DistanceClock=2;
            if(missions13Aiming){
                float d=Vector2.Distance(player,goal);
                int rounded=d<152?Mathf.RoundToInt(d*3.28084f/5):100+Mathf.RoundToInt(d/16);
                if(rounded!=missions13DistanceWas){missions13DistanceWas=rounded;missions13Distance=DistanceText(d);}
                var f=lens.transform.forward;
                missions13ArrowAngle=WorldData.Heading(goal-player)*Mathf.Rad2Deg-Mathf.Atan2(f.x,f.z)*Mathf.Rad2Deg;
            }
            if(e.TimeLeft>=0){
                int s=Mathf.CeilToInt(e.TimeLeft);
                if(s!=missions13SecondsWas){missions13SecondsWas=s;missions13Clocked=Missions13Minutes(e.TimeLeft);}
            }
            if(e.Of>0&&e.Count*100+e.Of!=missions13CountWas){missions13CountWas=e.Count*100+e.Of;missions13Counted=e.Count+" of "+e.Of;}
            Missions13Columns();
        }
        MaterialPropertyBlock missions13Ink;
        void Missions13Column(Material ink,Vector2 at,float lift,float radius,float height){
            var foot=data.World(at,lift);
            float far=Valley.CamDistance2(foot);
            if(far>135*135||!Valley.Visible(foot+Vector3.up*height*.5f,height*.5f+radius))return;
            // Fades out as the camera comes near or stands inside: from there it would cover the screen.
            float near=Mathf.Clamp01((new Vector2(foot.x-Valley.CamPos.x,foot.z-Valley.CamPos.z).magnitude-radius-2.5f)/9);
            if(near<=0)return;
            missions13Ink??=new MaterialPropertyBlock();
            missions13Ink.SetColor("_BaseColor",ink.GetColor("_BaseColor")*(.6f*near));
            var rp=new RenderParams(ink){shadowCastingMode=ShadowCastingMode.Off,receiveShadows=false,matProps=missions13Ink};
            Graphics.RenderMesh(rp,missions13Tube,0,Matrix4x4.TRS(foot,Quaternion.identity,new Vector3(radius,height,radius)));
        }
        void Missions13Columns(){
            var e=missions13;
            if(e.State==A13.State.Idle){
                for(int i=0;i<missions13HasStart.Length;i++)
                    if(missions13HasStart[i]&&Missions13Waiting(i))Missions13Column(missions13Warm,missions13Starts[i],0,.55f,11);
                return;
            }
            for(int i=0;i<e.MarkerCount;i++){
                var m=e.Markers[i];var at=new Vector2(m.X,m.Y);
                switch(m.Kind){
                    case A13.Mark.Person:case A13.Mark.Vehicle:Missions13Column(missions13Cool,at,2.3f,m.Kind==A13.Mark.Person?.16f:.3f,1.6f);break;
                    case A13.Mark.Next:Missions13Column(missions13Faint,at,0,Mathf.Min(m.Radius,4),3);break;
                    case A13.Mark.Search:Missions13Column(missions13Faint,at,0,1,6);break;
                    case A13.Mark.Photo:Missions13Column(missions13Cool,at,0,1,8);break;
                    default:
                        Missions13Column(missions13Warm,at,0,Mathf.Min(m.Radius,6),2.2f);
                        Missions13Column(missions13Warm,at,0,.4f,10);break;
                }
            }
        }

        // ---------------------------------------------------------------- the screen
        partial void MissionsHud(){
            if(missions13==null)return;
            var e=missions13;
            float y=90;
            // The phone's ride writes its pills and the friend's words along the bottom.
            float low=aboard14||sayTime14<sayLong14?H-82:H;
            if(e.State==A13.State.Running){
                Fill(26,y,330,104,missions13Shade);Fill(26,y,3,104,Mint);
                Text(missions13Kicker,42,y+4,306,20,12,Mint,bold);
                Text(e.GoalText,42,y+24,304,54,16,Milk,bold,TextAnchor.UpperLeft,true);
                if(e.Missing>=0)Text(e.Missing==(int)A13.Is.Foot?"Get out":"Back to the vehicle",42,y+78,200,20,14,Gold,bold);
                if(e.Of>0)Right(missions13Counted,236,y+78,108,20,14,Milk,bold);
                y+=108;
                if(missions13Aiming){Missions13Direction(y);y+=38;}
                if(e.TimeLeft>=0){
                    Fill(26,y,150,34,missions13Shade);
                    Text("TIME",38,y,50,34,12,Muted,bold);
                    Right(missions13Clocked,70,y,96,34,21,e.TimeLeft<30?Gold:Milk,bold);
                    y+=38;
                }
                if(e.Cargo>=0)y=Missions13Bar(y,e.CargoName,e.Cargo,e.Cargo<.4f?Gold:Mint);
                if(e.Holding>0)y=Missions13Bar(y,"Wait",e.Holding,Mint);
                if(e.Warn>0)y=Missions13Bar(y,e.WarnText,e.Warn,Gold);
            }else if(e.State==A13.State.Idle&&missions13Tracked>=0&&missions13Aiming){
                Fill(26,y,330,30,missions13Shade);
                Text(missions13Rows[missions13Tracked],42,y,306,30,15,Gold,bold);
                Missions13Direction(y+32);
            }
            // Checkpoints, finds and wrong tries.
            if(missions13SignLeft>0){
                float top=Time.unscaledTime<toastUntil?66:28;
                Fill(W*.5f-105,top,210,32,missions13Shade);Fill(W*.5f-105,top,3,32,Gold);
                Center(missions13SignText,W*.5f-105,top,210,32,15,Gold,bold);
            }
            if(missions13SaidLeft>0&&missions13Offer<0){
                Fill(W*.5f-290,low-150,580,92,missions13Shade);
                Text(missions13Heading1,W*.5f-274,low-146,548,22,13,Mint,bold);
                Text(missions13Said1,W*.5f-274,low-124,548,62,17,Milk,normal,TextAnchor.UpperLeft,true);
            }
            var question=e.Question;
            if(e.State==A13.State.Running&&question!=null){
                int n=question.Options.Length;
                float top=low-154-n*34;
                for(int i=0;i<n;i++){
                    Fill(W*.5f-290,top+i*34,580,31,missions13Shade);
                    Text(Missions13Number(i),W*.5f-276,top+i*34,30,31,17,Gold,bold);
                    Text(e.Option(i),W*.5f-244,top+i*34,524,31,16,Milk,bold);
                }
            }
            int talk=missions13Near>=0?missions13Near:-1;
            if(e.State!=A13.State.Stopped&&missions13Offer<0&&question==null&&missions13SaidLeft<=0){
                string prompt=null;
                if(talk>=0){
                    if(missions13PromptFor!=talk){
                        missions13PromptFor=talk;var a=missions13Book.Activities[talk];
                        missions13Prompt="E     Talk to "+missions13Book.People[a.Giver].Name;
                    }
                    prompt=missions13Prompt;
                }else if(Missions13Listener()>=0)prompt="E     Talk";
                if(prompt!=null){Fill(W*.5f-170,H-104,340,34,missions13Shade);Center(prompt,W*.5f-170,H-104,340,34,16,Gold,bold);}
            }
            if(missions13Offer>=0){
                float x=W*.5f-300,top=low-312;
                Fill(x,top,600,254,Ink);Fill(x,top,600,3,Gold);
                Text(missions13OfferWho,x+22,top+10,556,28,17,Mint,bold);
                Text(missions13OfferBody,x+22,top+42,556,128,17,Milk,normal,TextAnchor.UpperLeft,true);
                Text(missions13Yes,x+22,top+178,556,30,17,Gold,bold);
                Text(missions13No,x+22,top+212,556,30,17,Milk,bold);
            }
            if(e.State==A13.State.Stopped){
                float x=W*.5f-280,top=200;
                Fill(x,top,560,230,Ink);Fill(x,top,560,3,Gold);
                Center(e.Resumed?"Go on where you were?":"That did not work",x,top+14,560,48,32,Gold,bold);
                Text(e.Resumed?e.GoalText:missions13Why,x+28,top+72,504,76,18,Milk,normal,TextAnchor.MiddleCenter,true);
                Fill(x+40,top+166,220,44,Gold);Center("1     Again",x+40,top+166,220,44,18,Ink,bold);
                Fill(x+300,top+166,220,44,new Color(.16f,.232f,.26f));Center("2     Leave it",x+300,top+166,220,44,18,Milk,bold);
            }
            if(missions13DoneUp){
                float x=W*.5f-300,top=120;
                Fill(x,top,600,312,Ink);Fill(x,top,600,3,Gold);
                Center(missions13CardTitle,x,top+14,600,44,30,Gold,bold);
                for(int i=0;i<3;i++){
                    var p=new Vector2(W*.5f+(i-1)*44,top+84);
                    Circle(p,15,i<missions13CardStars?Gold:new Color(.2f,.27f,.3f),dot);
                }
                Center(missions13CardTime,x,top+110,600,28,18,Milk,bold);
                for(int i=0;i<missions13CardLines.Count&&i<2;i++)Center(missions13CardLines[i],x+20,top+142+i*30,560,28,16,Mint);
                Center(missions13CardMoney,x,top+210,600,30,19,Milk,bold);
                Center(missions13Unlocks,x+20,top+246,560,26,15,Muted);
                Center("I     All activities",x,top+278,600,24,13,Muted,bold);
            }
            if(missions13FadeLeft>0)Fill(0,0,W,H,new Color(0,0,0,Mathf.Clamp01(missions13FadeLeft)));
        }
        static readonly string[] missions13Numbers={"1","2","3","4"};
        static string Missions13Number(int i)=>missions13Numbers[i&3];
        void Missions13Direction(float y){
            Fill(26,y,150,34,missions13Shade);
            var arrow=arrows[Mathf.RoundToInt(Mathf.Repeat(missions13ArrowAngle,360)/5)%arrows.Length];
            Circle(new Vector2(47,y+17),12,Gold,arrow);
            Text(missions13Distance,68,y,104,34,18,Milk,bold);
        }
        float Missions13Bar(float y,string label,float value,Color c){
            Fill(26,y,330,30,missions13Shade);
            Text(label,38,y,190,30,13,Milk,bold);
            Fill(232,y+11,112,8,new Color(.2f,.27f,.3f));
            Fill(232,y+11,112*Mathf.Clamp01(value),8,c);
            return y+34;
        }

        // ---------------------------------------------------------------- the list
        void Missions13FillList(){
            var e=missions13;
            for(int i=0;i<missions13Book.Activities.Length;i++){
                var a=missions13Book.Activities[i];
                missions13Rows[i]=a.Texts[a.Title];
                missions13Bests[i]=e.Best[i]>0?Missions13Minutes(e.Best[i]):"";
                string state;
                if(!Missions13Offered(i))state="Not in town yet";
                else if(e.Now!=null&&e.Now.Index==i)state="Under way";
                else if(e.CanStart(i)||e.State!=A13.State.Idle&&e.Times[i]==0&&e.Open[i])state="Open";
                else if(e.Times[i]>0)state=a.Again>=0?"Again later":"Done";
                else{
                    state="Later";
                    foreach(int before in a.After)if(e.Times[before]==0){var b=missions13Book.Activities[before];state="After "+b.Texts[b.Title];break;}
                    if(state=="Later"&&a.AfterCount>0)state="After "+a.AfterCount+" others";
                }
                missions13States[i]=state;
            }
        }
        partial void MissionsPage(int index){
            if(missions13==null||index!=Valley.PageMissions){page=0;return;}
            var e=missions13;
            if(missions13States[0]==null)Missions13FillList();
            Fill(0,0,W,H,Glass);
            float x=(W-1080)*.5f,top=(H-656)*.5f;
            Fill(x,top,1080,656,Ink);
            Text("Around town",x+30,top+4,500,70,46,Gold,script);
            Right("I  /  ESC    CLOSE",x+700,top+26,350,26,14,Muted,bold);
            Text("$"+e.Cash,x+420,top+22,220,34,22,Mint,bold);
            for(int i=0;i<missions13Book.Activities.Length;i++){
                var a=missions13Book.Activities[i];
                float y=top+80+i*32;
                bool open=e.State==A13.State.Idle&&e.CanStart(i);
                var row=new Rect(x+20,y,1040,30);
                if(row.Contains(Event.current.mousePosition)||missions13Tracked==i)Fill(row.x,row.y,row.width,row.height,Glass);
                Text(missions13Rows[i],x+32,y,330,30,17,open?Milk:Muted,bold);
                Text(a.Kind,x+372,y,80,30,13,Muted);
                for(int s=0;s<3;s++)Circle(new Vector2(x+470+s*20,y+15),6,s<e.Stars[i]?Gold:new Color(.2f,.27f,.3f),dot);
                Text(missions13Bests[i],x+545,y,80,30,15,Milk,bold);
                Text(missions13States[i],x+640,y,300,30,14,open?Mint:Muted,bold);
                if(open&&missions13HasStart[i]&&Button("SHOW WAY",new Rect(x+950,y+1,108,28),missions13Tracked==i)){
                    missions13Tracked=i;missions13RouteDirty=true;page=0;
                }
            }
        }
        partial void MissionsPause(Rect panel){
            if(missions13==null||missions13.State==A13.State.Idle)return;
            if(Button("LEAVE THE ACTIVITY",new Rect(panel.x+530,panel.y+6,226,30))){missions13.Quit();Missions13Drain();page=0;}
        }

        // ---------------------------------------------------------------- maps
        partial void MissionsMap(in Valley.MapView view){
            if(missions13==null)return;
            var e=missions13;
            if(missions13Route.Count>0){
                var a=view.Project(player);
                for(int i=0;i<missions13Route.Count;i++){
                    var b=view.Project(missions13Route[i]);
                    if(Mathf.Min(a.x,b.x)<=view.width&&Mathf.Min(a.y,b.y)<=view.height&&Mathf.Max(a.x,b.x)>=0&&Mathf.Max(a.y,b.y)>=0)
                        Line(a,b,view.small?3:4,Mint);
                    a=b;
                }
            }
            if(e.State==A13.State.Idle){
                for(int i=0;i<missions13HasStart.Length;i++){
                    if(!missions13HasStart[i]||!Missions13Waiting(i))continue;
                    var p=view.Project(missions13Starts[i]);
                    if(!view.Inside(p,-8))continue;
                    float r=view.small?5:9;
                    Circle(p,r+2,Ink,dot);Circle(p,r,Gold,dot);
                    if(view.small)continue;
                    Center("!",p.x-8,p.y-10,16,20,14,Ink,bold);
                    var a=missions13Book.Activities[i];
                    Fill(p.x+13,p.y-11,220,22,missions13Shade);
                    Text(a.Texts[a.Title],p.x+18,p.y-11,214,22,13,Gold,bold);
                }
                return;
            }
            for(int i=0;i<e.MarkerCount;i++){
                var m=e.Markers[i];
                var p=view.Project(new Vector2(m.X,m.Y));
                if(!view.Inside(p,-6))continue;
                Color c=m.Kind==A13.Mark.Person||m.Kind==A13.Mark.Vehicle?Mint:m.Kind==A13.Mark.Next?Muted:Gold;
                float r=view.small?4:7;
                Circle(p,r+2,Ink,dot);Circle(p,r,c,dot);
            }
        }
    }
}
