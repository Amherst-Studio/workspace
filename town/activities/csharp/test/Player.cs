// The stand-in for the game (Game: carries out what the engine orders, reports what happens) and the simulated player (Bot).
// The bot sees only what a player sees on the screen: markers, the vehicle that is asked for, the question. It has no script for any activity.
using System;
using System.Collections.Generic;
using Amherst.Activities;
sealed class Body2{public bool Here,Aboard,Arrived,Down;public float X,Y,Heading,V;public int Serial=-1;public Trip Trip;public int WayAt;}
sealed class Game {
    public readonly Engine E;public readonly Roads R;public readonly Style Style;public readonly Body2[] Actors=new Body2[Book.MaxActors];
    public float X=643.7f,Y=-1068.5f,Heading=175,Speed,Lean,Hit,OwnX=643.7f,OwnY=-1068.5f;public int Vehicle=0,Car=-1;public double Clock=34;public int Weather;public float Time,Driven,Walked;
    public int Talk=-1,Answer=-1;public bool Shot,Freeze=false;public float ShotHeading;public readonly List<Event> Log=new List<Event>();public bool Keep=true;readonly List<(float x,float y)> trail=new List<(float,float)>();
    public Action<Game> Fake=null;
    public Game(Engine e,Roads r,Style s){E=e;R=r;Style=s;for(int i=0;i<Actors.Length;i++)Actors[i]=new Body2();}
    public int Alive{get{int n=0;foreach(var a in Actors)if(a.Here)n++;return n;}}
    public void Step(float dt){
        Time+=dt;Clock+=dt/120*E.DayPace;Weather=E.Sky>=0?E.Sky:0;
        if(E.State!=State.Idle)People(dt);
        var w=E.In;w.X=X;w.Y=Y;w.Heading=Heading;w.Speed=Speed;w.Lean=Lean;w.Hit=Hit;w.Clock=Clock;w.Weather=Weather;w.Vehicle=Vehicle;w.Car=Car;w.Driving=Vehicle>=0;w.Talk=Talk;w.Answer=Answer;w.Shot=Shot;w.ShotHeading=ShotHeading;
        for(int k=0;k<E.CastCount;k++){var a=Actors[k];w.Actors[k]=new Seen{Here=a.Here,Aboard=a.Aboard,Arrived=a.Arrived,Down=a.Down,X=a.X,Y=a.Y,Heading=a.Heading};}
        Fake?.Invoke(this);E.Step(dt);Talk=Answer=-1;Shot=false;Hit=0;Drain();
    }
    /// <summary>INTEGRATE.md, "The player's own car": nobody walks two miles back to it because a story gave them a truck.</summary>
    void Bring(float far){if(Roads.Far(OwnX,OwnY,X,Y)<=far)return;var p=R.Route(X,Y,660,-1045,0)[0];OwnX=p.X;OwnY=p.Y;}
    public void Drain(){
        while(E.Take(out var e)){
            if(Keep)Log.Add(e);
            switch(e.Kind){
                case EventKind.Clock:Clock=e.Clock;break;
                case EventKind.PutPlayer:X=e.X;Y=e.Y;Heading=e.Heading;Vehicle=e.A;Car=e.B;Speed=0;trail.Clear();if(Vehicle>=0&&Car<0){OwnX=X;OwnY=Y;}else Bring(60);break;
                case EventKind.PutActor:{var a=Actors[e.A];a.Here=true;a.Aboard=e.B==1;a.X=e.X;a.Y=e.Y;a.Heading=e.Heading;a.Down=a.Arrived=false;a.Serial=E.Cast[e.A].Serial;a.Trip=null;a.WayAt=0;a.V=0;break;}
                case EventKind.Release:Actors[e.A].Here=false;Actors[e.A].Aboard=false;if(Car==e.A){Vehicle=-1;Car=-1;}break;
                case EventKind.Done:case EventKind.Quit:Bring(200);break;
            }
        }
    }
    void People(float dt){
        for(int k=0;k<E.CastCount;k++){
            var t=E.Cast[k];var a=Actors[k];if(t.Order==Order.Gone){a.Here=false;a.Aboard=false;continue;}
            if(a.Serial!=t.Serial){bool born=!a.Here;a.Serial=t.Serial;a.Trip=null;a.WayAt=0;a.Arrived=false;a.Here=true;if(born){a.Down=false;a.Aboard=false;a.V=0;}if(born||t.Order==Order.Stand&&t.Place>=0){a.X=t.X;a.Y=t.Y;a.Heading=t.Heading;}if(t.Order!=Order.Ride)a.Aboard=false;}
            if(Car==k){a.X=X;a.Y=Y;a.Heading=Heading;continue;}if(Freeze)continue;
            switch(t.Order){
                case Order.Ride:
                    if(a.Aboard){if(Vehicle>=0){a.X=X;a.Y=Y;}}
                    else if(Vehicle>=0&&Speed<1){float d=Roads.Far(a.X,a.Y,X,Y);if(d<2.5f)a.Aboard=true;else if(d<60){a.X+=(X-a.X)/d*1.6f*dt;a.Y+=(Y-a.Y)/d*1.6f*dt;}}break;
                case Order.Walk:
                    if(a.Arrived)break;if(t.Way>=0){var p=E.Book.Ways[t.Way].Points;if(a.WayAt*2>=p.Length){a.Arrived=true;break;}if(Go(a,p[a.WayAt*2],p[a.WayAt*2+1],1.45f*t.Pace*dt))a.WayAt++;}
                    else if(Go(a,E.Book.Places[t.Place].X,E.Book.Places[t.Place].Y,1.45f*dt))a.Arrived=true;break;
                case Order.Drive:
                    if(a.Trip==null){var q=E.Book.Places[t.Place];var way=new List<Pt>(R.Route(a.X,a.Y,q.X,q.Y,0));way.Add(new Pt(q.X,q.Y,20));a.Trip=new Trip(R,way,Style.Careful,true,t.Pace);}
                    a.Trip.Step(dt,99,(float)(Time%1e5));a.X=a.Trip.X;a.Y=a.Trip.Y;a.Heading=a.Trip.Heading;a.Arrived=a.Trip.Done;break;
                case Order.Follow:                                                       // along the line the player has driven, 12 m behind, never faster than 15 m/s
                    if(Roads.Far(a.X,a.Y,X,Y)>12&&trail.Count>0){float left=15*dt;while(left>0&&trail.Count>0&&Roads.Far(a.X,a.Y,X,Y)>12){float d=Roads.Far(a.X,a.Y,trail[0].x,trail[0].y);if(d<=left){a.X=trail[0].x;a.Y=trail[0].y;trail.RemoveAt(0);left-=d;}else{Go(a,trail[0].x,trail[0].y,left);left=0;}}}
                    if(trail.Count==0||Roads.Far(trail[^1].x,trail[^1].y,X,Y)>3)trail.Add((X,Y));break;
            }
        }
    }
    static bool Go(Body2 a,float x,float y,float step){float d=Roads.Far(a.X,a.Y,x,y);if(d<=step){a.X=x;a.Y=y;return true;}a.Heading=MathF.Atan2(x-a.X,a.Y-y)*(180/MathF.PI);a.X+=(x-a.X)/d*step;a.Y+=(y-a.Y)/d*step;return false;}
}
sealed class Bot {
    readonly Game G;readonly Engine E;readonly Roads R;Style S;Trip trip;float goalX,goalY,wait,sinceHit;bool wheels,tripWheels;int last=-1;public bool Idle=false,WrongFirst=false;bool wrongDone;int step=-1;float serial;
    public Bot(Game g){G=g;E=g.E;R=g.R;S=g.Style;}
    /// <summary>After a failure one drives more carefully.</summary>
    public void Learn(){Forget();S=Style.Careful;}
    public void Forget(){trip=null;wait=0;last=-1;}
    void Stop(){G.Speed=0;G.Lean=0;trip=null;}
    void Leave(){if(G.Vehicle<0)return;last=G.Car;if(G.Car<0){G.OwnX=G.X;G.OwnY=G.Y;}G.Vehicle=G.Car=-1;G.Speed=0;trip=null;wait=1.5f;}
    void Enter(int car){G.Vehicle=car<0?0:Book.Vehicle(E.Now.Actors[car].Model);G.Car=car;last=car;trip=null;wait=1.5f;}
    void Travel(float x,float y,float dt,float cap,float exact,bool onto=false){
        wheels=G.Vehicle>=0;bool bike=wheels&&Book.Vehicles[G.Vehicle]=="bicycle";
        if(trip==null||tripWheels!=wheels||Roads.Far(goalX,goalY,x,y)>(wheels?3:6)||trip.Done&&Roads.Far(G.X,G.Y,x,y)>exact){
            float d=Roads.Far(G.X,G.Y,x,y);var way=new List<Pt>{new Pt(G.X,G.Y,20)};
            if(d>(wheels&&!bike?18:40)){way.AddRange(R.Route(G.X,G.Y,x,y,wheels&&!bike?0:1));if(!wheels||bike||onto||Roads.Far(way[^1].X,way[^1].Y,x,y)<30)way.Add(new Pt(x,y,20));}else way.Add(new Pt(x,y,20));
            for(int i=way.Count-1;i>0;i--)if(Roads.Far(way[i].X,way[i].Y,way[i-1].X,way[i-1].Y)<.05f)way.RemoveAt(i);if(way.Count<2){G.Speed=0;return;}
            float v=trip!=null&&wheels?G.Speed:0;trip=new Trip(R,way,S,wheels&&!bike,1,wheels&&Book.Vehicles[G.Vehicle]=="bus"?.83f:99)/* the bus of vehicles/physics: 16 s to 30 mph */{V=v};goalX=x;goalY=y;tripWheels=wheels;
        }
        float px=G.X,py=G.Y;trip.Step(dt,bike?S.Bike:wheels?cap:S.Walk,G.Time);G.X=trip.X;G.Y=trip.Y;G.Heading=trip.Heading;G.Speed=trip.V;G.Lean=trip.Lean;if(trip.Done)G.Speed=0;
        float m=Roads.Far(px,py,G.X,G.Y);if(wheels)G.Driven+=m;else G.Walked+=m;
        if(wheels&&S.HitEvery>0&&G.Speed>6){sinceHit+=dt;if(sinceHit>S.HitEvery){sinceHit=0;G.Hit=3.2f;}}
    }
    void Walk(float x,float y,float near,float dt){if(Roads.Far(G.X,G.Y,x,y)<=near){Stop();return;}Travel(x,y,dt,99,near);}
    public void Act(float dt){
        if(E.State!=State.Running||Idle){G.Speed=0;G.Lean=0;return;}
        if(step!=E.StepIndex||serial!=E.Fails){step=E.StepIndex;serial=E.Fails;wrongDone=false;trip=null;wait=.4f;}
        if(wait>0){wait-=dt;G.Speed=0;return;}
        var s=E.Now.Steps[E.StepIndex];int car=-2;bool foot=false,talk=false,photo=false;float cap=99;
        foreach(var c in s.Need){if(c.Not)continue;if(c.Is==Is.In)car=c.Actor;else if(c.Is==Is.Drive)car=-1;else if(c.Is==Is.Foot)foot=true;else if(c.Is==Is.Talk){foot=true;talk=true;}else if(c.Is==Is.Photo||c.Photo)photo=true;}
        foreach(var c in s.Fail)if(c.Is==Is.Speed)cap=MathF.Min(cap,c.Min*.86f);for(int k=0;k<E.CastCount;k++)if(E.Cast[k].Order==Order.Follow)cap=11.5f;
        if(E.Question!=null){var q=E.Question;bool heard=E.In!=null;foreach(var c in s.Need)if(c.Is==Is.Heard)heard=lineDone;if(heard){lineDone=false;if(WrongFirst&&!wrongDone&&q.Right>=0){wrongDone=true;G.Answer=(q.Right+1)%q.Options.Length;}else G.Answer=q.Right>=0?q.Right:0;wait=.6f;}else lineDone=true;}
        // where to?
        int pick=-1;float best=1e9f;
        for(int pass=0;pass<2&&pick<0;pass++)for(int i=0;i<E.MarkerCount;i++){
            var m=E.Markers[i];if(m.Kind==Mark.Next||m.Actor>=0&&m.Actor==car&&G.Car!=car)continue;bool who=m.Kind==Mark.Person||m.Kind==Mark.Vehicle;if(pass==0&&who&&!Waiting(s,m.Actor))continue;
            float d=Roads.Far(G.X,G.Y,m.X,m.Y)+(who&&pass==0?-1e6f:0);if(d<best){best=d;pick=i;}
        }
        // the right vehicle first
        if(car>=-1&&!(G.Vehicle>=0&&G.Car==car)){
            float cx=car<0?G.OwnX:G.Actors[car].X,cy=car<0?G.OwnY:G.Actors[car].Y,far=Roads.Far(G.X,G.Y,cx,cy);
            if(G.Vehicle>=0){if(far>70)Travel(cx,cy,dt,99,60);if(far<=70||trip!=null&&trip.Done)Leave();return;}
            if(far<3){Enter(car);return;}Walk(cx,cy,2.5f,dt);return;
        }
        if(pick<0){if(foot&&G.Vehicle>=0)Leave();Stop();return;}
        var t=E.Markers[pick];float dist=Roads.Far(G.X,G.Y,t.X,t.Y);bool person=t.Actor>=0;
        if(person&&Waiting(s,t.Actor)){if(G.Vehicle>=0&&dist>25)Travel(t.X,t.Y,dt,cap,12);else if(G.Vehicle<0){Ride(dt);}else Stop();return;}
        if(photo&&t.Kind==Mark.Photo)foot=true;
        if(car<-1&&!foot&&(t.Kind==Mark.Stop||t.Kind==Mark.Go)&&t.Place>=0&&!E.Book.Places[t.Place].OnFoot){if(G.Vehicle<0&&dist>60){Ride(dt);return;}}
        else if(car<-1){
            if(G.Vehicle>=0){if(dist<75||trip!=null&&trip.Done){Leave();return;}Travel(t.X,t.Y,dt,cap,70);return;}
            if(dist>260&&CarFar()<dist*.6f){Ride(dt);return;}
        }
        if(G.Vehicle>=0){if(dist<MathF.Min(t.Radius*.5f,4)&&t.Kind!=Mark.Go){if(G.Speed<.6f){Stop();return;}}Travel(t.X,t.Y,dt,cap,t.Radius*.6f,t.Place>=0&&!E.Book.Places[t.Place].OnFoot);return;}
        // on foot
        float near=t.Kind==Mark.Photo?(person?5:t.Radius*.5f):person?(E.Cast[t.Actor].Order==Order.Walk?14:talk?2.5f:1.8f):MathF.Min(t.Radius*.5f,2);
        Walk(t.X,t.Y,near,dt);if(Roads.Far(G.X,G.Y,t.X,t.Y)>near+.6f)return;
        if(t.Kind==Mark.Photo){float ax=person?t.X:E.Book.Places[t.Place].X,ay=person?t.Y:E.Book.Places[t.Place].Y;G.ShotHeading=MathF.Atan2(ax-G.X,G.Y-ay)*(180/MathF.PI);G.Shot=true;wait=1;}
        else if(talk&&person){G.Talk=t.Actor;wait=.5f;}
    }
    bool lineDone;
    bool Waiting(Amherst.Activities.Step s,int k){foreach(var c in s.Need)if(c.Is==Is.Aboard&&c.Actor==k&&!G.Actors[k].Aboard)return true;return false;}
    int Mine(){int c=last;if(c>=0&&(c>=E.CastCount||E.Cast[c].Order==Order.Gone))c=-1;return c;}
    float CarFar(){int c=Mine();return c<0?Roads.Far(G.X,G.Y,G.OwnX,G.OwnY):Roads.Far(G.X,G.Y,G.Actors[c].X,G.Actors[c].Y);}
    void Ride(float dt){int c=Mine();float x=c<0?G.OwnX:G.Actors[c].X,y=c<0?G.OwnY:G.Actors[c].Y;if(Roads.Far(G.X,G.Y,x,y)<3)Enter(c);else Walk(x,y,2.5f,dt);}
}
