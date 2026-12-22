/* One coupled field: semantic sites, Voronoi/Delaunay dual, Lorenz attractors,
   growth fronts, transported tracers. All coordinates in the unit rectangle. */
(()=>{
'use strict';
const canvas=document.querySelector('#atlas');if(!canvas)return;
let ctx=canvas.getContext('2d'); const ink='#252722', paper='#EFEBE1';
const relationColors={contradiction:'#A33E32',opposition:'#A33E32',entailment:'#365A78',equivalence:'#365A78',support:'#365A78',analogy:'#B49643',complementarity:'#61745C',extension:'#706083',influence:'#706083',reference:'#706083'};
const special=['contradiction','opposition','analogy','complementarity','extension','influence','reference','entailment','equivalence','support'];
function types(e){return (e.relations||[]).map(r=>r.type)}
const colors={photography:'#788873',research:'#77738d',poetry:'#ad8c43',writing:'#a75f56',music:'#536f87',learning:'#72968b',cinema:'#9e6d58',books:'#897b5b',travel:'#7796a4','visual-arts':'#a27979'};
const slider=document.querySelector('#atlas-time'), date=document.querySelector('#atlas-date'), count=document.querySelector('#atlas-count'), details=document.querySelector('#atlas-details');
const portals=[...document.querySelectorAll('.atlas-portal')];
const fallback=portals.map((_,i)=>[.5+.31*Math.cos(i*2.39996),.5+.32*Math.sin(i*2.39996)]);
for(const a of portals)if(!colors[a.dataset.discipline])colors[a.dataset.discipline]=a.dataset.color||["#648e83","#986b50","#897b5b","#77738d"][Object.keys(colors).length%4];
const reducedMotion=matchMedia('(prefers-reduced-motion: reduce)');
let W=0,H=0,seed=1,sites=[],cells=[],dual=[],triangles=[],links=[],fronts=[],particles=[],dots=[],focuses=[],relationTraces=[],time=0,frame=0,hist=[],data=null,choice=0,loadToken=0,paused=reducedMotion.matches,visible=true;
const MAX_STAGES=8, INSCRIPTION_FRAME=86, FADE_FRAMES=15, PRESENT_FRAME=166, RESET_FADE_FRAMES=34;
let loading=false, ready=false, replaying=false, sequence=[], sequenceCursor=0, memoryIndices=[], transition=null, memoryMode=false, cycle=0, scrubbing=false;
const stateCache=new Map(), layerCache=new Map();

const TAU=2*Math.PI, clamp=(x,a,b)=>Math.max(a,Math.min(b,x)), rand=()=>((seed=Math.imul(seed,1664525)+1013904223|0)>>>0)/4294967296;
const key=(i,j)=>i<j?i+':'+j:j+':'+i, dist=(a,b)=>(a.x-b.x)**2+(a.y-b.y)**2;
// Reproject the stored 2D semantic coordinates without discarding their topology.
// A variance-normalized, skew-dependent rotation opens the field in both axes;
// soft saturation keeps dense communities dense and distant entries separated.
function spatialProjection(entries){
 const p=entries.map(e=>({x:e.position?.[0]??.5,y:e.position?.[1]??.5,e}));
 if(p.length<2)return p;
 const mx=p.reduce((a,b)=>a+b.x,0)/p.length,my=p.reduce((a,b)=>a+b.y,0)/p.length;
 let xx=0,yy=0,xy=0;for(const q of p){let x=q.x-mx,y=q.y-my;xx+=x*x;yy+=y*y;xy+=x*y}
 const theta=.5*Math.atan2(2*xy,xx-yy),ca=Math.cos(theta),sa=Math.sin(theta);
 const uv=p.map(q=>({u:(q.x-mx)*ca+(q.y-my)*sa,v:-(q.x-mx)*sa+(q.y-my)*ca}));
 let su=Math.sqrt(uv.reduce((a,q)=>a+q.u*q.u,0)/p.length)||.01,sv=Math.sqrt(uv.reduce((a,q)=>a+q.v*q.v,0)/p.length)||.01;
 // Moderately whiten, not rank-stretch: true density differences survive.
 sv=Math.max(sv,su*.24);
 const skew=uv.reduce((a,q)=>a+Math.pow(clamp(q.u/su,-3,3),3)-.6*Math.pow(clamp(q.v/sv,-3,3),3),0)/p.length;
 const tilt=.44+.71*Math.tanh(skew*.8),ct=Math.cos(tilt),st=Math.sin(tilt);
 return p.map((q,i)=>{
  const u=Math.tanh(uv[i].u/(su*1.3)),v=Math.tanh(uv[i].v/(sv*1.22));
  const x=.50+.395*(u*ct-v*st*.91)+.033*u*v,y=.50+.425*(u*st+v*ct)+.035*(u*u-v*v);
  return {x:clamp(x,.065,.935),y:clamp(y,.065,.935),e:q.e}
 });
}
function reset(snap){
 data=snap;seed=snap.seed||1;time=0;frame=0;grid.fill(0);sites=[];cells=[];dual=[];triangles=[];links=[];fronts=[];particles=[];dots=[];focuses=[];relationTraces=[];
 const entries=snap.entries||[];if(!entries.length){frame=36;return}
 const points=spatialProjection(entries),k=Math.min(points.length,24,Math.max(6,Math.round(7+Math.sqrt(points.length)*.9))),centers=[points[(seed>>>0)%points.length]||points[0]];
 let nearest=points.map(p=>dist(p,centers[0]));
 while(centers.length<k){let idx=0;for(let i=1;i<nearest.length;i++)if(nearest[i]>nearest[idx])idx=i;
  if(nearest[idx]<1e-12){const extra=points.find(p=>!centers.includes(p));if(!extra)break;centers.push(extra)}else centers.push(points[idx]);
  const q=centers.at(-1);nearest=nearest.map((n,i)=>Math.min(n,dist(points[i],q)));
 }
 const owners=new Map();
 sites=centers.map((p,i)=>({x:p.x,y:p.y,bx:p.x,by:p.y,mass:0,sx:0,sy:0,internal:0,degree:0,tension:0,growth:0,col:colors[p.e.category]||ink,phase:rand()*TAU,spin:rand()<.5?-1:1,area:1/k,pressure:0,flux:0,acc:0,l:[.3+rand()*9,.1+rand()*4,18+rand()*12],trace:[],vx:0,vy:0,ids:[],hist:{},axis:0,power:.13,reach:.085,stretch:1,focus:false}));
 points.forEach(p=>{let best=0;for(let i=1;i<sites.length;i++)if(dist(p,sites[i])<dist(p,sites[best]))best=i;const a=sites[best];a.mass++;a.sx+=p.x;a.sy+=p.y;a.ids.push(p.e);a.hist[p.e.category]=(a.hist[p.e.category]||0)+1;owners.set(p.e.id,best)});
 sites=sites.map(a=>{if(a.mass){a.x=a.bx=a.sx/a.mass;a.y=a.by=a.sy/a.mass}else a.mass=1;a.col=colors[Object.keys(a.hist).sort((u,v)=>a.hist[v]-a.hist[u])[0]]||a.col;return a});
 const map=new Map(),byPoint=new Map(points.map(p=>[p.e.id,p]));
 // Preserve selected typed entry-level edges even if both entries share a representative site.
 // The rest of the full graph remains coupled through aggregated sites.
 const candidates=[];
 for(const e of snap.edges||[]){
  const a=owners.get(e.a),b=owners.get(e.b);if(a===undefined||b===undefined)continue;
  const d=e.dynamics||{attraction:e.weight,repulsion:0,growth:0};
  const t=types(e);
  for(const r of e.relations||[]){if(!special.includes(r.type)||!byPoint.has(e.a)||!byPoint.has(e.b))continue;
   const score=(r.type==='contradiction'||r.type==='opposition'?4:2)+(r.source==='editorial'?1:r.source==='nli'?.8:.1)+(r.score||0);
   candidates.push({e,r,score});
  }
  sites[a].tension+=d.repulsion;sites[a].growth+=d.growth;
  if(a!==b){sites[b].tension+=d.repulsion;sites[b].growth+=d.growth}
  if(a===b){sites[a].internal+=e.weight;continue}
  const id=key(a,b),o=map.get(id)||{a:Math.min(a,b),b:Math.max(a,b),weight:0,manual:0,attraction:0,repulsion:0,growth:0,directed:0,typeCounts:{}};
  o.weight+=e.weight;o.manual+=e.kind==='manual';o.attraction+=d.attraction;o.repulsion+=d.repulsion;o.growth+=d.growth;
  for(const k of t)o.typeCounts[k]=(o.typeCounts[k]||0)+1;
  for(const r of e.relations||[]){if(r.from&&r.to){const from=owners.get(r.from),to=owners.get(r.to);if(from!==to)o.directed+=(from===o.a?1:-1)*(r.score??(r.source==='editorial'?1:.35))}}
  map.set(id,o)
 }
 const endpoint=id=>{const p=byPoint.get(id),i=owners.get(id),a=sites[i];return{site:i,dx:p.x-a.bx,dy:p.y-a.by}};
 relationTraces=candidates.sort((a,b)=>b.score-a.score).slice(0,12).map(({e,r})=>({a:endpoint(r.from||e.a),b:endpoint(r.to||e.b),type:r.type,source:r.source,directed:Boolean(r.from)}));
 links=[...map.values()];
 for(const e of links){const a=sites[e.a],b=sites[e.b];a.degree+=e.weight;b.degree+=e.weight;e.rest=Math.sqrt(dist(a,b))*.91;e.direction=Math.atan2(b.y-a.y,b.x-a.x);e.type=special.find(k=>e.typeCounts[k])||'affinity';
  e.salience=Math.log1p(e.weight)*(1+.8*e.rest)+2*e.manual+1.65*Math.log1p(e.repulsion)+.8*Math.log1p(e.growth);
  e.tension=Math.min(1.5,Math.log1p(e.repulsion));e.growthSignal=Math.min(1,Math.log1p(e.growth));}
 // Spatially separated foci are selected by semantic mass and graph activity,
 // not predefined compass positions or the order of entry categories.
 for(let i=0;i<sites.length;i++){
  const a=sites[i],inc=links.filter(e=>e.a===i||e.b===i).sort((e,f)=>f.weight-e.weight),neighbor=inc.length?sites[inc[0].a===i?inc[0].b:inc[0].a]:null;
  a.axis=neighbor?Math.atan2(neighbor.y-a.y,neighbor.x-a.x)+.34*Math.sin(a.phase):Math.atan2(a.y-.5,a.x-.5)+a.phase*.15;
  a.score=Math.sqrt(a.mass)+.62*Math.log1p(a.internal+a.degree);
  a.cohesion=(a.internal+.7)/(a.internal+a.degree+1.4);
  a.shear=.27+.79*(1-a.cohesion)+.20*Math.min(2,Math.log1p(a.tension));
  a.sink=.09+.77*a.cohesion-.15*Math.min(2,Math.log1p(a.tension));
  a.stretch=.78+.75*(.5+.5*Math.sin(a.phase));a.reach=.075+.025*Math.log1p(a.mass);a.power=.12+.045*Math.log1p(a.mass);
 }
 for(const e of links){const a=sites[e.a],b=sites[e.b];
  e.bias=.65*Math.tanh((b.score-a.score)*.28)+.40*Math.sin(b.phase-a.phase)+.48*Math.tanh(e.directed);
  e.channels=e.rest>.15?Math.min(1.25,Math.log1p(e.weight)*.45):.15;
 }
 const maxFocus=Math.min(sites.length,Math.max(2,Math.min(5,Math.round(Math.sqrt(sites.length)))));
 const chosen=[];
 while(chosen.length<maxFocus){let best=-1,score=-Infinity;
  for(let i=0;i<sites.length;i++){if(chosen.includes(i))continue;const a=sites[i],near=chosen.length?Math.min(...chosen.map(j=>Math.sqrt(dist(a,sites[j])))):1;
   const metric=a.score*(chosen.length?(.16+Math.min(.65,near)*1.6):1);
   if(metric>score){score=metric;best=i}}
  if(best<0)break;chosen.push(best);
 }
 const largest=Math.max(...sites.map(a=>a.score),1);
 focuses=chosen.map((i,rank)=>{const a=sites[i];a.focus=true;a.rank=rank;a.power=.52+1.27*(a.score/largest)*Math.pow(.87,rank);a.reach=.15+.15*(a.score/largest)+.045*Math.sin(a.phase);a.stretch=.75+1.0*(.5+.5*Math.cos(a.phase));
  // Independent orientation, tilt and depth projection of each local attractor.
  a.pitch=.25+1.15*(.5+.5*Math.sin(a.phase*.91));return i});
 // Unequal differential-growth fronts form only around dominant territories.
 for(const i of focuses.slice(0,Math.min(4,focuses.length))){const a=sites[i],r=.023+.024*(a.score/largest),n=25,phase=rand()*TAU,ca=Math.cos(a.axis),sa=Math.sin(a.axis);
  fronts.push({i,r,p:Array.from({length:n},(_,j)=>{const t=j/n*TAU,q=r*(1+.26*Math.sin(3*t+phase)),u=Math.cos(t)*q*a.stretch*1.6,v=Math.sin(t)*q/a.stretch;return{x:a.x+u*ca-v*sa,y:a.y+u*sa+v*ca}})})
 }
 geometry();
 const n=Math.min(460,110+Math.round(52*Math.sqrt(entries.length)));
 for(let i=0;i<n;i++)particles.push(spawn(i,true));
 // Distinct points follow their own projected entry coordinates, not a uniform orbit.
 const m=Math.min(480,points.length);
 for(let i=0;i<m;i++){const p=points[Math.floor(i*points.length/m)],a=sites[owners.get(p.e.id)];
  dots.push({site:owners.get(p.e.id),dx:p.x-a.bx,dy:p.y-a.by,phase:rand()*TAU,col:colors[p.e.category]||ink,size:points.length<35?1.25+rand()*1.05:.54+rand()**2*1.20})}
 for(let i=0;i<36;i++)step();
}
// Exact bounded Voronoi polygons by half-plane intersection; dual edges are shared bisectors.
function geometry(){
 cells=[];const neighbors=new Set();
 for(let i=0;i<sites.length;i++){const a=sites[i];let poly=[{x:.035,y:.035},{x:.965,y:.035},{x:.965,y:.965},{x:.035,y:.965}];
  for(let j=0;j<sites.length&&poly.length;j++){if(i===j)continue;const b=sites[j],nx=b.x-a.x,ny=b.y-a.y,m=(b.x*b.x+b.y*b.y-a.x*a.x-a.y*a.y)/2;if(nx*nx+ny*ny<1e-12)continue;const out=[];
   for(let h=0;h<poly.length;h++){const p=poly[h],q=poly[(h+1)%poly.length],dp=p.x*nx+p.y*ny-m,dq=q.x*nx+q.y*ny-m;if(dp<=1e-10)out.push(p);if((dp>0)!==(dq>0)){const t=dp/(dp-dq);out.push({x:p.x+t*(q.x-p.x),y:p.y+t*(q.y-p.y)})}}poly=out;
  }
  let area=0;for(let h=0;h<poly.length;h++){const p=poly[h],q=poly[(h+1)%poly.length];area+=p.x*q.y-q.x*p.y;
   const x=(p.x+q.x)/2,y=(p.y+q.y)/2,da=(x-a.x)**2+(y-a.y)**2;
   if(dist(p,q)>1e-9)for(let j=0;j<sites.length;j++){if(j===i)continue;const b=sites[j];if(Math.abs(da-((x-b.x)**2+(y-b.y)**2))<2e-7)neighbors.add(key(i,j))}
  }
  a.area=Math.max(.001,Math.abs(area)/2);cells.push(poly);
 }
 dual=[...neighbors].map(k=>k.split(':').map(Number));
 triangles=[];
 for(let i=0;i<sites.length;i++)for(let j=i+1;j<sites.length;j++){
  if(!neighbors.has(key(i,j)))continue;
  for(let k=j+1;k<sites.length;k++){
   if(!neighbors.has(key(i,k))||!neighbors.has(key(j,k)))continue;
   const a=sites[i],b=sites[j],c=sites[k],d=2*(a.x*(b.y-c.y)+b.x*(c.y-a.y)+c.x*(a.y-b.y));
   if(Math.abs(d)<1e-8)continue;
   const aa=a.x*a.x+a.y*a.y,bb=b.x*b.x+b.y*b.y,cc=c.x*c.x+c.y*c.y,
    q={x:(aa*(b.y-c.y)+bb*(c.y-a.y)+cc*(a.y-b.y))/d,y:(aa*(c.x-b.x)+bb*(a.x-c.x)+cc*(b.x-a.x))/d},r=dist(q,a);
   if(sites.some((z,m)=>m!==i&&m!==j&&m!==k&&dist(q,z)<r-1e-7))continue;
   triangles.push({i,j,k,area:Math.abs(d)/4,score:(a.score+b.score+c.score)/3});
  }
 }
}
// Integrate Lorenz states with RK4; local pressure changes rho, flow controls rotation.
function lorenz(s){
 const rho=26+clamp(s.pressure*8,-3,10)+Math.log1p(s.internal)*.7, fn=([x,y,z])=>[10*(y-x),x*(rho-z)-y,x*y-8/3*z],dt=.009;
 for(let r=0;r<2;r++){let p=s.l,a=fn(p),b=fn(p.map((x,i)=>x+a[i]*dt/2)),c=fn(p.map((x,i)=>x+b[i]*dt/2)),d=fn(p.map((x,i)=>x+c[i]*dt));s.l=p.map((x,i)=>x+dt*(a[i]+2*b[i]+2*c[i]+d[i])/6)}
 if(!s.l.every(Number.isFinite))s.l=[.2,.4,20];
 const [x,y,z]=s.l,angle=s.axis+.28*Math.sin(time*.52+s.phase),ca=Math.cos(angle),sa=Math.sin(angle),pitch=s.pitch??.75;
 const radius=s.focus?(.0039+.0023*s.power):.0018,u=x*radius,v=(y*.46*Math.cos(pitch)+(z-26)*Math.sin(pitch))*radius;
 s.trace.push({x:s.x+u*ca*s.stretch-v*sa,y:s.y+u*sa*s.stretch+v*ca});if(s.trace.length>130)s.trace.shift();
}
const gx=37,gy=30,grid=new Float32Array(gx*gy*2);
function directField(x,y){
 let u=.023*Math.sin(y*8+x*4+time*.12)+.016*Math.cos(x*7-y*9),v=.025*Math.cos(x*9-y*5-time*.11)+.014*Math.sin(y*8+x*6);
 for(const s of sites){
  // Nonstationary, anisotropic local field: the Lorenz orbit displaces its centre,
  // and angular shear gives neighboring vortices different morphologies.
  const az=s.axis+.22*Math.sin(time*.68+s.phase)+.10*Math.tanh(s.l[1]/12),ca=Math.cos(az),sa=Math.sin(az),
   dx=s.x-x+(s.focus?s.l[0]*.0011:0),dy=s.y-y+(s.focus?(s.l[2]-25)*.00085:0),qx=dx*ca+dy*sa,qy=-dx*sa+dy*ca;
  const r=qx*qx/(s.stretch*s.stretch)+qy*qy*s.stretch*s.stretch+.0015;
  const local=Math.exp(-r/(s.reach*s.reach*1.7)),beat=.77+.30*Math.sin(time*1.6+s.phase);
  const phi=Math.atan2(qy,qx),k=.0021*s.power*beat*local*(1+clamp(s.pressure,-.6,1.4)*.16)/r,
   spin=s.spin*(1.47+.47*Math.tanh(s.l[0]/11)+.13*Math.min(2,s.flux))*(.86+.23*Math.sin(3*phi+s.phase+time*.22)),
   radial=s.sink+.52*s.shear*Math.sin(2*phi+s.phase)+.24*Math.sin(time*.56+s.phase);
  const a=k*(qx*radial-qy*spin*s.stretch),b=k*(qy*radial+qx*spin/s.stretch);
  u+=a*ca-b*sa;v+=a*sa+b*ca;
 }
 for(const g of fronts){const dx=g.cx-x,dy=g.cy-y;if(!Number.isFinite(dx))continue;const r=dx*dx+dy*dy+.007,k=.00018*g.length;u-=k*dx/r;v-=k*dy/r}
 for(const e of links){const a=sites[e.a],b=sites[e.b],dx=b.x-a.x,dy=b.y-a.y,len=dx*dx+dy*dy+.001,t=clamp(((x-a.x)*dx+(y-a.y)*dy)/len,0,1),r=(x-a.x-t*dx)**2+(y-a.y-t*dy)**2+.004;
  const k=.000068*Math.min(3,Math.log1p(e.attraction))/r,flow=.00019*e.bias*e.channels*(.28+.72*Math.sin(Math.PI*t))/r;
  const split=.00013*e.tension/r,swirl=.000055*e.growthSignal*Math.sin(Math.PI*t)/r;
  // Tension produces an outward bifurcation rather than another attractive filament.
  u+=dx*((k-split)*(.5-t)+flow)-dy*swirl;v+=dy*((k-split)*(.5-t)+flow)+dx*swirl}
 return [clamp(u,-.55,.55),clamp(v,-.55,.55)];
}
function fieldGrid(){for(let j=0;j<gy;j++)for(let i=0;i<gx;i++){const q=directField(i/(gx-1),j/(gy-1)),n=2*(j*gx+i);grid[n]=q[0];grid[n+1]=q[1]}}
function field(x,y){const a=clamp(x,0,1)*(gx-1),b=clamp(y,0,1)*(gy-1),i=Math.min(gx-2,a|0),j=Math.min(gy-2,b|0),f=a-i,g=b-j,n=(j*gx+i)*2,m=n+gx*2;return [0,1].map(k=>(grid[n+k]*(1-f)+grid[n+2+k]*f)*(1-g)+(grid[m+k]*(1-f)+grid[m+2+k]*f)*g)}
function spawn(i,warm=false){
 const rank=Math.floor(Math.pow(rand(),1.95)*Math.max(1,focuses.length)),s=sites[focuses[Math.min(focuses.length-1,rank)]??(i%sites.length)];
 const a=rand()*TAU,far=i%13===0,r=far?.12+rand()*.36:.012+Math.pow(rand(),1.8)*s.reach*1.55;
 const ca=Math.cos(s.axis),sa=Math.sin(s.axis),qx=r*Math.cos(a)*s.stretch,qy=r*Math.sin(a)/s.stretch;
 const x=clamp(s.x+qx*ca-qy*sa,.02,.98),y=clamp(s.y+qx*sa+qy*ca,.02,.98);
 return {x,y,p:[{x,y}],age:warm?Math.floor(rand()*90):0,life:125+rand()*220,col:i%11===0?s.col:i%6===0?ink:'#77766e',width:i%11===0?1.10:i%6===0?.65:.36,tail:22+Math.round(rand()*46),i}
}
function step(){
 time+=1/30;frame++;if(!sites.length)return;
 const desired=.865/sites.length;
 for(const s of sites){s.pressure=clamp((s.area-desired)/desired,-.8,2);s.flux=s.flux*.94+s.acc*.06;s.acc=0;lorenz(s);s.vx*=.91;s.vy*=.91;const [u,v]=field(s.x,s.y);s.vx+=(s.bx-s.x)*.028+u*.0015+s.l[0]*.000027;s.vy+=(s.by-s.y)*.028+v*.0015+(s.l[2]-25)*.000025;}
 for(const e of links){const a=sites[e.a],b=sites[e.b],dx=b.x-a.x,dy=b.y-a.y,r=Math.hypot(dx,dy)||1,k=(.00065*Math.min(3,Math.log1p(e.attraction))*(r-Math.max(.045,e.rest))-.0011*e.tension*Math.max(0,.35-r))/r;a.vx+=dx*k;a.vy+=dy*k;b.vx-=dx*k;b.vy-=dy*k}
 for(const [i,j] of dual){const a=sites[i],b=sites[j],dx=b.x-a.x,dy=b.y-a.y,r=Math.hypot(dx,dy)||1,k=.0016*Math.min(0,r-.085)/r+.00025*(a.pressure+b.pressure);a.vx+=dx*k;a.vy+=dy*k;b.vx-=dx*k;b.vy-=dy*k;}
 for(const s of sites){s.x=clamp(s.x+s.vx,.07,.93);s.y=clamp(s.y+s.vy,.07,.93)}
 if(frame%6===0)geometry();if(frame%3===1)fieldGrid();
 for(const g of fronts){const s=sites[g.i],p=g.p;let cx=0,cy=0,length=0;
  g.p=p.map((a,j)=>{const l=p[(j+p.length-1)%p.length],r=p[(j+1)%p.length],dx=a.x-s.x,dy=a.y-s.y,rr=Math.hypot(dx,dy)||1,[u,v]=field(a.x,a.y);
   let rx=0,ry=0;for(let q=0;q<p.length;q++){if(q===j||q===(j+1)%p.length||q===(j+p.length-1)%p.length)continue;const d=dist(a,p[q]);if(d<.00032&&d>1e-9){rx+=(a.x-p[q].x)*.00000045/d;ry+=(a.y-p[q].y)*.00000045/d}}
   const expand=.0006*(1+.4*Math.sin(time*.9+s.phase))+.00025*s.pressure+.00009*Math.min(2,Math.log1p(s.growth));
   const x=clamp(a.x+.009*u+.095*(l.x+r.x-2*a.x)+dx/rr*expand-.009*dx+rx,.025,.975),y=clamp(a.y+.009*v+.095*(l.y+r.y-2*a.y)+dy/rr*expand-.009*dy+ry,.025,.975);cx+=x;cy+=y;length+=Math.hypot(r.x-a.x,r.y-a.y);return{x,y}
  });
  g.cx=cx/p.length;g.cy=cy/p.length;g.length=length;s.vx+=(g.cx-s.x)*.00065;s.vy+=(g.cy-s.y)*.00065;
  if(frame%5===0)for(let j=g.p.length-1;j>=0&&g.p.length<76;j--){const a=g.p[j],b=g.p[(j+1)%g.p.length];if(dist(a,b)>.00019)g.p.splice(j+1,0,{x:(a.x+b.x)/2,y:(a.y+b.y)/2})}
 }
 for(let i=0;i<particles.length;i++){let p=particles[i];const [u,v]=field(p.x,p.y),h=.028,[u2,v2]=field(p.x+u*h/2,p.y+v*h/2);p.x+=u2*h;p.y+=v2*h;p.age++;if(p.x<.012||p.x>.988||p.y<.012||p.y>.988||p.age>p.life){particles[i]=spawn(i);continue}p.p.push({x:p.x,y:p.y});if(p.p.length>p.tail)p.p.shift();if(i%4===frame%4){let near=0;for(let j=1;j<sites.length;j++)if(dist(p,sites[j])<dist(p,sites[near]))near=j;sites[near].acc+=.12}}
}
// Historic inscriptions retain the actual polygons, traces and nodes, but not their paper or color.
function sceneColor(col){
 if(!memoryMode)return col;
 const opacity=col.length===9?Math.min(255,Math.round(parseInt(col.slice(7),16)*1.18)):255;
 return '#64635e'+opacity.toString(16).padStart(2,'0');
}
function path(p,col,width=.65,close=false,fill=null){if(p.length<2)return;ctx.beginPath();p.forEach((a,i)=>i?ctx.lineTo(a.x*W,a.y*H):ctx.moveTo(a.x*W,a.y*H));if(close)ctx.closePath();if(fill&&!memoryMode){ctx.fillStyle=fill;ctx.fill()}ctx.lineWidth=width;ctx.strokeStyle=sceneColor(col);ctx.stroke()}
function dot(x,y,r,col){ctx.beginPath();ctx.arc(x*W,y*H,r,0,TAU);ctx.fillStyle=sceneColor(col);ctx.fill()}
// Shared visual renderer: approved field grammar, independent of semantic coordinates.
const artAnchors={photography:[315,500,-105,-42],research:[775,465,65,-65],poetry:[420,640,-40,75],writing:[640,190,80,-80],music:[950,690,65,60],learning:[365,165,-80,-45],cinema:[950,340,75,-60],books:[590,760,-10,60],travel:[180,310,-30,-60],'visual-arts':[1050,150,-25,-55]};
let artCache=null,artKey='',artStreams=[],motionClock=0;
function artAnchor(a,i){return artAnchors[a.dataset.discipline]||[600+390*Math.cos(i*2.39996),455+300*Math.sin(i*2.39996),0,-35]}
function artBackground(){
 const key=portals.map(a=>a.dataset.discipline).join('|');if(artCache&&artKey===key)return artCache;
 artStreams=[];const bitmap=document.createElement('canvas');bitmap.width=1200;bitmap.height=910;const c=bitmap.getContext('2d');let seed=82931;const r=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
 const palette=['#797d73','#a65f57','#b59b58','#657b88','#999487'];
 const vortices=[[365,370,1.8],[660,190,-1.5],[535,640,1.5],[800,460,-.6],[1020,590,1.2]];
 portals.forEach((a,i)=>{if(!['photography','research','poetry','writing','music'].includes(a.dataset.discipline)){const [x,y]=artAnchor(a,i);vortices.push([x,y,i%2?.75:-.65])}});
 function fieldAt(x,y){let u=.48+.24*Math.sin(y/120+x/300),v=.1+.38*Math.sin(x/160-y/250);for(const [a,b,s] of vortices){let dx=x-a,dy=y-b,k=s*13000/(dx*dx+dy*dy+1600);u-=dy*k/40;v+=dx*k/40}return [u,v]}
 function stream(x,y,n,dir){let p=[];for(let j=0;j<n;j++){if(x<-60||x>1260||y<-60||y>970)break;p.push([x,y]);let [u,v]=fieldAt(x,y),d=Math.hypot(u,v)||1;x+=dir*u/d*4.3;y+=dir*v/d*4.3}return p}
 function line(p,col,w,alpha){if(p.length<2)return;artStreams.push({p,col,w,alpha})}
 function dot(x,y,r,col,alpha){c.beginPath();c.arc(x,y,r,0,TAU);c.fillStyle=col;c.globalAlpha=alpha;c.fill();c.globalAlpha=1}
 function poly(p,col,alpha){c.beginPath();c.moveTo(...p[0]);p.slice(1).forEach(q=>c.lineTo(...q));c.closePath();c.fillStyle=col;c.globalAlpha=alpha;c.fill();c.strokeStyle=col;c.globalAlpha=alpha*2;c.lineWidth=1;c.stroke();c.globalAlpha=1}
 for(let i=0;i<8500;i++)dot(r()*1200,r()*910,r()*.6,'#8c877b',.025+r()*.045);
 poly([[590,370],[910,394],[945,500],[800,625],[625,570]],'#898198',.15);poly([[210,465],[320,525],[220,685],[185,620]],'#b4776c',.15);poly([[230,580],[345,608],[255,700]],'#718c99',.16);
 for(let i=0;i<240;i++){let x=r()*1200,y=r()*910;if(Math.hypot((x-560)/1.2,y-480)>440&&r()<.7)continue;let col=palette[Math.floor(r()*palette.length)];line(stream(x,y,Math.floor(15+r()*120),r()>.5?1:-1),col,.35+r()*.65,.07+r()*.19)}
 const seeds=[[365,370,52,1],[660,190,100,-1],[535,640,48,1],[800,460,125,-1],[1020,590,70,1]];vortices.slice(5).forEach(([x,y,s])=>seeds.push([x,y,48,Math.sign(s)]));
 seeds.forEach(([x,y,rad,dir],k)=>{for(let j=0;j<22;j++){let a=j*.27+k*.8,rr=rad*(.45+j/24);line(stream(x+Math.cos(a)*rr,y+Math.sin(a)*rr,35+j*5,dir),j%7===0?'#a65f57':j%5===0?'#617b88':'#797d73',j%7===0?1.7:.55+j%3*.25,j%7===0?.55:.12+j%4*.07)}});
 for(let i=0;i<280;i++)dot(r()*1200,r()*910,.5+r()*1.5,palette[i%5],.1+r()*.45);
 artKey=key;artCache=bitmap;return bitmap;
}
function renderScene(){
 if(!W||!H||!sites.length)return;
 if(!memoryMode)ctx.drawImage(artBackground(),0,0,W,H);
 // Advect the geometry itself, not merely its opacity. Each family has a
 // distinct phase, direction and spatial wavelength; semantic nodes stay fixed.
 if(!memoryMode){
  ctx.save();ctx.scale(W/1200,H/910);ctx.lineCap='round';ctx.lineJoin='round';
  const t=motionClock;
  for(let i=0;i<artStreams.length;i++){
   const a=artStreams[i],n=a.p.length;
   ctx.beginPath();
   for(let j=0;j<n;j++){
    const [x,y]=a.p[j];
    const envelope=.55+.45*Math.sin(Math.PI*j/Math.max(1,n-1));
    const dx=envelope*(22*Math.sin(y*.009+t*.75+x*.002)+12*Math.sin(x*.014-t*.48+y*.004));
    const dy=envelope*(25*Math.sin(x*.008-t*.63+y*.003)+10*Math.cos(y*.015+t*.51));
    const X=x+dx,Y=y+dy;
    if(j===0)ctx.moveTo(X,Y);else ctx.lineTo(X,Y);
   }
   ctx.strokeStyle=a.col;ctx.lineWidth=a.w;ctx.globalAlpha=a.alpha;ctx.stroke();
  }
  ctx.restore();
 }
 // Only actual archive entries and edges are drawn as semantic marks.
 const pts=spatialProjection(data.entries||[]),byId=new Map(pts.map(p=>[p.e.id,p]));
 for(const e of data.edges||[]){const a=byId.get(e.a),b=byId.get(e.b);if(a&&b)path([a,b],'#676b6240',.65)}
 if(!memoryMode)for(const p of particles){if(p.i%7===0&&p.p.length>2)path(p.p.slice(-16),p.col+"30",p.width*.7);}
 for(const p of pts){const col=colors[p.e.category]||'#797d73';dot(p.x,p.y,3.5,col+'d9');}
 if(!memoryMode)portals.forEach((a,i)=>{const [x,y]=artAnchor(a,i),col=colors[a.dataset.discipline]||'#797d73';dot(x/1200,y/910,4,col+'d9');if(i%3!==1){ctx.beginPath();ctx.arc(x/1200*W,y/910*H,8,0,TAU);ctx.strokeStyle=col+'70';ctx.lineWidth=.7;ctx.stroke()}});
}
// Offscreen transparent artwork. Captures use the same engine as the live scene.
function capture(gray){
 const bitmap=document.createElement('canvas');bitmap.width=900;bitmap.height=616;
 const original={ctx,W,H,memoryMode};
 try{ctx=bitmap.getContext('2d');W=bitmap.width;H=bitmap.height;memoryMode=gray;renderScene()}finally{({ctx,W,H,memoryMode}=original)}
 return bitmap;
}
function remember(i){
 if(i<1)return;
 layerCache.set(i,capture(true));

}
function pastOpacity(rank,total){
 return Math.min(.47,.43*Math.pow(.59,total-rank-1)*Math.min(1,Math.sqrt(3/Math.max(1,total))));
}
function draw(){
 if(!W||!H)return;
 ctx.globalAlpha=1;ctx.fillStyle=paper;ctx.fillRect(0,0,W,H);
 const progress=transition?clamp(transition.age/(transition.duration||FADE_FRAMES),0,1):1;
 const blend=progress*progress*(3-2*progress);
 for(let j=0;j<memoryIndices.length;j++){
  const i=memoryIndices[j],image=layerCache.get(i);if(!image)continue;
  ctx.globalAlpha=pastOpacity(j,memoryIndices.length)*(transition?.from===i?blend:1);
  ctx.drawImage(image,0,0,W,H);
 }
 if(transition){ctx.globalAlpha=1-blend;ctx.drawImage(transition.color,0,0,W,H)}
 ctx.globalAlpha=blend;renderScene();ctx.globalAlpha=1;
}
function resize(){const rect=canvas.getBoundingClientRect(),d=Math.min(devicePixelRatio||1,2);W=rect.width;H=rect.height;if(!W||!H)return;canvas.width=Math.round(W*d);canvas.height=Math.round(H*d);ctx.setTransform(d,0,0,d,0,0);draw();if(data)updatePortals(data)}
new ResizeObserver(resize).observe(canvas);resize();
function animate(ms){
 requestAnimationFrame(animate);
 if(paused||loading||!ready||!visible||document.hidden||(!sites.length&&!replaying&&!transition)||ms-last<30)return;motionClock+=last?Math.min(.08,(ms-last)/1000):0;last=ms;
 // Keep the first inscription stable during the full-composition dissolve.
 if(transition?.duration!==RESET_FADE_FRAMES)step();
 if(transition&&++transition.age>=(transition.duration||FADE_FRAMES)){transition=null;canvas.dataset.transition="none"}
 draw();
 if(replaying&&!scrubbing){
  if(sequenceCursor<sequence.length-1&&frame>=INSCRIPTION_FRAME)advance();
  else if(sequenceCursor===sequence.length-1&&frame>=PRESENT_FRAME)restartCycle();
 }
}
let last=0;requestAnimationFrame(animate);
new IntersectionObserver(e=>{visible=e[0].isIntersecting}).observe(canvas);
function syncStatus(){
 canvas.dataset.memoryLayers=String(memoryIndices.length);
 canvas.dataset.typedTraces=String(relationTraces.length);
 canvas.dataset.state=String(choice);
 canvas.dataset.replaying=String(replaying);
 canvas.dataset.cycle=String(cycle);
 canvas.dataset.transition=transition?(transition.duration===RESET_FADE_FRAMES?'return':'advance'):'none';
}
function dateLabel(i){if(i===0)return 'Origin';const d=new Date(hist[i-1].at);return [d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-')}
function meta(s,i){date.textContent=dateLabel(i);slider.value=i;slider.setAttribute('aria-valuetext',date.textContent);}
// Navigation is an independent overlay: never changes the semantic field.


function updatePortals(s){
 portals.forEach((a,i)=>{const [x,y,dx,dy]=artAnchor(a,i);a.style.setProperty('--px',clamp((x+dx)/1200,.09,.91)*100+'%');a.style.setProperty('--py',clamp((y+dy)/910,.06,.94)*100+'%');a.style.setProperty('--portal-color',colors[a.dataset.discipline]);});
}
function showLinks(s){
 if(!s||!details)return;const selected=details.querySelector("select")?.value;details.replaceChildren();
 const by=new Map(s.entries.map(e=>[e.id,e]));
 const h=document.createElement('p');h.textContent=s.edges.length?'Relations recorded on '+dateLabel(choice)+'. Neural labels describe selected passages, not whole works. The inspector stays on this date until you reopen it or move the timeline.':'No recorded connections in this state.';details.append(h);
 if(!s.edges.length)return;
 const priorities=e=>types(e).includes('contradiction')?5:types(e).some(t=>special.includes(t))?3:e.kind==='manual'?2:0;
 const sorted=[...s.edges].sort((a,b)=>priorities(b)-priorities(a)||b.weight-a.weight);
 const filter=document.createElement('select');filter.setAttribute('aria-label','Relation type');filter.className='atlas-filter';
 const counts={};for(const e of sorted)for(const type of new Set(types(e).length?types(e):['affinity']))counts[type]=(counts[type]||0)+1;
 const opt=(val,label)=>{const o=document.createElement('option');o.value=val;o.textContent=label;filter.append(o)};
 opt('all','All connections · '+sorted.length);
 for(const t of [...special,'affinity'])if(counts[t])opt(t,t[0].toUpperCase()+t.slice(1)+' · '+counts[t]);
 details.append(filter);
 const listing=document.createElement('div');details.append(listing);
 function render(){
  listing.replaceChildren();
  const edges=sorted.filter(e=>filter.value==='all'||(types(e).length?types(e):['affinity']).includes(filter.value));
  const fragment=document.createDocumentFragment();
  for(const e of edges.slice(0,30)){
   const item=document.createElement('details');item.className='relation-item';
   const title=document.createElement('summary');title.textContent=(by.get(e.a)?.title||e.a)+' ↔ '+(by.get(e.b)?.title||e.b);
   const tags=document.createElement('span');tags.className='relation-tags';tags.textContent=' · '+(types(e).length?types(e).join(', '):e.kind==='manual'?'manual':'affinity');title.append(tags);item.append(title);
   const desc=document.createElement('p');desc.textContent=e.kind==='neural'?'Semantic affinity (cosine): '+e.weight.toFixed(3):'Explicit archive connection';item.append(desc);
   for(const r of e.relations||[]){
    if(r.source==='e5')continue;
    const p=document.createElement('p');const direction=r.from?' · '+(by.get(r.from)?.title||r.from)+' → '+(by.get(r.to)?.title||r.to):'';
    p.textContent=r.type+' · '+({nli:'NLI estimate',editorial:'curated',llm_suggestion:'unverified model proposal',manual:'manual'}[r.source]||r.source)+direction+(r.score!=null?' · score '+r.score.toFixed(3):'')+(r.note?' · '+r.note:'');item.append(p);
    if(r.source!=='nli'&&r.evidence){for(const k of ['a','b']){const q=document.createElement('blockquote');q.textContent=r.evidence[k];item.append(q)}}
   }
   if(e.nli){const p=document.createElement('p');p.textContent='NLI: '+e.nli.classification+' · forward / reverse model scores';item.append(p);
    for(const k of ['a_to_b','b_to_a']){const q=document.createElement('p');q.textContent=k.replaceAll('_',' ')+' · '+Object.entries(e.nli[k]).map(([t,v])=>t+' '+v.toFixed(3)).join(' · ');item.append(q)}
    for(const k of ['a','b']){const q=document.createElement('blockquote');q.textContent=e.nli.evidence[k];item.append(q)}
   }
   if(!window.atlasPreview)for(const k of ['a','b']){const entry=by.get(e[k]);if(entry?.url){const a=document.createElement('a');a.href=entry.url;a.textContent='Open '+entry.title;a.className='atlas-entry-link';item.append(a)}}
   fragment.append(item)
  }
  listing.append(fragment);
  if(edges.length>30){const p=document.createElement('p');p.textContent='Showing 30 of '+edges.length+' connections. Choose a relation type to narrow the list.';listing.append(p)}
 }
 if(selected&&[...filter.options].some(o=>o.value===selected))filter.value=selected;filter.addEventListener('change',render);render();
}
// All states remain individually selectable. The recurring performance is sampled.
function sample(end){
 if(end<=0)return [];
 if(end<=MAX_STAGES)return Array.from({length:end},(_,i)=>i+1);
 return Array.from({length:MAX_STAGES},(_,i)=>1+Math.round(i*(end-1)/(MAX_STAGES-1)));
}
function getState(i){
 if(i===0)return Promise.resolve({seed:1,entries:[],edges:[]});
 if(stateCache.has(i))return stateCache.get(i);
 const p=(async()=>{
  const demo=window.atlasPreview?.states?.[i-1];if(demo)return demo;
  const res=await fetch(new URL(hist[i-1].file,new URL(canvas.dataset.index,location.href)));
  if(!res.ok)throw Error('HTTP '+res.status);return res.json();
 })();
 stateCache.set(i,p);
 p.catch(()=>{if(stateCache.get(i)===p)stateCache.delete(i)});
 while(stateCache.size>18)stateCache.delete(stateCache.keys().next().value);
 return p;
}
const yieldUI=()=>new Promise(r=>setTimeout(r,0));
function prefetchNext(){if(replaying&&sequenceCursor<sequence.length-1)getState(sequence[sequenceCursor+1]).catch(()=>{})}
function display(s,i,prior,fade){
 reset(s);choice=i;memoryIndices=prior;transition=fade;meta(s,i);updatePortals(s);ready=true;loading=false;for(const k of layerCache.keys())if(layerCache.size>18&&!memoryIndices.includes(k))layerCache.delete(k);syncStatus();draw();
}
function failed(err,token){
 if(token!==loadToken)return;
 loading=false;replaying=false;transition=null;date.textContent='State unavailable';syncStatus();console.warn(err);
}
// A manual jump reconstructs the same inscription frame for any missing historical layer.
// No future layer is ever visible; a backward jump removes the later inscriptions.
async function select(i,resume=!reducedMotion.matches){
 const token=++loadToken;replaying=false;sequence=[];loading=true;transition=null;slider.value=i;date.textContent='Loading…';
 const prior=sample(i).slice(0,-1);
 try{
  const missing=prior.filter(k=>!layerCache.has(k));
  const [target,...states]=await Promise.all([getState(i),...missing.map(getState)]);
  if(token!==loadToken)return;
  for(let j=0;j<missing.length;j++){
   if(token!==loadToken)return;reset(states[j]);
   while(frame<INSCRIPTION_FRAME&&sites.length)step();
   remember(missing[j]);await yieldUI();
  }
  if(token!==loadToken)return;
  sequence=[i,...sample(hist.length).filter(k=>k>i)];sequenceCursor=0;
  replaying=resume&&hist.length>0&&(hist.length>1||i===0);paused=reducedMotion.matches;display(target,i,prior,null);prefetchNext();
 }catch(err){failed(err,token)}
}
async function startReplay(){
 if(!hist.length)return;
 const token=++loadToken;
 sequence=sample(hist.length);sequenceCursor=0;replaying=sequence.length>1;loading=true;paused=reducedMotion.matches;memoryIndices=[];transition=null;date.textContent='Loading…';
 try{
  const i=sequence[0],s=await getState(i);if(token!==loadToken)return;
  display(s,i,[],null);prefetchNext();
 }catch(err){failed(err,token)}
}
async function advance(){
 if(loading||!replaying)return;
 const token=++loadToken,from=choice,next=sequence[sequenceCursor+1];
 if(next===undefined){replaying=false;syncStatus();return}
 loading=true;
 // This is the actual final living frame: its contours are retained at the same coordinates.
 remember(from);
 const color=capture(false),all=[...new Set([...memoryIndices,from])].filter(i=>i>0),prior=all.length<MAX_STAGES?all:Array.from({length:MAX_STAGES-1},(_,j)=>all[Math.round(j*(all.length-1)/(MAX_STAGES-2))]);
 try{
  const target=await getState(next);if(token!==loadToken)return;
  sequenceCursor++;replaying=hist.length>1;
  display(target,next,prior,{from,color,age:0});prefetchNext();
 }catch(err){failed(err,token)}
}
// Return through a full-composition crossfade: old graphite and living color dissolve together.
async function restartCycle(){
 if(loading||!replaying||hist.length<2)return;
 const token=++loadToken;loading=true;
 const composite=document.createElement('canvas');composite.width=canvas.width;composite.height=canvas.height;
 composite.getContext('2d').drawImage(canvas,0,0);
 try{
  const beginning=sample(hist.length),first=beginning[0],s=await getState(first);if(token!==loadToken)return;
  sequence=beginning;sequenceCursor=0;cycle++;replaying=true;
  display(s,first,[],{from:null,color:composite,age:0,duration:RESET_FADE_FRAMES});prefetchNext();
 }catch(err){failed(err,token)}
}

slider.addEventListener('pointerdown',()=>{scrubbing=true});
window.addEventListener('pointerup',()=>{scrubbing=false});
window.addEventListener('pointercancel',()=>{scrubbing=false});
slider.addEventListener('input',()=>select(Number(slider.value),false));
reducedMotion.addEventListener('change',e=>{
 if(e.matches){paused=true;select(hist.length,false)}
 else{paused=false;syncStatus()}
});
(async()=>{try{
 let index=window.atlasPreview?.index;if(!index){const r=await fetch(canvas.dataset.index,{cache:"no-cache"});if(!r.ok)throw Error('HTTP '+r.status);index=await r.json()}
 hist=index.history;slider.max=hist.length;slider.disabled=!hist.length;
 await select(hist.length,false);
 }catch(e){date.textContent='Archive unavailable';slider.disabled=true;console.warn(e)}})();
})();
