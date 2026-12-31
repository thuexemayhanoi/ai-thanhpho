/* Diễn viên: nạp rig, tính tư thế 3D, khuôn mặt, khẩu hình, tóc và vải có quán tính.
   Actor.load(stage,'NV01') → a.play('CD02'), a.face('BC02'), a.say(khẩu_hình, giây), a.look(x,y), a.update(dt). */
(function(root){
const V=V3,Q=Quat,M=Mat,rad=Math.PI/180,clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),sm=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x)},lerp=(a,b,t)=>a+(b-a)*t;
/* chiều cao trong cảnh, mét */
const CAO={NV01:1.98,NV02:1.8,NV03:1.84,NV04:1.86,NV05:1.92,NV06:2.05,NV07:1.95,NV08:2.15,NV09:2.35,NV10:1.95,NV11:1.68,NV12:1.76,VT01:1.18,VT02:1.6,VT03:1.62,VT04:1.45,VT05:1.64,VT06:1.82,VT07:1.5,VT08:2.7,VT09:1.35,VT10:1.7,VT11:1.68,VT12:2.0,VT13:1.78,VT14:1.76,VT15:1.58,VT16:1.62,VT17:1.95,VT18:1.8,VT19:1.85,VT20:1.78,VT21:1.35,VT22:1.92,VT23:1.63,VT24:1.88,VT25:1.84,VT26:1.15,VT27:1.75,VT28:1.6,NV13:3.4};
const UP=[191,80,81,82,13,312,311,310,415],LO=[95,88,178,87,14,317,402,318,324],LOALL=new Set([95,88,178,87,14,317,402,318,324,146,91,181,84,17,314,405,321,375,77,90,180,85,16,315,404,320,307,96,89,179,86,15,316,403,319,325]),UPALL=new Set([191,80,81,82,13,312,311,310,415,185,40,39,37,0,267,269,270,409,184,74,73,72,11,302,303,304,408,183,42,41,38,12,268,271,272,407]);
const EYE={R:{u:[246,161,160,159,158,157,173],l:[7,163,144,145,153,154,155],c:[33,133],i:468},L:{u:[466,388,387,386,385,384,398],l:[249,390,373,374,380,381,382],c:[263,362],i:473}},BROW={R:[70,63,105,66,107,55,65,52,53,46],L:[300,293,334,296,336,285,295,282,283,276]};
/* đặc điểm riêng: kính đen hoặc mặt nạ không chớp mắt, răng nanh, một mắt kính tròn */
const TINH={NV04:{noEyes:1,noBlink:1},NV02:{giu:'L'},NV03:{giu:'L'},NV12:{giu:'RL',khoanh:1},VT02:{giu:'RL',khoanh:1},VT03:{giu:'RL',khoanh:1},VT05:{giu:'L'},VT07:{giu:'RL',gk:.1},VT09:{giu:'RL',gk:.08},VT11:{giu:'L'},VT14:{giu:'R'},VT15:{giu:'RL',gk:.08},VT16:{giu:'L',gk:.14},VT18:{giu:'R'},VT19:{giu:'L'},VT20:{giu:'R'},VT21:{giu:'L'},VT24:{giu:'R'},VT28:{giu:'L'},VT06:{noEyes:1,noBlink:1,giu:'R'},VT27:{noEyes:1,noBlink:1,giu:'RL',khoanh:1},VT25:{noEyes:1,noBlink:1,giu:'RL'},NV06:{fang:1,mot:'L',giu:'RL',khoanh:1},NV07:{fang:1,giu:'L'},NV08:{fang:1,giu:'RL',gk:.1},NV09:{fang:1},NV10:{fang:1,giu:'L'},VT08:{noEyes:1,noBlink:1,fang:1},VT12:{noBlink:1,giu:'L'},VT17:{noBlink:1}};
const REST={mo:0,rong:0,tron:0,mim:0,rang:0};
/* Lấy mẫu động tác: nội suy bậc ba liên tục vận tốc, không khựng ở từng mốc. */
function sample(clip,t,base){const o={...base},u0=clip.loop?((t/clip.sec)%1+1)%1:clamp(t/clip.sec);
 for(const k in clip.keys){const p=clip.keys[k],n=p.length-1,x=u0*n,i=Math.min(n-1,Math.floor(x)),f=x-i,g=j=>clip.loop?p[((j%n)+n)%n][1]:p[clamp(j,0,n)][1],a=g(i-1),b=g(i),c=g(i+1),d=g(i+2);let m0=(c-a)/2,m1=(d-b)/2;if(!clip.loop){if((c-b)*(b-a)<=0)m0=0;if((d-c)*(c-b)<=0)m1=0}
  const f2=f*f,f3=f2*f;o[k]=(2*f3-3*f2+1)*b+(f3-2*f2+f)*m0+(-2*f3+3*f2)*c+(f3-f2)*m1}return o}
