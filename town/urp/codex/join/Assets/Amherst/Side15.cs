using System;
using System.Globalization;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Rendering;
using Object=UnityEngine.Object;

// Things to do between missions: fares, street races, stunts, hidden finds and a
// statistics page. Starts itself; play, errands and missions hooks are taken.
// Off with -nosidejobs. Probe: -sidejobs15Probe.
namespace Amherst
{
    public sealed partial class Homecoming
    {
        internal bool Side15Alive=>ready&&data!=null&&town!=null;
        internal bool Side15Walking=>walking;
        internal bool Side15Clean=>cleanFrame;
        internal int Side15Page=>page;
        internal bool Side15PhoneUp=>up14;
        internal bool Side15Aboard=>aboard14;
        internal bool Side15PhoneOver=>Over14();
        internal bool Side15Mask(Key key)=>Mask14(key);
        internal bool Side15Tap(Key key)=>Tap(key);
        internal bool Side15Held(Key key)=>Held(key);
        internal float Side15Speed=>speed;
        internal Vector2 Side15Player=>player;
        internal float Side15Heading=>heading;
        internal Transform Side15Car=>car;
        internal int Side15Impacts=>crash8Impacts;
        internal float Side15LastDv=>crash8LastDv;
        internal void Side15Tell(string message,float seconds=3)=>Tell(message,seconds);
        internal void Side15Hold(Vector3 eye,Vector3 aim,float fov)=>HoldCamera(eye,aim,fov);
        internal void Side15FreeCam()=>ReleaseCamera();
        internal Mesh Side15Shell(int type)=>town!=null?town.Street13Shell(type):null;
        internal bool Side15Resident(Vector2 map)=>town!=null&&town.Tile(map)!=null;
    }

    [DefaultExecutionOrder(80)]
    public sealed partial class Side15Host:MonoBehaviour
    {
        const string Side15SaveKey="amherst.sidejobs.v1";
        const Key Side15TaxiKey=Key.Digit5,Side15FoodKey=Key.Digit6,Side15StatsKey=Key.Digit7,Side15RaceKey=Key.Digit8,Side15QuitKey=Key.Digit9;
        const float Side15HoldNeed=.55f;
        static Side15Host side15Live;
        static readonly Color Side15Ink=new Color(.045f,.092f,.136f,.95f);
        static readonly Color Side15Milk=new Color(1,.956f,.838f);
        static readonly Color Side15Gold=new Color(1,.745f,.234f);
        static readonly Color Side15Mint=new Color(.34f,.906f,.814f);
        static readonly Color Side15Mute=new Color(.68f,.765f,.77f);
        static readonly Color Side15Shade=new Color(.018f,.03f,.044f,.88f);

        Homecoming side15Game;
        bool side15On,side15Ready,side15Fault,side15Probe,side15Probed,side15Logged,side15Stats,side15HeldCam;
        float side15TaxiHold,side15FoodHold,side15SaveClock,side15Scale=1,side15W=1280,side15H=720;
        float side15SlowLeft,side15SlowWas=1;
        int side15SeenImpacts;
        Vector2 side15LastMap=new Vector2(1e9f,1e9f);
        GUIStyle side15Label;
        Font side15Normal,side15Bold;
        Texture2D side15Dot;
        AudioSource side15Voice;
        AudioClip side15Chime,side15FindClip,side15RaceClip;
        Material side15Glow,side15Body,side15WheelMat,side15Wood;
        Mesh side15Arch,side15Wheel,side15Cube,side15Ball,side15Spike,side15Ramp,side15Arrow;
        readonly Material[] side15Paint=new Material[3];

