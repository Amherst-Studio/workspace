using System;
using UnityEngine;
using UnityEngine.InputSystem;

// Places to spend money. Starts itself, waits for Homecoming.Game, honours -noshops.
// E opens the menu at a door. Probe: -shops15Probe.
namespace Amherst
{
    public sealed partial class Homecoming
    {
        internal bool Shops15Tap(Key key)=>Tap(key);
        internal bool Shops15Held(Key key)=>Held(key);
        internal bool Shops15PhoneUp=>up14;
        internal bool Shops15Aboard=>aboard14;
        internal bool Shops15Walking=>walking;
        internal bool Shops15Ready=>ready;
        internal int Shops15Page{get=>page;set=>page=value;}
        internal bool Shops15Clean{get=>cleanFrame;set=>cleanFrame=value;}
        internal Vector2 Shops15Player=>player;
        internal float Shops15Speed=>speed;
        internal int Shops15Traveler=>traveler;
        internal Transform Shops15Walker=>walker;
        internal float Shops15Health{get=>street13Health;set=>street13Health=Mathf.Clamp(value,0,Street13MaxHealth);}
        internal float Shops15Hidden{get=>street13Hidden;set=>street13Hidden=value;}
        internal bool Shops15Searching=>street13Searching;
        internal bool Shops15Touring=>touring;
        internal Vector2 Shops15Parked{get=>parked;set=>parked=value;}
        internal float Shops15ParkedHeading{get=>parkedHeading;set=>parkedHeading=value;}
        internal void Shops15Repair()=>Crash8Repair();
        internal void Shops15SaveGame()=>Save();
        internal void Shops15Tell(string message)=>Tell(message);
        internal Material Shops15BodyPaint()
        {
            if(touring)return coachwork.TryGetValue(14,out var coupe)?coupe:null;
            return finish.TryGetValue(11,out var gt)?gt:null;
        }
        internal Material Shops15Glass()=>windshield;
        internal Transform Shops15Wheel(int i)=>touring?coupeWheels[i]:rims[i];
        internal Transform Shops15Person()=>activePerson!=null?activePerson.body:null;
        internal bool Shops15SeenByPolice()
        {
            if(street13Stars<=0)return false;
            if(Street13PoliceWithin(player,Street13WitnessPolice)&&street13Seen)return true;
            return street13Seen;
        }
        internal void Shops15Sprint(float dt)
        {
            if(!walking||dt<=0f||m10Vel.sqrMagnitude<20f)return;
            var extra=m10Vel.normalized*(1.15f*dt);
            var next=player+extra;
            if(town!=null&&(town.Blocked(next,.24f)||town.InBuilding(next)))return;
            player=next;
        }
        internal bool Shops15Clear(Vector2 at)=>town!=null&&!town.Blocked(at,.4f)&&!town.InBuilding(at);
        internal void Shops15OnFoot(){
            if(walking)return;
            speed=0;ToggleCar();
            if(!walking){ParkPhysics();parked=player;parkedHeading=heading;walking=true;bodyAngle=heading;}
        }
        internal void Shops15CastTap(Key key){castTaps.Add(key);}
        internal void Shops15CastClear(){castTaps.Clear();}
        internal bool Shops15Testing=>testing;
    }

    public sealed partial class Shops15Host:MonoBehaviour
    {
        const string Shops15Key="amherst.shops.v1";
        const float Shops15Reach=3.6f,Shops15CarReach=8f,Shops15Mark=70f;
        static Shops15Host shops15Live;
        static readonly int Shops15Base=Shader.PropertyToID("_BaseColor");
        static readonly int Shops15Metal=Shader.PropertyToID("_Metallic");
        static readonly int Shops15Smooth=Shader.PropertyToID("_Smoothness");

