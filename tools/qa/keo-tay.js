/* Độ kéo giãn của lớp ảnh trên cánh tay: tính lưới da theo xương trên CPU, cộng diện tích các tam giác có cạnh dài hơn 1,8 lần lúc đứng nghỉ. */
(()=>{const CAP=[8,14,22,32,45,60,80,110,180],NG=.05;
async function nap(id){const u='../rig/'+id+'/',a=await Actor.load(st,id,'../'),buf=await(await fetch(u+'mesh.bin')).arrayBuffer(),c=document.createElement('canvas'),x=c.getContext('2d',{willReadFrequently:true}),M={};
 for(const l of a.L){const s=/^(arm|prop)([RL])$/.exec(l.ten);if(!s)continue;const d=new DataView(buf,l.o,l.v*24),I=new Uint16Array(buf,l.oi,l.i),w=c.width=Math.min(400,l.img.width),h=c.height=Math.min(400,l.img.height);x.clearRect(0,0,w,h);x.drawImage(l.img,0,0,w,h);const al=x.getImageData(0,0,w,h).data,V=[];
  for(let i=0;i<l.v;i++){const o=i*24;V.push({p:[0,2,4].map(k=>d.getInt16(o+k,true)/16),b:[12,13,14,15].map(k=>d.getUint8(o+k)),w:[16,17,18,19].map(k=>d.getUint8(o+k)/255),a:al[(Math.min(h-1,d.getUint16(o+22,true)/65535*h|0)*w+Math.min(w-1,d.getUint16(o+20,true)/65535*w|0))*4+3]})}
  const T=[];for(let i=0;i<I.length;i+=3){const t=[I[i],I[i+1],I[i+2]];if(t.filter(k=>V[k].a>110).length>=2)T.push(t)}(M[s[2]]=M[s[2]]||[]).push({V,T})}return{a,M}}
const len=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2]),dt=(a,b,c)=>Math.abs((b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]))/2;
function rach(a,L){let bad=0,all=0;const m=a.mats;for(const{V,T}of L){const P=V.map(v=>{const o=[0,0,0];for(let k=0;k<4;k++)if(v.w[k]){const q=v.b[k]*16;for(let d=0;d<3;d++)o[d]+=v.w[k]*(m[q+d]*v.p[0]+m[q+4+d]*v.p[1]+m[q+8+d]*v.p[2]+m[q+12+d])}return o});
 for(const[i,j,k]of T){const S=dt(P[i],P[j],P[k]);all+=S;let r=0;for(const[u,v]of[[i,j],[j,k],[k,i]])r=Math.max(r,len(P[u],P[v])/Math.max(.35,len(V[u].p,V[v].p)));if(r>1.8)bad+=S}}return bad/Math.max(1,all)}
const DICH=[[.42,.62,.2],[.5,.8,.1],[.35,.45,.3],[.15,.68,.38],[.3,1.02,.12],[.05,.55,.32]],DT=['CD04','CD07','CD10','CD14','CD20','CD33','CD41','CD53'];
function dem(a,L,s){const sg=s==='R'?-1:1,k=a.h/1.8,o=[];for(const t of DICH){a.stop();a.prev=null;a.sm=null;a.sq={};a.mixT=1;a.hands={[s]:{w:1,p:[sg*t[0]*k,t[1]*a.h,t[2]*k],local:false}};a.update(0);o.push(rach(a,L))}a.hands={};
 for(const c of DT)for(const q of[.3,.55,.8]){a.sq={};a.sm=null;a.play(c,{cut:1,at:Pose.clips[c].sec*q});a.update(0);o.push(rach(a,L))}a.stop();a.prev=null;o.sort((x,y)=>y-x);return(o[0]+o[1]+o[2])/3}
window.KeoTay={async do(id){const{a,M}=await nap(id);a.travel=false;return Object.fromEntries(['R','L'].map(s=>[s,M[s]?+dem(a,M[s],s).toFixed(4):0]))},
 async gioiHan(id){const{a,M}=await nap(id);a.travel=false;const o={};for(const s of'RL'){const d=[];let b=CAP[0];for(const c of CAP){a.r.bien={R:180,L:180,[s]:c};const v=M[s]?dem(a,M[s],s):0;d.push(c+':'+(v*100).toFixed(1));if(v<=NG)b=c;else break}o[s]={bien:b,do:d}}return o}}})();
