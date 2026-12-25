// The save: a few lines of plain text. It holds what the player has done and, if an activity is under way, its last checkpoint.
// Steps, places and actors are saved by name, so a save survives new activities and moved places. If a running activity has changed too much, only the run is dropped.
using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text;
namespace Amherst.Activities {
    public sealed partial class Engine {
        const string Head="amherst-activities 1";
        static string N(double v)=>v.ToString("R",CultureInfo.InvariantCulture);
        static uint Sum(string s){uint h=2166136261;foreach(char c in s){h=(h^c)*16777619;}return h;}
        public string Save(){
            var b=new StringBuilder(Head).Append('\n');void W(params string[] w){b.Append(string.Join(" ",w)).Append('\n');}
            W("cash",N(Cash));W("seed",N(seed));
            for(int i=0;i<Times.Length;i++)if(Times[i]>0||Offered[i])W("activity",Book.Activities[i].Id,Offered[i]?"1":"0",N(Times[i]),N(Stars[i]),N(Best[i]),N(When[i]));
            foreach(var u in unlocked)W("unlocked",u);
            if(State!=State.Idle){
                var s=snap;W("run",Now.Id,Now.Steps[s.Step].Id,N(s.StepTime),N(s.Seconds),N(s.Timer),N(s.Cargo),s.Loaded?"1":"0",N(s.Got),N(s.GotCount),N(s.Hits),N(Fails),N(s.Sky),N(s.Clock));
                W("player",N(s.X),N(s.Y),N(s.Heading),N(s.Vehicle),s.Car<0?"-":Now.Actors[s.Car].Id,s.Driving?"1":"0");
                for(int i=0;i<Now.PickCount;i++)W("pick",Book.Places[picked[i]].Id);
                for(int k=0;k<CastCount;k++){var t=s.Cast[k];W("actor",Now.Actors[k].Id,t.Order.ToString(),t.Place<0?"-":Book.Places[t.Place].Id,t.Way<0?"-":Book.Ways[t.Way].Id,N(t.Pace),N(t.X),N(t.Y),N(t.Heading),s.Aboard[k]?"1":"0");}
            }
            string body=b.ToString();return body+"sum "+Sum(body).ToString(CultureInfo.InvariantCulture)+"\n";
        }
        /// <summary>Null if all is well. Otherwise what was wrong; if the text itself was damaged nothing has changed, and if only the running activity did not fit any more the rest is loaded.
        /// With a run in the save the state is Stopped and Resumed is true: offer "go on" (Retry) or "leave it" (Quit).</summary>
        public string Load(string text){
            if(string.IsNullOrEmpty(text))return "the save is empty";text=text.Replace("\r","");
            int cut=text.LastIndexOf("sum ",StringComparison.Ordinal);if(cut<=0||text[cut-1]!='\n')return "the save is cut off";
            string body=text.Substring(0,cut);if(!uint.TryParse(text.Substring(cut+4).Trim(),NumberStyles.None,CultureInfo.InvariantCulture,out uint sum)||sum!=Sum(body))return "the save is damaged";
            var lines=body.Split('\n');if(lines[0]!=Head)return "the save is of another version: "+lines[0];
            int n=Times.Length,cash=0;uint seedNow=seed;var times=new int[n];var stars=new int[n];var best=new float[n];var when=new double[n];var offered=new bool[n];var un=new List<string>();string[] run=null,player=null;var picks=new List<string>();var actors=new List<string[]>();
            try{
                for(int l=1;l<lines.Length;l++){
                    if(lines[l].Length==0)continue;var w=lines[l].Split(' ');
                    switch(w[0]){
                        case "cash":cash=I(w[1]);break;case "seed":seedNow=(uint)D(w[1]);if(seedNow==0)seedNow=1;break;case "unlocked":if(!un.Contains(w[1]))un.Add(w[1]);break;
                        case "activity":{int i=Book.Find(w[1]);if(i<0)break;offered[i]=w[2]=="1";times[i]=Math.Max(0,I(w[3]));stars[i]=Math.Min(3,Math.Max(0,I(w[4])));best[i]=(float)D(w[5]);when[i]=D(w[6]);break;}
                        case "run":run=w;break;case "player":player=w;break;case "pick":picks.Add(w[1]);break;case "actor":actors.Add(w);break;
                    }
                }
            }catch(Exception e)when(e is FormatException||e is OverflowException||e is IndexOutOfRangeException){return "the save is damaged: "+e.Message;}
            if(State!=State.Idle)Clean();
            Cash=cash;seed=seedNow;Array.Copy(times,Times,n);Array.Copy(stars,Stars,n);Array.Copy(best,Best,n);Array.Copy(when,When,n);Array.Copy(offered,Offered,n);unlocked.Clear();unlocked.AddRange(un);Array.Clear(Open,0,n);Array.Clear(Here,0,n);Reach=-1;Last=default;second=0;
            if(run==null)return null;
            string trouble=null;try{trouble=Resume(run,player,picks,actors);}catch(Exception e)when(e is FormatException||e is OverflowException||e is IndexOutOfRangeException){trouble=e.Message;}
            if(trouble==null)return null;
            for(int k=0;k<Cast.Length;k++)Cast[k]=default;CastCount=0;Now=null;State=State.Idle;return "the running activity could not be taken up again: "+trouble;
        }
        static double D(string s){double v=double.Parse(s,NumberStyles.Float,CultureInfo.InvariantCulture);if(double.IsNaN(v)||double.IsInfinity(v))throw new FormatException("not a number: "+s);return v;}
        static float R(string s)=>(float)D(s);
        static int I(string s)=>int.Parse(s,NumberStyles.AllowLeadingSign,CultureInfo.InvariantCulture);
        string Resume(string[] run,string[] player,List<string> picks,List<string[]> actors){
            int at=Book.Find(run[1]);if(at<0)return "there is no activity \""+run[1]+"\"";var a=Book.Activities[at];
            int step=Array.FindIndex(a.Steps,s=>s.Id==run[2]);if(step<0||!a.Steps[step].Checkpoint&&I(run[9])==0)return "its step \""+run[2]+"\" is gone";
            if(player==null||picks.Count!=a.PickCount||actors.Count!=a.Actors.Length)return "it has other places or people now";
            var where=new int[picks.Count];foreach(var p in a.Picks)for(int k=0;k<p.Count;k++){where[p.First+k]=Book.FindPlace(picks[p.First+k]);if(Array.IndexOf(p.From,where[p.First+k])<0)return "its place \""+picks[p.First+k]+"\" is gone";}
            var x=new Snap{Step=step,StepTime=R(run[3]),Seconds=R(run[4]),Timer=R(run[5]),Cargo=MathF.Min(1,MathF.Max(0,R(run[6]))),Loaded=run[7]=="1"&&a.Cargo!=null,Got=(uint)D(run[8]),GotCount=I(run[9]),Hits=I(run[10]),Sky=I(run[12]),Clock=D(run[13]),
                X=R(player[1]),Y=R(player[2]),Heading=R(player[3]),Vehicle=I(player[4]),Car=player[5]=="-"?-1:Array.FindIndex(a.Actors,d=>d.Id==player[5]),Driving=player[6]=="1"};
            if(x.Sky< -1||x.Sky>=Book.Skies.Length||x.Vehicle>=Book.Vehicles.Length||x.GotCount<0||x.GotCount>Book.MaxPlaces||x.Timer==0)return "it does not add up";
            for(int k=0;k<actors.Count;k++){
                var w=actors[k];if(w[1]!=a.Actors[k].Id)return "it has other people now";if(!Enum.TryParse(w[2],out Order o)||!Enum.IsDefined(typeof(Order),o))return "unknown order \""+w[2]+"\"";
                int place=w[3]=="-"?-1:Book.FindPlace(w[3]),way=w[4]=="-"?-1:Book.Ways.FindIndex(q=>q.Id==w[4]);if(w[3]!="-"&&place<0||w[4]!="-"&&way<0)return "a place is gone";
                if((o==Order.Walk||o==Order.Drive)&&place<0&&way<0)return "someone has nowhere to go";
                x.Cast[k]=new Told{Order=o,Place=place,Way=way,Pace=R(w[5]),X=R(w[6]),Y=R(w[7]),Heading=R(w[8])};x.Aboard[k]=w[9]=="1";
            }
            // all is well: from here on nothing can fail
            snap.Step=x.Step;snap.StepTime=x.StepTime;snap.Seconds=x.Seconds;snap.Timer=x.Timer;snap.Cargo=x.Cargo;snap.Loaded=x.Loaded;snap.Got=x.Got;snap.GotCount=x.GotCount;snap.Hits=x.Hits;snap.Sky=x.Sky;snap.Clock=x.Clock;snap.X=x.X;snap.Y=x.Y;snap.Heading=x.Heading;snap.Vehicle=x.Vehicle;snap.Car=x.Car;snap.Driving=x.Driving;
            Array.Copy(x.Cast,snap.Cast,x.Cast.Length);Array.Copy(x.Aboard,snap.Aboard,x.Aboard.Length);Array.Copy(where,picked,where.Length);
            Now=a;Words(a);State=State.Stopped;Resumed=true;Fails=I(run[11]);StepIndex=step;Seconds=x.Seconds;Hits=x.Hits;Sky=x.Sky;Why="";GoalText=texts[a.Steps[step].Goal];CastCount=a.Actors.Length;for(int k=0;k<CastCount;k++){Cast[k]=new Told{Order=Order.Gone,Place=-1,Way=-1,Pace=1};In.Actors[k]=default;}
            TimeLeft=x.Timer>=0?x.Timer:-1;Cargo=x.Loaded?x.Cargo:-1;MarkerCount=0;return null;
        }
    }
}