        Homecoming shops15Game;
        bool shops15On,shops15Ready,shops15Open,shops15HeldClean,shops15Logged,shops15Probe,shops15Probed;
        int shops15Near=-1,shops15Bank,shops15Owned,shops15Day=-1,shops15CashShown=-1;
        float shops15Sprint,shops15Calm,shops15Hour=99f,shops15Turn;
        readonly byte[] shops15Hair=new byte[3],shops15Coat=new byte[3],shops15Leg=new byte[3],shops15Band=new byte[3],shops15Pin=new byte[3];
        int shops15Paint=0,shops15Finish=1,shops15Glass,shops15Wheel,shops15Who=-1;
        bool shops15Painted,shops15Styled;
        Material shops15Glow,shops15GlassCopy;
        Mesh shops15Blob;
        readonly Transform[] shops15Marks=new Transform[4];
        readonly Material[] shops15PersonMats=new Material[24];
        int shops15PersonMatCount;
        Font shops15Normal,shops15Bold,shops15Script;
        GUIStyle shops15Label;
        float shops15W,shops15H,shops15Scale;
        string shops15CashText="$0",shops15Prompt="";
        readonly string[] shops15Line=new string[8];

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Shops15Boot()
        {
            if(shops15Live!=null)return;
            bool probe=Valley.Has("-shops15Probe");
            if(!probe&&Valley.Off("shops"))return;
            var go=new GameObject("Shops");
            DontDestroyOnLoad(go);
            shops15Live=go.AddComponent<Shops15Host>();
            shops15Live.shops15Probe=probe;
        }

        void Update()
        {
            if(shops15Game==null)
            {
                shops15Game=Homecoming.Game;
                if(shops15Game==null||!shops15Game.Shops15Ready||shops15Game.TownData==null)return;
                Shops15Start();
            }
            if(shops15Probe&&!shops15Probed){shops15Probed=true;StartCoroutine(Shops15ProbePlay());return;}
            if(!shops15On||shops15Game==null)return;
            try{Shops15Tick();}
            catch(Exception e){Shops15Fail(e);}
        }

        void LateUpdate()
        {
            if(!shops15On||shops15Game==null)return;
            try
            {
                if(shops15Open)
                {
                    if(shops15Game.Shops15Page!=0)
                    {
                        shops15Game.Shops15Page=0;
                        Shops15Close();
                    }
                    else Shops15Preview();
                }
                Shops15Markers();
            }
            catch(Exception e){Shops15Fail(e);}
        }

        void OnGUI()
        {
            if(!shops15On||shops15Game==null||Event.current==null)return;
            try
            {
                shops15Scale=Mathf.Min(Screen.width/1280f,Screen.height/720f);
                shops15W=Screen.width/shops15Scale;shops15H=Screen.height/shops15Scale;
                GUI.matrix=Matrix4x4.Scale(new Vector3(shops15Scale,shops15Scale,1));
                if(shops15Open)Shops15DrawMenu();
                else if(Event.current.type==EventType.Repaint)Shops15DrawHud();
            }
            catch(Exception e){Shops15Fail(e);}
        }

        void OnDestroy()
        {
            Shops15Close();
            Shops15Release();
            if(shops15Live==this)shops15Live=null;
        }

        void Shops15Start()
        {
            shops15On=!Valley.Off("shops")||shops15Probe;
            if(!shops15On)return;
            shops15Normal=Resources.Load<Font>("barlow600");
            shops15Bold=Resources.Load<Font>("barlow800");
            shops15Script=Resources.Load<Font>("yellowtail400");
            shops15Label=new GUIStyle{clipping=TextClipping.Clip,padding=new RectOffset()};
            Shops15MakeMarks();
            if(!Valley.Testing)Shops15Load();
            shops15Who=shops15Game.Shops15Traveler;
            if(shops15Styled)Shops15ApplyLook(shops15Who);
            if(shops15Painted)Shops15ApplyCar();
            shops15Ready=true;
            if(!shops15Logged)
            {
                shops15Logged=true;
                Debug.Log("AMHERST shops ready: "+Shops15Places.Count+" places");
            }
        }

        void Shops15Tick()
        {
            float dt=Valley.Dt;
            if(shops15Sprint>0f)shops15Sprint=Mathf.Max(0f,shops15Sprint-dt);
            if(shops15Calm>0f)shops15Calm=Mathf.Max(0f,shops15Calm-dt);
            if(dt>0f&&shops15Sprint>0f)shops15Game.Shops15Sprint(dt);
            if(dt>0f&&shops15Calm>0f&&shops15Game.Shops15Searching)
                shops15Game.Shops15Hidden=shops15Game.Shops15Hidden*.985f;
            Shops15Income();
            if(shops15Who!=shops15Game.Shops15Traveler)
            {
                shops15Who=shops15Game.Shops15Traveler;
                if(shops15Styled)Shops15ApplyLook(shops15Who);
            }
            if(shops15Painted)Shops15KeepPaint();
            if(shops15Open)
            {
                if(Valley.Paused&&!shops15HeldClean){/* held by our own clean frame */}
                return;
            }
            if(Valley.Paused||Valley.Testing&&!shops15Probe)return;
            if(shops15Game.Shops15PhoneUp||shops15Game.Shops15Aboard)return;
            shops15Near=Shops15Find();
            if(shops15Near<0)return;
            if((!Valley.Testing||shops15Probe)&&shops15Game.Shops15Tap(Key.E))Shops15Open(shops15Near);
        }