        int side15Fares,side15Foods,side15RaceWins,side15JumpsFound,side15FindsFound,side15StuntPays,side15BestCombo;
        int side15TaxiStreak,side15FoodStreak;
        readonly float[] side15Best=new float[6];
        readonly byte[] side15JumpBit=new byte[12];
        readonly byte[] side15FindBit=new byte[40];
        readonly byte[] side15SetPaid=new byte[5];
        readonly byte[] side15RaceWon=new byte[6];

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Side15Boot(){
            if(side15Live!=null)return;
            bool probe=Valley.Has("-sidejobs15Probe");
            if(!probe&&Valley.Off("sidejobs"))return;
            var go=new GameObject("Side jobs");
            DontDestroyOnLoad(go);
            side15Live=go.AddComponent<Side15Host>();
            side15Live.side15Probe=probe;
        }

        void Awake(){
            side15Normal=Resources.Load<Font>("barlow600");
            side15Bold=Resources.Load<Font>("barlow800");
            side15Dot=Side15MakeDot();
            side15Label=new GUIStyle{clipping=TextClipping.Clip,padding=new RectOffset(),wordWrap=false};
            if(!Valley.Testing)Side15Load();
        }

        void Update(){
            if(side15Fault)return;
            try{Side15Tick();}
            catch(Exception e){Side15Fail(e);}
        }

        void LateUpdate(){
            if(side15Fault||!side15Ready)return;
            try{
                Side15DrawWorld();
                if(!Valley.Testing){
                    side15SaveClock+=Valley.RealDt;
                    if(side15SaveClock>12){side15SaveClock=0;Side15Save();}
                }
            }catch(Exception e){Side15Fail(e);}
        }

        void OnGUI(){
            if(side15Fault||!side15Ready||Event.current==null||Event.current.type!=EventType.Repaint)return;
            try{Side15DrawHud();}
            catch(Exception e){Side15Fail(e);}
        }

        void OnApplicationQuit(){if(!Valley.Testing)Side15Save();}
        void OnApplicationFocus(bool focus){if(!focus&&!Valley.Testing)Side15Save();}

        void OnDestroy(){
            Side15Dispose();
            if(side15Live==this)side15Live=null;
        }

        void Side15Fail(Exception e){
            if(side15Fault)return;
            side15Fault=true;
            Valley.Disable("sidejobs",e.GetType().Name+": "+e.Message);
            Debug.LogException(e);
            Side15RestoreTime();
            if(side15HeldCam&&side15Game!=null){side15Game.Side15FreeCam();side15HeldCam=false;}
            if(side15Probe){
                Debug.Log("PROBE FAIL sidejobs boot 1 0");
                Application.Quit();
            }
        }

        void Side15Tick(){
            var game=Homecoming.Game;
            if(game==null||!game.Side15Alive){
                if(side15Ready)Side15ResetLocal();
                side15Game=null;
                return;
            }
            if(side15Game!=game){side15Game=game;side15Ready=false;}
            if(!side15Ready){
                Side15Start(game);
                return;
            }
            if(side15Probe&&!side15Probed){side15Probed=true;Side15Probe(game);return;}
            if(Valley.Off("sidejobs"))return;

            float dt=Valley.Paused?0:Valley.Dt;
            Side15WatchPlace(game);
            Side15SlowClock();
            if(side15Stats){
                if(Valley.Page!=0||game.Side15Clean)side15Stats=false;
                else if(!Valley.Testing&&!game.Side15PhoneUp&&game.Side15Tap(Side15StatsKey))side15Stats=false;
                return;
            }
            if(!Valley.Testing&&Valley.Page==0&&!game.Side15Clean&&!game.Side15PhoneUp&&!game.Side15Aboard&&!game.Side15PhoneOver
                &&!game.Side15Mask(Side15StatsKey)&&game.Side15Tap(Side15StatsKey)){
                side15Stats=true;
                return;
            }
            if(Valley.Paused||game.Side15Clean||Valley.Page!=0)return;
            Side15ReadKeys(game,dt);
            Side15JobsTick(game,dt);
            Side15RacesTick(game,dt);
            Side15StuntsTick(game,dt);
            Side15FindsTick(game,dt);
            side15SeenImpacts=game.Side15Impacts;
        }

