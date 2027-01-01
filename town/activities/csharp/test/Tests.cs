// The tests. Every activity is played by the simulated player: to the end, into every way to fail and out again, with quitting and saving at every step.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Text;
using System.Threading;
using System.Threading.Tasks;
using Amherst.Activities;
using Activity=Amherst.Activities.Activity;

namespace Amherst.Activities {
    public sealed partial class Engine {
        internal int CheckpointStep=>State==State.Idle?-1:snap.Step;
    }
}
static partial class Program {
    static int bad;static readonly List<string> notes=new List<string>();static readonly System.Collections.Concurrent.ConcurrentDictionary<string,(float,float)> stands=new System.Collections.Concurrent.ConcurrentDictionary<string,(float,float)>();
    static bool Check(bool ok,string what){if(!ok){Interlocked.Increment(ref bad);lock(notes)if(notes.Count<60){notes.Add(what);Console.WriteLine("FAILED "+what);}}return ok;}
    sealed class Row{public Activity A;public float[] Time=new float[2],Way=new float[2],Wheel=new float[2],Foot=new float[2],Low=new float[2],High=new float[2];public int[] Stars=new int[2],Retries=new int[2];public string Hours;public float Need=0;public string NeedAt="";public int Fails,FailsOk,Quits,Saves;public List<string> Not=new List<string>();}

    /// <summary>Plays on until the step is reached (or the end, step = -1). Failures on the way are retried, by a player who has learned.</summary>
    static bool Until(Game g,Bot b,int step,float limit=2700){
        while(g.E.State!=State.Idle&&g.E.StepIndex!=step){
            if(g.Time>limit)return false;
            if(g.E.State==State.Stopped){int was=g.E.Fails;if(was>5)return false;g.E.Retry();g.Drain();b.Learn();}
            b.Act(Dt);g.Step(Dt);
        }
        return true;
    }
    /// <summary>What must hold when nothing runs: nobody left standing around, nothing on the screen, nothing loaned, no weather asked for.</summary>
    static string Dirt(Game g){
        var e=g.E;if(e.State!=State.Idle)return "state "+e.State;if(e.Now!=null)return "an activity";if(e.MarkerCount!=0)return "markers";if(e.CastCount!=0||g.Alive!=0)return "actors left over: "+g.Alive;
        if(e.TimeLeft!=-1||e.Cargo!=-1||e.Sky!=-1||e.Warn!=0||e.WarnText!=""||e.GoalText!=""||e.Why!=""||e.CargoName!=""||e.Holding!=0||e.Count!=0||e.Of!=0||e.Question!=null||e.StepIndex!=-1||e.CheckpointStep!=-1||e.Hits!=0||e.Fails!=0||e.Resumed||e.Missing!=-1)return "something on the screen";
        for(int k=0;k<Book.MaxActors;k++)if(e.Cast[k].Order!=Order.Gone)return "an order";if(g.Car!=-1)return "the player sits in a loaned car";return null;
    }
    static void Clean(Game g,string where){string d=Dirt(g);Check(d==null,where+": not clean: "+d);}
    static Game Begin(int i,Style s,uint seed,out Bot b){var g=Fresh(i,s,seed);b=new Bot(g);g.Step(Dt);g.Drain();if(!g.E.Start(i))throw new Exception("cannot start "+book.Activities[i].Id);g.Drain();return g;}

