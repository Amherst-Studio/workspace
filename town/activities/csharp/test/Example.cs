// The example of INTEGRATE.md. It is compiled with the tests and run once by them, so it cannot go out of date.
using System.Collections.Generic;
using Amherst.Activities;
interface ITown {                                                  // what the game already has or must provide
    float X{get;}float Y{get;}float HeadingDegrees{get;}float Speed{get;}double Clock{get;}int Weather{get;}int VehicleKind{get;}int LoanedCar{get;}float HitThisFrame{get;}float SideG{get;}
    Seen Actor(int k);                                             // where the game's copy of actor k is now
    void Carry(int k,ActorDef who,in Told order);                  // spawn it or give it its new order
    void Event(in Event e);                                        // words, sounds, fades, teleports: the table in INTEGRATE.md
    void Draw(Engine e);                                           // goal, timer, bars, markers
    bool Pressed(string key);
}
sealed class Errands {
    public readonly Engine E;readonly ITown town;readonly int[] serial=new int[Book.MaxActors];
    public Errands(Book book,ITown town,string save){E=new Engine(book,(uint)save.Length+1);this.town=town;if(save!="")E.Load(save);}
    public void Tick(float dt){
        var w=E.In;w.X=town.X;w.Y=town.Y;w.Heading=town.HeadingDegrees;w.Speed=town.Speed;w.Clock=town.Clock;w.Weather=town.Weather;
        w.Vehicle=town.VehicleKind;w.Car=town.LoanedCar;w.Driving=w.Vehicle>=0;w.Hit=town.HitThisFrame;w.Lean=town.SideG;
        for(int k=0;k<E.CastCount;k++)w.Actors[k]=town.Actor(k);
        if(town.Pressed("use")){if(E.Reach>=0)E.Start(E.Reach);else for(int i=0;i<E.MarkerCount;i++)if(E.Markers[i].Kind==Mark.Person)w.Talk=E.Markers[i].Actor;}
        if(E.State==State.Stopped){if(town.Pressed("retry"))E.Retry();else if(town.Pressed("quit"))E.Quit();}
        E.Step(dt);
        while(E.Take(out var e))town.Event(e);                     // events first: they say where to put people ...
        for(int k=0;k<E.CastCount;k++)if(serial[k]!=E.Cast[k].Serial){serial[k]=E.Cast[k].Serial;town.Carry(k,E.Now.Actors[k],E.Cast[k]);}     // ... then what they do from now on
        town.Draw(E);
    }
}