        void Side15Start(Homecoming game){
            side15On=!Valley.Off("sidejobs")||side15Probe;
            if(!side15On)return;
            Side15MakeMeshes();
            Side15MakeAudio();
            Side15JobsStart();
            Side15RacesStart(game);
            Side15StuntsStart(game);
            Side15FindsStart(game);
            side15SeenImpacts=game.Side15Impacts;
            side15Ready=true;
            if(!side15Logged){
                side15Logged=true;
                Debug.Log("AMHERST sidejobs ready: races "+Side15RaceCount+" jumps "+Side15JumpCount+" finds "+Side15FindCount);
            }
        }

        void Side15ResetLocal(){
            Side15JobsClear("left the place");
            Side15RaceClear(false);
            Side15StuntBreak(false);
            Side15RestoreTime();
            if(side15HeldCam&&side15Game!=null){side15Game.Side15FreeCam();side15HeldCam=false;}
            side15Stats=false;
            side15LastMap=new Vector2(1e9f,1e9f);
        }

        void Side15WatchPlace(Homecoming game){
            var map=game.Side15Player;
            if((map-side15LastMap).sqrMagnitude>90*90&&side15LastMap.x<1e8f)Side15ResetLocal();
            side15LastMap=map;
        }

        void Side15ReadKeys(Homecoming game,float dt){
            if(Valley.Testing||game.Side15PhoneUp||game.Side15Aboard||game.Side15PhoneOver)return;
            bool driving=!game.Side15Walking;
            if(driving&&!game.Side15Mask(Side15TaxiKey)&&game.Side15Held(Side15TaxiKey)){
                side15TaxiHold+=Valley.RealDt;
                if(side15TaxiHold>=Side15HoldNeed){side15TaxiHold=-9;Side15ToggleJob(game,false);}
            }else side15TaxiHold=0;
            if(driving&&!game.Side15Mask(Side15FoodKey)&&game.Side15Held(Side15FoodKey)){
                side15FoodHold+=Valley.RealDt;
                if(side15FoodHold>=Side15HoldNeed){side15FoodHold=-9;Side15ToggleJob(game,true);}
            }else side15FoodHold=0;
            if(!game.Side15Mask(Side15RaceKey)&&game.Side15Tap(Side15RaceKey))Side15RaceTryStart(game);
            if(side15RaceOn&&!game.Side15Mask(Side15QuitKey)&&game.Side15Tap(Side15QuitKey))Side15RaceClear(true);
        }

        void Side15SlowClock(){
            if(side15SlowLeft<=0)return;
            side15SlowLeft-=Valley.RealDt;
            if(side15Game!=null&&side15HeldCam){
                var car=Valley.CarPos;
                var side=Vector3.Cross(Vector3.up,Valley.PlayerForward).normalized;
                if(side.sqrMagnitude<.1f)side=Vector3.right;
                side15Game.Side15Hold(car+side*7.5f+Vector3.up*2.4f-Valley.PlayerForward*1.5f,car+Vector3.up*.8f,48);
            }
            if(side15SlowLeft<=0||Valley.Paused)Side15EndSlow();
        }

        void Side15BeginSlow(Homecoming game){
            if(side15SlowLeft>0)return;
            side15SlowWas=Time.timeScale>0?Time.timeScale:1;
            Time.timeScale=.32f;
            side15SlowLeft=1.15f;
            side15HeldCam=true;
            var car=Valley.CarPos;
            var side=Vector3.Cross(Vector3.up,Valley.PlayerForward).normalized;
            game.Side15Hold(car+side*7.5f+Vector3.up*2.4f,car+Vector3.up*.8f,48);
        }

        void Side15EndSlow(){
            Side15RestoreTime();
            side15SlowLeft=0;
            if(side15HeldCam&&side15Game!=null){side15Game.Side15FreeCam();side15HeldCam=false;}
        }