const HUM={x:0,y:0,spine:0,head:0,yaw:0,roll:0,armL:5,armR:-6,elbowL:9,elbowR:12,hipL:8,hipR:1,kneeL:6,kneeR:9,wrist:0,grip:0,spread:0};
const AIR=new Set(['CD08','CD12','CD13','CD29','CD45','CD46','CD50','CD52','CD60','CD63']),DI=new Set(['CD02','CD03','CD19','CD22','CD27','CD43','CD44','CD72']);
class Actor{
 static async load(stage,id,base=''){const u=base+'rig/'+id+'/',r=await(await fetch(u+'rig.json')).json(),buf=await(await fetch(u+'mesh.bin')).arrayBuffer(),a=new Actor(stage,r);
  await Promise.all(r.lop.map(async(l,i)=>{const img=await Stage.image(u+l.anh);a.L[i]={...l,img,t:stage.texture(img),...stage.mesh(new Uint8Array(buf,l.o,l.v*24),new Uint16Array(buf,l.oi,l.i))}}));a.initFace();if(a.initLed)a.initLed();a.ready=true;a.update(0);return a}
 constructor(stage,r){this.stage=stage;this.r=r;this.id=r.id;this.L=[];this.bi=Object.fromEntries(r.xuong.map((b,i)=>[b,i]));this.par=r.cha;this.rest=r.xuong.map(b=>r.khop[b]);const n=r.xuong.length;this.gq=Array.from({length:n},Q.id);this.gp=this.rest.map(p=>p.slice());this.mats=new Float32Array(32*16);for(let i=0;i<32;i++)this.mats.set([1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1],i*16);
  this.pos=[0,0,0];this.yaw=0;this.lean=0;this.scale=(CAO[r.id]||1.7)/r.cao;this.h=CAO[r.id]||1.7;this.t=0;this.seed=[...r.id].reduce((s,c)=>s*31+c.charCodeAt(0),7)%1000;this.clip=null;this.prev=null;this.ch={};this.chT={};this.vis={...REST};this.lag=[0,0,0];this.lagV=[0,0,0];this.look=[0,0];this.lk=[0,0];this.hands={};this.tint=[1,1,1,0];this.squash=1;this.breath=1;this.travel=true;this.extra={};this.sayT=null;this.over={};Object.assign(this,TINH[r.id]||{})}
 play(id,o={}){const c=Pose.clips[id];if(!c)throw Error('Chưa có động tác '+id);if(this.clip&&!o.cut)this.prev={c:this.clip,t:this.ct,id:this.cid};this.clip=c;this.cid=id;this.ct=o.at||0;this.speed=o.speed||1;this.loop=o.loop??c.loop;this.mixT=o.cut?1:0;if(o.cut)this.cutNow=true;this.feet=null;return this}
 stop(){if(this.clip)this.prev={c:this.clip,t:this.ct,id:this.cid};this.clip=null;this.mixT=0;return this}
 face(id,amount=1){const c=this.chT=id?Face(id,amount):{};/* hài hoạt hình: đẩy nét diễn mạnh hơn mẫu gốc */for(const k in c)if(!/blink|look/.test(k))c[k]=Math.min(1.32,c[k]*(k==='jaw'?1.12:1.38));return this}
 say(track,t0=0){this.sayT=track?{track,t:t0}:null;return this}
 clipV(c,t,loop){const v=sample(loop&&!c.loop?{...c}:c,loop&&!c.loop?t%c.sec:t,HUM);return v}
 update(dt){this.t+=dt;this.mixT=Math.min(1,(this.mixT??1)+dt/.22);let v={...HUM},w=0,id=null;
  if(this.clip){this.ct+=dt*this.speed;v=this.clipV(this.clip,this.ct,this.loop);w=1;id=this.cid}
  if(this.mixT<1){const e=sm(0,1,this.mixT),p=this.prev?this.clipV(this.prev.c,this.prev.t,true):HUM,pw=this.prev?1:0;const o={};for(const k in HUM)o[k]=lerp(p[k],v[k],e);v=o;w=lerp(pw,w,e)}else this.prev=null;
  Object.assign(v,this.over);
  // làm mềm hai tầng (khoảng 25 ms mỗi tầng): cắt đỉnh gia tốc khi đổi hướng gấp hoặc đổi động tác
  if(dt>0&&this.sm&&!this.cutNow){const q=1-Math.exp(-dt/.026),m=this.sm;for(const c in v){if(typeof v[c]!=='number')continue;m[0][c]=lerp(m[0][c]??v[c],v[c],q);m[1][c]=lerp(m[1][c]??v[c],m[0][c],q);v[c]=m[1][c]}m[2]=lerp(m[2],w,q);w=m[2]}else if(!this.sm||this.cutNow){this.sm=[{...v},{...v},w];this.cutNow=false;this.sq={}}this.v=v;this.w=w;
  // kênh khuôn mặt đuổi theo mục tiêu có quán tính
  const k=1-Math.exp(-dt*13);for(const c of['browL','browR','knit','blinkL','blinkR','wide','lookX','lookY','jaw','smile','frown','cheek','pucker'])this.ch[c]=lerp(this.ch[c]||0,this.chT[c]||0,dt?k:1);
  if(this.sayT){this.sayT.t+=dt;const s=visAt(this.sayT.track,this.sayT.t),q=1-Math.exp(-dt*34);for(const c in REST)this.vis[c]=lerp(this.vis[c],s[c],dt?q:1);if(this.sayT.t>this.sayT.track.dai+.4)this.sayT=null}else for(const c in REST)this.vis[c]=lerp(this.vis[c],0,dt?k:1);
  {const on=this.sayT||this.vis.mo+this.vis.mim+this.vis.rang>.03||this.ch.jaw>.04?1:0;this.spk=lerp(this.spk||0,on,dt?1-Math.exp(-dt*18):1)}
  // nhân vật đội mũ kín: diễn bằng gật đầu, nghiêng đầu và nhún vai theo lời nói và cảm xúc
  if(!this.ft&&!this.led&&this.r.loai==='nguoi'){const c=this.ch,q=dt?1-Math.exp(-dt*16):1,K=this.kin||(this.kin=[0,0,0]),g=[this.vis.mo*13+this.vis.tron*6+c.frown*24-c.wide*17-c.smile*9+c.blinkL*c.blinkR*16+c.lookY*8,(c.browR-c.browL)*16+c.lookX*13+c.smile*8*Math.sin(this.t*7)+(c.blinkL-c.blinkR)*9,c.pucker*.8+c.wide*.9+c.jaw*.35+c.cheek*.3-c.knit*.25];for(let j=0;j<3;j++)K[j]=lerp(K[j],g[j],q)}
  // chớp mắt tự nhiên, khoảng cách không đều
  const T=this.t+this.seed*.137,cy=3.3,i=Math.floor(T/cy),off=(Math.sin(i*12.9898+this.seed)*43758.5453%1+1)%1,q=T-i*cy-off*2.1;this.bl=this.noBlink?0:q>0&&q<.24?(q<.08?q/.08:q<.11?1:1-(q-.11)/.13):0;
  const sx=Math.sin(i*7.77+this.seed)*.22,sy=Math.sin(i*3.31+this.seed*2)*.1;for(let j=0;j<2;j++)this.lk[j]=lerp(this.lk[j],this.look[j]+(j?sy:sx),dt?1-Math.exp(-dt*22):1);
  (Kind[this.r.loai]||Kind.nguoi)(this,v,w,id,dt);
  // quán tính cho tóc, vải
  const hd=this.world(this.headBone||'head'),ph=this.ph||hd;this.ph=hd;if(dt>0){const vel=V.mul(V.sub(hd,ph),1/dt/this.scale);for(let j=0;j<3;j++){const target=clamp(-vel[j]*.16,-70,70)*(j==1?.35:1),acc=(target-this.lag[j])*95-this.lagV[j]*11;this.lagV[j]+=acc*dt;this.lag[j]+=this.lagV[j]*dt}}
  return this}
 local(b){return V.sub(this.rest[this.bi[b]],this.rest[this.par[this.bi[b]]])}
 set(b,q,off){const i=this.bi[b],p=this.par[i];this.gq[i]=q;this.gp[i]=p<0?V.add(this.rest[i],off||[0,0,0]):V.add(V.add(this.gp[p],Q.rot(this.gq[p],V.sub(this.rest[i],this.rest[p]))),off||[0,0,0])}
 rel(b,q,off){this.set(b,Q.mul(this.gq[this.par[this.bi[b]]],q),off)}
 dir(b,c){const e=this.r.cuoi[b],a=this.rest[this.bi[b]],z=c?this.rest[this.bi[c]]:[e[0],e[1],a[2]];return V.norm(V.sub(z,a))}
 flush(){for(let i=0;i<this.gq.length;i++){const q=this.gq[i],p=V.sub(this.gp[i],Q.rot(q,this.rest[i]));this.mats.set(M.trs(p,q),i*16)}const sq=this.squash;this.model=M.trs(this.pos,Q.mul(Q.axis([0,1,0],this.yaw),Q.axis([0,0,1],this.lean)),[this.scale/Math.sqrt(sq),this.scale*sq,this.scale/Math.sqrt(sq)])}
 world(b,off=[0,0,0]){const i=typeof b==='string'?this.bi[b]:b;return M.apply(this.model||M.trs(this.pos,Q.axis([0,1,0],this.yaw),[this.scale,this.scale,this.scale]),V.add(this.gp[i],Q.rot(this.gq[i],off))).slice(0,3)}
 toLocal(p){const q=Q.inv(Q.axis([0,1,0],this.yaw));return V.mul(Q.rot(q,V.sub(p,this.pos)),1/this.scale)}
 draw(st,o){const gl=st.gl,P=st.p.actor,u=P.u,L=st.light;if(o.sh&&this.shadow===false)return;gl.useProgram(P.p);gl.uniformMatrix4fv(u.uVP,false,o.vp);let m=this.model;if(o.mirror){m=M.mul(new Float32Array([1,0,0,0,0,-1,0,0,0,0,1,0,0,0,0,1]),m)}gl.uniformMatrix4fv(u.uM,false,m);gl.uniformMatrix4fv(u.uB,false,this.mats);
  gl.uniform1f(u.uFlat,o.flat||0);gl.uniform1f(u.uMode,o.mode);gl.uniform1f(u.uFade,o.fade||0);gl.uniform1f(u.uNight,L.night);gl.uniform1f(u.uAlpha,1);gl.uniform1f(u.uBlurry,o.mirror?1.6:-.35);gl.uniform3fv(u.uLag,this.lag);const w=this.wind??2.4;gl.uniform4f(u.uWind,this.t*2.6+this.seed,w+Math.min(9,Math.hypot(this.lag[0],this.lag[2])*.12),.021*(500/this.r.cao+.5),0);
  gl.uniform3fv(u.uKey,L.key);gl.uniform3fv(u.uKeyC,L.keyC);gl.uniform3fv(u.uAmb,L.amb);gl.uniform3fv(u.uRimC,L.rim);gl.uniform3fv(u.uEye,st.cam.eye);gl.uniform4fv(u.uTint,this.tint);gl.uniform1i(u.uT,0);gl.activeTexture(gl.TEXTURE0);
  for(const l of this.L){if(l.hide)continue;gl.bindTexture(gl.TEXTURE_2D,l.ten==='head'&&this.ft?this.ft.t:l.t);gl.bindVertexArray(l.a);const far=Math.abs(((this.yaw%360)+540)%360-180)>62||this.closed;for(const b of(o.mode===1?[0]:l.ten==='cloth'||l.ten==='back'?[1,0]:[1,0])){if(b&&o.mode===1)continue;gl.uniform1f(u.uBack,b);gl.drawElements(gl.TRIANGLES,l.n,gl.UNSIGNED_SHORT,0)}}gl.bindVertexArray(null)}
 /* ---- khuôn mặt ---- */
 initFace(){const l=this.L.find(l=>l.ten==='head'),f=this.r.mat,gl=this.stage.gl;this.hl=l;if(!l||!f)return;this.ft=this.stage.target(l.img.width,l.img.height,true);const[x0,y0,x1,y1]=l.vung,S=x1-x0,T=y1-y0;this.fs=[S,T];const p=this.F=f.map(q=>[q[0]-x0,q[1]-y0]);
  const ux=V.norm([p[263][0]-p[33][0],p[263][1]-p[33][1],0]),uy=[-ux[1],ux[0]],dot=(a,b)=>a[0]*b[0]+a[1]*b[1],mid=(a,b)=>[(p[a][0]+p[b][0])/2,(p[a][1]+p[b][1])/2],dist=(a,b)=>Math.hypot(p[a][0]-p[b][0],p[a][1]-p[b][1]);
  const F=this.fd={ux,uy,fw:dist(234,454),fh:dist(10,152),mc:mid(78,308),mw:dist(78,308)/2,gap:dist(13,14)};F.eh={R:dist(159,145),L:dist(386,374)};F.wj=[];F.eye={R:[],L:[]};F.g=(i,c,r)=>Math.exp(-((p[i][0]-c[0])**2+(p[i][1]-c[1])**2)/(r*r));
  for(let i=0;i<468;i++){const d=[p[i][0]-F.mc[0],p[i][1]-F.mc[1]],X=dot(d,ux),Y=dot(d,uy),s=Math.abs(X)/F.mw;let w=0;if(LOALL.has(i))w=Math.max(0,1-Math.pow(Math.min(1,s*.97),2.6));else if(!UPALL.has(i)&&Y>-.01*F.fh)w=sm(-.01*F.fh,.15*F.fh,Y)*(1-sm(.42,.98,Math.abs(X)/(F.fw*.5)));F.wj.push([w,X,Y,s]);
   for(const e of'RL'){const E=EYE[e];let b=1e9,bi=0;E.u.forEach((k,j)=>{const q=Math.hypot(p[k][0]-p[i][0],p[k][1]-p[i][1]);if(q<b){b=q;bi=j}});const above=dot([p[i][0]-p[E.u[bi]][0],p[i][1]-p[E.u[bi]][1]],uy)<=.001;F.eye[e].push(E.u.includes(i)?[1,bi]:above&&!E.c.includes(i)&&!E.l.includes(i)?[Math.exp(-((b/(.05*F.fh+F.eh[e]*.55))**2)),bi]:[0,bi])}}
  this.fv=gl.createBuffer();this.fa=gl.createVertexArray();gl.bindVertexArray(this.fa);gl.bindBuffer(gl.ARRAY_BUFFER,this.fv);for(const[i,n,o]of[[0,2,0],[1,2,8],[2,4,16]]){gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,n,gl.FLOAT,false,32,o)}gl.bindVertexArray(null);this.D=p.map(q=>q.slice())}
 deform(){const F=this.fd,p=this.F,D=this.D,c=this.ch,v=this.vis,{ux,uy,fw,fh,mw}=F;const talk=clamp(v.mo+c.jaw*(this.sayT?.35:1)*.9),close=Math.max(v.mim,v.rang*.72),big=F.gap>.13*fh,jaw=(this.spk??0)*((big?F.gap*(.66+.46*talk):talk*.215*fh)*(1-close*(big?.45:1))-F.gap),round=clamp(c.pucker*.8+v.tron),wide=clamp(v.rong*.9)-round,smi=c.smile*(this.sayT?.75:1),fr=c.frown,cR=p[61],cL=p[291],chk=c.cheek;
  const blink={R:this.mot==='L'?0:clamp(Math.max(c.blinkR,this.bl)+chk*.12),L:clamp(Math.max(c.blinkL,this.bl)+chk*.12)};
  for(let i=0;i<468;i++){const[wj,X,Y,s]=F.wj[i];let dx=0,dy=wj*jaw;if(UPALL.has(i))dy-=(.10*Math.max(0,jaw)+close*0)*(1-Math.min(1,s*s));if(v.rang>.05&&LOALL.has(i))dy-=v.rang*.018*fh*(1-s*s);
   const lip=Math.exp(-((Y/(.13*fh))**2))*Math.exp(-((Math.max(0,s-1)/.8)**2));dx+=X*lip*(wide*.17-round*.36);
   const gR=F.g(i,cR,.15*fw),gL=F.g(i,cL,.15*fw);dx+=(gL-gR)*(smi*.052-fr*.012)*fw;dy+=(gL+gR)*(-smi*.052+fr*.05)*fh;
   const hR=F.g(i,p[50],.17*fw),hL=F.g(i,p[280],.17*fw);dy-=(hR+hL)*(chk*.022+smi*.014)*fh;dx+=(hL-hR)*smi*.008*fw;
   for(const e of'RL'){const E=EYE[e],[we,bi]=F.eye[e][i],u=p[E.u[bi]],l=p[E.l[bi]];if(we>.01){const b=blink[e];dx+=(l[0]-u[0])*b*we*.93-ux[0]*0;dy+=(l[1]-u[1])*b*we*.93-c.wide*.36*F.eh[e]*we*(1-b)}const j=E.l.indexOf(i);if(j>=0){dy-=(blink[e]*.09+chk*.14)*F.eh[e]+-c.wide*.1*F.eh[e]}
    const up=e==='R'?c.browR:c.browL,mb=p[e==='R'?105:334],ib=p[e==='R'?107:336],ob=p[e==='R'?70:300],gb=F.g(i,mb,.14*fw),gi=F.g(i,ib,.095*fw),go=F.g(i,ob,.1*fw);dy-=(gb*.062*up+gi*.02*up)*fh;dy+=c.knit*(gi*.042-go*.018)*fh;dx+=(e==='R'?1:-1)*c.knit*gi*.022*fw}
   D[i][0]=p[i][0]+ux[0]*dx+uy[0]*dy;D[i][1]=p[i][1]+ux[1]*dx+uy[1]*dy}
  this.open=Math.hypot(D[13][0]-D[14][0],D[13][1]-D[14][1])}
 drawFace(st){if(!this.ft)return this.led&&this.led(st);this.deform();const gl=st.gl,P=st.p.face,[S,T]=this.fs,p=this.F,D=this.D,F=this.fd,out=[],push=(q,uv,x=0,y=0,z=0,w=0)=>out.push(q[0]/S,q[1]/T,uv[0]/S,uv[1]/T,x,y,z,w);
  gl.bindFramebuffer(gl.FRAMEBUFFER,this.ft.f);gl.viewport(0,0,this.ft.w,this.ft.h);gl.disable(gl.DEPTH_TEST);gl.disable(gl.BLEND);gl.useProgram(P.p);gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,this.hl.t);gl.uniform1i(P.u.uT,0);gl.bindVertexArray(this.fa);gl.bindBuffer(gl.ARRAY_BUFFER,this.fv);
  const run=(mode,a,b)=>{gl.uniform1f(P.u.uMode,mode);gl.drawArrays(gl.TRIANGLES,a,b-a)},n=()=>out.length/8;
  for(const q of[[0,0],[S,0],[0,T],[S,0],[S,T],[0,T]])push(q,q);const a0=n();
  if(!this.noEyes)for(const e of'RL'){const E=EYE[e],ring=[E.c[0],...E.u,E.c[1],...E.l.slice().reverse()],c=p[E.i]||[(p[E.c[0]][0]+p[E.c[1]][0])/2,(p[E.c[0]][1]+p[E.c[1]][1])/2],ew=Math.hypot(p[E.c[0]][0]-p[E.c[1]][0],p[E.c[0]][1]-p[E.c[1]][1]),gx=clamp(this.lk[0]+this.ch.lookX,-1,1)*ew*.17,gy=clamp(-(this.lk[1]+this.ch.lookY),-1,1)*F.eh[e]*.24,rr=ew*.27,m=ring.length,mids=ring.map(k=>{const d=[p[k][0]-c[0],p[k][1]-c[1]],l=Math.hypot(...d)||1,r=Math.min(l*.78,rr);return[c[0]+d[0]/l*r,c[1]+d[1]/l*r]}),sh=q=>[q[0]+gx,q[1]+gy];
   for(let i=0;i<m;i++){const j=(i+1)%m,A=mids[i],B=mids[j],R0=p[ring[i]],R1=p[ring[j]];push(sh(c),c);push(sh(A),A);push(sh(B),B);push(sh(A),A);push(R0,R0);push(R1,R1);push(sh(A),A);push(R1,R1);push(sh(B),B)}}const a1=n();
  const U=[D[78],...UP.map(i=>D[i]),D[308]],W=[D[78],...LO.map(i=>D[i]),D[308]],k=1/(2*F.mw),N=11;for(let i=0;i<N-1;i++){const h0=Math.max(0,(W[i][0]-U[i][0])*F.uy[0]+(W[i][1]-U[i][1])*F.uy[1])*k,h1=Math.max(0,(W[i+1][0]-U[i+1][0])*F.uy[0]+(W[i+1][1]-U[i+1][1])*F.uy[1])*k,s0=i/5-1,s1=(i+1)/5-1,z=[0,0];push(U[i],z,s0,0,h0);push(W[i],z,s0,h0,0);push(U[i+1],z,s1,0,h1);push(U[i+1],z,s1,0,h1);push(W[i],z,s0,h0,0);push(W[i+1],z,s1,h1,0)}const a2=n();
  if(F.gap>.022*F.fh){const c=p[13].map((v,i)=>(v+p[14][i])/2),dc=D[13].map((v,i)=>(v+D[14][i])/2),ri=[78,...UP,308,...LO.slice().reverse()];for(let i=0;i<ri.length;i++){const a=ri[i],b=ri[(i+1)%ri.length];push(dc,c);push(D[a],p[a]);push(D[b],p[b])}}const a3=n();
  const tr=FaceTri;for(let i=0;i<tr.length;i++){const j=tr[i];push(D[j],p[j],0,0,0,1)}const a4=n();
  gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(out),gl.DYNAMIC_DRAW);gl.uniform1f(P.u.uShade,0);run(0,0,a0);run(0,a0,a1);gl.uniform1f(P.u.uOpen,this.open*k);gl.uniform1f(P.u.uTongue,.5+this.vis.rong*.4);gl.uniform1f(P.u.uFang,this.fang?1:0);run(1,a1,a2);if(a3>a2)run(0,a2,a3);run(0,a3,a4);
  gl.bindVertexArray(null);gl.bindTexture(gl.TEXTURE_2D,this.ft.t);gl.generateMipmap(gl.TEXTURE_2D);gl.bindFramebuffer(gl.FRAMEBUFFER,null)}
}
function visAt(tr,t){const k=tr.k;if(t<=k[0][0])return{...REST};let i=1;while(i<k.length&&k[i][0]<t)i++;if(i>=k.length)return{...REST};const a=k[i-1],b=k[i],f=sm(0,1,(t-a[0])/Math.max(1e-3,b[0]-a[0]));return{mo:lerp(a[1],b[1],f),rong:lerp(a[2],b[2],f),tron:lerp(a[3],b[3],f),mim:lerp(a[4],b[4],f),rang:lerp(a[5],b[5],f)}}
/* ---- tư thế theo loại cơ thể ---- */
const Kind={},capQ=(q,m)=>{if(q[3]<0)q=q.map(v=>-v);const a=2*Math.acos(Math.min(1,q[3]))/rad;return a<.05?q:Q.slerp(Q.id(),q,m*(1-Math.exp(-a/m))/a)};
Kind.nguoi=(A,v,w,id,dt)=>{const R=A.rest,bi=A.bi,X=[1,0,0],Y=[0,1,0],Z=[0,0,1],t=A.t,br=Math.sin(t*1.75+A.seed)*A.breath,H=A.r.cao,sway=Math.sin(t*.62+A.seed*.7);
 const walk=DI.has(id)&&w>.05,hd=v.hipR-v.hipL,lean=v.spine*w;
 // trọng tâm dồn sang chân trụ, hông và vai xoay ngược chiều
 const load=walk?clamp((v.kneeL-v.kneeR)/40,-1,1):0;A.loadS=lerp(A.loadS||0,load,dt?1-Math.exp(-dt*9):1);const swx=walk?A.loadS*.016*H*w*-1:sway*.0045*H*(1-w*.6);
 A.set('root',Q.id());const py=walk?hd*.10*w:0;A.set('pelvis',Q.euler(lean*.12,py,(walk?A.loadS*3*w:sway*.7)),[0,0,0]);const pi=bi.pelvis;A.gp[pi]=[R[pi][0]+swx,R[pi][1],R[pi][2]];
 const yawT=v.yaw*w+(A.turn||0);A.rel('spine',Q.euler(lean*.40+br*.35,-py*.9+yawT*.12,(walk?-A.loadS*2.2:-sway*.5)+v.roll*w*.15));A.rel('chest',Q.euler(lean*.48-br*.9,-py*1.0+yawT*.16,(walk?-A.loadS*1.6:-sway*.35)+v.roll*w*.15));
 const by=((A.yaw+540)%360+360)%360-180,room=Math.abs(by)<70?34:60,hy0=yawT*.66+A.lk[0]*8,hy=Math.abs(by)<70?clamp(hy0,-room-by-yawT*.28,room-by-yawT*.28):hy0,hx=v.head*w*.55-A.lk[1]*4+((A.nod||0)+(A.kin?A.kin[0]:0))*.5;A.rel('neck',Q.euler(hx*.45-lean*.12,hy*.4,v.roll*w*.25+((A.tilt||0)+(A.kin?A.kin[1]:0))*.4));A.rel('head',Q.euler(hx*.55+br*.25-lean*.18,hy*.6,v.roll*w*.4+((A.tilt||0)+(A.kin?A.kin[1]:0))*.6+sway*.5));A.rel('jaw',Q.euler(0,0,0));A.rel('extra',Q.euler(0,0,(A.extra.wheel||0)));if(bi.extraR!=null){const f=A.extra.flap||0;A.rel('extraR',Q.euler(0,-f*.7,f*.55+br*.8));A.rel('extraL',Q.euler(0,f*.7,-f*.55-br*.8))}
 const cq=A.gq[bi.chest],ch=V=>V;for(const s of'RL'){const sg=s==='R'?-1:1,ab='arm'+s,b0=HUM[ab],e0=HUM['elbow'+s],kp=A.giu&&A.giu.includes(s)&&!A.thaTay?(A.khoanh?.03:A.gk||(walk?.16:.28)):1,arm=b0+(v[ab]-b0)*kp,el=e0+(v['elbow'+s]-e0)*kp;const shr=clamp((arm-75)/80)*13*w+br*.5+((A.shrug||0)+(A.kin?A.kin[2]:0))*12;A.rel('clav'+s,Q.euler(0,0,sg*shr));
  const r1=A.dir(ab,'fore'+s),r2=A.dir('fore'+s,'hand'+s),r3=A.dir('hand'+s,'fin'+s),k=clamp((Math.abs(arm-b0)-9)/24+(Math.abs(el-e0)-14)/38)*w,a=(Math.max(A.r.co[0]&&walk?-12:-99,arm)+lean*.7)*rad,abd=(walk?9:7+Math.min(24,Math.abs(arm)*.13))*rad+v.spread*.62*w;
  const dA=(ang,out)=>V.norm([sg*Math.sin(out),-Math.cos(ang)*Math.cos(out),Math.sin(ang)*Math.cos(out)]);const inn=-clamp(el/110)*.34-(v.spread<.001&&v.grip>.5?.12:0);const d1=dA(a,abd),d2=dA(a+el*rad,abd*.5+inn+v.spread*.35*w);
  const tw=(rA,d,del)=>{const g=Q.axis(X,-del*w*(1-k)),loc=Q.rot(g,rA);return Q.mul(Q.from(loc,V.norm(V.mix(loc,d,k))),g)};
  let q1=tw(r1,d1,(arm-b0)*.8),q2=tw(r2,d2,(arm-b0)*.8+(el-e0)*.7);if(dt>0){const S=A.sq||(A.sq={}),lim=(q,k)=>{const p=S[k];if(p){const d=Math.abs(p[0]*q[0]+p[1]*q[1]+p[2]*q[2]+p[3]*q[3]),g=2*Math.acos(Math.min(1,d)),mx=17*dt;if(g>mx)q=Q.slerp(p,q,mx/g)}return S[k]=q};q1=lim(q1,ab);q2=lim(q2,'f'+s)}const ik=A.hands[s];A.set(ab,Q.mul(cq,q1));A.set('fore'+s,Q.mul(cq,q2));
  if(ik&&ik.w>0&&!A.khoanh){const sh=A.gp[bi[ab]],T=ik.local?ik.p:A.toLocal(ik.p),l1=V.len(V.sub(R[bi['fore'+s]],R[bi[ab]])),l2=V.len(V.sub(R[bi['prop'+s]],R[bi['fore'+s]]));let d=V.sub(T,sh),L=Math.min(V.len(d),(l1+l2)*.995),n=V.norm(d),pole=V.norm(ik.pole||[sg*.75,-.75,-.35]),pe=V.norm(V.sub(pole,V.mul(n,V.dot(pole,n)))),ca=clamp((l1*l1+L*L-l2*l2)/(2*l1*L),-1,1),E=V.add(V.mul(n,l1*ca),V.mul(pe,l1*Math.sqrt(1-ca*ca))),f=V.sub(V.mul(n,L),E);
   const rr=V.norm(V.sub(R[bi['prop'+s]],R[bi['fore'+s]]));A.gq[bi[ab]]=Q.slerp(A.gq[bi[ab]],Q.from(r1,V.norm(E)),ik.w);A.set('fore'+s,Q.slerp(A.gq[bi['fore'+s]],Q.from(rr,V.norm(f)),ik.w))}
  // biên cử động riêng của từng tay: vượt quá thì lớp ảnh bị kéo rách, nên khớp dừng êm trong giới hạn đã đo
  const gh=A.r.bien?A.r.bien[s]:180;if(gh<170){const ua=capQ(Q.mul(Q.inv(cq),A.gq[bi[ab]]),gh),fa=capQ(Q.mul(Q.inv(A.gq[bi[ab]]),A.gq[bi['fore'+s]]),gh);A.set(ab,Q.mul(cq,ua));A.set('fore'+s,Q.mul(A.gq[bi[ab]],fa))}
  A.rel('hand'+s,Q.mul(Q.axis(X,s==='R'?-v.wrist*w*.7:0),Q.axis(Z,(A.wristZ&&A.wristZ[s])||0)));A.rel('fin'+s,Q.axis(X,-(12+v.grip*26)*w*.5+br));A.rel('prop'+s,Q.id())}
 // chân: hướng tuyệt đối theo gốc, bàn chân bám sàn
 const cal=[],damp=A.r.co[1]?.62:1;for(const s of'RL'){const hip=(v['hip'+s]-HUM['hip'+s])*w*damp,kn=Math.max(-2,(v['knee'+s]-HUM['knee'+s]))*w*damp,gt=Q.axis(X,-hip),gs=Q.axis(X,-(hip-kn));A.set('thigh'+s,gt);A.set('shin'+s,gs);cal.push([hip-kn,s])}
 for(const[an,s]of cal){const pit=an<0?an*.62:an*.35;A.set('foot'+s,Q.axis(X,-pit));A.rel('toe'+s,Q.axis(X,an<-24?(an+24)*.55:0))}
 // hạ thân để chân thấp nhất chạm sàn
 const sole=s=>{const a=A.gp[bi['foot'+s]],q=A.gq[bi['foot'+s]],f=R[bi['foot'+s]],tl=[0,-f[1],.045*H],hl=[0,-f[1],-.03*H];return Math.min(a[1]+Q.rot(q,tl)[1],a[1]+Q.rot(q,hl)[1])},lowR=sole('R'),lowL=sole('L');let lift=-Math.min(lowR,lowL);if(id&&AIR.has(id))lift+=Math.max(0,-v.y)*.0075*H*w;lift=Math.max(lift,.082*H-A.gp[bi.pelvis][1]);if(A.seat)lift=A.seat;if(A.fly)lift+=A.fly/A.scale;
 for(let i=1;i<A.gp.length;i++)A.gp[i][1]+=lift;
 // đi theo bước chân: thân tiến đúng bằng quãng chân trụ lùi lại, nên chân không trượt
 const fz={R:A.gp[bi.footR][2],L:A.gp[bi.footL][2]},st=lowR<lowL?'R':'L';if(A.feet&&walk&&A.travel&&dt>0){const d=(A.feet[A.stance]-fz[A.stance])*A.scale*(this_ok(d_abs(A.feet[A.stance]-fz[A.stance]),H)?1:0),y=A.yaw*rad;A.pos[0]+=Math.sin(y)*d;A.pos[2]+=Math.cos(y)*d}else if(id&&!walk&&!(A.over.x!=null)){const dx=(v.x-(A.px??v.x))*.0075*H*A.scale*w,y=A.yaw*rad;if(Math.abs(dx)<.2&&A.travel){A.pos[0]+=Math.sin(y)*dx;A.pos[2]+=Math.cos(y)*dx}}A.px=v.x;A.feet=fz;A.stance=st;A.low={R:lowR+lift,L:lowL+lift};
 A.flush()};
const d_abs=Math.abs,this_ok=(d,H)=>d<.12*H;
root.Actor=Actor;root.ActorKind=Kind;root.sampleClip=sample;root.CAO=CAO;
})(typeof window==='undefined'?globalThis:window);
