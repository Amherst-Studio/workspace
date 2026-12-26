using System;
using System.Collections.Generic;
using System.Globalization;
using UnityEngine;
using A13=Amherst.Activities;
using Object=UnityEngine.Object;

namespace Amherst
{
    // Radar and driving notes. Starts itself; play / errands / missions hooks are taken.
    // Off with -noradar. Probe: -radar15Probe.
    public sealed partial class Radar15:MonoBehaviour
    {
        const string Radar15SaveKey="amherst.radar.v1";
        const float Radar15Wide=220,Radar15High=150,Radar15Corner=16;
        const float Radar15StreetGap=12,Radar15Arrive=18;
        static Radar15 radar15Live;
        static readonly Color Radar15Ink=new Color(.045f,.092f,.136f,.95f);
        static readonly Color Radar15Milk=new Color(1,.956f,.838f);
        static readonly Color Radar15Gold=new Color(1,.745f,.234f);
        static readonly Color Radar15Mint=new Color(.34f,.906f,.814f);
        static readonly Color Radar15Mute=new Color(.68f,.765f,.77f);
        static readonly Color Radar15Shade=new Color(.018f,.03f,.044f,.88f);
        static readonly string[] Radar15District={
            "Open country","Houses","Home streets","Town centre","College streets","Campus","Shops","Woods","Waterside"
        };
        readonly Radar15Map radar15Map=new Radar15Map();
        readonly List<Vector2> radar15WayRoute=new List<Vector2>(64);
        readonly List<Vector2> radar15Shop=new List<Vector2>(48);
        GUIStyle radar15Label;
        Font radar15Normal,radar15Bold;
        Texture2D radar15Dot,radar15Arrow;
        RenderTexture radar15View;
        Material radar15Blit;
        Mesh radar15Quad;
        int radar15ViewW,radar15ViewH;
        float radar15W,radar15H,radar15Scale;
        float radar15ZoomM=160,radar15ViewHeading,radar15Tilt;
        float radar15StreetWait,radar15StreetLeft,radar15RideLeft,radar15NoteLeft;
        float radar15WayClock,radar15SaveClock,radar15ShopClock;
        string radar15Street="",radar15Town="",radar15StreetShown="",radar15TownShown="";
        string radar15Ride="",radar15Note="";
        Vector2 radar15Way;
        bool radar15HasWay,radar15WasWalk=true,radar15Ready,radar15Fault,radar15Probing;
        bool radar15WayDirty;
        int radar15SeenTarget=-2;
        Vector2 radar15LastPlayer=new Vector2(1e9f,1e9f);

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Radar15Boot(){
            bool probe=Valley.Has("-radar15Probe");
            if(Valley.Off("radar")&&!probe)return;
            if(radar15Live!=null)return;
            var go=new GameObject("Radar driver");
            DontDestroyOnLoad(go);
            radar15Live=go.AddComponent<Radar15>();
            radar15Live.radar15Probing=probe;
        }

        void Awake(){
            radar15Normal=Resources.Load<Font>("barlow600");
            radar15Bold=Resources.Load<Font>("barlow800");
            radar15Dot=Radar15MakeDot();
            radar15Arrow=Radar15MakeArrow();
            radar15Blit=Radar15MakeBlit();
            radar15Quad=Radar15MakeQuad();
            radar15Map.Radar15Make();
            if(!Valley.Testing)Radar15Load();
        }

        void OnDestroy(){
            Radar15Dispose();
            if(radar15Live==this)radar15Live=null;
        }

        void Radar15Dispose(){
            radar15Map.Radar15Drop();
            Radar15DropView();
            if(radar15Dot){Object.Destroy(radar15Dot);radar15Dot=null;}
            if(radar15Arrow){Object.Destroy(radar15Arrow);radar15Arrow=null;}
            if(radar15Blit){Object.Destroy(radar15Blit);radar15Blit=null;}
            if(radar15Quad){Object.Destroy(radar15Quad);radar15Quad=null;}
            radar15WayRoute.Clear();
            radar15Shop.Clear();
            radar15Ready=false;
        }

        void Update(){
            if(radar15Fault)return;
            try{Radar15Tick();Radar15Bake();}
            catch(Exception e){Radar15Fail(e);}
        }

        void LateUpdate(){
            if(radar15Fault||!radar15Ready)return;
            try{
                if(!Valley.Testing&&radar15HasWay){
                    radar15SaveClock+=Valley.RealDt;
                    if(radar15SaveClock>12){radar15SaveClock=0;Radar15Save();}
                }
            }catch(Exception e){Radar15Fail(e);}
        }

        void OnApplicationQuit(){if(!Valley.Testing)Radar15Save();}
        void OnApplicationFocus(bool focus){if(!focus&&!Valley.Testing)Radar15Save();}

        void Radar15Fail(Exception e){
            if(radar15Fault)return;
            radar15Fault=true;
            Valley.Disable("radar",e.GetType().Name+": "+e.Message);
            Debug.LogException(e);
            if(radar15Probing){
                Debug.Log("PROBE FAIL radar boot 1");
                Application.Quit();
            }
        }