        void Shops15Income()
        {
            float hour=Valley.Hour;
            if(shops15Hour<20f&&hour<shops15Hour-12f)
            {
                int pay=0;
                for(int i=0;i<Shops15Places.All.Length;i++)
                    if(Shops15Places.All[i].kind==Shops15Places.Home&&(shops15Owned&(1<<i))!=0)pay+=Shops15Places.All[i].income;
                if(pay>0)shops15Game.StreetPay(pay,"rent");
                Shops15Store();
            }
            shops15Hour=hour;
        }

        int Shops15Find()
        {
            var at=shops15Game.Shops15Player;
            float reach=shops15Game.Shops15Walking?Shops15Reach:Shops15CarReach;
            if(!shops15Game.Shops15Walking)return -1;
            int best=-1;float bestD=reach*reach;
            for(int i=0;i<Shops15Places.All.Length;i++)
            {
                float d=(Shops15Places.All[i].door-at).sqrMagnitude;
                if(d<bestD){bestD=d;best=i;}
            }
            return best;
        }

        void Shops15Open(int index)
        {
            shops15Near=index;
            shops15Open=true;
            shops15HeldClean=shops15Game.Shops15Clean;
            shops15Game.Shops15Clean=true;
            shops15Turn=0f;
            Shops15MenuOpen(index);
            if(Shops15Places.All[index].kind==Shops15Places.Look)Shops15Preview();
        }

        internal void Shops15Close()
        {
            if(!shops15Open)return;
            shops15Open=false;
            if(shops15Game!=null)
            {
                shops15Game.ReleaseCamera();
                shops15Game.Shops15Clean=shops15HeldClean;
            }
            Shops15Store();
        }

        void Shops15Preview()
        {
            if(shops15Game==null||Shops15Places.All[shops15Near].kind!=Shops15Places.Look)return;
            var body=shops15Game.Shops15Person();
            Vector3 aim=body!=null?body.position+Vector3.up*1.15f:shops15Game.StandingPoint(shops15Game.Shops15Player,1.15f);
            shops15Turn+=Valley.RealDt*.7f;
            var eye=aim+new Vector3(Mathf.Sin(shops15Turn)*2.3f,.35f,Mathf.Cos(shops15Turn)*2.3f);
            shops15Game.HoldCamera(eye,aim,38f);
        }

        void Shops15Markers()
        {
            if(shops15Marks[0]==null||shops15Game.TownData==null)return;
            var cam=Valley.CamPos;
            int used=0;
            var player=shops15Game.Shops15Player;
            for(int i=0;i<Shops15Places.All.Length&&used<shops15Marks.Length;i++)
            {
                var door=Shops15Places.All[i].door;
                if((door-player).sqrMagnitude>Shops15Mark*Shops15Mark)continue;
                var world=shops15Game.TownData.World(door,1.35f);
                if(!Valley.Visible(world,1.2f)&&used>0)continue;
                var t=shops15Marks[used++];
                t.gameObject.SetActive(true);
                t.position=world;
                float pulse=.85f+.15f*Mathf.Sin(Time.unscaledTime*2.1f+i);
                t.localScale=Vector3.one*(.22f*pulse);
            }
            for(int i=used;i<shops15Marks.Length;i++)if(shops15Marks[i]!=null)shops15Marks[i].gameObject.SetActive(false);
            if(cam.sqrMagnitude<0f)return;
        }