        void Side15RestoreTime(){
            if(Time.timeScale<.99f||Time.timeScale>1.01f)Time.timeScale=side15SlowWas>0?side15SlowWas:1;
        }

        bool Side15HitHard(Homecoming game){
            if(game.Side15Walking)return false;
            if(game.Side15Impacts!=side15SeenImpacts&&game.Side15LastDv>5.5f)return true;
            if((Valley.CarRot*Vector3.up).y<.25f)return true;
            return false;
        }

        void Side15Pay(Homecoming game,int dollars,string why){
            if(dollars==0||game==null)return;
            if(dollars<0&&game.StreetCash<-dollars)return;
            game.StreetPay(dollars,why);
        }

        void Side15ChimePlay(AudioClip clip,float gain){
            if(clip==null||side15Voice==null||Valley.Muted)return;
            side15Voice.PlayOneShot(clip,gain);
        }

        void Side15MakeAudio(){
            side15Voice=gameObject.AddComponent<AudioSource>();
            side15Voice.playOnAwake=false;side15Voice.spatialBlend=0;side15Voice.loop=false;
            side15Chime=Side15Tone("side15 fare",660,880,.16f);
            side15FindClip=Side15Tone("side15 find",520,780,.22f);
            side15RaceClip=Side15Tone("side15 race",440,660,.28f);
        }

        static AudioClip Side15Tone(string name,float a,float b,float seconds){
            const int rate=22050;
            int n=Mathf.Max(32,Mathf.RoundToInt(seconds*rate));
            var samples=new float[n];
            for(int i=0;i<n;i++){
                float t=i/(float)rate;
                float env=Mathf.Sin(Mathf.PI*i/(n-1));
                float f=Mathf.Lerp(a,b,i/(float)(n-1));
                samples[i]=Mathf.Sin(t*f*Mathf.PI*2)*env*.35f;
            }
            var clip=AudioClip.Create(name,n,1,rate,false);
            clip.SetData(samples,0);
            return clip;
        }

        void Side15MakeMeshes(){
            side15Glow=Valley.NewMaterial("LitEmissive");
            if(side15Glow!=null){side15Glow.SetColor("_BaseColor",new Color(.2f,.7f,.65f));LitGlow.Set(side15Glow,new Color(.25f,.85f,.75f)*1400);}
            side15Body=Valley.NewMaterial("Lit");
            side15WheelMat=Valley.NewMaterial("Lit");
            if(side15WheelMat!=null){side15WheelMat.SetColor("_BaseColor",new Color(.04f,.04f,.045f));side15WheelMat.SetFloat("_Smoothness",.2f);}
            Color[] paints={new Color(.72f,.18f,.14f),new Color(.16f,.28f,.62f),new Color(.82f,.74f,.28f)};
            for(int i=0;i<3;i++){
                side15Paint[i]=Valley.NewMaterial("Lit");
                if(side15Paint[i]!=null){side15Paint[i].SetColor("_BaseColor",paints[i]);side15Paint[i].SetFloat("_Smoothness",.55f);}
            }
            side15Wood=Valley.NewMaterial("Lit");
            if(side15Wood!=null){side15Wood.SetColor("_BaseColor",new Color(.46f,.29f,.14f));side15Wood.SetFloat("_Smoothness",.22f);side15Wood.SetFloat("_Metallic",0);}
            side15Arch=Side15ArchMesh();
            side15Wheel=Side15WheelMesh();
            side15Cube=Side15BoxMesh();
            side15Ball=Side15BallMesh();
            side15Spike=Side15SpikeMesh();
            side15Ramp=Side15RampMesh();
            side15Arrow=Side15ArrowMesh();
        }

        void Side15DrawWorld(){
            if(!side15Ready||side15Game==null||Valley.Off("sidejobs"))return;
            if(side15Game.Side15Clean)return;
            Side15DrawRivals();
            Side15DrawGates();
            Side15DrawFinds();
            Side15DrawJobMark();
            Side15DrawRamps();
        }

