// The real roads and paths of the map for the simulated player: src/map.json with the speed limits, one-way signs and signals of src/road-survey.json.
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Amherst.Activities;
struct Link{public int To,Road;public float Length;public bool Legal;}
struct Pt{public float X,Y,Mph;public Pt(float x,float y,float m){X=x;Y=y;Mph=m;}}
sealed class Roads {
    const float Cell=60;static readonly float[] Guess={15,25,30,35,55};                      // mph by class where the survey has no sign, as in town.py
    readonly List<float> nx=new List<float>(),ny=new List<float>();readonly List<List<Link>> links=new List<List<Link>>();readonly Dictionary<(int,int),int> nodeAt=new Dictionary<(int,int),int>();
    readonly Dictionary<(int,int),List<(int a,int b,int road)>> grid=new Dictionary<(int,int),List<(int,int,int)>>();readonly List<int> kind=new List<int>();readonly List<float> mph=new List<float>();
    readonly List<(float x,float y)> signals=new List<(float,float)>();bool[] core,foot;readonly Dictionary<(int,int,int,int,int),List<Pt>> known=new Dictionary<(int,int,int,int,int),List<Pt>>();
    int Node(float x,float y){var k=((int)MathF.Round(x*10),(int)MathF.Round(y*10));if(!nodeAt.TryGetValue(k,out int i)){i=nodeAt[k]=nx.Count;nx.Add(x);ny.Add(y);links.Add(new List<Link>());}return i;}
    public Roads(string root){
        var map=Json.Read(File.ReadAllText(Path.Combine(root,"src/map.json")),"map.json");var survey=Json.Read(File.ReadAllText(Path.Combine(root,"src/road-survey.json")),"road-survey.json");int way=0;
        foreach(var r in map["roads"].List){
            int k=(int)r.List[1].Number;int one=0;float limit=k>=0?Guess[k]:12;
            if(k>=0){var t=survey["tags"][survey["wayIds"].List[way++].Number.ToString("0")];if(t!=null){string o=t["oneway"]?.Text;one=o=="yes"?1:o=="-1"?-1:0;string m=t["maxspeed"]?.Text;if(m!=null)limit=float.Parse(m.Split(' ')[0]);}}
            int road=kind.Count;kind.Add(k);mph.Add(limit);var p=r.List[2].List;int last=-1;
            for(int i=0;i+1<p.Count;i+=2){
                int n=Node((float)p[i].Number,(float)p[i+1].Number);if(last>=0&&last!=n){
                    float d=Far(nx[last],ny[last],nx[n],ny[n]);links[last].Add(new Link{To=n,Road=road,Length=d,Legal=k>=0&&one>=0});links[n].Add(new Link{To=last,Road=road,Length=d,Legal=k>=0&&one<=0});
                    int steps=(int)(d/30)+1;var seen=new HashSet<(int,int)>();for(int s=0;s<=steps;s++){var c=(Div(nx[last]+(nx[n]-nx[last])*s/steps),Div(ny[last]+(ny[n]-ny[last])*s/steps));if(seen.Add(c)){if(!grid.TryGetValue(c,out var l))grid[c]=l=new List<(int,int,int)>();l.Add((last,n,road));}}
                }last=n;
            }
        }
        foreach(var q in survey["points"].List)if(q.List[3]["highway"]?.Text=="traffic_signals")signals.Add(((float)q.List[1].Number,(float)q.List[2].Number));
        int start=Near(660,-1045,0,null,out _,out _,out _);var back=new List<List<int>>();for(int i=0;i<nx.Count;i++)back.Add(new List<int>());for(int i=0;i<nx.Count;i++)foreach(var l in links[i])if(l.Legal)back[l.To].Add(i);
        var a=Flood(start,n=>links[n].Where(l=>l.Legal).Select(l=>l.To));var b=Flood(start,n=>back[n]);core=new bool[nx.Count];for(int i=0;i<nx.Count;i++)core[i]=a[i]&&b[i];
        foot=Flood(Near(-398,1660,0,null,out _,out _,out _),n=>links[n].Select(l=>l.To));
    }
    bool[] Flood(int start,Func<int,IEnumerable<int>> next){var seen=new bool[nx.Count];seen[start]=true;var q=new Queue<int>();q.Enqueue(start);while(q.Count>0)foreach(int t in next(q.Dequeue()))if(!seen[t]){seen[t]=true;q.Enqueue(t);}return seen;}
    static int Div(float v)=>(int)MathF.Floor(v/Cell);
    public static float Far(float a,float b,float c,float d)=>MathF.Sqrt((a-c)*(a-c)+(b-d)*(b-d));
    int Near(float x,float y,int low,bool[] net,out float px,out float py,out float dist){
        int best=-1;dist=1e9f;px=x;py=y;
        for(int reach=1;reach<=16&&(best<0||dist>(reach-1)*Cell);reach*=2)for(int i=Div(x)-reach;i<=Div(x)+reach;i++)for(int j=Div(y)-reach;j<=Div(y)+reach;j++)if(grid.TryGetValue((i,j),out var l))foreach(var (a,b,road) in l){
            if(kind[road]<low||net!=null&&(!net[a]||!net[b]))continue;
            float ux=nx[b]-nx[a],uy=ny[b]-ny[a],dd=ux*ux+uy*uy,t=dd<=0?0:Math.Clamp(((x-nx[a])*ux+(y-ny[a])*uy)/dd,0,1),d=Far(x,y,nx[a]+t*ux,ny[a]+t*uy);if(d<dist){dist=d;best=t<.5f?a:b;px=nx[a]+t*ux;py=ny[a]+t*uy;}
        }
        return best;
    }
    /// <summary>mode 0 car: streets, by the one-way signs. 1 bicycle or on foot: all roads and paths.</summary>
    public List<Pt> Route(float ax,float ay,float bx,float by,int mode){
        var key=((int)ax,(int)ay,(int)bx,(int)by,mode);lock(known)if(known.TryGetValue(key,out var old))return old;
        int low=mode==0?0:-2;var net=mode==0?core:foot;int s=Near(ax,ay,low,net,out float sx,out float sy,out _),e=Near(bx,by,low,net,out float ex,out float ey,out _);
        var came=new Dictionary<int,(int from,int road)>();var cost=new Dictionary<int,float>{[s]=0};var q=new PriorityQueue<int,float>();q.Enqueue(s,0);came[s]=(-1,-1);var done=new HashSet<int>();float top=mode==0?30:1;
        while(q.Count>0){
            int n=q.Dequeue();if(!done.Add(n))continue;if(n==e)break;
            foreach(var l in links[n]){
                float c;if(mode==0){if(!l.Legal)continue;c=l.Length/(mph[l.Road]*.447f);}else{if(kind[l.Road]==4&&mph[l.Road]>40)continue;c=l.Length*(kind[l.Road]<0?1:1.15f);}
                float g=cost[n]+c;if(cost.TryGetValue(l.To,out float had)&&had<=g)continue;cost[l.To]=g;came[l.To]=(n,l.Road);q.Enqueue(l.To,g+Far(nx[l.To],ny[l.To],nx[e],ny[e])/top);
            }
        }
        if(!done.Contains(e))throw new Exception($"no way from {ax:0},{ay:0} to {bx:0},{by:0}");
        var o=new List<Pt>();for(int n=e;n>=0;n=came[n].from)o.Add(new Pt(nx[n],ny[n],came[n].road<0?20:mph[came[n].road]));o.Reverse();
        o.Insert(0,new Pt(sx,sy,20));o.Add(new Pt(ex,ey,o[^1].Mph));
        if(o.Count>2&&Far(o[0].X,o[0].Y,o[2].X,o[2].Y)<Far(o[1].X,o[1].Y,o[2].X,o[2].Y))o.RemoveAt(1);if(o.Count>2&&Far(o[^1].X,o[^1].Y,o[^3].X,o[^3].Y)<Far(o[^2].X,o[^2].Y,o[^3].X,o[^3].Y))o.RemoveAt(o.Count-2);
        lock(known)known[key]=o;return o;
    }
    public bool Signal(float x,float y,out int which){for(int i=0;i<signals.Count;i++)if(MathF.Abs(signals[i].x-x)<9&&MathF.Abs(signals[i].y-y)<9){which=i;return true;}which=-1;return false;}
}
/// <summary>How somebody drives and walks.</summary>
sealed class Style{public string Name;public float Limit,Side,Speedup,Brake,Walk,Bike,HitEvery;public bool Lights;
    public static readonly Style Careful=new Style{Name="careful",Limit=.92f,Side=.22f,Speedup=2,Brake=2.5f,Walk=3,Bike=6.2f,Lights=true},Hurried=new Style{Name="hurried",Limit=1.3f,Side=.5f,Speedup=3.2f,Brake=5,Walk=4.2f,Bike=8,HitEvery=110,Lights=false};}
