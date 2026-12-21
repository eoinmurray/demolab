(() => {
  const style=getComputedStyle(document.documentElement);
  const [ink,blue,red,rule,paper,muted]=['ink','blue','red','rule','paper','muted']
    .map(name=>style.getPropertyValue('--'+name).trim());
  const {circle,rotation,wave,ease,flow,step,sample,turn}=geometry;
  const {sin,cos,PI:pi}=Math;
  const cache={};
  const clamp=x=>Math.max(0,Math.min(1,x));
  for(const formula of document.querySelectorAll('.math > span')) katex.render(formula.textContent,formula);

  function draw(ctx,scene,p) {
    ctx.clearRect(0,0,1312,500);
    ctx.lineJoin=ctx.lineCap='round';
    const a=turn*p;
    function stroke(c,w=2,dash=[]) {
      ctx.setLineDash(dash);ctx.strokeStyle=c;ctx.lineWidth=w;ctx.stroke();ctx.setLineDash([]);
    }
    function line(x,y,u,v,c=rule,w=1.6,dash=[]) {
      ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(u,v);stroke(c,w,dash);
    }
    function curve(fn,start,end,c,w=3,dash=[],n=240) {
      ctx.beginPath();
      for(let i=0;i<=n;i++) ctx.lineTo(...fn(start+(end-start)*i/n));
      stroke(c,w,dash);
    }
    function dot(x,y,c=ink,r=8) {
      ctx.beginPath();ctx.arc(x,y,r,0,turn);ctx.fillStyle=c;ctx.fill();
      if(r>=6) stroke(paper,2);
    }
    function label(s,x,y,c=ink,size=21,align='center') {
      ctx.font=size+'px "IBM Plex Sans"';ctx.textAlign=align;
      ctx.textBaseline='middle';ctx.fillStyle=c;ctx.fillText(s,x,y);
    }
    function arrow(x,y,dx,dy,c=ink,w=2.6,head=11) {
      const u=x+dx,v=y+dy,theta=Math.atan2(dy,dx);
      line(x,y,u,v,c,w);
      for(const sign of [-1,1]) {
        const angle=theta+sign*.46;
        line(u,v,u-head*cos(angle),v-head*sin(angle),c,w);
      }
    }
    function dial(x,y,r,angle,c=blue,guide=true) {
      ctx.beginPath();ctx.arc(x,y,r,0,turn);stroke(rule,2);
      if(guide) {
        line(x-r-17,y,x+r+17,y);line(x,y-r-17,x,y+r+17);
        for(let i=0;i<24;i++) {
          const u=cos(i*turn/24),v=sin(i*turn/24);
          line(x+r*u,y+r*v,x+(r+6)*u,y+(r+6)*v,muted,1);
        }
      }
      const [dx,dy]=circle(angle,r);
      line(x,y,x+dx,y-dy,c,3);dot(x,y,ink,5);dot(x+dx,y-dy,c,10);
      return [x+dx,y-dy];
    }
    if(scene==='path') {
      const route=q=>[114+1084*q,250-153*sin(q*turn)*(.63+.37*sin(pi*q))];
      curve(route,0,1,muted,2,[3,9]);
      curve(route,0,p,blue,4);
      dot(...route(0),ink,6);dot(...route(1),ink,6);
      label('Start',114,288);label('Finish',1198,211);
      const [x,y]=route(p);
      dot(x,y,blue,12);
      if(p>.06 && p<.94) {
        line(x,y-16,x,y-48,blue,1.4);
        label('Now',x,y-68,blue);
      }
      line(517,465,559,465,blue,4);label('Trace',598,465);
      line(680,465,722,465,muted,2,[3,9]);label('Route',767,465);
      return;
    }
    if(scene==='timing') {
      for(const [fn,y,c,name] of [[q=>q,151,blue,'Constant speed'],[ease,337,red,'Eased motion']]) {
        label(name,70,y-55,c,24,'left');
        const x=q=>70+1172*fn(q);
        line(70,y,1242,y);line(70,y,x(p),y,c,2.6);
        for(let i=0;i<=10;i++) dot(x(i/10),y,i/10<=p?c:rule,5);
        dot(x(p),y,c,12);
        label((100*fn(p)).toFixed(1)+'% of the distance',1242,y-55,c,21,'right');
      }
      label('Small dots mark equal time intervals',656,450,muted);
      return;
    }
    if(scene==='orbit'||scene==='components') {
      const measuring=scene==='components',x=measuring?317:656,y=247,r=191;
      const theta=measuring?p*2*pi/3:a;
      const [u,v]=dial(x,y,r,theta,ink);
      if(!measuring) {
        curve(q=>[x+r*cos(q),y-r*sin(q)],0,theta,blue,4);
        for(let i=0;i<4;i++) label(i*90+'°',x+239*cos(i*pi/2),y-226*sin(i*pi/2),muted);
        label('Angle',160,215,muted);label(Math.round(360*p)+'°',160,266,blue,38);
        label('Radius',1152,215,muted);label('1 unit',1152,266,ink,32);
      } else {
        line(u,v,u,y,red,2,[6,6]);line(u,v,x,v,blue,2,[6,6]);
        line(x,y,u,y,blue,5);line(x,y,x,v,red,5);
        curve(q=>[x+46*cos(q),y-46*sin(q)],0,theta,ink,1.7);
        label('Unit radius',733,87,muted,21,'left');
        label('θ = '+Math.round(120*p)+'°',733,396,ink,25,'left');
        label(cos(theta).toFixed(2),1110,174,blue,30);
        label(sin(theta).toFixed(2),1110,286,red,30);
      }
      dot(u,v,ink,10);
      return;
    }
    if(scene==='traces'||scene==='phase') {
      const phase=scene==='phase',left=523,span=728,x=227,y=244,r=161;
      const X=q=>left+span*q/turn;
      for(let i=0;i<=4;i++) {
        const u=X(i*pi/2);
        line(u,y-r-12,u,y+r+12);label(i*90+'°',u,448,muted,18);
      }
      line(left,y,left+span,y,ink,1.4);
      for(const n of [-1,0,1]) label(n,left-24,y-r*n,muted,18);
      line(X(a),y-r-12,X(a),y+r+12,muted,1);
      const tip=dial(x,y,r,a,red);
      const second=phase?dial(x,y,r,a-pi/2,blue,false):[tip[0],y];
      if(!phase) {
        line(x,y,tip[0],y,blue,4);line(...tip,...second,ink,1.5,[4,5]);
        line(x,y,x,tip[1],red,4);
      } else {
        curve(q=>[x+45*cos(q),y-45*sin(q)],a-pi/2,a,ink,2);
        dot(...tip,red,10);
      }
      for(const [fn,c,dash,caption,u] of [[sin,red,[],phase?'First':'Sine',558],[phase?q=>-cos(q):cos,blue,[8,6],phase?'Quarter turn behind':'Cosine',878]]) {
        curve(q=>[X(q),y-r*fn(q)],0,a,c,3.8,dash);
        dot(X(a),y-r*fn(a),c);
        line(u,30,u+45,30,c,3.6,dash);label(caption,u+59,30,c,21,'left');
      }
      label(phase?'Two rotating vectors':'One rotating vector',x,448,ink);
      if(phase && p>=.5) {
        line(X(pi/2),62,X(pi),62,ink,1.4);
        for(const z of [pi/2,pi]) line(X(z),57,X(z),67,ink);
        label('90°',X(.75*pi),41);
      }
      return;
    }
    if(scene==='wave') {
      const X=q=>84+1144*q, Y=q=>247-139*wave(q,p);
      line(84,247,1228,247);
      for(let j=0;j<=32;j++) {
        const q=j/32,x=X(q);
        line(x,101,x,393,j===16?red:rule,j===16?2:1);
      }
      curve(q=>[X(q),Y(q)],0,1,blue,3.2);
      for(let j=0;j<=32;j++) dot(X(j/32),Y(j/32),j===16?red:blue,j===16?11:5);
      const crest=X(p/2);
      label('Crest',crest,39,blue);arrow(crest,58,0,32,blue,2,8);
      label('One oscillator',656,428,red);
      arrow(923,445,259,0,blue);
      label('Wave travels right',1052,418,blue);
      return;
    }
    if(scene==='tangent') {
      for(const [x,r,theta] of [[315,164,a],[966,0,a]]) {
        const u=cos(theta),v=-sin(theta);
        if(r) {
          dial(x,244,r,theta,ink);
          arrow(x,244,r*u,r*v,ink,3,17);
        }
        const h=x+r*u,k=244+r*v,len=r?93:161;
        arrow(h,k,v*len,-u*len,red,3.4);
        if(!r) line(h,k,h-u*len,k-v*len,ink,3.4);
        const m=h+22*(v-u),n=k-22*(u+v);
        line(h-22*u,k-22*v,m,n,ink);line(m,n,h+22*v,k-22*u,ink);
        dot(h,k,blue,9);
      }
      label('Position from the centre',315,467);
      label('Velocity is perpendicular to the radius',966,467,red);
      return;
    }
    if(scene==='field') {
      const x=445,y=245;
      for(let j=-5;j<=5;j++) for(let i=-9;i<=9;i++) {
        const [u,v]=rotation(i,-j);
        if(i||j) arrow(x+i*41,y+j*41,u*3.65,-v*3.65,muted,1.5,Math.min(6,Math.hypot(i,j)*1.3));
      }
      dot(x,y,ink,4);
      for(const [r,c,w] of [[91,blue,169],[182,red,302]]) {
        curve(q=>[x+r*cos(q),y-r*sin(q)],0,a,c,2.8);
        const [dx,dy]=circle(a,r),[u,v]=rotation(dx,dy);
        arrow(x+dx,y-dy,u*3.65/41,-v*3.65/41,c,2,4);dot(x+dx,y-dy,c,4);
        label(r===91?'Inner orbit':'Outer orbit',935,w-36,c,22,'left');
        arrow(935,w,r*.94,0,c,3);
        label(r===91?'1× speed':'2× speed',1140,w,c,20,'left');
      }
      return;
    }
    // The dashed line uses a frozen velocity field. Trails use successive model times.
    const moving=scene==='gyre';
    const {points,count,frames,duration}=cache[scene]??=sample(moving);
    const scale=430,left=20,bottom=465;
    const frame=p*frames,t=p*duration;
    const X=x=>left+scale*x,Y=y=>bottom-scale*y;
    function position(i,f) {
      const j=Math.floor(f),k=(j*count+i)*2,n=j===frames?k:k+2*count;
      return [points[k]+(f-j)*(points[n]-points[k]),points[k+1]+(f-j)*(points[n+1]-points[k+1])];
    }
    ctx.save();ctx.beginPath();ctx.rect(left,35,860,430);ctx.clip();
    ctx.fillStyle=blue+'06';ctx.fillRect(left,35,860,430);
    // Short, separately batched segments keep the trail cost bounded when scrubbing.
    ctx.lineCap='butt';
    for(let j=0;j<4;j++) {
      const t0=Math.max(0,frame-16+j*4),t1=Math.max(0,frame-12+j*4);
      if(t1===0) continue;
      for(let i=1;i<count;i++) {
        if(i%64===1) ctx.beginPath();
        const [u,v]=position(i,t0),[x,y]=position(i,t1);
        ctx.moveTo(X(u),Y(v));ctx.lineTo(X(x),Y(y));
        if(i%64===0 || i===count-1) stroke(blue+['1b','32','50','80'][j],moving?1.15:1.55);
      }
    }
    ctx.lineCap='round';
    ctx.fillStyle=blue;
    const size=moving?2.3:3;
    for(let i=1;i<count;i++) {
      const [x,y]=position(i,frame);
      ctx.fillRect(X(x)-size/2,Y(y)-size/2,size,size);
    }
    if(!moving) for(let j=1;j<=5;j++) for(let i=1;i<12;i++) {
      const [u,v]=flow(i/6,j/6,t,false);
      if(Math.hypot(u,v)>.04) arrow(X(i/6),Y(j/6),u*94,-v*94,ink,1.8,7);
    }
    const [tx,ty]=position(0,frame);
    const frozen=(x,y)=>flow(x,y,t,moving);
    const path=[];
    for(const direction of [-1,1]) {
      let x=tx,y=ty;
      const branch=[];
      for(let j=0;j<400;j++) {
        branch.push([X(x),Y(y)]);
        [x,y]=step(frozen,x,y,t,direction*.025);
        if(j>35 && Math.hypot(x-tx,y-ty)<.005) break;
      }
      if(direction===1) path.push(...branch);
      else path.push(...branch.reverse());
      if(Math.hypot(x-tx,y-ty)<.005) break;
    }
    ctx.beginPath();
    for(let j=0;j<frame;j++) {
      const [x,y]=position(0,j);
      ctx.lineTo(X(x),Y(y));
    }
    ctx.lineTo(X(tx),Y(ty));stroke(paper,7);stroke(red,4.5);
    ctx.beginPath();
    for(const pt of path) ctx.lineTo(...pt);
    stroke(paper,3.5,[7,6]);stroke(ink,2.4,[7,6]);dot(X(tx),Y(ty),red,9);
    ctx.restore();
    ctx.strokeStyle=rule;ctx.lineWidth=1;ctx.strokeRect(left,35,860,430);
    label(moving?'Changing flow':'Steady flow',939,102,ink,27,'left');
    for(const [name,c,y,dash] of [['Particle trail',red,194,[]],['Streamline now',ink,254,[7,6]],['Other tracers',blue,314,[]]]) {
      line(939,y,997,y,c,3,dash);
      if(c!==ink) dot(997,y,c,6);
      label(name,1019,y,c,21,'left');
    }
    label(count.toLocaleString('en-US')+' particles',939,403,muted,20,'left');
  }

  const motion=matchMedia('(prefers-reduced-motion: reduce)');
  for (const slide of document.querySelectorAll('.slide:has(canvas)')) {
    const scene=slide.getAttribute('aria-labelledby');
    const duration=Number(slide.dataset.duration);
    const canvas=slide.querySelector('canvas');
    const ctx=canvas.getContext('2d');
    canvas.width=2624; canvas.height=1000;
    ctx.scale(2,2);
    const bar=document.createElement('div');
    bar.className='transport';
    bar.innerHTML='<button>Play</button><input type="range" min="0" max="1000" aria-label="Animation progress"><output aria-live="off"></output><small>Illustrative model</small>';
    slide.append(bar);
    const [button,range,readout]=bar.children;
    const state={progress:0};
    function paint() {
      range.value=state.progress*1000;
      range.style.setProperty('--played',state.progress*100+'%');
      readout.value=Math.round(state.progress*100)+'%';
      range.setAttribute('aria-valuetext',readout.value);
      draw(ctx,scene,state.progress);
    }
    function action(label) {
      button.textContent=label;
      button.dataset.action=label;
    }
    const animation=anime.animate(state,{
      progress:1,duration,ease:'linear',autoplay:false,
      onUpdate:paint,onComplete:()=>action('Replay')
    });
    function play() {
      action('Pause');
      if (animation.completed || state.progress>=1) animation.restart();
      else animation.play();
    }
    function pause() {
      animation.pause();
      action(animation.completed ? 'Replay' : 'Play');
    }
    button.onclick = () => animation.paused ? play() : pause();
    range.oninput = () => {
      pause();
      const fraction=range.valueAsNumber/1000;
      animation.seek(fraction*duration, true);
      state.progress=fraction;
      paint();
      action(range.valueAsNumber === 1000 ? 'Replay' : 'Play');
    };
    function enter() {
      pause();
      if (!slide.classList.contains('is-active')) return;
      animation.seek(motion.matches ? duration : 0);
      paint();
      if (!motion.matches) play();
      else action('Replay');
    }
    new MutationObserver(enter).observe(slide,{attributes:true,attributeFilter:['class']});
    motion.addEventListener('change',enter);
    document.fonts.ready.then(enter);
    window.addEventListener('beforeprint',() => draw(ctx,scene,1));
    window.addEventListener('afterprint',paint);
  }
})();