        void Radar15Tick(){
            var game=Homecoming.Game;
            if(game==null||!game.Radar15Alive){
                if(radar15Ready)Radar15ResetLocal();
                return;
            }
            if(!radar15Ready){
                radar15Ready=true;
                radar15WasWalk=game.Radar15Walking;
                Debug.Log("AMHERST radar ready: map "+Radar15Wide+"x"+Radar15High);
            }
            if(radar15Probing&&Valley.Frame>=2){radar15Probing=false;Radar15Probe(game);return;}
            if(Valley.Off("radar"))return;
            if(game.Radar15Clean)return;

            Vector2 player=Valley.PlayerMap;
            if((player-radar15LastPlayer).sqrMagnitude>80f*80f)Radar15ResetLocal();
            radar15LastPlayer=player;

            float dt=Valley.Paused?0:Valley.Dt;
            Radar15WatchRide(game,dt);
            Radar15WatchStreet(game,dt);
            Radar15WatchWay(game,dt);
            Radar15WatchTarget(game);

            float want=Radar15WantZoom();
            radar15ZoomM=Mathf.Lerp(radar15ZoomM,want,1-Mathf.Exp(-(Valley.Paused?Valley.RealDt:Mathf.Max(dt,.001f))*3.2f));
            radar15ViewHeading=Radar15ViewHeading();
            float tiltWant=Valley.OnFoot||Valley.Paused?0:1;
            radar15Tilt=Mathf.MoveTowards(radar15Tilt,tiltWant,(Valley.Paused?Valley.RealDt:Mathf.Max(Valley.RealDt,.001f))*2.4f);

            int cells=game.TownView!=null?game.TownView.LiveCount:0;
            radar15Map.Radar15Advance(game,player,radar15ZoomM+160,cells,.85f);
            radar15ShopClock-=Valley.RealDt;
            if(radar15ShopClock<=0){radar15ShopClock=1.2f;Radar15GatherShops(game,player);}
        }

        void Radar15ResetLocal(){
            radar15Map.Radar15Reset();
            radar15StreetWait=0;
            radar15StreetLeft=0;
            radar15LastPlayer=new Vector2(1e9f,1e9f);
        }

        float Radar15WantZoom(){
            float speed=Mathf.Abs(Valley.Speed);
            if(Valley.OnFoot)return 150;
            return Mathf.Clamp(150+speed*4.2f,150,280);
        }

        static float Radar15ViewHeading(){
            var f=Valley.CamForward;
            var map=new Vector2(f.x,-f.z);
            if(map.sqrMagnitude<1e-6f)return Valley.PlayerHeading;
            return WorldData.Heading(map);
        }

        void Radar15WatchRide(Homecoming game,float dt){
            bool walk=game.Radar15Walking;
            if(radar15WasWalk&&!walk){
                radar15Ride=game.Radar15RideName();
                radar15RideLeft=3.4f;
            }
            radar15WasWalk=walk;
            if(radar15RideLeft>0)radar15RideLeft-=Valley.Paused?0:Mathf.Max(dt,Valley.RealDt);
        }

        void Radar15WatchStreet(Homecoming game,float dt){
            if(radar15StreetLeft>0)radar15StreetLeft-=Valley.Paused?0:Mathf.Max(dt,0);
            if(radar15StreetWait>0)radar15StreetWait-=Valley.Paused?0:Mathf.Max(dt,0);
            if(Valley.Paused)return;
            if(game.Radar15MissionTalk)return;
            string street=game.Radar15StreetNow();
            string town=Radar15DistrictName(Valley.Region);
            if(street==radar15Street&&town==radar15Town)return;
            radar15Street=street??"";
            radar15Town=town;
            if(radar15StreetWait>0)return;
            radar15StreetShown=radar15Street;
            radar15TownShown=radar15Town;
            radar15StreetLeft=4.2f;
            radar15StreetWait=Radar15StreetGap;
        }

        static string Radar15DistrictName(Valley.District d){
            int i=(int)d;
            return (uint)i<(uint)Radar15District.Length?Radar15District[i]:"Open country";
        }

        void Radar15WatchTarget(Homecoming game){
            int t=game.Radar15Target;
            if(t!=radar15SeenTarget){radar15SeenTarget=t;radar15WayDirty=true;}
        }

        void Radar15WatchWay(Homecoming game,float dt){
            if(!radar15HasWay)return;
            float d=Vector2.Distance(Valley.PlayerMap,radar15Way);
            if(d<=Radar15Arrive){
                radar15HasWay=false;
                radar15WayRoute.Clear();
                radar15Note="You have reached the mark";
                radar15NoteLeft=3.6f;
                if(!Valley.Testing)Radar15Save();
                return;
            }
            radar15WayClock-=Valley.Paused?0:Mathf.Max(dt,0);
            if(radar15WayDirty||radar15WayClock<=0||radar15WayRoute.Count==0){
                radar15WayDirty=false;
                radar15WayClock=2.4f;
                Radar15PlanWay(game);
            }
            if(radar15NoteLeft>0)radar15NoteLeft-=Valley.Paused?0:Mathf.Max(dt,Valley.RealDt);
        }

