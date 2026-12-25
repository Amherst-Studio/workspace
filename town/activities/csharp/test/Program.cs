using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Amherst.Activities;
static partial class Program {
    static string root,data;static Roads roads;static Book book;const float Dt=.1f;
    static Book LoadBook(){var files=Directory.GetFiles(Path.Combine(data,"activities"),"*.json").OrderBy(f=>f,StringComparer.Ordinal).ToArray();return Book.Load(Read("places.json"),Read("ways.json"),Read("cast.json"),files.Select(File.ReadAllText).ToArray(),files.Select(Path.GetFileName).ToArray());}
    static string Read(string f)=>File.ReadAllText(Path.Combine(data,f));
    static int Main(string[] a){
        var dir=new DirectoryInfo(Directory.GetCurrentDirectory());while(dir!=null&&!File.Exists(Path.Combine(dir.FullName,"src/map.json")))dir=dir.Parent;if(dir==null){Console.WriteLine("run inside the repository");return 1;}
        root=dir.FullName;data=Path.Combine(root,"town/activities/data");
        try{book=LoadBook();}catch(BookError e){Console.WriteLine(e.Message);return 1;}
        roads=new Roads(root);
        if(a.Length>1&&a[0]=="play"){Play(a[1],a.Length>2&&a[2]=="hurried"?Style.Hurried:Style.Careful);return 0;}
        return All(a);
    }
    /// <summary>A new game with everything open that activity i waits for, the player at the giver or at home.</summary>
    public static Game Fresh(int i,Style s,uint seed){
        var e=new Engine(book,seed);foreach(int k in Enumerable.Range(0,book.Activities.Length))if(k!=i)e.Times[k]=1;var g=new Game(e,roads,s);
        var act=book.Activities[i];if(act.OfferPlace>=0){var p=book.Places[act.OfferPlace];g.X=p.X;g.Y=p.Y;g.Vehicle=-1;var q=roads.Route(p.X,p.Y,660,-1045,0)[0];g.OwnX=q.X;g.OwnY=q.Y;}return g;
    }
    static void Play(string id,Style s){
        int i=book.Find(id);var g=Fresh(i,s,1);var b=new Bot(g);g.E.Start(i);g.Drain();int step=-1,seen=0;
        while(g.E.State==State.Running&&g.Time<2400){
            if(step!=g.E.StepIndex){step=g.E.StepIndex;Console.WriteLine($"{g.Time,6:0} s  {g.Driven,6:0} m + {g.Walked,4:0} m  [{g.E.Now.Steps[step].Id}] {g.E.GoalText}  {(g.E.TimeLeft>=0?$"timer {g.E.TimeLeft:0}":"")} {(g.E.Cargo>=0?$"cargo {g.E.Cargo:0.00}":"")}");}
            b.Act(Dt);g.Step(Dt);for(;seen<g.Log.Count;seen++){var v=g.Log[seen];if(v.Kind==EventKind.Say)Console.WriteLine($"         {g.Time,5:0}   {v.Who}: {v.Text}");else if(v.Kind==EventKind.Failed)Console.WriteLine("FAILED "+v.Text);}
        }
        for(int k=0;k<400;k++)g.Step(Dt);for(;seen<g.Log.Count;seen++){var v=g.Log[seen];if(v.Kind==EventKind.Say)Console.WriteLine($"         {g.Time,5:0}   {v.Who}: {v.Text}");}
        Console.WriteLine($"{g.E.State} after {g.E.Last.Seconds:0} s, {g.Driven:0} m by wheel, {g.Walked:0} m on foot, {g.E.Last.Stars} stars, {g.E.Last.Cash} dollars; {(g.E.State==State.Running?$"stuck at {g.X:0},{g.Y:0}, vehicle {g.Vehicle}/{g.Car}, markers {g.E.MarkerCount}":"")}");
    }
}