        static void Side15Put(Mesh mesh,Material material,Matrix4x4 pose){
            if(mesh==null||material==null)return;
            Graphics.RenderMesh(new RenderParams(material){receiveShadows=true,shadowCastingMode=ShadowCastingMode.On},mesh,0,pose);
        }

        void Side15Dispose(){
            Side15RestoreTime();
            if(side15HeldCam&&side15Game!=null){side15Game.Side15FreeCam();side15HeldCam=false;}
            if(!Valley.Testing)Side15Save();
            Side15DropRamps();
            Side15Drop(ref side15Glow);Side15Drop(ref side15Body);Side15Drop(ref side15WheelMat);Side15Drop(ref side15Wood);
            for(int i=0;i<side15Paint.Length;i++)Side15Drop(ref side15Paint[i]);
            Side15DropMesh(ref side15Arch);Side15DropMesh(ref side15Wheel);Side15DropMesh(ref side15Cube);
            side15Ball=null; // Unity owns the shared sphere.
            Side15DropMesh(ref side15Spike);Side15DropMesh(ref side15Ramp);Side15DropMesh(ref side15Arrow);
            if(side15Dot){Object.Destroy(side15Dot);side15Dot=null;}
            if(side15Chime){Object.Destroy(side15Chime);side15Chime=null;}
            if(side15FindClip){Object.Destroy(side15FindClip);side15FindClip=null;}
            if(side15RaceClip){Object.Destroy(side15RaceClip);side15RaceClip=null;}
            if(side15Voice){Object.Destroy(side15Voice);side15Voice=null;}
            side15Ready=false;side15Game=null;
        }

        static void Side15Drop(ref Material m){if(m){Object.Destroy(m);m=null;}}
        static void Side15DropMesh(ref Mesh m){if(m){Object.Destroy(m);m=null;}}

        void Side15Save(){
            if(Valley.Testing||!side15Ready)return;
            var inv=CultureInfo.InvariantCulture;
            var bits=new char[40];
            for(int i=0;i<40;i++)bits[i]=side15FindBit[i]!=0?'1':'0';
            var jumps=new char[12];
            for(int i=0;i<12;i++)jumps[i]=side15JumpBit[i]!=0?'1':'0';
            var won=new char[6];
            for(int i=0;i<6;i++)won[i]=side15RaceWon[i]!=0?'1':'0';
            string best="";
            for(int i=0;i<6;i++){if(i>0)best+=",";best+=side15Best[i].ToString("0.###",inv);}
            string text=side15Fares+"|"+side15Foods+"|"+side15RaceWins+"|"+side15JumpsFound+"|"+side15FindsFound+"|"+side15StuntPays+"|"+side15BestCombo
                +"|"+side15TaxiStreak+"|"+side15FoodStreak+"|"+new string(bits)+"|"+new string(jumps)+"|"+new string(won)+"|"+best
                +"|"+side15SetPaid[0]+side15SetPaid[1]+side15SetPaid[2]+side15SetPaid[3]+side15SetPaid[4];
            PlayerPrefs.SetString(Side15SaveKey,text);
            PlayerPrefs.Save();
        }