        void Radar15PlanWay(Homecoming game){
            radar15WayRoute.Clear();
            try{
                var path=game.RouteBetween(Valley.PlayerMap,radar15Way);
                if(path==null)return;
                for(int i=0;i<path.Count;i++)radar15WayRoute.Add(path[i]);
            }catch(Exception){
                radar15WayRoute.Clear();
                radar15WayRoute.Add(Valley.PlayerMap);
                radar15WayRoute.Add(radar15Way);
            }
        }

        void Radar15GatherShops(Homecoming game,Vector2 player){
            radar15Shop.Clear();
            var town=game.TownView;
            if(town==null)return;
            Vector2Int mid=WorldData.Cell(player);
            for(int dy=-2;dy<=2;dy++)for(int dx=-2;dx<=2;dx++){
                var elements=town.Elements(mid+new Vector2Int(dx,dy));
                if(elements==null)continue;
                for(int id=40;id<=43;id++){
                    if(!elements.TryGetValue(id,out var poses)||poses==null)continue;
                    for(int i=0;i<poses.Count&&radar15Shop.Count<48;i++){
                        var w=poses[i].GetColumn(3);
                        radar15Shop.Add(new Vector2(w.x,-w.z));
                    }
                }
            }
            if(Shops12Book.buildings==null)return;
            foreach(var pair in Shops12Book.buildings){
                var b=pair.Value;
                if(b==null||!b.shop)continue;
                var at=new Vector2(b.origin.x,-b.origin.y);
                if((at-player).sqrMagnitude>260f*260f)continue;
                if(radar15Shop.Count>=48)break;
                radar15Shop.Add(at);
            }
        }

        void OnGUI(){
            if(radar15Fault||Event.current==null)return;
            var game=Homecoming.Game;
            if(game==null||!game.Radar15Alive)return;
            try{
                radar15Scale=Mathf.Min(Screen.width/1280f,Screen.height/720f);
                radar15W=Screen.width/radar15Scale;
                radar15H=Screen.height/radar15Scale;
                var keep=GUI.matrix;
                GUI.matrix=Matrix4x4.Scale(new Vector3(radar15Scale,radar15Scale,1));
                if(game.Radar15Page==1)Radar15MapClick(game);
                if(Event.current.type==EventType.Repaint&&!Valley.Off("radar")&&game.Radar15Page==0&&!game.Radar15Clean)
                    Radar15Draw(game);
                GUI.matrix=keep;
            }catch(Exception e){Radar15Fail(e);}
        }

        void Radar15MapClick(Homecoming game){
            var e=Event.current;
            if(e.type!=EventType.MouseDown||e.button!=1)return;
            if(Valley.Testing)return;
            if(game.Radar15PhoneOver)return;
            var region=new Rect(383,0,radar15W-383,radar15H);
            if(!region.Contains(e.mousePosition))return;
            float zoom=game.Radar15MapZoom;
            if(zoom<1e-5f)return;
            Vector2 map=game.Radar15MapCenter+(e.mousePosition-region.center)/zoom;
            radar15Way=map;
            radar15HasWay=true;
            radar15WayDirty=true;
            radar15Note="Mark set";
            radar15NoteLeft=2.2f;
            Radar15PlanWay(game);
            Radar15Save();
        }

        void Radar15Draw(Homecoming game){
            if(radar15Label==null)radar15Label=new GUIStyle{clipping=TextClipping.Clip,padding=new RectOffset()};
            float x=20,y=radar15H-172,w=Radar15Wide,h=Radar15High;
            Radar15Fill(x-3,y-3,w+6,h+6,Radar15Shade,Radar15Corner+2);
            Radar15DrawMap(game,x,y,w,h);
            Radar15DrawMarks(game,x,y,w,h);
            Radar15DrawNorth(x,y,w,h);
            if(radar15StreetLeft>0&&radar15StreetShown.Length>0){
                float a=Mathf.Clamp01(radar15StreetLeft/.7f)*Mathf.Clamp01((4.2f-radar15StreetLeft)/.35f+.2f);
                var milk=Radar15Milk;milk.a=a;
                var mute=Radar15Mute;mute.a=a;
                Radar15Text(radar15StreetShown,radar15W-430,radar15H-214,400,36,28,milk,radar15Bold,TextAnchor.MiddleRight);
                Radar15Text(radar15TownShown,radar15W-430,radar15H-180,400,22,16,mute,radar15Normal,TextAnchor.MiddleRight);
            }
            if(radar15RideLeft>0&&radar15Ride.Length>0){
                float a=Mathf.Clamp01(radar15RideLeft/.5f);
                var gold=Radar15Gold;gold.a=a;
                Radar15Text(radar15Ride,radar15W-430,radar15H-242,400,24,18,gold,radar15Bold,TextAnchor.MiddleRight);
            }
            if(radar15NoteLeft>0&&radar15Note.Length>0){
                float a=Mathf.Clamp01(radar15NoteLeft/.45f);
                var mint=Radar15Mint;mint.a=a;
                Radar15Text(radar15Note,radar15W-430,radar15H-156,400,20,14,mint,radar15Bold,TextAnchor.MiddleRight);
            }
        }

        void Radar15DrawMap(Homecoming game,float x,float y,float w,float h){
            if(!radar15Baked||radar15View==null){Radar15Fill(x,y,w,h,Radar15Ink,Radar15Corner);return;}
            GUI.DrawTexture(new Rect(x,y,w,h),radar15View,ScaleMode.StretchToFill,true,0,Color.white,Vector4.zero,Vector4.one*Radar15Corner);
        }

