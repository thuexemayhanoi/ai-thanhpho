/* Đạo diễn: nạp một kịch bản JSON rồi cho nhiều vai diễn cùng lúc, có thoại, khẩu hình, đạo cụ, máy quay, kỹ xảo, tiếng động và phụ đề.
   Chạy tất định theo bước 1/60 giây: tua tới mốc nào cũng ra đúng khung đó.
   Mỗi dòng "dien": [giây, đối tượng, việc, ...tham số]. Danh sách việc nằm ở bảng VIEC bên dưới. */
(function(root){
const V=V3,Q=Quat,rad=Math.PI/180,clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),lerp=(a,b,t)=>a+(b-a)*t,E=t=>t*t*(3-2*t),EASE={em:E,thang:t=>t,vao:t=>t*t,ra:t=>1-(1-t)*(1-t),nay:t=>{const c=1.70158*1.2;return 1+(c+1)*(t-1)**3+c*(t-1)**2}};
const angle=a=>((a+540)%360+360)%360-180;
class Director{
 constructor(stage,over){this.st=stage;this.over=over;this.base='';this.audio=null;this.dt=1/60}
 async load(k,base=''){const st=this.st,lan=this.lan=(this.lan||0)+1,vai={},do_={},mieng={};await st.loadSet(k.set,base);
  await Promise.all([...Object.entries(k.vai||{}).map(async([n,c])=>{vai[n]=await Actor.load(st,c.id,base)}),...Object.entries(k.do||{}).map(async([n,c])=>{do_[n]=await Prop.load(st,c.id,base)})]);
  for(const e of k.dien)if(e[2]==='noi'){const g=e[3];if(!mieng[g])mieng[g]=await(await fetch(base+(g.includes('/')?g+'.json':'data/mouth/'+g+'.json'))).json()}
  if(lan!==this.lan)return this;Object.assign(this,{k,base,A:vai,P:do_,mouth:mieng});this.ev=k.dien.map((e,i)=>[...e]).sort((a,b)=>a[0]-b[0]);this.reset();return this}
 reset(){const st=this.st,k=this.k;this.t=0;this.i=0;this.tw=[];this.fx=[];this.sub=null;this.cue=[];this.shake=0;this.walk={};this.spk=null;st.light.night=k.dem||0;st.light.warm=0;st.reflect=k.san??st.set.san;Object.assign(st.post,{fade:0,ab:0,sat:1.06,con:1.05,bloom:.55,vig:.42});st.dof=.55;
  for(const[n,c]of Object.entries(k.vai||{})){const a=this.A[n];Object.assign(a,{pos:[c.x||0,c.y||0,c.z||0],yaw:c.yaw||0,yawT:null,turn:0,turnT:0,look:[0,0],hands:{},fly:0,nod:0,tilt:0,lean:0,seat:0,squash:1,shrug:0,tint:[1,1,1,0],visible:c.an?false:true,t:0,lag:[0,0,0],lagV:[0,0,0],ph:null,ch:{},vis:{mo:0,rong:0,tron:0,mim:0,rang:0},spk:0,sayT:null,extra:{},travel:true,feet:null,px:undefined,ten:n,nhin:c.nhin||null,scale:(CAO[a.id]||1.7)/a.r.cao*(c.co||1)});a.clip=a.prev=null;a.mixT=1;a.face(c.mat||null,1);if(c.dong)a.play(c.dong,{cut:1});a.update(0)}
  for(const[n,c]of Object.entries(k.do||{})){const p=this.P[n];Object.assign(p,{pos:[c.x||0,c.y||0,c.z||0],rot:Q.euler(...(c.xoay||[0,0,0])),scale:c.co||1,open:c.mo||0,hold:null,vel:null,spin:null,visible:!c.an,t:0,tint:[1,1,1,0],ten:n,path:null});if(c.tay)p.attach(this.A[c.tay[0]],c.tay[1],c.tay[2]||{})}
  st.actors=Object.values(this.A);st.props=Object.values(this.P);st.camHome();this.cam={a:this.snap(),b:null};this.shot=null;this.step(0)}
 snap(){const c=this.st.cam;return{eye:c.eye.slice(),at:c.at.slice(),fov:c.fov,roll:c.roll,shift:c.shift.slice()}}
 tween(o,key,to,dur=.4,ease='em'){const from=Array.isArray(o[key])?o[key].slice():o[key]??0;this.tw=this.tw.filter(w=>!(w.o===o&&w.key===key));this.tw.push({o,key,from,to,t0:this.t,dur:Math.max(.001,dur),ease:EASE[ease]||E})}
 obj(n){return this.A[n]||this.P[n]}
 point(n){const o=this.obj(n);if(Array.isArray(n))return n;if(!o)return[0,1.2,0];return o instanceof Actor?o.world(o.bi.head!=null?'head':'face'):V.add(o.pos,[0,o.h*o.scale*.5,0])}
 /* ---- máy quay ---- */
 goal(s,t){const k=s.kieu,o=s.o,names=[].concat(s.vao||Object.keys(this.A)),st=this.st,asp=st.W/st.H,A=names.map(n=>this.obj(n)).filter(Boolean),hd=names.map(n=>this.point(n)),mid=hd.reduce((a,b)=>V.add(a,b),[0,0,0]).map(v=>v/hd.length),mainA=A[0],H=mainA?(mainA instanceof Actor?mainA.h*(mainA.scale/((CAO[mainA.id]||1.7)/mainA.r.cao)):mainA.h*mainA.scale):1.7,q=clamp((t-s.t0)/(o.giay||3)),u=E(q);
  const hm=st.set.may;if(k==='nha')return{eye:[(o.x||0)*1,hm.eye[1]+(o.y||0),hm.eye[2]+(o.z||0)-(o.day||0)*u],at:[(o.x||0)*.6,hm.eye[1]+(o.y||0)*.4,-6],fov:hm.fov,roll:o.nghieng||0,shift:[0,hm.shift]};
  let fov=o.fov||34,yaw=o.goc||0,pit=o.cao||0,at,frac,span;const lo=Math.min(...A.map(a=>a.pos[1]));const spread=A.length>1?Math.max(...A.map(a=>a.pos[0]))-Math.min(...A.map(a=>a.pos[0]))+1.0:0;
  if(k==='toan'){const top=Math.max(...hd.map(p=>p[1]))+H*.13;span=(top-lo)*1.22;at=[mid[0],lo+(top-lo)*.5,mid[2]];if(spread)span=Math.max(span,spread*1.12/asp)}
  else if(k==='trung'){span=H*.62;at=[mid[0],mid[1]-H*.13,mid[2]];if(spread)span=Math.max(span,spread/asp*1.02)}
  else if(k==='can'){const lo=mainA&&mainA.r?{khunglong:.30,noi:.34}[mainA.r.loai]:0,h=lo?H*lo:(mainA&&mainA.r&&mainA.r.dau?mainA.r.dau*mainA.scale:H*.14);span=h*(lo?2.35:o.ti||2.35);at=[mid[0],mid[1]+h*(lo?.45:.12),mid[2]]}
  else if(k==='dacta'){const p=this.point(s.vao);span=o.rong||.5;at=p}
  else if(k==='thap'){span=H*1.22;at=[mid[0],lo+H*.56,mid[2]];pit=-13;fov=o.fov||44}
  else if(k==='cao'){span=H*1.7;at=[mid[0],lo+H*.45,mid[2]];pit=30}
  else if(k==='quavai'){const f=this.obj(o.vai);at=mid.slice();span=H*.75;const d=V.sub(at,f.world('head'));yaw=Math.atan2(-d[0],-d[2])/rad*.55}
  else{span=H*1.2;at=[mid[0],lo+H*.5,mid[2]]}
  yaw+=(o.quanh||0)*u;let d=span/(2*Math.tan(fov*rad/2))*(1-(o.day||0)*u+(o.lui||0)*u);if(o.zoom){const f2=lerp(fov,fov*o.zoom,u);d*=Math.tan(fov*rad/2)/Math.tan(f2*rad/2);fov=f2}
  const eye=[at[0]+Math.sin(yaw*rad)*Math.cos(pit*rad)*d+(o.luot||0)*(u-.5),at[1]+Math.sin(pit*rad)*d,at[2]+Math.cos(yaw*rad)*Math.cos(pit*rad)*d];if(o.luot)at=[at[0]+(o.luot||0)*(u-.5),at[1],at[2]];eye[1]=Math.max(.18,eye[1]);const off=o.lech||[0,0];
  return{eye,at,fov,roll:(o.nghieng||0),shift:off}}
 camera(dt){const s=this.shot,st=this.st;let g=s?this.goal(s,this.t):this.goal({kieu:'nha',o:{},t0:0},this.t);if(s&&s.from&&this.t<s.t0+s.noi){const f=E(clamp((this.t-s.t0)/s.noi)),a=s.from;g={eye:V.mix(a.eye,g.eye,f),at:V.mix(V.add(a.eye,V.mul(V.norm(V.sub(a.at,a.eye)),5)),V.add(g.eye,V.mul(V.norm(V.sub(g.at,g.eye)),5)),f),fov:lerp(a.fov,g.fov,f),roll:lerp(a.roll,g.roll,f),shift:[lerp(a.shift[0],g.shift[0],f),lerp(a.shift[1],g.shift[1],f)]}}
  const o=s?s.o:{},T=this.t,h=(o.tay??.35)*.012,sh=this.shake;this.shake*=Math.exp(-dt*5);const n=(a,b)=>Math.sin(T*a+b)+.5*Math.sin(T*a*2.17+b*3);st.cam={eye:[g.eye[0]+n(1.1,0)*h+n(41,1)*sh*.05,g.eye[1]+n(1.4,2)*h+n(47,2)*sh*.05,g.eye[2]],at:[g.at[0]+n(.9,1)*h*1.2+n(39,4)*sh*.03,g.at[1]+n(1.2,3)*h*1.2,g.at[2]],fov:g.fov,roll:g.roll+n(.7,5)*h*18+n(33,1)*sh*1.6,shift:g.shift};const f=s&&s.vao?this.point([].concat(s.vao)[0]):[0,0,0];st.focus=f[2];if(s&&(s.kieu==='can'||s.kieu==='dacta'))st.dof=1;else st.dof=.5}
 /* ---- từng bước ---- */
 step(dt){while(this.i<this.ev.length&&this.ev[this.i][0]<=this.t+1e-6){const[t,who,viec,...a]=this.ev[this.i++];(VIEC[viec]||VIEC._)(this,who,a,viec)}
  for(const w of this.tw){const q=clamp((this.t-w.t0)/w.dur),f=w.ease(q);w.o[w.key]=Array.isArray(w.to)?w.to.map((v,i)=>lerp(w.from[i],v,f)):lerp(w.from,w.to,f);if(q>=1)w.done=1}this.tw=this.tw.filter(w=>!w.done);
  const L=Object.values(this.A);for(const a of L){const w=this.walk[a.ten];if(w){const d=[w.x-a.pos[0],w.z-a.pos[2]],l=Math.hypot(...d);if(l<(w.near||.07)||(w.last!=null&&l>w.last+.02&&l<.35)){delete this.walk[a.ten];a.stop();if(w.yaw!=null)this.tween(a,'yaw',a.yaw+angle(w.yaw-a.yaw),.38)}else{w.last=l;const g=Math.atan2(d[0],d[1])/rad;a.yaw+=angle(g-a.yaw)*(1-Math.exp(-dt*9))}}
   // nhìn: người nghe hướng về người nói nếu chưa được chỉ định
   const tg=a.nhin||(this.spk&&this.spk!==a.ten?this.spk:null);let lx=0,ly=0,tn=0;if(tg==='may'){const c=this.st.cam.eye,h=a.world(a.bi.head!=null?'head':'face');lx=angle(Math.atan2(c[0]-h[0],c[2]-h[2])/rad-a.yaw);ly=Math.atan2(c[1]-h[1],Math.hypot(c[0]-h[0],c[2]-h[2]))/rad}else if(tg&&this.obj(tg)){const h=a.world(a.bi.head!=null?'head':'face'),p=this.point(tg);lx=angle(Math.atan2(p[0]-h[0],p[2]-h[2])/rad-a.yaw);ly=Math.atan2(p[1]-h[1],Math.hypot(p[0]-h[0],p[2]-h[2]))/rad}
   if(tg){tn=clamp(lx,-46,46);a.look=[clamp(lx/38,-1,1),clamp(ly/26,-1,1)]}else a.look=[0,0];a.turn=lerp(a.turn||0,tn*.8+(a.turnT||0),dt?1-Math.exp(-dt*6):1);
   if(a.sayT){const tr=a.sayT.track,w=tr.tu.find(w=>a.sayT.t>=w[0]&&a.sayT.t<w[1]);const beat=w?Math.sin(clamp((a.sayT.t-w[0])/(w[1]-w[0]))*Math.PI):0;a.nod=lerp(a.nod||0,-beat*3.2,1-Math.exp(-dt*16));a.tilt=lerp(a.tilt||0,Math.sin(this.t*1.9+a.seed)*3,1-Math.exp(-dt*4))}else{a.nod=lerp(a.nod||0,0,dt?1-Math.exp(-dt*8):1);if(!a.giuNghieng)a.tilt=lerp(a.tilt||0,0,dt?1-Math.exp(-dt*5):1)}
   a.update(dt)}
  // không đi xuyên người
  for(let i=0;i<L.length;i++)for(let j=i+1;j<L.length;j++){const a=L[i],b=L[j];if(a.visible===false||b.visible===false||a.xuyen||b.xuyen||a.r.loai==='cau'||b.r.loai==='cau')continue;const d=[b.pos[0]-a.pos[0],b.pos[2]-a.pos[2]],l=Math.hypot(...d)||.01,m=.46;if(l<m){const k=(m-l)*.5*Math.min(1,dt*10);a.pos[0]-=d[0]/l*k;a.pos[2]-=d[1]/l*k;b.pos[0]+=d[0]/l*k;b.pos[2]+=d[1]/l*k}}
  for(const p of Object.values(this.P)){if(p.path){const q=clamp((this.t-p.path.t0)/p.path.dur),f=p.path.ease(q),a=p.path.a,b=typeof p.path.b==='function'?p.path.b():p.path.b;p.pos=V.add(V.mix(a,b,f),[0,Math.sin(q*Math.PI)*p.path.arc,0]);if(p.path.spin)p.rot=Q.euler(p.path.spin[0]*q,p.path.spin[1]*q,p.path.spin[2]*q);if(q>=1){const c=p.path.then;p.path=null;if(c)c()}}p.update(dt)}
  this.camera(dt);this.fx=this.fx.filter(f=>this.t<f.t0+f.dur);this.st.time=this.t;this.t+=dt}
 seek(t){if(t<this.t-1e-6)this.reset();while(this.t<t-1e-6)this.step(this.dt)}
 get end(){return this.k.dai}
 draw(){this.st.draw();const c=this.over;if(!c)return;if(c.width!==this.st.W||c.height!==this.st.H){c.width=this.st.W;c.height=this.st.H}const x=c.getContext('2d');x.clearRect(0,0,c.width,c.height);for(const f of this.fx){const p=clamp((this.t-f.t0)/f.dur);let X=0,Y=0,sc=f.o.scale||1;if(f.o.tai){const P0=f.o.tai==='tay'?null:this.point(f.o.tai),s=this.st.screen(V.add(P0,f.o.lech||[0,0,0]));X=s[0]-this.st.W/2;Y=s[1]-this.st.H/2;if(f.o.m)sc=f.o.m*this.st.H/(2*Math.tan(this.st.cam.fov*rad/2)*s[2])/(560*Math.min(this.st.W/1000,this.st.H/560))}else if(f.o.y!=null||f.o.x!=null){X=(f.o.x||0)*this.st.W;Y=(f.o.y||0)*this.st.H}
   const src=f.o.anh&&this.P[f.o.anh]?this.P[f.o.anh].img:f.src;if(f.o.lopSang)x.globalCompositeOperation='screen';Stage.paint(x,f.id,p,{...f.o,source:src,after:f.o.sau&&this.P[f.o.sau]?this.P[f.o.sau].img:src,x:X,y:Y,scale:sc});x.globalCompositeOperation='source-over'}
  if(this.sub&&this.t<this.sub.t1+.25&&this.phuDe!==false)this.subtitle(x)}
 subtitle(x){const s=this.sub,W=x.canvas.width,H=x.canvas.height,doc=H>W,fs=Math.round((doc?.052:.034)*(doc?W:W)),mx=W*.86;x.save();x.font=`800 ${fs}px "Be Vietnam Pro","Segoe UI",Roboto,"DejaVu Sans",Arial,sans-serif`;x.textBaseline='middle';x.lineJoin='round';const sp=x.measureText(' ').width,T=this.t-s.t0;
  // mỗi trang tối đa hai dòng cân nhau, ngắt trang ở cuối câu
  if(s.fs!==fs||!s.tg){s.fs=fs;s.tg=[];const wd=q=>q.reduce((k,[,m])=>k+m+sp,-sp),put=q=>{while(q.length){let n=q.length;while(n>1&&wd(q.slice(0,n))>mx*1.86)n--;if(n<q.length&&q.length-n<3)n=Math.ceil(q.length/2);const g=q.splice(0,n);if(wd(g)<=mx){s.tg.push([g]);continue}let k=1,bd=1e9;for(let i=1;i<g.length;i++){const d=Math.max(wd(g.slice(0,i)),wd(g.slice(i)));if(d<bd){bd=d;k=i}}s.tg.push([g.slice(0,k),g.slice(k)])}};let q=[];for(const u of s.tr.tu){q.push([u,x.measureText(u[2]).width]);if(/[.!?…]["”']?$/.test(u[2])){put(q);q=[]}}put(q)}
  let L=s.tg[0]||[];for(const g of s.tg)if(g[0][0][0][0]<=T+.08)L=g;const y0=H*(doc?.79:.88)-(L.length-1)*fs*.66;L.forEach((l,i)=>{const tw=l.reduce((a,b)=>a+b[1],0)+sp*(l.length-1);let X=(W-tw)/2;const Y=y0+i*fs*1.32;for(const[u,m]of l){const on=T>=u[0]&&T<u[1]+.06,past=T>=u[1];x.strokeStyle='rgba(6,14,28,.92)';x.lineWidth=fs*.24;x.strokeText(u[2],X,Y);x.fillStyle=on?'#ffcf5a':past?'#fff7e6':'#e9eef6';x.fillText(u[2],X,Y);X+=m+sp}});x.restore()}
 /* ---- phát trực tiếp có tiếng ---- */
 async play(onTick){if(!this.audio){const C=root.AudioContext||root.webkitAudioContext;this.audio=C?new C():null;this.buf={}}const need=new Set(this.ev.filter(e=>e[2]==='noi'||e[2]==='am').map(e=>this.wav(e[3])));if(this.audio){await this.audio.resume();await Promise.all([...need].map(async u=>{if(!this.buf[u])this.buf[u]=await this.audio.decodeAudioData(await(await fetch(this.base+u)).arrayBuffer())}))}
  this.reset();this.on=true;let last=performance.now(),acc=0;const f=now=>{if(!this.on)return;acc+=Math.min(.12,(now-last)/1000);last=now;while(acc>=this.dt){this.step(this.dt);acc-=this.dt}for(const c of this.cue.splice(0))this.sound(c);this.draw();if(onTick)onTick(this.t);if(this.t<this.end)requestAnimationFrame(f);else{this.on=false;if(onTick)onTick(this.end,true)}};requestAnimationFrame(f)}
 stop(){this.on=false;for(const s of this.live||[])try{s.stop()}catch{}this.live=[]}
 wav(g){return g.includes('/')?g+'.wav':g.startsWith('AT')?'audio/'+g+'.wav':'voices/'+g+'.wav'}
 sound(c){if(!this.audio||!this.buf[c.u])return;const a=this.audio,s=a.createBufferSource(),g=a.createGain(),p=a.createStereoPanner?a.createStereoPanner():null;s.buffer=this.buf[c.u];s.loop=!!c.lap;g.gain.value=c.to;if(c.lap&&c.dai){g.gain.setValueAtTime(c.to,a.currentTime+c.dai-.4);g.gain.linearRampToValueAtTime(0,a.currentTime+c.dai)}s.connect(g);if(p){p.pan.value=clamp(c.pan||0,-1,1);g.connect(p).connect(a.destination)}else g.connect(a.destination);s.start();if(c.lap&&c.dai)s.stop(a.currentTime+c.dai+.05);(this.live=this.live||[]).push(s)}
}
const VIEC={
 _(D,w,a,v){throw Error('Chưa có việc “'+v+'”')},
 dong(D,w,[id,o={}]){D.A[w].play(id,o)},dung(D,w){delete D.walk[w];D.A[w].stop()},mat(D,w,[id,k=1]){D.A[w].face(id,k)},
 noi(D,w,[g,o={}]){const tr=D.mouth[g],a=D.A[w];if(a)a.say(tr);D.spk=w;D.sub={tr,t0:D.t,t1:D.t+tr.dai};D.cue.push({u:D.wav(g),to:o.to??1,pan:a?clamp(a.pos[0]*.35,-1,1):0});const e=D.t+tr.dai;D.ev.splice(D.i,0);D.tw.push({o:{},key:'x',from:0,to:1,t0:e,dur:.35,ease:t=>{if(t>=1&&D.spk===w)D.spk=null;return t}})},
 am(D,w,[g,o={}]){D.cue.push({u:D.wav(g),to:o.to??.7,pan:o.pan||0,lap:o.lap,dai:o.dai})},
 nhin(D,w,[t]){D.A[w].nhin=t||null},quay(D,w,[y,s=.5,e]){const a=D.A[w];D.tween(a,'yaw',a.yaw+angle(y-a.yaw),s,e)},vong(D,w,[deg,s=.8]){const a=D.A[w];D.tween(a,'yaw',a.yaw+deg,s)},
 toi(D,w,[o]){D.walk[w]={yaw:0,...o};D.A[w].play(o.dong||'CD02',{speed:o.nhanh||1})},dat(D,w,[p]){const o=D.obj(w);if(p.x!=null)o.pos[0]=p.x;if(p.y!=null)o.pos[1]=p.y;if(p.z!=null)o.pos[2]=p.z;if(p.yaw!=null)o.yaw=p.yaw},
 bay(D,w,[h,s=.8,e]){D.tween(D.A[w],'fly',h,s,e)},nghieng(D,w,[d,s=.4]){const a=D.A[w];a.giuNghieng=d!==0;D.tween(a,'tilt',d,s)},nga(D,w,[d,s=.4,e]){D.tween(D.A[w],'lean',d,s,e)},ngoi(D,w,[h,s=.5]){D.tween(D.A[w],'seat',h,s)},nen(D,w,[k,s=.15,e]){D.tween(D.A[w],'squash',k,s,e)},nhun(D,w,[k,s=.2]){D.tween(D.A[w],'shrug',k,s)},vay(D,w,[k,s=.2]){D.tween(D.A[w].extra,'flap',k,s)},
 truot(D,w,[p,s=.6,e]){const o=D.obj(w);D.tween(o,'pos',[p.x??o.pos[0],p.y??o.pos[1],p.z??o.pos[2]],s,e)},hien(D,w){D.obj(w).visible=true},an(D,w){D.obj(w).visible=false},mau(D,w,[c,s=.3]){D.tween(D.obj(w),'tint',c,s)},lon(D,w,[k,s=.5,e]){D.tween(D.obj(w),'scale',D.obj(w) instanceof Actor?k*(CAO[D.obj(w).id]||1.7)/D.obj(w).r.cao:k,s,e)},
 voi(D,w,[to,o={}]){/* với tay tới vật hoặc điểm bằng IK */const a=D.A[w],h=o.tay||'R',H=a.hands[h]=a.hands[h]||{w:0,p:[0,0,0]};H.p=null;Object.defineProperty(H,'p',{configurable:true,get:()=>Array.isArray(to)?to:D.P[to]?V.add(D.P[to].pos,Q.rot(D.P[to].rot,V.mul(D.P[to].grip(),D.P[to].scale))):D.A[to]?D.A[to].world('prop'+(o.den||'R')):D.point(to)});D.tween(H,'w',o.w??1,o.giay||.35)},
 thu(D,w,[h='R',s=.4]){const H=D.A[w].hands[h];if(H)D.tween(H,'w',0,s)},
 cam(D,w,[p,h='R',o={}]){D.P[p].path=null;D.P[p].attach(D.A[w],h,o)},trao(D,w,[p,o={}]){const P=D.P[p],h=o.tay||'R',to=D.A[w],a=P.pos.slice();P.hold=null;P.path={a,b:()=>V.sub(to.world('prop'+h),V.mul(P.grip(),P.scale)),t0:D.t,dur:o.giay||.3,arc:o.cung??.05,ease:E,then:()=>P.attach(to,h,o)}},
 doi(D,w,[a,o={}]){/* đội mũ, đeo kính: gắn vào đỉnh đầu */const A=D.A[a],r=A.r,k=A.bi.head!=null&&r.cuoi.head?(r.cuoi.head[1]-r.khop.head[1])*A.scale:0;D.P[w].path=null;D.P[w].attach(A,A.bi.hat!=null?'hat':'head',{day:1,off:[0,k*(o.cao??.62),.02],...o})},
 cam_boi(D,w,[a,h='R',o={}]){D.P[w].path=null;D.P[w].attach(D.A[a],h,o)},
 buong(D,w,[v]){D.P[w].release(v||[0,0,0])},nem(D,w,[to,s=.8,o={}]){const P=D.P[w],a=P.pos.slice();P.hold=null;P.path={a,b:Array.isArray(to)?to:()=>D.point(to),t0:D.t,dur:s,arc:o.cung??.8,spin:o.xoay,ease:EASE[o.nhip]||(t=>t),then:o.xong?()=>VIEC[o.xong[0]](D,w,o.xong.slice(1)):null}},
 mo(D,w,[v,s=.5,e]){D.tween(D.P[w],'open',v,s,e)},xoay(D,w,[r,s=.5,e]){D.tween(D.P[w],'rot',Q.euler(...r),s,e)},
 fx(D,w,[id,s=1,o={}]){D.fx.push({id,t0:D.t,dur:s,o})},rung(D,w,[k=1]){D.shake=Math.max(D.shake,k)},toi_den(D,w,[v,s=.4]){D.tween(D.st.post,'fade',v,s)},dem(D,w,[v,s=1]){D.tween(D.st.light,'night',v,s)},lech_mau(D,w,[v,s=.2]){D.tween(D.st.post,'ab',v,s)},
 may(D,w,[kieu,vao,o={}]){D.shot={kieu,vao,o,t0:D.t,from:o.noi?D.snap():null,noi:o.noi||0}}
};
root.Director=Director;root.VIEC=VIEC;
})(typeof window==='undefined'?globalThis:window);