        void Side15Load(){
            if(!PlayerPrefs.HasKey(Side15SaveKey))return;
            string text=PlayerPrefs.GetString(Side15SaveKey,"");
            if(string.IsNullOrEmpty(text))return;
            var p=text.Split('|');
            if(p.Length<13)return;
            int.TryParse(p[0],out side15Fares);int.TryParse(p[1],out side15Foods);int.TryParse(p[2],out side15RaceWins);
            int.TryParse(p[3],out side15JumpsFound);int.TryParse(p[4],out side15FindsFound);int.TryParse(p[5],out side15StuntPays);
            int.TryParse(p[6],out side15BestCombo);int.TryParse(p[7],out side15TaxiStreak);int.TryParse(p[8],out side15FoodStreak);
            Side15Bits(p[9],side15FindBit);Side15Bits(p[10],side15JumpBit);Side15Bits(p[11],side15RaceWon);
            var times=p[12].Split(',');
            for(int i=0;i<6&&i<times.Length;i++)float.TryParse(times[i],NumberStyles.Float,CultureInfo.InvariantCulture,out side15Best[i]);
            if(p.Length>13&&p[13].Length>=5)for(int i=0;i<5;i++)side15SetPaid[i]=(byte)(p[13][i]=='1'?1:0);
            side15JumpsFound=Side15Count(side15JumpBit);
            side15FindsFound=Side15Count(side15FindBit);
        }

        static void Side15Bits(string s,byte[] into){
            if(s==null)return;
            for(int i=0;i<into.Length&&i<s.Length;i++)into[i]=(byte)(s[i]=='1'?1:0);
        }
        static int Side15Count(byte[] bits){int n=0;for(int i=0;i<bits.Length;i++)if(bits[i]!=0)n++;return n;}

        int Side15Percent(){
            int races=0;for(int i=0;i<6;i++)if(side15RaceWon[i]!=0)races++;
            float got=races+side15JumpsFound+side15FindsFound+Mathf.Min(side15Fares+side15Foods,20)+Mathf.Min(side15StuntPays,10);
            float all=6+12+40+20+10;
            return Mathf.Clamp(Mathf.RoundToInt(100f*got/all),0,100);
        }

        static Texture2D Side15MakeDot(){
            var tex=new Texture2D(32,32,TextureFormat.RGBA32,false);
            for(int y=0;y<32;y++)for(int x=0;x<32;x++){
                float dx=x-15.5f,dy=y-15.5f;
                tex.SetPixel(x,y,dx*dx+dy*dy<210?Color.white:Color.clear);
            }
            tex.Apply(false,true);return tex;
        }

        static Mesh Side15ArchMesh(){
            var m=new Mesh{vertexBufferTarget=LitMesh.Vertices,indexBufferTarget=LitMesh.Indices,name="side15 arch"};
            var v=new Vector3[24];
            var t=new int[108];
            Side15BoxInto(v,t,0,new Vector3(-3.4f,0,-.12f),new Vector3(-3.05f,4.2f,.12f));
            Side15BoxInto(v,t,8,new Vector3(3.05f,0,-.12f),new Vector3(3.4f,4.2f,.12f));
            Side15BoxInto(v,t,16,new Vector3(-3.4f,3.85f,-.12f),new Vector3(3.4f,4.25f,.12f));
            m.vertices=v;m.triangles=t;m.RecalculateNormals();m.RecalculateBounds();
            return m;
        }

        static void Side15BoxInto(Vector3[] v,int[] t,int vo,Vector3 a,Vector3 b){
            v[vo]=new Vector3(a.x,a.y,a.z);v[vo+1]=new Vector3(b.x,a.y,a.z);v[vo+2]=new Vector3(b.x,b.y,a.z);v[vo+3]=new Vector3(a.x,b.y,a.z);
            v[vo+4]=new Vector3(a.x,a.y,b.z);v[vo+5]=new Vector3(b.x,a.y,b.z);v[vo+6]=new Vector3(b.x,b.y,b.z);v[vo+7]=new Vector3(a.x,b.y,b.z);
            int[] q={0,2,1,0,3,2,4,5,6,4,6,7,0,1,5,0,5,4,2,3,7,2,7,6,0,4,7,0,7,3,1,2,6,1,6,5};
            int to=vo/8*36;
            for(int i=0;i<36;i++)t[to+i]=vo+q[i];
        }

