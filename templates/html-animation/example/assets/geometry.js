// The same functions drive the browser figures and the offline checks.
const geometry = (() => {
  const {sin,cos,PI:pi}=Math;
  const turn=2*pi;
  const circle=(a,r=1)=>[r*cos(a),r*sin(a)];
  const rotation=(x,y)=>[-y,x];
  const wave=(x,p)=>cos(turn*(2*x-p));
  const ease=p=>p*p*(3-2*p);

  // Standard kinematic double gyre, in dimensionless coordinates [0,2] × [0,1].
  // The deformation fixes both walls. Setting its amplitude to zero freezes the flow.
  function flow(x,y,t,moving=true) {
    const a=moving ? .25*sin(turn*t/10) : 0;
    const f=pi*(x+a*x*(x-2)), df=1+2*a*(x-1);
    return [-.1*pi*sin(f)*cos(pi*y), .1*pi*cos(f)*sin(pi*y)*df];
  }
  function step(field,x,y,t,h) {
    const [u,v]=field(x,y,t);
    const [a,b]=field(x+h*u/2,y+h*v/2,t+h/2);
    const [c,d]=field(x+h*a/2,y+h*b/2,t+h/2);
    const [e,f]=field(x+h*c,y+h*d,t+h);
    return [x+h*(u+2*a+2*c+e)/6,y+h*(v+2*b+2*d+f)/6];
  }

  // Store frame-major positions. Rendering a frame never advances the model.
  function sample(moving) {
    const count=moving?2400:640, frames=240, duration=moving?12:8;
    const points=new Float32Array(2*count*(frames+1));
    const field=(x,y,t)=>flow(x,y,t,moving);
    for(let i=0;i<count;i++) {
      let x=i ? 2*((i*.754877666)%1) : .83;
      let y=i ? (i*.569840296)%1 : .38;
      for(let j=0;j<=frames;j++) {
        const k=2*(j*count+i);
        points[k]=x;points[k+1]=y;
        if(j<frames) [x,y]=step(field,x,y,j*duration/frames,duration/frames);
      }
    }
    return {points,count,frames,duration};
  }
  return {circle,rotation,wave,ease,flow,step,sample,turn};
})();