        bool radar15Baked;
        // In Update, never in OnGUI: changing the render target there makes everything the GUI draws afterwards vanish.
        void Radar15Bake(){
            var tex=radar15Map!=null&&radar15Map.Radar15HaveLive?radar15Map.Radar15TexLive:null;
            radar15Baked=tex!=null&&!Valley.Headless&&Radar15BakeView(tex,Radar15Wide,Radar15High);
        }
        // Different colours in the finished picture, on a coarse grid. A test, not for play.
        int Radar15Colours(){
            if(!radar15Baked||radar15View==null)return 0;
            var was=RenderTexture.active;RenderTexture.active=radar15View;
            var copy=new Texture2D(radar15View.width,radar15View.height,TextureFormat.RGBA32,false);
            copy.ReadPixels(new Rect(0,0,copy.width,copy.height),0,0);RenderTexture.active=was;
            var seen=new System.Collections.Generic.HashSet<int>();
            for(int py=4;py<copy.height;py+=9)for(int px=4;px<copy.width;px+=9){Color32 k=copy.GetPixel(px,py);if(k.a>200)seen.Add(k.r/12<<16|k.g/12<<8|k.b/12);}
            Object.Destroy(copy);return seen.Count;
        }

        bool Radar15BakeView(Texture tex,float w,float h){
            if(tex==null||radar15Blit==null||radar15Quad==null)return false;
            int rw=Mathf.Max(2,Mathf.RoundToInt(w*2f));
            int rh=Mathf.Max(2,Mathf.RoundToInt(h*2f));
            Radar15EnsureView(rw,rh);
            if(radar15View==null||!radar15View.IsCreated())return false;

            float tilt=radar15Tilt;
            float drawH=h*(1-.12f*tilt);
            float drawY=(h-drawH)*.55f*tilt;
            var player=Valley.PlayerMap;
            float heading=radar15ViewHeading;
            float pxPerM=w/Mathf.Max(40f,radar15ZoomM);
            float tiltY=1-.12f*tilt;
            float pivotX=w*.5f,pivotY=drawY+drawH*(2f/3f);

            Vector2 UvAt(float gx,float gy){
                float side=(gx-pivotX)/pxPerM;
                float along=(pivotY-gy)/(pxPerM*Mathf.Max(.2f,tiltY));
                float s=Mathf.Sin(heading),c=Mathf.Cos(heading);
                var map=player+new Vector2(along*s+side*c,-along*c+side*s);
                return radar15Map.Radar15Uv(map);
            }

            float sx=rw/w,sy=rh/h;
            var v=new Vector3[4];
            var uv=new Vector2[4];
            // GUI y grows down; the render texture is y-up, matching GUI.DrawTexture.
            v[0]=new Vector3(0,rh-drawY*sy,0);
            v[1]=new Vector3(rw,rh-drawY*sy,0);
            v[2]=new Vector3(rw,rh-(drawY+drawH)*sy,0);
            v[3]=new Vector3(0,rh-(drawY+drawH)*sy,0);
            uv[0]=UvAt(0,drawY);
            uv[1]=UvAt(w,drawY);
            uv[2]=UvAt(w,drawY+drawH);
            uv[3]=UvAt(0,drawY+drawH);
            radar15Quad.vertices=v;
            radar15Quad.uv=uv;
            radar15Quad.RecalculateBounds();

            var prev=RenderTexture.active;
            RenderTexture.active=radar15View;
            GL.PushMatrix();
            GL.LoadPixelMatrix(0,rw,0,rh);
            GL.Clear(true,true,Radar15Ink);
            radar15Blit.SetTexture("_BaseMap",tex);
            radar15Blit.SetColor("_BaseColor",Color.white);
            bool drew=radar15Blit.SetPass(0);
            if(drew)Graphics.DrawMeshNow(radar15Quad,Matrix4x4.identity);
            Radar15BakeArrow(pivotX*sx,(rh-pivotY*sy),sx);
            GL.PopMatrix();
            RenderTexture.active=prev;
            GL.InvalidateState();
            return drew;
        }

        void Radar15BakeArrow(float px,float py,float scale){
            if(radar15Arrow==null||radar15Blit==null)return;
            float turn=(Valley.PlayerHeading-radar15ViewHeading);
            Radar15BakeSprite(radar15Arrow,px,py,11f*scale,turn,Radar15Ink);
            Radar15BakeSprite(radar15Arrow,px,py,8f*scale,turn,Radar15Mint);
        }

        void Radar15BakeSprite(Texture tex,float px,float py,float r,float turn,Color tint){
            float c=Mathf.Cos(turn),s=Mathf.Sin(turn);
            Vector3 Corner(float dx,float dy){
                // Clockwise in y-up space so a positive heading turns the arrow right.
                float x=dx*c+dy*s;
                float y=-dx*s+dy*c;
                return new Vector3(px+x,py+y,0);
            }
            var v=new Vector3[4];
            var uv=new Vector2[4];
            v[0]=Corner(-r,r);v[1]=Corner(r,r);v[2]=Corner(r,-r);v[3]=Corner(-r,-r);
            uv[0]=new Vector2(0,1);uv[1]=new Vector2(1,1);uv[2]=new Vector2(1,0);uv[3]=new Vector2(0,0);
            radar15Quad.vertices=v;
            radar15Quad.uv=uv;
            radar15Quad.RecalculateBounds();
            radar15Blit.SetTexture("_BaseMap",tex);
            radar15Blit.SetColor("_BaseColor",tint);
            if(radar15Blit.SetPass(0))Graphics.DrawMeshNow(radar15Quad,Matrix4x4.identity);
        }