        static Mesh Side15BoxMesh(){
            var m=new Mesh{vertexBufferTarget=LitMesh.Vertices,indexBufferTarget=LitMesh.Indices,name="side15 box"};
            var v=new Vector3[8];var t=new int[36];
            Side15BoxInto(v,t,0,new Vector3(-.5f,-.5f,-.5f),new Vector3(.5f,.5f,.5f));
            m.vertices=v;m.triangles=t;m.RecalculateNormals();m.RecalculateBounds();return m;
        }

        // One even arc: at 57 mph a 58 m radius asks 1.1 g of the springs. Tighter, and the nose digs in.
        internal const float Side15RampLen=13f,Side15RampWide=4.2f,Side15RampRadius=58f;
        internal static float Side15RampRise(float s){
            s=Mathf.Clamp(s,0,Side15RampLen);
            return Side15RampRadius-Mathf.Sqrt(Side15RampRadius*Side15RampRadius-s*s);
        }
        // Tilted with the road, its front edge just under the surface. The collider and the picture both stand here.
        internal static void Side15RampPose(WorldData data,Vector2 lip,Vector2 dir,out Vector3 at,out Quaternion turn){
            var low=data.World(lip-dir*Side15RampLen,-.015f);var high=data.World(lip,-.015f);
            at=(low+high)*.5f;turn=Quaternion.LookRotation(high-low,Vector3.up);
        }

        // Wooden kicker: low at -Z, lip at +Z, 13 m long, 4.2 m wide, 1.5 m high, closed sides.
        static Mesh Side15RampMesh(){
            const int slices=26;
            float hw=Side15RampWide*.5f,len=Side15RampLen;
            int n=slices+1;
            var v=new Vector3[n*4+8];
            var t=new System.Collections.Generic.List<int>(n*24+36);
            for(int i=0;i<n;i++){
                float u=i/(float)slices;
                float z=Mathf.Lerp(-len*.5f,len*.5f,u);
                float y=Side15RampRise(u*len);
                int o=i*4;
                v[o]=new Vector3(-hw,y,z);v[o+1]=new Vector3(hw,y,z);
                v[o+2]=new Vector3(-hw,0,z);v[o+3]=new Vector3(hw,0,z);
            }
            void Quad(int a,int b,int c,int d){t.Add(a);t.Add(c);t.Add(b);t.Add(a);t.Add(d);t.Add(c);}   // clockwise from outside: seen and driven on from there
            for(int i=0;i<slices;i++){
                int a=i*4,b=a+4;
                Quad(a,a+1,b+1,b);
                Quad(a+2,b+2,b+3,a+3);
                Quad(a,b,b+2,a+2);
                Quad(a+1,a+3,b+3,b+1);
            }
            int last=slices*4;
            Quad(0,2,3,1);
            Quad(last,last+1,last+3,last+2);
            var m=new Mesh{vertexBufferTarget=LitMesh.Vertices,indexBufferTarget=LitMesh.Indices,name="side15 ramp",vertices=v,triangles=t.ToArray()};
            m.RecalculateNormals();m.RecalculateBounds();
            return m;
        }

        static Mesh Side15ArrowMesh(){
            var m=new Mesh{vertexBufferTarget=LitMesh.Vertices,indexBufferTarget=LitMesh.Indices,name="side15 arrow"};
            var v=new Vector3[16];var t=new int[72];
            Side15BoxInto(v,t,0,new Vector3(-.04f,0,-.04f),new Vector3(.04f,1.15f,.04f));
            Side15BoxInto(v,t,8,new Vector3(-.38f,1.05f,-.03f),new Vector3(.38f,1.55f,.03f));
            m.vertices=v;m.triangles=t;m.RecalculateNormals();m.RecalculateBounds();
            return m;
        }

