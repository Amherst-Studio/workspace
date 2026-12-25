using UnityEngine;

namespace Amherst
{
    // The tyre seam. Everything a tyre model needs about one contact, and the two forces it
    // gives back. A library's tyre code can be compared by writing another IDrive10Tyre.
    public struct Drive10Patch {
        public float vx,vy;          // contact velocity in the wheel's frame: forward, right (m/s)
        public float omega,radius;   // wheel spin (rad/s, forward positive), rolling radius (m)
        public float load;           // N
        public float muX,muY;        // peak friction at this load on this surface
        public float peakX,peakY;    // slip ratio and tan(slip angle) at the peak
        public float shape;          // Pacejka C: higher drops more after the peak
    }
    // Carried between steps: the tyre's deflection, as slip ratio and tan(slip angle).
    public struct Drive10Slip { public float x,y; }
    public interface IDrive10Tyre {
        // Advance the slip state by h seconds and give the ground force on the car:
        // fx along the wheel, fy to its right (N).
        void Force(in Drive10Patch p,ref Drive10Slip s,float h,out float fx,out float fy);
    }
    // Combined slip on a friction ellipse, Pacejka-shaped, with relaxation length. At rest the
    // deflection integrates displacement, so the tyre is a spring and a parked car does not creep.
    public sealed class Drive10Pacejka : IDrive10Tyre {
        public float relaxX=.11f,relaxY=.24f;   // m of rolling to build force
        public float restDamping=8000;          // N per m/s of slip, faded out by restFade m/s
        public float restFade=3;
        public void Force(in Drive10Patch p,ref Drive10Slip s,float h,out float fx,out float fy){
            float slide=p.omega*p.radius-p.vx;
            // The deflection is carried away by whatever rolls or slides through the patch.
            float transport=Mathf.Max(Mathf.Abs(p.vx),Mathf.Abs(p.omega*p.radius));
            // Solver noise at a standstill must not bleed the spring away (that is creep).
            float carried=Mathf.Max(0,transport-.03f);
            s.x=(s.x+h*slide/relaxX)/(1+h*carried/relaxX);
            s.y=(s.y+h*p.vy/relaxY)/(1+h*carried/relaxY);
            // Near rest the spring may only wind just past its peak, or it would push on after release.
            float wide=Mathf.Clamp01(transport/6);
            float limitX=Mathf.Lerp(p.peakX*1.6f,2.5f,wide),limitY=Mathf.Lerp(p.peakY*1.6f,2.5f,wide);
            s.x=Mathf.Clamp(s.x,-limitX,limitX);s.y=Mathf.Clamp(s.y,-limitY,limitY);
            float nx=s.x/p.peakX,ny=s.y/p.peakY;
            float n=Mathf.Sqrt(nx*nx+ny*ny);
            fx=fy=0;
            if(n>1e-6f){
                float b=Mathf.Tan(Mathf.PI/(2*p.shape));          // puts the peak at n=1
                float g=Mathf.Sin(p.shape*Mathf.Atan(b*n))/n;
                fx=p.muX*p.load*g*nx;fy=-p.muY*p.load*g*ny;
            }
            float rest=1-Mathf.Clamp01(transport/restFade);
            if(rest>0){
                float c=restDamping*rest*Mathf.Clamp01(p.load/2000);
                fx+=c*slide;fy-=c*p.vy;
                // Never more than the friction there is.
                float ex=fx/(p.muX*p.load+1),ey=fy/(p.muY*p.load+1),e=ex*ex+ey*ey;
                if(e>1){float k=1/Mathf.Sqrt(e);fx*=k;fy*=k;}
            }
        }
    }
}