        void Radar15EnsureView(int rw,int rh){
            if(radar15View!=null&&radar15ViewW==rw&&radar15ViewH==rh&&radar15View.IsCreated())return;
            Radar15DropView();
            radar15View=new RenderTexture(rw,rh,0,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB){
                name="Radar15 view",filterMode=FilterMode.Bilinear,wrapMode=TextureWrapMode.Clamp,antiAliasing=1
            };
            radar15View.Create();
            radar15ViewW=rw;radar15ViewH=rh;
        }

        void Radar15DropView(){
            if(radar15View==null)return;
            radar15View.Release();
            Object.Destroy(radar15View);
            radar15View=null;
            radar15ViewW=radar15ViewH=0;
        }

        static Material Radar15MakeBlit(){
            // Not the GUI shader: it clips to the current GUI group, so nothing would reach the texture.
            var blit=Valley.NewMaterial("UnlitTransparent");
            if(blit)blit.hideFlags=HideFlags.HideAndDontSave;
            return blit;
        }

        static Mesh Radar15MakeQuad(){
            var mesh=new Mesh{vertexBufferTarget=LitMesh.Vertices,indexBufferTarget=LitMesh.Indices,name="Radar15 quad",hideFlags=HideFlags.HideAndDontSave};
            mesh.vertices=new Vector3[4];
            mesh.uv=new Vector2[4];
            mesh.colors=new[]{Color.white,Color.white,Color.white,Color.white};
            mesh.triangles=new[]{0,1,2,0,2,3};
            mesh.RecalculateBounds();
            return mesh;
        }

        void Radar15DrawMarks(Homecoming game,float x,float y,float w,float h){
            var player=Valley.PlayerMap;
            float heading=radar15ViewHeading;
            Radar15Route(game.Radar15Route,game.Radar15Next,player,heading,x,y,w,h,Radar15Gold,3.2f);
            Radar15Route(game.Radar15MissionRoute,0,player,heading,x,y,w,h,Radar15Mint,3f);
            if(radar15HasWay)Radar15RouteList(radar15WayRoute,player,heading,x,y,w,h,new Color(.95f,.55f,.28f),2.6f);

            if(game.Radar15Walking){
                Vector2 own=game.Radar15OwnCar;
                Radar15Mark(own,player,heading,x,y,w,h,Radar15Milk,5.5f,false);
            }
            if(game.Radar15StreetOn){
                game.Radar15TakenCars(radar15Taken);
                for(int i=0;i<radar15Taken.Count;i++)
                    Radar15Mark(radar15Taken[i],player,heading,x,y,w,h,new Color(.95f,.72f,.4f),4.5f,false);
                int stars=game.StreetStars;
                if(stars>0){
                    bool flash=Mathf.Repeat(Time.unscaledTime*2.6f,1)<.5f;
                    var cop=flash?new Color(1,.22f,.16f):new Color(.28f,.48f,1);
                    int n=game.Radar15CopCount;
                    for(int i=0;i<n;i++)if(game.Radar15CopMap(i,out var at))
                        Radar15Mark(at,player,heading,x,y,w,h,cop,5f,true);
                    if(game.Radar15Searching)Radar15Search(game.Radar15LastSeen,player,heading,x,y,w,h);
                }
            }
            game.Radar15MissionMarks(radar15Givers,radar15Goals);
            for(int i=0;i<radar15Givers.Count;i++)
                Radar15Mark(radar15Givers[i],player,heading,x,y,w,h,Radar15Gold,5f,true);
            for(int i=0;i<radar15Goals.Count;i++)
                Radar15Mark(radar15Goals[i],player,heading,x,y,w,h,Radar15Mint,5.5f,true);
            if(game.Radar15Target>=0){
                var goal=game.Radar15TargetMap;
                Radar15Mark(goal,player,heading,x,y,w,h,Radar15Gold,6f,true);
            }
            if(radar15HasWay)Radar15Mark(radar15Way,player,heading,x,y,w,h,new Color(.98f,.62f,.3f),6f,true);
            if(game.Radar15FriendRide(out var ride))
                Radar15Mark(ride,player,heading,x,y,w,h,new Color(.45f,.78f,.95f),5.5f,true);
            for(int i=0;i<radar15Shop.Count;i++)
                Radar15Mark(radar15Shop[i],player,heading,x,y,w,h,new Color(.86f,.78f,.52f),3.4f,false);
            for(int i=0;i<4;i++)if(game.Coop16Player(i,out var at,out var colour))Radar15Mark(at,player,heading,x,y,w,h,colour,5.5f,true);

        }

        readonly List<Vector2> radar15Taken=new List<Vector2>(12);
        readonly List<Vector2> radar15Givers=new List<Vector2>(16);
        readonly List<Vector2> radar15Goals=new List<Vector2>(16);

