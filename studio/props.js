/* Đạo cụ 3D dựng từ ảnh tách nền và bản đồ nổi. Mỗi vật có thân (xương 0) và hai phần động (xương 1, 2).
   p.open 0..1 điều khiển biến đổi theo kiểu: tach, gap, cuon, nap, bat, xoay, chay, bop, bay, keo. */
(function(root){
const V=V3,Q=Quat,M=Mat,clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),sm=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x)};let DB=null;
class Prop{
 static async db(base=''){return DB||(DB=await(await fetch(base+'rig/props/props.json')).json())}
 static async load(st,id,base=''){const d=(await Prop.db(base))[id];if(!d)throw Error('Chưa có đạo cụ '+id);const p=new Prop(st,id,d);p.img=await Stage.image(base+'rig/props/'+d.anh);p.build();p.ready=true;return p}
 constructor(st,id,d){this.stage=st;this.id=id;this.d=d;const[w,h]=d.kt,k=d.co/Math.max(w,h);this.w=w*k;this.h=h*k;this.pos=[0,0,0];this.rot=Q.id();this.scale=1;this.open=0;this.t=0;this.glow=0;this.hold=null;this.vel=null;this.tint=[1,1,1,0];this.mats=new Float32Array(32*16);for(let i=0;i<32;i++)this.mats.set([1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1],i*16)}
 build(){const N=40,im=this.img,c=document.createElement('canvas');c.width=c.height=N+1;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(im,0,0,N+1,N+1);const a=x.getImageData(0,0,N+1,N+1).data,n=N+1,on=new Uint8Array(n*n),al=new Float32Array(n*n);for(let i=0;i<n*n;i++){al[i]=a[i*4+3]/255;on[i]=al[i]>.45?1:0}
  let u=new Float32Array(n*n),q=new Float32Array(n*n);const hx=this.w/N,hy=this.h/N;for(let k=0;k<260;k++){for(let j=1;j<N;j++)for(let i=1;i<N;i++){const p=j*n+i;q[p]=on[p]?((u[p-1]+u[p+1])/(hx*hx)+(u[p-n]+u[p+n])/(hy*hy)+2)/(2/(hx*hx)+2/(hy*hy)):0}[u,q]=[q,u]}
  const dep=Uint8Array.from(atob(this.d.noi),c=>c.charCodeAt(0)),S=1000,flat={gap:.12,cuon:.14,tach:.6,keo:.3}[this.d.mo]??.72,size=Math.max(this.w,this.h),K=this.K=.0625/ .0625,vb=new ArrayBuffer(n*n*24),dv=new DataView(vb),mo=this.d.mo,z=new Float32Array(n*n);
  for(let i=0;i<n*n;i++){const gx=(i%n)/N,gy=((i/n)|0)/N,dx=Math.min(31,gx*32|0),dy=Math.min(31,gy*32|0);z[i]=Math.min(Math.sqrt(Math.max(0,u[i])),size*.24)*flat+(on[i]?(dep[dy*32+dx]/255-.5)*size*.10*Math.min(1,flat*1.4):0)}
  // toạ độ lưu theo 1/16 đơn vị, 1 đơn vị = size/800
  const un=this.un=size/800,ps=(v)=>Math.max(-32767,Math.min(32767,Math.round(v/un*16)));this.part=new Uint8Array(n*n);
  for(let j=0;j<n;j++)for(let i=0;i<n;i++){const p=j*n+i,X=(i/N-.5)*this.w,Y=(1-j/N)*this.h,o=p*24;dv.setInt16(o,ps(X),true);dv.setInt16(o+2,ps(Y),true);dv.setInt16(o+4,ps(z[p]),true);dv.setInt16(o+6,ps(-Math.sqrt(Math.max(0,u[p]))*flat*.85),true);
   const zx=((z[Math.min(p+1,n*n-1)]-z[Math.max(0,p-1)])/(2*hx)),zy=((z[Math.max(0,p-n)]-z[Math.min(n*n-1,p+n)])/(2*hy)),l=Math.hypot(zx,zy,1);dv.setInt8(o+8,Math.round(-zx/l*127));dv.setInt8(o+9,Math.round(-zy/l*127));dv.setInt8(o+10,Math.round(127/l));dv.setInt8(o+11,mo==='bop'?Math.round((1-j/N)*50):0);
   let b=0;if(mo==='tach'||mo==='gap'||mo==='keo')b=i<=N/2-(mo==='gap'?0:.5)?1:2;if(mo==='gap'&&i===N/2)b=0;if(mo==='nap')b=j<N*.34?1:0;this.part[p]=b;if(mo==='cuon')b=0;dv.setUint8(o+12,b);dv.setUint8(o+16,255);dv.setUint16(o+20,i/N*65535,true);dv.setUint16(o+22,j/N*65535,true)}
  const I=[];for(let j=0;j<N;j++)for(let i=0;i<N;i++){const p=j*n+i,A=[p,p+1,p+n,p+n+1];if(!A.some(k=>al[k]>.02||(k+1<n*n&&al[k+1]>.02)))continue;if((mo==='tach'||mo==='nap'||mo==='keo')&&new Set(A.map(k=>this.part[k])).size>1){continue}I.push(p,p+n,p+1,p+1,p+n,p+n+1)}
  this.m=this.stage.mesh(new Uint8Array(vb),new Uint16Array(I));this.tex=this.stage.texture(im);const L=this.L=[{a:this.m.a,n:this.m.n,t:this.tex}];if(mo==='tach'||mo==='nap'||mo==='keo'){/* khe cắt được phủ kín bằng một dải mỏng thuộc phần 1 và 2 */const I2=[];for(let j=0;j<N;j++)for(let i=0;i<N;i++){const p=j*n+i,A=[p,p+1,p+n,p+n+1];if(A.some(k=>al[k]>.02)&&new Set(A.map(k=>this.part[k])).size>1)I2.push(p,p+n,p+1,p+1,p+n,p+n+1)}this.seam={...this.stage.mesh(new Uint8Array(vb),new Uint16Array(I2)),t:this.tex}}}
 grip(){return[(this.d.cam[0]-.5)*this.w,(1-this.d.cam[1])*this.h,0]}
 attach(actor,hand='R',o={}){this.hold={actor,hand,rot:o.rot||[0,0,0],off:o.off||[0,0,0],day:o.day};return this}
 release(v){this.hold=null;this.vel=v||null;return this}
 update(dt){this.t+=dt;const mo=this.d.mo,o=clamp(this.open),un=this.un,T=(p,q,s)=>M.trs([p[0]/un,p[1]/un,p[2]/un],q,s),W=this.w,H=this.h,id=T([0,0,0],Q.id()),pv=(px,py,q,off=[0,0,0],s=[1,1,1])=>{const r=V.sub([px,py,0],Q.rot(q,[px*s[0],py*s[1],0]));return T(V.add(r,off),q,s)};let b0=id,b1=id,b2=id;const e=sm(0,1,o);this.glow=0;let extra=Q.id(),lift=0;
  if(mo==='tach'){b1=pv(0,0,Q.euler(0,-10*e,9*e),[-W*.22*e,0,0]);b2=pv(0,0,Q.euler(0,10*e,-9*e),[W*.22*e,0,0])}
  else if(mo==='gap'){b1=pv(0,0,Q.axis([0,1,0],78*e));b2=pv(0,0,Q.axis([0,1,0],-78*e))}
  else if(mo==='keo'){b1=pv(0,H*.45,Q.axis([0,0,1],16*Math.sin(this.t*9)*e));b2=pv(0,H*.45,Q.axis([0,0,1],-16*Math.sin(this.t*9)*e))}
  else if(mo==='nap')b1=pv(-W*.42,H*.66,Q.euler(-14*e,0,62*e),[0,H*.03*e,0]);
  else if(mo==='cuon')b0=pv(0,H,Q.id(),[0,0,0],[1,1-.86*e,1]);
  else if(mo==='bat'){this.glow=e*(.8+.2*Math.sin(this.t*11));lift=e*.004*Math.sin(this.t*40)}
  else if(mo==='xoay')extra=Q.axis([0,1,0],360*e);
  else if(mo==='chay'){extra=Q.axis([0,0,1],Math.sin(this.t*13)*1.6*e);lift=Math.abs(Math.sin(this.t*13))*.018*H*e;b0=pv(0,0,Q.id(),[0,0,0],[1+.03*Math.sin(this.t*13)*e,1-.03*Math.sin(this.t*13)*e,1])}
  else if(mo==='bay'){extra=Q.euler(8*Math.sin(this.t*1.9)*e,18*Math.sin(this.t*1.3)*e,10*Math.sin(this.t*1.6)*e);lift=(.12+.05*Math.sin(this.t*2.2))*e*Math.max(.5,H)}
  else{const s=Math.sin(e*Math.PI)*.28;b0=pv(0,0,Q.id(),[0,0,0],[1+s,1-s,1+s])}
  this.mats.set(b0,0);this.mats.set(mo==='cuon'?b0:b1,16);this.mats.set(b2,32);
  if(this.hold){const h=this.hold,a=h.actor,b=a.bi[h.hand]!=null?h.hand:'prop'+h.hand,i=a.bi[b],aq=Q.mul(Q.mul(Q.axis([0,1,0],a.yaw),Q.axis([0,0,1],a.lean)),a.gq[i]),q=Q.mul(aq,Q.euler(...h.rot));const wp=a.world(b,V.mul(V.add(h.off,[0,0,.02]),1/a.scale));this.rot=q;this.pos=V.sub(wp,Q.rot(q,V.mul(h.day?[0,this.h*.06,0]:this.grip(),this.scale)))}
  else if(this.vel){this.vel[1]-=9.8*dt;this.pos=V.add(this.pos,V.mul(this.vel,dt));if(this.pos[1]<0){this.pos[1]=0;if(Math.abs(this.vel[1])<.7){this.vel=null}else{this.vel=[this.vel[0]*.6,-this.vel[1]*.42,this.vel[2]*.6]}}if(this.spin)this.rot=Q.mul(this.rot,Q.euler(this.spin[0]*dt,this.spin[1]*dt,this.spin[2]*dt))}
  const c=[0,H*.5,0],q=Q.mul(this.rot,extra),k=this.scale;this.model=M.trs(V.add(V.add(this.pos,[0,lift,0]),V.sub(Q.rot(this.rot,V.mul(c,k)),Q.rot(q,V.mul(c,k)))),q,[k*un,k*un,k*un]);return this}
 draw(st,o){const gl=st.gl,P=st.p.actor,u=P.u,L=st.light;gl.useProgram(P.p);gl.uniformMatrix4fv(u.uVP,false,o.vp);let m=this.model;if(o.mirror)m=M.mul(new Float32Array([1,0,0,0,0,-1,0,0,0,0,1,0,0,0,0,1]),m);gl.uniformMatrix4fv(u.uM,false,m);gl.uniformMatrix4fv(u.uB,false,this.mats);const g=this.glow;
  gl.uniform1f(u.uFlat,o.flat||0);gl.uniform1f(u.uMode,o.mode);gl.uniform1f(u.uFade,o.fade||0);gl.uniform1f(u.uNight,L.night);gl.uniform1f(u.uAlpha,1);gl.uniform1f(u.uBlurry,o.mirror?1.6:-.3);gl.uniform3f(u.uLag,0,0,0);gl.uniform4f(u.uWind,0,0,0,0);gl.uniform3fv(u.uKey,L.key);gl.uniform3fv(u.uKeyC,L.keyC.map(v=>v*(1+g*.9)));gl.uniform3fv(u.uAmb,L.amb.map((v,i)=>v+[.18,.34,.4][i]*g));gl.uniform3fv(u.uRimC,L.rim.map((v,i)=>v+[.2,.8,.9][i]*g));gl.uniform3fv(u.uEye,st.cam.eye);gl.uniform4fv(u.uTint,this.tint);gl.uniform1i(u.uT,0);gl.activeTexture(gl.TEXTURE0);
  for(const l of[...this.L,...(this.seam&&this.open<.02?[this.seam]:[])]){gl.bindTexture(gl.TEXTURE_2D,l.t);gl.bindVertexArray(l.a);for(const b of o.mode===1?[0]:[1,0]){gl.uniform1f(u.uBack,b);gl.drawElements(gl.TRIANGLES,l.n,gl.UNSIGNED_SHORT,0)}}gl.bindVertexArray(null)}
}
root.Prop=Prop;
})(typeof window==='undefined'?globalThis:window);