/// <summary>A point that moves along a line with speed limits, bends and red lights.</summary>
sealed class Trip {
    readonly float[] x,y,at,top,bend;readonly int[] light;readonly Style style;int i;public float S,V,X,Y,Heading,Lean;readonly bool wheels;readonly float pull;public bool Done=>S>=at[^1]-.05f;
    public Trip(Roads r,List<Pt> way,Style st,bool wheels,float pace=1,float pull=99){
        style=st;this.wheels=wheels;this.pull=MathF.Min(pull,st.Speedup);int n=way.Count;x=new float[n];y=new float[n];at=new float[n];top=new float[n];bend=new float[n];light=new int[n];int last=-1;
        for(int k=0;k<n;k++){x[k]=way[k].X;y[k]=way[k].Y;light[k]=-1;if(k>0)at[k]=at[k-1]+Roads.Far(x[k-1],y[k-1],x[k],y[k]);top[k]=way[k].Mph*.447f*st.Limit*pace;bend[k]=99;if(wheels&&r.Signal(x[k],y[k],out int l)&&l!=last){light[k]=l;last=l;}}
        for(int k=1;k<n-1;k++){
            float a=MathF.Atan2(x[k]-x[k-1],y[k-1]-y[k]),b=MathF.Atan2(x[k+1]-x[k],y[k]-y[k+1]),t=MathF.Abs(MathF.IEEERemainder(b-a,2*MathF.PI));if(t<.02f)continue;
            float half=MathF.Min(MathF.Min(at[k]-at[k-1],at[k+1]-at[k]),30)/2,radius=MathF.Max(6,half/MathF.Tan(MathF.Min(t,3)/2));bend[k]=MathF.Sqrt(st.Side*9.81f*radius);
        }
        if(wheels)bend[n-1]=0;for(int k=n-2;k>=0;k--)bend[k]=MathF.Min(bend[k],MathF.Sqrt(bend[k+1]*bend[k+1]+2*st.Brake*(at[k+1]-at[k])));
        X=x[0];Y=y[0];if(n>1)Heading=Deg(0);
    }
    float Deg(int k)=>MathF.Atan2(x[k+1]-x[k],y[k]-y[k+1])*(180/MathF.PI);
    public void Step(float dt,float cap,float clock){
        if(Done){V=0;S=at[^1];X=x[^1];Y=y[^1];Lean=0;return;}while(i<x.Length-2&&S>=at[i+1])i++;
        if(!wheels)V=cap;else{
            float want=MathF.Min(cap,top[i+1]);want=MathF.Min(want,MathF.Sqrt(bend[i+1]*bend[i+1]+2*style.Brake*MathF.Max(0,at[i+1]-S)));
            if(style.Lights)for(int k=i+1;k<x.Length&&at[k]-S<60;k++)if(light[k]>=0&&((int)((clock+light[k]*17)/28)&1)==0&&at[k]-S>4)want=MathF.Min(want,MathF.Sqrt(2*style.Brake*MathF.Max(0,at[k]-S-6)));
            V=V<want?MathF.Min(want,V+pull*dt):MathF.Max(want,V-1.6f*style.Brake*dt);if(V<.25f&&at[^1]-S<8)V=.8f;
        }
        S=MathF.Min(at[^1],S+V*dt);while(i<x.Length-2&&S>=at[i+1])i++;float d=at[i+1]-at[i],t=d<=0?1:(S-at[i])/d;X=x[i]+(x[i+1]-x[i])*t;Y=y[i]+(y[i+1]-y[i])*t;if(d>.01f)Heading=Deg(i);
        Lean=wheels&&bend[i+1]<40&&at[i+1]-S<6?MathF.Min(style.Side,V*V/MathF.Max(1,bend[i+1]*bend[i+1])*style.Side):0;
    }
}
