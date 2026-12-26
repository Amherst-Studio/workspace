using System;
using System.Collections.Generic;

namespace Amherst.TownSound
{
    // How much of each layer a place has, 0..1. The order of the numbers in mix.json "districts" and map.json "layers".
    public enum Layer{Leaves,Bare,Pine,Open,Road,People,Insects,Birds,Curb}

    // map.json: areas change the layers and the reverb, points hold a sound, lines are roads, the railway, brooks and shores. x east, y south, metres.
    public sealed class SoundMap
    {
        public const int Layers=9;
        public sealed class Area{public string Id,Space;public float[] P;public float R,Edge,X0,Y0,X1,Y1;public float[] Layer=new float[Layers];public bool[] Has=new bool[Layers];}
        public sealed class Point{public string Id,Sound,Event;public int Index=-1;public float X,Y,H,Gain,From,To=24,Late,Every=1,Clock;}
        public sealed class Line{public string Id,Kind;public float[] P,At;public float Weight,Gain,Length,X0,Y0,X1,Y1,D=1e9f,PX,PY;}      // D, PX, PY: nearest point to the listener, kept fresh for water
        public readonly List<Area> Areas=new List<Area>();public readonly List<Point> Points=new List<Point>();public readonly List<Line> Roads=new List<Line>(),Waters=new List<Line>();
        public Line Rail;public float[] Crossings=new float[0];
        public SoundMap(string json){
            var m=Json.Map(Json.Read(json));
            foreach(var o in Json.List(m["areas"])){
                var a=Json.Map(o);var area=new Area{Id=Json.Str(a,"id"),Space=Json.Str(a,"space",null),P=Json.Nums(a,"p"),R=Json.Num(a,"r"),Edge=Json.Num(a,"edge",10)};
                if(a.TryGetValue("layers",out var l))foreach(var pair in Json.Map(l)){int i=(int)Enum.Parse(typeof(Layer),pair.Key,true);area.Layer[i]=(float)(double)pair.Value;area.Has[i]=true;}
                Box(area.P,area.R+area.Edge,out area.X0,out area.Y0,out area.X1,out area.Y1);Areas.Add(area);
            }
            foreach(var o in Json.List(m["points"])){
                var a=Json.Map(o);var h=Json.Nums(a,"hours");
                Points.Add(new Point{Id=Json.Str(a,"id"),Sound=Json.Str(a,"sound"),Event=Json.Str(a,"event",null),X=Json.Num(a,"x"),Y=Json.Num(a,"y"),H=Json.Num(a,"h"),Gain=Json.Num(a,"gain"),
                    From=h!=null?h[0]:0,To=h!=null?h[1]:24,Late=Json.Num(a,"late"),Every=Json.Num(a,"every",1)});
            }
            foreach(var o in Json.List(m["lines"])){
                var a=Json.Map(o);var line=ReadLine(a);
                if(line.Kind=="rail"){Rail=line;Crossings=Json.Nums(a,"crossings")??Crossings;}else if(line.Kind=="road")Roads.Add(line);else Waters.Add(line);
            }
        }
        public static Line ReadLine(Dictionary<string,object> a){
            var line=new Line{Id=Json.Str(a,"id",null),Kind=Json.Str(a,"kind"),P=Json.Nums(a,"p"),Weight=Json.Num(a,"weight",1),Gain=Json.Num(a,"gain")};
            line.At=new float[line.P.Length/2];
            for(int i=1;i<line.At.Length;i++)line.At[i]=line.At[i-1]+Far(line.P[2*i]-line.P[2*i-2],line.P[2*i+1]-line.P[2*i-1]);
            line.Length=line.At[line.At.Length-1];Box(line.P,0,out line.X0,out line.Y0,out line.X1,out line.Y1);return line;
        }
        public static Area Ring(float[] p){var a=new Area{P=p,Edge=.01f};Box(p,0,out a.X0,out a.Y0,out a.X1,out a.Y1);return a;}
        static float Far(float x,float y)=>MathF.Sqrt(x*x+y*y);
        static void Box(float[] p,float grow,out float x0,out float y0,out float x1,out float y1){
            x0=y0=1e9f;x1=y1=-1e9f;
            for(int i=0;i+1<p.Length;i+=2){x0=MathF.Min(x0,p[i]);x1=MathF.Max(x1,p[i]);y0=MathF.Min(y0,p[i+1]);y1=MathF.Max(y1,p[i+1]);}
            x0-=grow;y0-=grow;x1+=grow;y1+=grow;
        }
        // 1 inside, falling to 0 over Edge metres outside.
        public static float Inside(Area a,float x,float y){
            if(x<a.X0||x>a.X1||y<a.Y0||y>a.Y1)return 0;
            if(a.P.Length==2)return 1-Dsp.Smooth(Far(x-a.P[0],y-a.P[1]),a.R,a.R+a.Edge);
            bool odd=false;float near=1e9f;int n=a.P.Length/2;
            for(int i=0,j=n-1;i<n;j=i++){
                float xi=a.P[2*i],yi=a.P[2*i+1],xj=a.P[2*j],yj=a.P[2*j+1];
                if((yi>y)!=(yj>y)&&x<(xj-xi)*(y-yi)/(yj-yi)+xi)odd=!odd;
                near=MathF.Min(near,ToPiece(x,y,xi,yi,xj,yj,out _));
            }
            return odd?1:1-Dsp.Smooth(near,0,a.Edge);
        }
        static float ToPiece(float x,float y,float ax,float ay,float bx,float by,out float t){
            float dx=bx-ax,dy=by-ay,q=dx*dx+dy*dy;t=q<1e-6f?0:Dsp.Sat(((x-ax)*dx+(y-ay)*dy)/q);return Far(x-ax-dx*t,y-ay-dy*t);
        }
        // Distance to a line, the nearest point on it, and how far along that point is.
        public static float Nearest(Line l,float x,float y,out float px,out float py,out float along){
            float best=1e9f;px=py=along=0;
            for(int i=0;i+3<l.P.Length;i+=2){
                float d=ToPiece(x,y,l.P[i],l.P[i+1],l.P[i+2],l.P[i+3],out float t);
                if(d<best){best=d;px=Dsp.Lerp(l.P[i],l.P[i+2],t);py=Dsp.Lerp(l.P[i+1],l.P[i+3],t);along=Dsp.Lerp(l.At[i/2],l.At[i/2+1],t);}
            }
            return best;
        }
        public static void Along(Line l,float s,out float x,out float y){
            int i=1;while(i<l.At.Length-1&&l.At[i]<s)i++;
            float t=Dsp.Sat((s-l.At[i-1])/MathF.Max(.01f,l.At[i]-l.At[i-1]));x=Dsp.Lerp(l.P[2*i-2],l.P[2*i],t);y=Dsp.Lerp(l.P[2*i-1],l.P[2*i+1],t);
        }
    }
}