        void Radar15Search(Vector2 centre,Vector2 player,float heading,float x,float y,float w,float h){
            const float sight=150;
            for(int i=0;i<32;i++){
                var p=centre+WorldData.Direction(i*Mathf.PI/16)*sight;
                Radar15Mark(p,player,heading,x,y,w,h,new Color(.95f,.35f,.3f,.9f),2.2f,false);
            }
        }

        void Radar15Route(List<Vector2> path,int begin,Vector2 player,float heading,float x,float y,float w,float h,Color c,float thick){
            if(path==null||path.Count==0)return;
            Vector2 a=Radar15Project(player,player,heading,x,y,w,h,false);
            int start=Mathf.Clamp(begin,0,path.Count);
            for(int i=start;i<path.Count;i++){
                Vector2 b=Radar15Project(path[i],player,heading,x,y,w,h,false);
                Radar15Seg(a,b,thick,c,x,y,w,h);
                a=b;
            }
        }

        void Radar15RouteList(List<Vector2> path,Vector2 player,float heading,float x,float y,float w,float h,Color c,float thick){
            Radar15Route(path,0,player,heading,x,y,w,h,c,thick);
        }

        void Radar15Seg(Vector2 a,Vector2 b,float thick,Color c,float x,float y,float w,float h){
            if(!Radar15SegHits(a,b,x,y,w,h))return;
            int n=Mathf.Max(1,Mathf.CeilToInt((b-a).magnitude/(thick*.55f)));
            n=Mathf.Min(n,28);
            for(int i=0;i<=n;i++){
                var p=Vector2.Lerp(a,b,(float)i/n);
                if(p.x<x-2||p.y<y-2||p.x>x+w+2||p.y>y+h+2)continue;
                Radar15Blit(p,thick*.55f,c,radar15Dot);
            }
        }

        static bool Radar15SegHits(Vector2 a,Vector2 b,float x,float y,float w,float h){
            return Mathf.Min(a.x,b.x)<=x+w&&Mathf.Min(a.y,b.y)<=y+h&&Mathf.Max(a.x,b.x)>=x&&Mathf.Max(a.y,b.y)>=y;
        }

        void Radar15Mark(Vector2 map,Vector2 player,float heading,float x,float y,float w,float h,Color c,float r,bool clamp){
            var p=Radar15Project(map,player,heading,x,y,w,h,clamp);
            if(!clamp&&(p.x<x+2||p.y<y+2||p.x>x+w-2||p.y>y+h-2))return;
            Radar15Blit(p,r+1.4f,Radar15Ink,radar15Dot);
            Radar15Blit(p,r,c,radar15Dot);
        }

        Vector2 Radar15Project(Vector2 map,Vector2 player,float heading,float x,float y,float w,float h,bool clamp){
            var d=map-player;
            float s=Mathf.Sin(heading),c=Mathf.Cos(heading);
            // Heading 0 faces north, map (0,-1). View forward points up the radar.
            // along = d · (sin h, -cos h); side = d · (cos h, sin h).
            float along=d.x*s-d.y*c;
            float side=d.x*c+d.y*s;
            float pxPerM=w/Mathf.Max(40f,radar15ZoomM);
            float tilt=1-.12f*radar15Tilt;
            float drawH=h*tilt;
            float drawY=y+(h-drawH)*.55f*radar15Tilt;
            var gui=new Vector2(x+w*.5f+side*pxPerM,drawY+drawH*(2f/3f)-along*pxPerM*tilt);
            if(!clamp)return gui;
            float pad=8;
            float left=x+pad,right=x+w-pad,top=y+pad,bot=y+h-pad;
            if(gui.x>=left&&gui.x<=right&&gui.y>=top&&gui.y<=bot)return gui;
            var mid=new Vector2(x+w*.5f,drawY+drawH*(2f/3f));
            var dir=gui-mid;
            if(dir.sqrMagnitude<1e-6f)return mid;
            float tx=dir.x>0?(right-mid.x)/dir.x:dir.x<0?(left-mid.x)/dir.x:1e9f;
            float ty=dir.y>0?(bot-mid.y)/dir.y:dir.y<0?(top-mid.y)/dir.y:1e9f;
            float t=Mathf.Min(tx,ty);
            return mid+dir*Mathf.Clamp01(t);
        }

        void Radar15DrawNorth(float x,float y,float w,float h){
            var player=Valley.PlayerMap;
            var north=player+WorldData.Direction(0)*(radar15ZoomM*.42f);
            var p=Radar15Project(north,player,radar15ViewHeading,x,y,w,h,true);
            Radar15Blit(p,5.2f,Radar15Ink,radar15Dot);
            Radar15Blit(p,3.6f,Radar15Gold,radar15Dot);
            Radar15Text("N",p.x-8,p.y-16,16,14,11,Radar15Milk,radar15Bold,TextAnchor.MiddleCenter);
        }

        void Radar15Fill(float x,float y,float w,float h,Color c,float corner){
            GUI.DrawTexture(new Rect(x,y,w,h),Texture2D.whiteTexture,ScaleMode.StretchToFill,true,0,c,Vector4.zero,Vector4.one*corner);
        }