        static Mesh Side15WheelMesh(){
            var m=new Mesh{vertexBufferTarget=LitMesh.Vertices,indexBufferTarget=LitMesh.Indices,name="side15 wheel"};
            const int n=10;
            var v=new Vector3[n*2];var t=new int[n*6];
            for(int i=0;i<n;i++){
                float a=i/(float)n*Mathf.PI*2;
                float y=Mathf.Cos(a)*.34f,z=Mathf.Sin(a)*.34f;
                v[i]=new Vector3(-.12f,y,z);v[i+n]=new Vector3(.12f,y,z);
                int j=(i+1)%n;
                int k=i*6;
                t[k]=i;t[k+1]=j;t[k+2]=i+n;t[k+3]=j;t[k+4]=j+n;t[k+5]=i+n;
            }
            m.vertices=v;m.triangles=t;m.RecalculateNormals();m.RecalculateBounds();return m;
        }

        static Mesh Side15BallMesh(){
            var src=GameObject.CreatePrimitive(PrimitiveType.Sphere);
            var mesh=src.GetComponent<MeshFilter>().sharedMesh;
            src.SetActive(false);
            Object.Destroy(src);
            return mesh;
        }

        static Mesh Side15SpikeMesh(){
            var m=new Mesh{vertexBufferTarget=LitMesh.Vertices,indexBufferTarget=LitMesh.Indices,name="side15 spike"};
            m.vertices=new[]{new Vector3(0,.7f,0),new Vector3(.45f,-.3f,.45f),new Vector3(.45f,-.3f,-.45f),new Vector3(-.45f,-.3f,-.45f),new Vector3(-.45f,-.3f,.45f)};
            m.triangles=new[]{0,1,2,0,2,3,0,3,4,0,4,1,1,4,3,1,3,2};
            m.RecalculateNormals();m.RecalculateBounds();return m;
        }

        // Fair clock from route length and the posted limits, in seconds.
        internal static float Side15LimitSeconds(Homecoming game,System.Collections.Generic.List<Vector2> route){
            if(game==null||route==null||route.Count<2)return 45;
            var data=game.TownData;
            float metres=0,seconds=0;
            for(int i=1;i<route.Count;i++){
                float d=Vector2.Distance(route[i-1],route[i]);
                metres+=d;
                var mid=(route[i-1]+route[i])*.5f;
                var dir=route[i]-route[i-1];
                int mph=25;
                if(data!=null&&data.controls!=null&&game.RoadNear(mid,out var road))
                    mph=data.controls.Speed(road.id,mid,dir);
                if(mph<=0)mph=25;
                float pace=Mathf.Max(6f,mph*.44704f*.78f);
                seconds+=d/pace;
            }
            return Mathf.Clamp(seconds+8f+metres*.01f,28f,240f);
        }

        void Side15Probe(Homecoming game){
            int fails=0;
            void Line(bool pass,string what,int a,int b){
                if(pass)Debug.Log("PROBE PASS "+what);
                else{fails++;Debug.Log("PROBE FAIL "+what+" "+a+" "+b);}
            }
            Line(Side15RaceCount==6,"six races",Side15RaceCount,6);
            Line(Side15JumpCount==12,"twelve jumps",Side15JumpCount,12);
            Line(Side15FindCount==40,"forty finds",Side15FindCount,40);
            int sets=0;for(int s=0;s<5;s++){int n=0;for(int i=0;i<40;i++)if(side15FindSet[i]==s)n++;if(n==8)sets++;}
            Line(sets==5,"five sets of eight",sets,5);
            var sample=new System.Collections.Generic.List<Vector2>(4){Vector2.zero,new Vector2(100,0)};
            float clock=Side15LimitSeconds(game,sample);
            Line(clock>=28&&clock<=240,"fare clock",(int)clock,28);
            Line(Side15SaveKey=="amherst.sidejobs.v1","save key",Side15SaveKey.Length,18);
            Line(!side15Stats,"stats closed",side15Stats?1:0,0);
            int named=0;
            for(int i=0;i<Side15JumpCount;i++)if(!string.IsNullOrEmpty(side15JumpName[i]))named++;
            Line(named==12,"jump names",named,12);
            Line(fails==0,"sidejobs probe",fails,0);
            Application.Quit();
        }
    }
}