    static Row Success(Activity a){
        var r=new Row{A=a};
        for(int s=0;s<2;s++){
            int runs=a.PickCount>0?12:1;var times=new List<float>();
            for(uint seed=1;seed<=runs;seed++){
                var g=Begin(a.Index,s==0?Style.Careful:Style.Hurried,seed,out var b);string at=a.Id+" "+g.Style.Name+" "+seed;float way=0,limit=0;int step=0;double first=g.Clock,over=0;
                while(g.E.State!=State.Idle&&g.Time<3000){
                    for(int k=0;k<g.E.CastCount;k++)if(g.E.Cast[k].Order==Order.Stand)stands[$"{a.Id} {a.Actors[k].Id} {g.E.Cast[k].X:0.0} {g.E.Cast[k].Y:0.0}"]=(g.E.Cast[k].X,g.E.Cast[k].Y);
                    if(step!=g.E.StepIndex){if(step==0&&way==0)way=g.Time;step=g.E.StepIndex;if(a.Steps[step].Timer>0)limit=a.Steps[step].Timer;}
                    if(s==0&&g.E.State==State.Running&&g.E.TimeLeft>=0&&limit>0){float used=1-g.E.TimeLeft/limit;if(used>r.Need){r.Need=used;r.NeedAt=a.Steps[step].Id;}}
                    if(g.E.State==State.Stopped){r.Retries[s]++;Check(s==1,at+": the careful player failed at "+a.Steps[step].Id+": "+g.E.Why);if(g.E.Fails>4)break;g.E.Retry();g.Drain();b.Learn();}
                    b.Act(Dt);g.Step(Dt);over=g.Clock;
                }
                if(!Check(g.E.State==State.Idle&&g.E.Times[a.Index]==1,at+$": did not reach the end, at step {(g.E.StepIndex>=0?a.Steps[g.E.StepIndex].Id:"-")}"))continue;
                Clean(g,at);var last=g.E.Last;Check(last.Activity==a.Index&&last.Stars>=1&&last.Stars<=3&&g.E.Cash==last.Cash&&last.Cash>=a.Cash&&last.Cash<=a.Cash+a.Tip,at+": the result does not add up");
                Check(g.Log.Count(e=>e.Kind==EventKind.Done)==1&&g.Log.Count(e=>e.Kind==EventKind.Star)==last.Stars-1&&g.Log.Count(e=>e.Kind==EventKind.Unlock)==a.Unlock.Length,at+": wrong events at the end");
                Check(g.E.EventsLost==0&&g.E.LinesDropped==0,at+": events or lines lost");
                for(int k=0;k<1200;k++)g.Step(Dt);foreach(var l in a.Ending)Check(g.Log.Any(e=>e.Kind==EventKind.Say&&e.Text==a.Texts[l.Text]),at+": the ending was not spoken");
                Check(!g.Log.Any(e=>e.Text!=null&&e.Text.Contains('{')),at+": an unfilled { } in a text");
                if(s==0&&seed==1)r.Hours=$"{Of(first)} to {Of(over)}";times.Add(last.Seconds);r.Way[s]+=way/runs;r.Wheel[s]+=g.Driven/runs;r.Foot[s]+=g.Walked/runs;r.Stars[s]=Math.Max(r.Stars[s],last.Stars);
            }
            if(times.Count>0){r.Time[s]=times.Average();r.Low[s]=times.Min();r.High[s]=times.Max();}
        }
        return r;
    }
    // ---- every way to fail ----
    static void Failures(Activity a,Row r){
        int none=-1;                                                                           // the ways: 0.. the step's, 100.. the whole activity's, 200 the clock, 300.. somebody hurt or a vehicle wrecked
        for(int step=0;step<a.Steps.Length;step++){
            var ways=new List<int>();for(int i=0;i<a.Steps[step].Fail.Length;i++)ways.Add(i);for(int i=0;i<a.Always.Length;i++)if(step>=a.Always[i].Since)ways.Add(100+i);ways.Add(200);for(int k=0;k<a.Actors.Length;k++)ways.Add(300+k);
            foreach(int way in ways){
                var g=Begin(a.Index,Style.Careful,3,out var b);string at=$"{a.Id} step {a.Steps[step].Id} way {way}";
                if(!Check(Until(g,b,step)&&g.E.State==State.Running,at+": not reached"))continue;
                if(way==200&&g.E.TimeLeft<0)continue;if(way>=300&&(a.Actors[way-300].Is==Stuff.Thing||g.E.Cast[way-300].Order==Order.Gone))continue;
                Condition c=way<100?a.Steps[step].Fail[way]:way<200?a.Always[way-100]:null;string want=way==200?a.Texts[a.TimerText]:way>=300?a.Texts[a.Actors[way-300].Is==Stuff.Person?a.HurtText:a.WreckText]:a.Texts[c.Text];
                r.Fails++;Provoke(g,b,c,way);float t0=g.Time;while(g.E.State==State.Running&&g.E.StepIndex==step&&g.Time-t0<1500)
                    {if(way>=300)g.Actors[way-300].Down=true;b.Act(Dt);g.Step(Dt);}
                g.Fake=null;g.Freeze=false;b.Idle=false;
                if(g.E.State!=State.Stopped){r.Not.Add($"{a.Steps[step].Id}: {want}");none++;continue;}                      // the step was over before it could go wrong
                if(!Check(g.E.Why==want,at+$": failed with \"{g.E.Why}\" and not \"{want}\""))continue;
                Check(g.E.MarkerCount==0&&g.E.Question==null,at+": markers after failing");int cp=g.E.CheckpointStep;string save=g.E.Save();
                Check(cp<=step&&a.Steps[cp].Checkpoint||cp==step,at+": wrong checkpoint");for(int k=0;k<50;k++)g.Step(Dt);Check(g.E.State==State.Stopped&&g.E.Save()==save,at+": moved on by itself after failing");
                Check(g.E.Retry()&&g.E.StepIndex==cp&&g.E.State==State.Running,at+": no retry");g.Drain();b.Learn();float again=g.Time;while(g.Time-again<2){b.Act(Dt);g.Step(Dt);}
                if(!Check(g.E.State==State.Running||g.E.Times[a.Index]==1,at+": lost again at once: "+g.E.Why))continue;
                if(!Check(Until(g,b,-1,g.Time+2700)&&g.E.Times[a.Index]==1,at+$": not finished after the retry, step {g.E.StepIndex}, {g.E.State} {g.E.Why}"))continue;
                Check(g.E.Last.Fails>=1,at+": failure not counted");Clean(g,at);r.FailsOk++;
            }
        }
    }
    static void Provoke(Game g,Bot b,Condition c,int way){
        b.Idle=true;if(way>=200)return;float x0=g.X,y0=g.Y;
        switch(c.Is){
            case Is.Cargo:g.Fake=q=>q.E.In.Hit=9;break;
            case Is.Speed:g.Fake=q=>q.E.In.Speed=c.Min+1;break;
            case Is.In:g.Fake=q=>{q.E.In.Vehicle=q.E.In.Car=-1;q.E.In.Driving=false;};break;
            case Is.Away:g.Fake=q=>{q.E.In.X=x0+c.Radius*2+100;q.E.In.Vehicle=-1;};break;
            case Is.Near when !float.IsInfinity(c.Min):g.Freeze=true;g.Fake=q=>{q.E.In.Vehicle=q.E.In.Car=-1;q.E.In.X=q.Actors[c.Actor].X+c.Min+30;q.E.In.Y=q.Actors[c.Actor].Y;};break;
            case Is.Near:g.Fake=q=>{q.E.In.X=q.Actors[c.Actor].X+1;q.E.In.Y=q.Actors[c.Actor].Y;};break;
            case Is.Time:case Is.Arrived:break;
            default:throw new Exception("no way to provoke "+c.Is);
        }
    }
    // ---- quitting, saving ----
    static void Quits(Activity a,Row r){
        for(int step=0;step<a.Steps.Length;step++)for(int when=0;when<4;when++){
            var g=Begin(a.Index,Style.Careful,5,out var b);string at=$"{a.Id} quit at {a.Steps[step].Id} ({when})";if(!Check(Until(g,b,step),at+": not reached"))continue;
            if(when==1)for(int k=0;k<30&&g.E.StepIndex==step;k++){b.Act(Dt);g.Step(Dt);}if(g.E.State==State.Idle)continue;                       // over in less than three seconds
            if(when>=2){for(int k=0;k<g.E.CastCount&&g.E.State==State.Running;k++)if(a.Actors[k].Is!=Stuff.Thing&&g.E.Cast[k].Order!=Order.Gone){g.Actors[k].Down=true;g.Step(Dt);}if(g.E.State!=State.Stopped){g.E.Quit();g.Drain();Clean(g,at);continue;}}   // nobody there who could be hurt
            if(when==3){string s=g.E.Save();g.E.Retry();g.Drain();}
            int cash=g.E.Cash;Check(g.E.Quit(),at+": refused");g.Drain();Clean(g,at);Check(g.E.Cash==cash&&g.E.Times[a.Index]==0,at+": paid for quitting");Check(g.Log[^1].Kind==EventKind.Quit&&!g.E.Quit()&&!g.E.Retry(),at+": quit twice");
            int n=g.Log.Count;for(int k=0;k<300;k++)g.Step(Dt);Check(!g.Log.Skip(n).Any(e=>e.Kind!=EventKind.Message),at+": something went on after quitting");Clean(g,at);
            Check(!g.E.Save().Contains("\nrun "),at+": a run in the save");Check(g.E.CanStart(a.Index)&&g.E.Start(a.Index),at+": cannot be started again");g.Drain();g.E.Quit();g.Drain();Clean(g,at+" again");r.Quits++;
        }
    }
    static void Saves(Activity a,Row r){
        for(int step=0;step<a.Steps.Length;step++){
            var g=Begin(a.Index,Style.Careful,7,out var b);string at=$"{a.Id} saved at {a.Steps[step].Id}";if(!Check(Until(g,b,step),at+": not reached"))continue;for(int k=0;k<(step<a.Steps.Length-1?12:0)&&g.E.StepIndex==step;k++){b.Act(Dt);g.Step(Dt);}
            string save=g.E.Save();var e=new Engine(book,99);string trouble=e.Load(save);if(!Check(trouble==null,at+": "+trouble))continue;string back=e.Save();if(!Check(back==save,at+": saved again it is different"))continue;
            Check(e.State==State.Stopped&&e.Resumed&&e.Now==a&&e.StepIndex==g.E.CheckpointStep,at+": wrong state after loading");
            var h=new Game(e,roads,Style.Careful){X=100,Y=100,OwnX=100,OwnY=100,Vehicle=-1};var c=new Bot(h);e.Retry();h.Drain();
            if(!Check(Until(h,c,-1)&&e.Times[a.Index]==1,at+$": not finished after loading, step {e.StepIndex} {e.Why}"))continue;Clean(h,at);
            var q=new Engine(book,98);q.Load(save);Check(q.Quit(),at+": no quitting after loading");Check(!q.Save().Contains("\nrun "),at+": still in the save after quitting");r.Saves++;
        }
    }
    static uint Sum(string s){uint h=2166136261;foreach(char c in s)h=(h^c)*16777619;return h;}
    static int Broken(){
        int n=0;var rng=new Random(4);var saves=new List<string>{new Engine(book).Save()};
        foreach(var a in book.Activities){var g=Begin(a.Index,Style.Careful,2,out var b);Until(g,b,a.Steps.Length/2);saves.Add(g.E.Save());}
        var target=new Engine(book,3);target.Load(saves[1]);string keep=target.Save();
        foreach(var s in saves){
            for(int k=0;k<s.Length-1;k+=7){Check(target.Load(s.Substring(0,k))!=null,"a cut save was taken");var c=s.ToCharArray();c[k]^=(char)1;Check(target.Load(new string(c))!=null,"a changed save was taken: "+k);n+=2;}
            Check(target.Save()==keep,"a damaged save changed something");
            string body=s.Substring(0,s.LastIndexOf("sum "));                                   // somebody edits it and mends the checksum: whatever comes, no exception, and the game goes on
            for(int k=0;k<400;k++){
                var lines=body.Split('\n').ToList();int l=rng.Next(1,Math.Max(2,lines.Count-1));var w=lines[l].Split(' ');string[] odd={"-1","0","999999999999","NaN","x","","1e30","-","home","1","Walk","Infinity","16"};
                if(k%5==4)lines.RemoveAt(l);else if(k%5==3)lines.Insert(l,lines[rng.Next(lines.Count)]);else{w[rng.Next(w.Length)]=odd[rng.Next(odd.Length)];lines[l]=string.Join(" ",w);}
                string t=string.Join("\n",lines);var e=new Engine(book,3);string what="";
                try{what="load";e.Load(t+"sum "+Sum(t)+"\n");what="save";e.Save();if(e.State==State.Stopped){what="retry";e.Retry();what="step";for(int q=0;q<20;q++)e.Step(.1f);what="save 2";e.Save();what="quit";e.Quit();}what="idle";e.Step(1);}
                catch(Exception x){Check(false,$"{what} of an edited save threw {x.GetType().Name}: {lines[Math.Min(l,lines.Count-1)]}");}n++;
            }
        }
        Check(new Engine(book).Load("")!=null&&new Engine(book).Load(null)!=null&&new Engine(book).Load("hello")!=null,"rubbish was loaded");return n;
    }
    // ---- rubbish in, nothing may break ----
    static long Fuzz(int seed,int steps){
        var rng=new Random(seed);var e=new Engine(book,(uint)seed+1);long n=0;float Odd()=>rng.Next(30)==0?new[]{float.NaN,float.PositiveInfinity,float.NegativeInfinity,1e30f,-1e30f}[rng.Next(5)]:(float)(rng.NextDouble()*8000-4000);
        for(int k=0;k<steps;k++){
            if(rng.Next(60)==0)switch(rng.Next(6)){case 0:case 1:case 2:e.Start(rng.Next(-1,book.Activities.Length+1));break;case 3:e.Retry();break;case 4:if(rng.Next(6)==0)e.Quit();break;case 5:if(rng.Next(20)==0){string s=e.Save();var f=new Engine(book);string t=f.Load(s);Check(t==null&&f.Save()==s,"fuzz: save and load "+t);}e.Skip(rng.Next(20)==0?float.NaN:rng.Next(100));break;}
            var w=e.In;w.X=Odd();w.Y=Odd();w.Speed=rng.Next(3)==0?0:Odd();w.Lean=rng.Next(9)==0?Odd():0;w.Hit=rng.Next(40)==0?Odd():0;w.Clock+=.01;w.Weather=rng.Next(4);w.Vehicle=rng.Next(-1,15);w.Car=rng.Next(-1,12);w.Driving=rng.Next(2)==0;w.Talk=rng.Next(-1,12);w.Answer=rng.Next(-1,5);w.Shot=rng.Next(4)==0;w.ShotHeading=Odd();
            if(e.State==State.Running&&e.MarkerCount>0&&rng.Next(3)>0){var m=e.Markers[rng.Next(e.MarkerCount)];w.X=m.X;w.Y=m.Y;w.Speed=0;}          // often in the right place, so that the steps go on
            for(int i=0;i<e.CastCount;i++)w.Actors[i]=new Seen{Here=rng.Next(9)>0,Aboard=rng.Next(2)==0,Arrived=rng.Next(2)==0,Down=rng.Next(400)==0,X=w.X+rng.Next(-9,9),Y=w.Y+rng.Next(-9,9)};
            e.Step(rng.Next(50)==0?Odd():.1f);n++;while(e.Take(out var v)){}
            if(!(e.Cargo==-1||e.Cargo>=0&&e.Cargo<=1)||e.MarkerCount<0||e.MarkerCount>e.Markers.Length||!(e.Holding>=0&&e.Holding<=1)||!(e.Warn>=0&&e.Warn<=1.001f)||float.IsNaN(e.TimeLeft)||e.GoalText==null)Check(false,$"fuzz {seed}: out of range");
        }
        Check(e.Times.Sum()>0,"fuzz "+seed+" never finished anything");return n;
    }
    // ---- cost ----
    static (double ns,double worst,long bytes,long steps) Cost(){
        long steps=0,bytes=0,ticks=0;double worst=0;
        for(int round=0;round<2;round++){
            steps=bytes=ticks=0;worst=0;
            foreach(var a in book.Activities){
                var g=Begin(a.Index,Style.Careful,1,out var b);g.Keep=false;var e=g.E;
                while(e.State==State.Running&&g.Time<2400){
                    b.Act(Dt);  // everything of the game first, then only the engine under the clock
                    long m0=GC.GetAllocatedBytesForCurrentThread();long t0=Stopwatch.GetTimestamp();e.Step(1e-4f);long t1=Stopwatch.GetTimestamp();long m1=GC.GetAllocatedBytesForCurrentThread();
                    bytes+=m1-m0;ticks+=t1-t0;worst=Math.Max(worst,(t1-t0)*1e9/Stopwatch.Frequency);steps++;g.Step(Dt);
                }
            }
            var idle=new Engine(book);idle.Step(1);long i0=GC.GetAllocatedBytesForCurrentThread();for(int k=0;k<20000;k++)idle.Step(.05f);bytes+=GC.GetAllocatedBytesForCurrentThread()-i0;
        }
        return (ticks*1e9/Stopwatch.Frequency/steps,worst,bytes,steps);
    }
    // ---- a whole autumn: from a new game, taking what the phone and the people offer ----
    static List<string> Career(out float hours){
        var o=new List<string>();var e=new Engine(book,11);var g=new Game(e,roads,Style.Careful);var b=new Bot(g);var waiting=new List<int>();int seen=0;float played=0;int done=0;
        while(done<book.Activities.Length&&g.Time<3600*9){
            g.Step(Dt);for(;seen<g.Log.Count;seen++)if(g.Log[seen].Kind==EventKind.Message){waiting.Add(g.Log[seen].A);o.Add($"{g.Time/60,4:0} min  message: {g.Log[seen].Who}");}
            if(e.State!=State.Idle)continue;int next=-1;foreach(int i in waiting)if(e.Times[i]==0&&e.CanStart(i)){next=i;break;}
            if(next<0)foreach(var a in book.Activities)if(a.OfferPlace>=0&&e.Times[a.Index]==0&&e.CanStart(a.Index)&&g.Time>300){next=a.Index;var p=book.Places[a.OfferPlace];g.Time+=Roads.Far(g.X,g.Y,p.X,p.Y)*1.4f/9;if(a.From>=0&&!Engine.HourIn((float)(g.Clock%24),a.From,a.To))g.Clock+=((a.StartHour-g.Clock%24)%24+24)%24;g.X=p.X;g.Y=p.Y;g.Vehicle=-1;var q=roads.Route(p.X,p.Y,660,-1045,0)[0];g.OwnX=q.X;g.OwnY=q.Y;for(int k=0;k<20&&e.Reach!=a.Index;k++)g.Step(Dt);Check(e.Reach==a.Index,"career: "+a.Id+" is not offered where its giver stands");break;}
            if(next<0)continue;var act=book.Activities[next];float t0=g.Time;if(!Check(e.Start(next),"career: cannot start "+act.Id))break;g.Drain();b.Forget();
            if(!Check(Until(g,b,-1,g.Time+3000)&&e.Times[next]==1,"career: stuck in "+act.Id+" at "+e.StepIndex))break;done++;g.Speed=0;played+=g.Time-t0;o.Add($"{g.Time/60,4:0} min  done {done,2}: {act.Texts[act.Title]} ({(g.Time-t0)/60:0.0} min, {e.Last.Stars} stars, {e.Cash} dollars)");Clean(g,"career "+act.Id);
        }
        Check(done==book.Activities.Length,"career: only "+done+" activities could be played from a new game");Check(e.EventsLost==0&&e.LinesDropped==0,"career: events lost");hours=g.Time/3600;return o;
    }
    // ---- the loader refuses what cannot work ----
    static int Refuses(){
        string good=@"{'id':'t','rank':1,'title':'T','blurb':'b','kind':'job','giver':'p','offer':{'by':'phone','message':'m','yes':'y','no':'n'},'actors':[{'id':'a','person':'p','at':'home'},{'id':'v','vehicle':'van','at':'home'}],'cargo':{'id':'c','name':'C','bump':[1,1],'lean':[1,1]},
'steps':[{'id':'one','goal':'g','need':[{'is':'at','place':'home'}],'cargo':'load','timer':50},{'id':'two','goal':'g','need':[{'is':'talk','actor':'a'}],'fail':[{'is':'cargo','below':0.1,'text':'x'}]}],'bonus':[{'text':'b','hits':0},{'text':'b','fails':0}]}";
        string places="{\"home\":{\"label\":\"Home\",\"kind\":\"road\",\"x\":1,\"y\":2,\"heading\":0}}",ways="{\"w\":[0,0,1,1]}",cast="{\"people\":{\"p\":{\"name\":\"P\",\"look\":\"l\",\"about\":\"a\"}},\"hurt\":\"h\",\"wreck\":\"w\",\"timer\":\"t\"}";
        string Try(string s){try{Book.Load(places,ways,cast,new[]{s.Replace('\'','"')},new[]{"t.json"});return null;}catch(BookError e){return e.Message;}}
        Check(Try(good)==null,"the good example is refused: "+Try(good));int n=0;
        foreach(var (from,to,word) in new[]{("'place':'home'","'place':'nowhere'","nowhere"),("'actor':'a'","'actor':'v'","people"),("'is':'talk'","'is':'shout'","shout"),("'id':'two'","'id':'one'","own"),("'timer':50","'timer':50,'tiemr':3","tiemr"),("'id':'two','goal'","'id':'two','checkpoint':true,'goal'","timer"),
            ("'text':'x'","'txt':'x'","txt"),(",'text':'x'","","text"),("'below':0.1","'below':0.1,'above':1","below"),("'van'","'tank'","tank"),("'giver':'p'","'giver':'q'","q"),("'hits':0},{","'hits':0,'fails':1},{","one measure"),("'by':'phone'","'by':'mail'","phone"),("'steps':[","'steps':[[],","line"),
            ("'at':'home'},{'id':'v'","'at':'home'},{'id':'a'","own"),("'goal':'g','need':[{'is':'at','place':'home'}]","'goal':'g','need':[]","nothing"),("'kind':'job'","'kind':'war'","kind"),("'goal':'g','need':[{'is':'at'","'goal':'g {who}','need':[{'is':'at'","who"),("'rank':1","'rank':'1'","rank"),("'cargo':'load',","","cargo"),("}]}","}]","EndArray"),("'title':'T'","'title':''","title"),("'at','place':'home'}","'at','place':'home','radius':-1}","radius"),("'at','place':'home'}","'at','place':'home','text':'x'}","text"),("'at','place':'home'}","'at','place':'home','since':'one'}","since")}){
            int at=good.IndexOf(from,StringComparison.Ordinal);if(!Check(at>=0,"test of the loader: "+from))continue;string e=Try(good.Substring(0,at)+to+good.Substring(at+from.Length));Check(e!=null&&e.Contains(word),$"the loader took {to}: {e}");Check(e==null||e.Contains("t.json"),"no file name in: "+e);n++;
        }
        return n;
    }
    /// <summary>The real files with random damage: the loader takes them or refuses them with a BookError, nothing else.</summary>
    static int Damaged(){
        var rng=new Random(8);var files=Directory.GetFiles(Path.Combine(data,"activities"),"*.json").OrderBy(f=>f,StringComparer.Ordinal).Select(File.ReadAllText).ToArray();string p=Read("places.json"),w=Read("ways.json"),c=Read("cast.json");string[] odd={"null","[]","{}","\"\"","-1","true","\"x\"","1e40","[null]","\"@\"","\"@stop\"","\"drive:\"","99999999999"};int n=0,refused=0;
        for(int k=0;k<1500;k++){
            var f=(string[])files.Clone();string pp=p,ww=w,cc=c;int which=k%10==0?-1-rng.Next(3):rng.Next(f.Length);string s=which==-1?p:which==-2?w:which==-3?c:f[which];
            var at=new List<int>();for(int i=0;i<s.Length;i++)if(s[i]==':'||s[i]=='['||s[i]==',')at.Add(i);int a=at[rng.Next(at.Count)]+1,b=a;while(b<s.Length&&s[b]==' ')b++;if(b<s.Length&&s[b]=='"'){b=s.IndexOf('"',b+1)+1;if(b<=0)b=s.Length;}else if(b<s.Length&&(s[b]=='{'||s[b]=='[')){int d=0;do{if(s[b]=='{'||s[b]=='[')d++;if(s[b]=='}'||s[b]==']')d--;b++;}while(b<s.Length&&d>0);}else while(b<s.Length&&",]} \n".IndexOf(s[b])<0)b++;
            s=s.Substring(0,a)+odd[rng.Next(odd.Length)]+s.Substring(b);if(which==-1)pp=s;else if(which==-2)ww=s;else if(which==-3)cc=s;else f[which]=s;n++;
            try{Book.Load(pp,ww,cc,f);}catch(BookError){refused++;}catch(Exception e){Check(false,$"the loader threw {e.GetType().Name} at {s.Substring(Math.Max(0,a-40),Math.Min(80,s.Length-Math.Max(0,a-40))).Replace('\n',' ')} {e.StackTrace.Split('\n')[0]}");}
        }
        Check(refused>n/2,"the loader refused only "+refused);return n;
    }
    /// <summary>The example of INTEGRATE.md, on a town that only answers: Hattie's message must come, and her story must start and quit.</summary>
    sealed class Paper:ITown{public string Key="";public readonly List<EventKind> Got=new List<EventKind>();public int Carried;public float X=>427;public float Y=>-1391;public float HeadingDegrees=>0;public float Speed=>0;public double Clock=>10;public int Weather=>0;public int VehicleKind=>0;public int LoanedCar=>-1;public float HitThisFrame=>0;public float SideG=>0;public Seen Actor(int k)=>new Seen{Here=true,Aboard=true,X=427,Y=-1391};public void Carry(int k,ActorDef who,in Told order)=>Carried++;public void Event(in Event e)=>Got.Add(e.Kind);public void Draw(Engine e){}public bool Pressed(string key)=>key==Key;}
    static void Example(){
        var t=new Paper();var x=new Errands(book,t,"");for(int k=0;k<3000;k++)x.Tick(1/60f);Check(t.Got.Contains(EventKind.Message),"example: no message");
        Check(x.E.Start(book.Find("overdue")),"example: no start");for(int k=0;k<120;k++)x.Tick(1/60f);Check(x.E.StepIndex==2&&t.Carried>=1&&t.Got.Contains(EventKind.Checkpoint),"example: the story does not move, step "+x.E.StepIndex);var y=new Errands(book,t,x.E.Save());Check(y.E.State==State.Stopped,"example: not loaded");t.Key="quit";y.Tick(1/60f);Check(y.E.State==State.Idle&&t.Got.Contains(EventKind.Quit),"example: no quitting");
    }
    static string Of(double clock){int m=(int)Math.Round(clock*60);return $"{m/60%24}:{m%60:00}";}
    static string Min(float s)=>(s/60).ToString("0.0");
    static int All(string[] args){
        var watch=Stopwatch.StartNew();int refused=Refuses();Example();var cost=Cost();
        Check(cost.bytes==0,"the engine used "+cost.bytes+" bytes in its steps");
        var rows=new Row[book.Activities.Length];var jobs=new List<Action>();foreach(var a in book.Activities)rows[a.Index]=Success(a);
        foreach(var a in book.Activities){var r=rows[a.Index];jobs.Add(()=>Failures(a,r));jobs.Add(()=>Quits(a,r));jobs.Add(()=>Saves(a,r));}
        int broken=0,damaged=0;long fuzz=0;jobs.Add(()=>damaged=Damaged());List<string> career=null;float hours=0;jobs.Add(()=>broken=Broken());jobs.Add(()=>career=Career(out hours));for(int s=0;s<8;s++){int seed=s;jobs.Add(()=>Interlocked.Add(ref fuzz,Fuzz(seed,150000)));}
        Parallel.ForEach(jobs,new ParallelOptions{MaxDegreeOfParallelism=Math.Max(1,Environment.ProcessorCount-1)},j=>{try{j();}catch(Exception e){Check(false,"a test threw "+e);}});
        var o=new StringBuilder();o.Append("# Results of the simulated player\n\nWritten by `csharp/test`; do not edit. Every activity was played by a program on the real roads of the map, not by a person and not in Unity.\n\n");
        o.Append("**Careful** keeps to 92 percent of the speed limit, brakes softly and waits at red lights. **Hurried** drives at 130 percent, corners hard, hits something every 110 s and learns from failing. *Way there* is the time from the start to the end of the first step, from Cherry Lane or from the giver; *length* is everything after it. Activities with drawn places: mean of 12 draws, shortest to longest in brackets.\n\n");
        o.Append("| activity | kind | steps | way there, min | length careful, min | length hurried, min | by wheel, km | on foot, m | stars careful / hurried | retries hurried | tightest timer, careful | hour of the game, careful |\n|---|---|--:|--:|--:|--:|--:|--:|--:|--:|---|---|\n");
        string Span(Row r,int s)=>Min(r.Time[s])+(r.A.PickCount>0?$" ({Min(r.Low[s])}–{Min(r.High[s])})":"");
        foreach(var r in rows)o.Append($"| {r.A.Texts[r.A.Title]} (`{r.A.Id}`) | {r.A.Kind} | {r.A.Steps.Length} | {Min(r.Way[0])} | {Span(r,0)} | {Span(r,1)} | {r.Wheel[0]/1000:0.0} | {r.Foot[0]:0} | {r.Stars[0]} / {r.Stars[1]} | {r.Retries[1]} | {(r.Need>0?$"{r.Need*100:0} % used, `{r.NeedAt}`":"no timer")} | {r.Hours} |\n");
        o.Append("\n## Failing, quitting, saving\n\n*Ways to fail*: every condition of every step, the clock, everybody who can be hurt and every vehicle that can be wrecked, each brought about once; then retry from the checkpoint and on to the end. *Quits*: at each step on arrival, after three seconds, after a failure and after a retry. *Saves*: at each step into a new engine, then on to the end.\n\n| activity | ways to fail | failed, retried, finished | quits, all clean | saves, all finished |\n|---|--:|--:|--:|--:|\n");
        foreach(var r in rows)o.Append($"| `{r.A.Id}` | {r.Fails} | {r.FailsOk} | {r.Quits} | {r.Saves} |\n");o.Append($"| all | {rows.Sum(r=>r.Fails)} | {rows.Sum(r=>r.FailsOk)} | {rows.Sum(r=>r.Quits)} | {rows.Sum(r=>r.Saves)} |\n");
        var not=rows.Where(r=>r.Not.Count>0).ToList();if(not.Count>0){o.Append("\nCould not be brought about, because the step was over first:\n\n");foreach(var r in not)foreach(var s in r.Not)o.Append($"- `{r.A.Id}` {s}\n");}
        o.Append($"\n## One autumn from a new game\n\nThe careful player answers every message at once and visits the people who stand in town: {hours:0.0} hours.\n\n```\n{string.Join("\n",career??new List<string>())}\n```\n");
        o.Append($"\n## Engine\n\n- Memory per step: {cost.bytes} bytes over {cost.steps} steps of all activities and 20000 idle ones.\n- Damaged saves: {broken} tried, no exception; none with a wrong checksum was taken.\n- Random input, including NaN and infinity: {fuzz} steps, nothing out of range.\n- Loader: {refused} wrong activity files, all refused with file and reason; {damaged} real files with random damage, loaded or refused, no other exception.\n- Failed checks: {bad}.\n");
        string outDir=Path.Combine(root,"town/activities/review");Directory.CreateDirectory(outDir);File.WriteAllText(Path.Combine(outDir,"results.md"),o.ToString());
        File.WriteAllLines(Path.Combine(outDir,"stands.txt"),stands.Select(k=>k.Key).OrderBy(k=>k,StringComparer.Ordinal));
        foreach(var r in rows)Console.WriteLine($"{r.A.Id,-10} way {Min(r.Way[0]),5}  careful {Span(r,0),-16} hurried {Span(r,1),-16} {r.Wheel[0]/1000,5:0.0} km {r.Foot[0],5:0} m  stars {r.Stars[0]}/{r.Stars[1]}  retries {r.Retries[1]}  timer {r.Need*100,3:0}% {r.NeedAt,-8} fails {r.FailsOk}/{r.Fails} quits {r.Quits} saves {r.Saves}");
        foreach(var r in rows)foreach(var s in r.Not)Console.WriteLine("  not brought about: "+r.A.Id+" "+s);
        Console.WriteLine($"step {cost.ns:0} ns on average here, {cost.bytes} bytes; broken saves {broken}; fuzz {fuzz}; loader {refused}+{damaged}; career {hours:0.0} h; {watch.Elapsed.TotalSeconds:0} s");
        Console.WriteLine(bad==0?"all good":bad+" checks failed");return bad==0?0:1;
    }
}