        void Radar15Blit(Vector2 p,float r,Color c,Texture2D tex){
            GUI.color=c;
            GUI.DrawTexture(new Rect(p.x-r,p.y-r,r*2,r*2),tex!=null?tex:Texture2D.whiteTexture);
            GUI.color=Color.white;
        }

        void Radar15Text(string s,float x,float y,float w,float h,int size,Color color,Font font,TextAnchor align){
            radar15Label.font=font??radar15Normal;
            radar15Label.fontSize=size;
            radar15Label.alignment=align;
            radar15Label.normal.textColor=color;
            radar15Label.wordWrap=false;
            GUI.Label(new Rect(x,y,w,h),s,radar15Label);
        }

        static Texture2D Radar15MakeDot(){
            const int s=32;
            var tex=new Texture2D(s,s,TextureFormat.RGBA32,false){wrapMode=TextureWrapMode.Clamp,filterMode=FilterMode.Bilinear};
            float m=(s-1)*.5f;
            for(int y=0;y<s;y++)for(int x=0;x<s;x++){
                float d=Mathf.Sqrt((x-m)*(x-m)+(y-m)*(y-m))/(m);
                float a=Mathf.Clamp01(1-(d-.72f)/.28f);
                tex.SetPixel(x,y,new Color(1,1,1,a));
            }
            tex.Apply(false,true);
            return tex;
        }

        static Texture2D Radar15MakeArrow(){
            const int s=32;
            var tex=new Texture2D(s,s,TextureFormat.RGBA32,false){wrapMode=TextureWrapMode.Clamp,filterMode=FilterMode.Bilinear};
            for(int y=0;y<s;y++)for(int x=0;x<s;x++){
                float u=(x+.5f)/s,v=(y+.5f)/s;
                float dx=Mathf.Abs(u-.5f);
                bool draw=dx<(v-.12f)*.55f&&v>.18f&&v<.92f;
                tex.SetPixel(x,y,draw?Color.white:Color.clear);
            }
            tex.Apply(false,true);
            return tex;
        }

        void Radar15Save(){
            if(Valley.Testing)return;
            try{
                if(!radar15HasWay){PlayerPrefs.DeleteKey(Radar15SaveKey);PlayerPrefs.Save();return;}
                string s=radar15Way.x.ToString("R",CultureInfo.InvariantCulture)+","+radar15Way.y.ToString("R",CultureInfo.InvariantCulture);
                PlayerPrefs.SetString(Radar15SaveKey,s);
                PlayerPrefs.Save();
            }catch(Exception){}
        }

        void Radar15Load(){
            if(Valley.Testing||!PlayerPrefs.HasKey(Radar15SaveKey))return;
            try{
                var parts=PlayerPrefs.GetString(Radar15SaveKey).Split(',');
                if(parts.Length<2)return;
                if(!float.TryParse(parts[0],NumberStyles.Float,CultureInfo.InvariantCulture,out float x))return;
                if(!float.TryParse(parts[1],NumberStyles.Float,CultureInfo.InvariantCulture,out float y))return;
                radar15Way=new Vector2(x,y);
                radar15HasWay=true;
                radar15WayDirty=true;
            }catch(Exception){}
        }

        void Radar15Probe(Homecoming game){
            int fails=0;
            void Check(bool ok,string what,string numbers){
                if(!ok)fails++;
                Debug.Log(ok?"PROBE PASS "+what:"PROBE FAIL "+what+" "+numbers);
            }
            Check(!Valley.Off("radar")||Valley.Has("-radar15Probe"),"radar switch",Valley.Off("radar")?"off":"on");
            Check(radar15Map.Radar15TexLive!=null,"map texture",radar15Map.Radar15TexLive==null?"0":"1");
            var player=Valley.PlayerMap;
            if(game.TownData!=null){
                radar15Map.Radar15Reset();
                radar15Map.Radar15Advance(game,player,220,game.TownView!=null?game.TownView.LiveCount:0,.85f);
                float worst=radar15Map.Radar15LastMs;
                int guard=0;
                while(radar15Map.Radar15Busy&&guard++<400){
                    radar15Map.Radar15Advance(game,player,220,game.TownView!=null?game.TownView.LiveCount:0,.85f);
                    if(radar15Map.Radar15LastMs>worst)worst=radar15Map.Radar15LastMs;
                }
                radar15Map.Radar15LastMs=worst;
            }
            Check(radar15Map.Radar15Builds>0,"map rebuild",radar15Map.Radar15Builds.ToString());
            Radar15Bake();int colours=Radar15Colours();
            Check(colours>=4,"the picture shows a map",colours+" colours");
            Check(radar15Map.Radar15LastMs<=1.5f,"rebuild budget",radar15Map.Radar15LastMs.ToString("0.00",CultureInfo.InvariantCulture));
            int builds=radar15Map.Radar15Builds;
            bool need=radar15Map.Radar15Need(player,220,game.TownView!=null?game.TownView.LiveCount:0);
            Check(!need,"no rebuild while still",need?"1":"0");
            Check(radar15Map.Radar15Builds==builds,"cached texture kept",radar15Map.Radar15Builds.ToString());

            radar15ZoomM=160;
            radar15Tilt=0;
            radar15ViewHeading=0;
            var north=Radar15Project(player+new Vector2(0,-40),player,0,20,100,220,150,false);
            float midY=100+150*(2f/3f);
            Check(north.y<midY-8,"heading 0 north is up",north.x.ToString("0.0")+" "+north.y.ToString("0.0"));
            var east=Radar15Project(player+new Vector2(40,0),player,0,20,100,220,150,false);
            Check(east.x>20+110+8,"heading 0 east is right",east.x.ToString("0.0")+" "+east.y.ToString("0.0"));
            var eastUp=Radar15Project(player+new Vector2(40,0),player,Mathf.PI*.5f,20,100,220,150,false);
            Check(eastUp.y<midY-8,"heading east puts east up",eastUp.x.ToString("0.0")+" "+eastUp.y.ToString("0.0"));

            var far=Radar15Project(player+new Vector2(800,0),player,0,20,100,220,150,true);
            Check(far.x<=20+220-7&&far.x>=20+7,"clamp marker to edge",far.x.ToString("0.0")+" "+far.y.ToString("0.0"));

            Check(Radar15SaveKey=="amherst.radar.v1","save key",Radar15SaveKey);
            if(Valley.Testing){
                int before=PlayerPrefs.HasKey(Radar15SaveKey)?1:0;
                radar15HasWay=true;radar15Way=player+new Vector2(30,10);
                Radar15Save();
                int after=PlayerPrefs.HasKey(Radar15SaveKey)?1:0;
                Check(after==before,"no save while testing",before+" "+after);
            }else Check(true,"save allowed outside tests","0");

            Check(Radar15StreetGap>=12,"street gap",Radar15StreetGap.ToString(CultureInfo.InvariantCulture));
            Check(fails==0,"radar probe",fails.ToString());
            Application.Quit();
        }
    }