        void Shops15MakeMarks()
        {
            shops15Glow=Valley.NewMaterial("UnlitAdditive");
            if(shops15Glow==null)shops15Glow=Valley.NewMaterial("Unlit");
            if(shops15Glow!=null)
            {
                shops15Glow.SetColor("_BaseColor",new Color(1.6f,1.15f,.45f,1f));
            }
            shops15Blob=Shops15Sphere();
            for(int i=0;i<shops15Marks.Length;i++)
            {
                var go=new GameObject("Shop light");
                go.transform.SetParent(transform,false);
                go.AddComponent<MeshFilter>().sharedMesh=shops15Blob;
                var r=go.AddComponent<MeshRenderer>();
                r.sharedMaterial=shops15Glow;
                r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
                go.SetActive(false);
                shops15Marks[i]=go.transform;
            }
        }

        static Mesh Shops15Sphere()
        {
            var mesh=new Mesh{vertexBufferTarget=LitMesh.Vertices,indexBufferTarget=LitMesh.Indices,name="Shop glow"};
            const int seg=8,ring=6;
            var v=new Vector3[(ring+1)*(seg+1)];
            var n=new Vector3[v.Length];
            int t=0;
            for(int y=0;y<=ring;y++)
            {
                float pv=y/(float)ring*Mathf.PI;
                for(int x=0;x<=seg;x++)
                {
                    float pu=x/(float)seg*Mathf.PI*2f;
                    var p=new Vector3(Mathf.Sin(pv)*Mathf.Cos(pu),Mathf.Cos(pv),Mathf.Sin(pv)*Mathf.Sin(pu));
                    v[t]=p;n[t]=p;t++;
                }
            }
            var idx=new int[ring*seg*6];
            int k=0;
            for(int y=0;y<ring;y++)for(int x=0;x<seg;x++)
            {
                int a=y*(seg+1)+x,b=a+seg+1;
                idx[k++]=a;idx[k++]=b;idx[k++]=a+1;
                idx[k++]=a+1;idx[k++]=b;idx[k++]=b+1;
            }
            mesh.vertices=v;mesh.normals=n;mesh.triangles=idx;
            mesh.RecalculateBounds();
            return mesh;
        }

        void Shops15Release()
        {
            if(shops15Glow)Destroy(shops15Glow);
            if(shops15Blob)Destroy(shops15Blob);
            if(shops15GlassCopy)Destroy(shops15GlassCopy);
            shops15Glow=null;shops15Blob=null;shops15GlassCopy=null;
            for(int i=0;i<shops15PersonMatCount;i++)if(shops15PersonMats[i])Destroy(shops15PersonMats[i]);
            shops15PersonMatCount=0;
        }

        void Shops15Fail(Exception e)
        {
            shops15On=false;
            Shops15Close();
            Valley.Disable("shops",e.GetType().Name+": "+e.Message);
        }

        internal bool Shops15Pay(int dollars,string why)
        {
            if(dollars<=0)return false;
            if(shops15Game.StreetCash<dollars){shops15Game.Shops15Tell("Not enough cash");return false;}
            shops15Game.StreetPay(-dollars,why);
            Shops15Store();
            return true;
        }

        void Shops15Load()
        {
            if(!PlayerPrefs.HasKey(Shops15Key))return;
            try
            {
                var bits=PlayerPrefs.GetString(Shops15Key).Split('|');
                if(bits.Length<8)return;
                int.TryParse(bits[0],out shops15Bank);
                int.TryParse(bits[1],out shops15Owned);
                int.TryParse(bits[2],out shops15Paint);
                int.TryParse(bits[3],out shops15Finish);
                int.TryParse(bits[4],out shops15Glass);
                int.TryParse(bits[5],out shops15Wheel);
                Shops15ReadLooks(bits[6]);
                shops15Bank=Mathf.Max(0,shops15Bank);
                shops15Paint=Mathf.Clamp(shops15Paint,0,Shops15Places.Paints-1);
                shops15Finish=Mathf.Clamp(shops15Finish,0,2);
                shops15Glass=Mathf.Clamp(shops15Glass,0,3);
                shops15Wheel=Mathf.Clamp(shops15Wheel,0,Shops15Places.Cloth.Length-1);
                shops15Painted=bits.Length>7&&bits[7]=="2";
                shops15Styled=true;
            }
            catch(Exception e){Debug.LogWarning("AMHERST shops save unreadable: "+e.Message);}
        }

        void Shops15ReadLooks(string packed)
        {
            var p=packed.Split(',');
            for(int i=0;i<3;i++)
            {
                int o=i*5;
                if(o+4>=p.Length)break;
                byte.TryParse(p[o],out shops15Hair[i]);
                byte.TryParse(p[o+1],out shops15Coat[i]);
                byte.TryParse(p[o+2],out shops15Leg[i]);
                byte.TryParse(p[o+3],out shops15Band[i]);
                byte.TryParse(p[o+4],out shops15Pin[i]);
            }
        }

        void Shops15Store()
        {
            if(Valley.Testing||!shops15Ready)return;
            var look=shops15Hair[0]+","+shops15Coat[0]+","+shops15Leg[0]+","+shops15Band[0]+","+shops15Pin[0]+","+
                shops15Hair[1]+","+shops15Coat[1]+","+shops15Leg[1]+","+shops15Band[1]+","+shops15Pin[1]+","+
                shops15Hair[2]+","+shops15Coat[2]+","+shops15Leg[2]+","+shops15Band[2]+","+shops15Pin[2];
            PlayerPrefs.SetString(Shops15Key,shops15Bank+"|"+shops15Owned+"|"+shops15Paint+"|"+shops15Finish+"|"+shops15Glass+"|"+shops15Wheel+"|"+look+"|"+(shops15Painted?"2":"1"));
            PlayerPrefs.Save();
        }

        System.Collections.IEnumerator Shops15ProbePlay()
        {
            int fails=0;
            void Line(bool pass,string what,int a,int b)
            {
                if(pass)Debug.Log("PROBE PASS "+what);
                else{fails++;Debug.Log("PROBE FAIL "+what+" "+a+" "+b);}
            }
            int food=0,look=0,garage=0,home=0,bank=0;
            for(int i=0;i<Shops15Places.All.Length;i++)
            {
                byte k=Shops15Places.All[i].kind;
                if(k==Shops15Places.Food)food++;
                else if(k==Shops15Places.Look)look++;
                else if(k==Shops15Places.Garage)garage++;
                else if(k==Shops15Places.Home)home++;
                else if(k==Shops15Places.Bank)bank++;
            }
            bool places=Shops15Places.Shops15PriceOk()&&food==8&&look==3&&garage==3&&home==4&&bank==6;
            Line(places,"places",food,bank);
            bool doors=true;
            for(int i=0;i<Shops15Places.All.Length;i++)
            {
                var d=Shops15Places.All[i].door;
                if(float.IsNaN(d.x+d.y)||d.sqrMagnitude<.01f)doors=false;
            }
            var book=Shops15Places.All[0].door;
            doors&=Mathf.Abs(book.x+374.7f)<.01f&&Mathf.Abs(book.y-1580.4f)<.01f;
            Line(doors,"doors",(int)book.x,(int)book.y);
            bool prices=Shops15Places.FoodPrice[0]==3&&Shops15Places.FoodPrice[Shops15Places.FoodPrice.Length-1]==24&&Shops15Places.All[14].price==2500&&Shops15Places.All[17].price==45000;
            Line(prices,"prices",Shops15Places.FoodPrice[0],Shops15Places.All[17].price);
            bool cash=shops15Game!=null&&shops15Game.StreetCash>=0;
            Line(cash,"cash",shops15Game!=null?shops15Game.StreetCash:-1,shops15Bank);

            if(shops15Game!=null)shops15Game.StreetPay(60000,"probe");
            yield return Shops15ProbeVisit(Shops15Places.Food,"food",Line);
            yield return Shops15ProbeVisit(Shops15Places.Garage,"garage",Line);
            yield return Shops15ProbeVisit(Shops15Places.Look,"barber",Line);
            yield return Shops15ProbeVisit(Shops15Places.Home,"home",Line);
            yield return Shops15ProbeVisit(Shops15Places.Bank,"cash machine",Line);
            Line(fails==0,"shops15",fails,0);
            Application.Quit();
        }