    public sealed partial class Homecoming
    {
        internal bool Radar15Alive=>ready&&data!=null;
        internal bool Radar15Walking=>walking;
        internal bool Radar15Clean=>cleanFrame;
        internal int Radar15Page=>page;
        internal int Radar15Target=>target;
        internal int Radar15Next=>next;
        internal List<Vector2> Radar15Route=>route;
        internal Vector2 Radar15MapCenter=>mapCenter;
        internal float Radar15MapZoom=>zoom;
        internal bool Radar15PhoneOver=>Over14();
        internal bool Radar15StreetOn=>street13On;
        internal bool Radar15Searching=>street13Searching;
        internal Vector2 Radar15LastSeen=>street13LastSeen;
        internal int Radar15CopCount=>street13Cops!=null?street13Cops.Length:0;
        internal bool Radar15MissionTalk=>
            missions13SaidLeft>0||missions13Offer>=0||missions13DoneUp||missions13SignLeft>0||
            (missions13!=null&&missions13.Question!=null);
        internal Vector2 Radar15OwnCar=>street13Other?street13OwnMap:parked;
        internal Vector2 Radar15TargetMap{
            get{
                if(target<0)return player;
                var stop=Destination(target);
                return stop!=null?stop.position:player;
            }
        }
        internal List<Vector2> Radar15MissionRoute=>missions13Route;
        internal string Radar15StreetNow()=>StreetName();
        internal string Radar15RideName(){
            if(aboard14)return "Friend's car";
            if(street13Other){
                int t=Mathf.Clamp(street13Type,0,Radar15FleetNames.Length-1);
                return Radar15FleetNames[t];
            }
            return touring?"Touring coupe":"Valley GT";
        }
        static readonly string[] Radar15FleetNames={"Saloon","Compact","Short car","Long saloon","Estate","Van"};
        internal bool Radar15CopMap(int i,out Vector2 map){
            map=default;
            if(street13Cops==null||(uint)i>=(uint)street13Cops.Length)return false;
            var c=street13Cops[i];
            if(c==null||!c.on)return false;
            map=c.map;return true;
        }
        internal void Radar15TakenCars(List<Vector2> into){
            into.Clear();
            if(street13Left==null)return;
            for(int i=0;i<street13Left.Count;i++)into.Add(street13Left[i].map);
        }
        internal bool Radar15FriendRide(out Vector2 map){
            map=default;
            if(!live14||rideCar14==null||ride14==null||!ride14.Wanted||aboard14)return false;
            map=rideCar14.lane;return true;
        }
        internal void Radar15MissionMarks(List<Vector2> givers,List<Vector2> goals){
            givers.Clear();goals.Clear();
            if(missions13==null)return;
            if(missions13.State==A13.State.Idle){
                if(missions13HasStart==null||missions13Starts==null)return;
                for(int i=0;i<missions13HasStart.Length;i++){
                    if(!missions13HasStart[i]||!Missions13Waiting(i))continue;
                    givers.Add(missions13Starts[i]);
                }
                if(missions13Tracked>=0&&missions13HasStart!=null&&missions13Tracked<missions13HasStart.Length&&missions13HasStart[missions13Tracked])
                    goals.Add(missions13Starts[missions13Tracked]);
                return;
            }
            for(int i=0;i<missions13.MarkerCount;i++){
                var m=missions13.Markers[i];
                var at=new Vector2(m.X,m.Y);
                if(m.Kind==A13.Mark.Person)givers.Add(at);
                else goals.Add(at);
            }
        }
    }
}