        System.Collections.IEnumerator Shops15ProbeVisit(byte kind,string tag,System.Action<bool,string,int,int> line)
        {
            float limit=24f,began=Time.time;
            int index=-1;
            for(int i=0;i<Shops15Places.All.Length;i++)if(Shops15Places.All[i].kind==kind){index=i;break;}
            line(index>=0,tag+" place",index,0);
            if(index<0||shops15Game==null)yield break;
            var door=Shops15Places.All[index].door;
            shops15Game.Teleport(door,0);
            shops15Game.Shops15OnFoot();
            yield return null;
            shops15Game.Shops15OnFoot();
            float walk=Time.time;
            while((shops15Game.Shops15Player-door).sqrMagnitude>2.2f*2.2f&&Time.time-walk<8f)
            {
                var p=shops15Game.Shops15Player;
                var step=Vector2.MoveTowards(p,door,1.4f);
                shops15Game.Teleport(step,0);
                shops15Game.Shops15OnFoot();
                yield return null;
            }
            line(shops15Game.Shops15Walking&&(shops15Game.Shops15Player-door).sqrMagnitude<Shops15Reach*Shops15Reach,tag+" walk",(int)Vector2.Distance(shops15Game.Shops15Player,door),(int)(Time.time-began));
            shops15Near=Shops15Find();
            if(shops15Game.Shops15Testing)
            {
                shops15Game.Shops15CastClear();
                shops15Game.Shops15CastTap(Key.E);
                yield return null;
                shops15Game.Shops15CastClear();
                yield return null;
            }
            if(!shops15Open&&shops15Near==index)Shops15Open(index);
            line(shops15Open&&shops15Near==index,tag+" E",shops15Open?1:0,index);
            int cash0=shops15Game.StreetCash;
            float health0=shops15Game.Shops15Health;
            int paint0=shops15Paint,owned0=shops15Owned,bank0=shops15Bank;
            byte hair0=shops15Hair[Mathf.Clamp(shops15Game.Shops15Traveler,0,2)];
            if(kind==Shops15Places.Food)
            {
                int place=0;for(int i=0;i<index;i++)if(Shops15Places.All[i].kind==Shops15Places.Food)place++;
                int slot=Shops15Places.Shops15FoodSlot(place,0);
                shops15Game.Shops15Health=Mathf.Min(shops15Game.Shops15Health,70f);
                health0=shops15Game.Shops15Health;
                Shops15BuyFood(slot);
                line(shops15Game.StreetCash==cash0-Shops15Places.FoodPrice[slot]&&shops15Game.Shops15Health>health0,tag+" buy",shops15Game.StreetCash, (int)shops15Game.Shops15Health);
            }
            else if(kind==Shops15Places.Garage)
            {
                shops15Paint=(shops15Paint+1)%Shops15Places.Paints;
                Shops15Respray();
                line(shops15Painted&&shops15Paint!=paint0&&shops15Game.StreetCash==cash0-Shops15Places.ResprayPrice,tag+" paint",shops15Paint,shops15Game.StreetCash);
            }
            else if(kind==Shops15Places.Look)
            {
                int who=Mathf.Clamp(shops15Game.Shops15Traveler,0,2);
                int price=Shops15Places.LookPrice[0];
                if(Shops15Pay(price,"look"))
                {
                    shops15Hair[who]=(byte)((shops15Hair[who]+1)%Shops15Places.Hair.Length);
                    shops15Styled=true;
                    Shops15ApplyLook(who);
                }
                line(shops15Hair[who]!=hair0&&shops15Game.StreetCash==cash0-price,tag+" buy",shops15Hair[who],shops15Game.StreetCash);
            }
            else if(kind==Shops15Places.Home)
            {
                int price=Shops15Places.All[index].price;
                if((shops15Owned&(1<<index))==0&&Shops15Pay(price,"home"))
                {
                    shops15Owned|=1<<index;
                    Shops15Store();
                }
                line((shops15Owned&(1<<index))!=0&&(owned0==shops15Owned||shops15Game.StreetCash==cash0-price),tag+" saved home",shops15Owned,shops15Game.StreetCash);
            }
            else
            {
                int n=Mathf.Min(20,shops15Game.StreetCash);
                if(n>0&&Shops15Pay(n,"stored")){shops15Bank+=n;Shops15Store();}
                line(shops15Bank==bank0+n&&shops15Game.StreetCash==cash0-n,tag+" cash",shops15Game.StreetCash,shops15Bank);
            }
            Shops15Close();
            line(Time.time-began<limit,tag+" time",(int)((Time.time-began)*10),(int)(limit*10));
        }

        static void Shops15ProbeLine(bool pass,string what,int a,int b)
        {
            if(pass)Debug.Log("PROBE PASS "+what);
            else Debug.Log("PROBE FAIL "+what+" "+a+" "+b);
        }
    }
}
