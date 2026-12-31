/* Trường quay WebGL2. Không thư viện ngoài. Đơn vị cảnh: mét, trục y hướng lên, nhân vật nhìn về +z (máy quay).
   Stage vẽ: mặt (texture riêng) → bóng đổ → bối cảnh nhiều lớp → phản chiếu sàn → diễn viên, đạo cụ → tiền cảnh → hậu kỳ. */
(function(root){
const V={add:(a,b)=>[a[0]+b[0],a[1]+b[1],a[2]+b[2]],sub:(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],mul:(a,s)=>[a[0]*s,a[1]*s,a[2]*s],dot:(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],
 cross:(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],len:a=>Math.hypot(a[0],a[1],a[2]),norm:a=>{const l=Math.hypot(a[0],a[1],a[2])||1;return[a[0]/l,a[1]/l,a[2]/l]},mix:(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t)};
const Q={id:()=>[0,0,0,1],axis:(ax,deg)=>{const r=deg*Math.PI/360,s=Math.sin(r);return[ax[0]*s,ax[1]*s,ax[2]*s,Math.cos(r)]},
 mul:(a,b)=>[a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1],a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0],a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3],a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2]],
 inv:a=>[-a[0],-a[1],-a[2],a[3]],rot:(q,v)=>{const u=[q[0],q[1],q[2]],c=V.cross(u,v),d=V.cross(u,V.add(c,V.mul(v,q[3])));return V.add(v,V.mul(d,2))},
 euler:(x,y,z)=>Q.mul(Q.mul(Q.axis([0,1,0],y),Q.axis([1,0,0],x)),Q.axis([0,0,1],z)),
 from:(a,b)=>{const d=V.dot(a,b);if(d<-.9999)return[1,0,0,0];const c=V.cross(a,b),q=[c[0],c[1],c[2],1+d],l=Math.hypot(...q);return q.map(v=>v/l)},
 slerp:(a,b,t)=>{let d=a[0]*b[0]+a[1]*b[1]+a[2]*b[2]+a[3]*b[3],s=d<0?-1:1;d=Math.abs(d);let k0=1-t,k1=t;if(d<.9995){const th=Math.acos(d),sn=Math.sin(th);k0=Math.sin((1-t)*th)/sn;k1=Math.sin(t*th)/sn}const q=a.map((v,i)=>v*k0+b[i]*k1*s),l=Math.hypot(...q);return q.map(v=>v/l)}};
const M={mul(a,b){const o=new Float32Array(16);for(let c=0;c<4;c++)for(let r=0;r<4;r++)o[c*4+r]=a[r]*b[c*4]+a[4+r]*b[c*4+1]+a[8+r]*b[c*4+2]+a[12+r]*b[c*4+3];return o},
 trs(p,q,s=[1,1,1]){const[x,y,z,w]=q;return new Float32Array([(1-2*(y*y+z*z))*s[0],2*(x*y+z*w)*s[0],2*(x*z-y*w)*s[0],0,2*(x*y-z*w)*s[1],(1-2*(x*x+z*z))*s[1],2*(y*z+x*w)*s[1],0,2*(x*z+y*w)*s[2],2*(y*z-x*w)*s[2],(1-2*(x*x+y*y))*s[2],0,p[0],p[1],p[2],1])},
 view(eye,at,roll=0){const f=V.norm(V.sub(at,eye));let up=[Math.sin(roll*Math.PI/180),Math.cos(roll*Math.PI/180),0],s=V.norm(V.cross(f,up)),u=V.cross(s,f);return new Float32Array([s[0],u[0],-f[0],0,s[1],u[1],-f[1],0,s[2],u[2],-f[2],0,-V.dot(s,eye),-V.dot(u,eye),V.dot(f,eye),1])},
 persp(fov,asp,n,f,sx=0,sy=0){const t=1/Math.tan(fov*Math.PI/360);return new Float32Array([t/asp,0,0,0,0,t,0,0,-sx,-sy,(f+n)/(n-f),-1,0,0,2*f*n/(n-f),0])},
 apply(m,p){const w=m[3]*p[0]+m[7]*p[1]+m[11]*p[2]+m[15];return[(m[0]*p[0]+m[4]*p[1]+m[8]*p[2]+m[12])/w,(m[1]*p[0]+m[5]*p[1]+m[9]*p[2]+m[13])/w,(m[2]*p[0]+m[6]*p[1]+m[10]*p[2]+m[14])/w,w]}};
const NB=32;
const VS_ACTOR=`#version 300 es
precision highp float;precision highp int;
layout(location=0) in vec4 aP;layout(location=1) in vec4 aN;layout(location=2) in uvec4 aB;layout(location=3) in vec4 aW;layout(location=4) in vec2 aUV;
uniform mat4 uB[${NB}],uM,uVP;uniform float uBack,uFlat,uFlap;uniform vec3 uLag;uniform vec4 uWind;uniform vec3 uSun;
out vec2 vUV;out vec3 vN,vN0,vW;out float vH;
void main(){vec3 p=vec3(aP.xy,mix(aP.z,aP.w,uBack))*.0625;vec3 n=aN.xyz;if(uBack>.5)n.z=-n.z;
 mat4 S=uB[aB.x]*aW.x+uB[aB.y]*aW.y+uB[aB.z]*aW.z+uB[aB.w]*aW.w;vec4 q=S*vec4(p,1.);float l=max(aN.w,0.);
 q.xyz+=uLag*pow(l,1.6);float ph=uWind.x-p.y*uWind.z+p.x*uWind.z*.6;
 q.x+=l*uWind.y*(sin(ph)+.45*sin(ph*1.9+1.3));q.z+=l*uWind.y*1.3*(cos(ph*.9)+.4*sin(ph*2.3));q.y+=l*l*uWind.w;
 vec4 w=uM*q;vH=w.y;vW=w.xyz;vN=mat3(uM)*mat3(S)*n;vN0=n;vUV=aUV;
 if(uFlat>.5){float k=w.y;w.xz+=uSun.xz*k;w.y=.004;}
 gl_Position=uVP*w;}`;
const FS_ACTOR=`#version 300 es
precision highp float;in vec2 vUV;in vec3 vN,vN0,vW;in float vH;uniform sampler2D uT;uniform float uBack,uMode,uFade,uNight,uAlpha,uBlurry;uniform vec3 uKey,uKeyC,uAmb,uRimC,uEye;uniform vec4 uTint;out vec4 o;
void main(){float st=smoothstep(.6,.12,abs(vN0.z)/max(length(vN0),.01));vec2 ts=vec2(textureSize(uT,0)),gx=dFdx(vUV)*ts,gy=dFdy(vUV)*ts;float ga=dot(gx,gx),gb=dot(gx,gy),gc=dot(gy,gy),gm=(ga+gc)*.5,gd=sqrt(max(gm*gm-(ga*gc-gb*gb),0.)),keo=clamp(.5*log2((gm+gd)/max(gm-gd,1e-4*(gm+gd)))-1.3,0.,4.5);vec4 t=texture(uT,vUV,uBlurry+max(st*3.,keo));if(keo>0.)t.a=texture(uT,vUV,uBlurry+st*3.).a;float a=t.a;
 if(uMode>1.5){if(a<.4)discard;o=vec4(1.);return;}
 float e=max(fwidth(a),.02);a=clamp((a-.42)/e+.5,0.,1.);if(a<.03)discard;
 vec3 N=normalize(vN),N0=normalize(vN0),Vv=normalize(uEye-vW);
 float d=dot(N,uKey)-dot(N0,normalize(vec3(-.25,.45,.86)))*.85;float sh=clamp(1.+.55*d,.42,1.4);
 vec3 c=t.rgb;c=pow(c,vec3(1.06));vec3 lit=c*(uAmb+uKeyC*(.62+.38*sh)*sh*.9);
 float rim=pow(clamp(1.-abs(dot(N,Vv)),0.,1.),2.6)*smoothstep(-.35,.7,dot(N,normalize(vec3(uKey.x*-1.,.55,-.35)))+.35);lit+=uRimC*min(rim,.8)*(.10+c*.75);
 float glow=smoothstep(.62,.95,max(c.r,max(c.g,c.b)))*smoothstep(.35,.8,(max(c.r,max(c.g,c.b))-min(c.r,min(c.g,c.b))));
 lit=mix(lit,mix(lit*vec3(.55,.62,.92),c*1.25,glow*.85),uNight);
 lit*=mix(1.,.8,uBack);lit=mix(lit,uTint.rgb*(.4+dot(lit,vec3(.35))),uTint.a);
 if(uMode>.5){float f=uFade*exp(-abs(vH)*2.1);o=vec4(lit*f,f);return;}
 o=vec4(lit,a*uAlpha);}`;
const VS_SET=`#version 300 es
precision highp float;layout(location=0) in vec3 aP;layout(location=1) in vec2 aUV;uniform mat4 uVP;uniform vec3 uOff;out vec2 vUV;out vec3 vW;void main(){vUV=aUV;vW=aP+uOff;gl_Position=uVP*vec4(vW,1.);}`;
const FS_SET=`#version 300 es
precision highp float;in vec2 vUV;in vec3 vW;uniform sampler2D uT,uS;uniform float uNight,uWarm,uDof,uHasA,uTime,uFocus,uGround;uniform vec4 uSh;out vec4 o;
void main(){float dz=abs(vW.z-uFocus);float lod=uDof*smoothstep(1.2,9.,dz)*3.2;vec4 t=textureLod(uT,vUV,lod);vec3 c=t.rgb;
 float ex=max(max(-vUV.x,vUV.x-1.),max(-vUV.y,vUV.y-1.));if(uHasA<.5&&ex>0.){float b=clamp(ex*30.,0.,5.2);c*=.2;for(int i=0;i<8;i++){float a=float(i)*.785+.3;c+=textureLod(uT,vUV+vec2(cos(a),sin(a))*b*(i%2==0?.016:.008),max(lod,b)).rgb*.1;}}
 float mx=max(c.r,max(c.g,c.b)),mn=min(c.r,min(c.g,c.b));float glow=smoothstep(.72,.98,mx)*smoothstep(.12,.55,mx-mn+.25*step(.95,mn));
 vec3 night=c*vec3(.27,.34,.62)+vec3(.014,.022,.055);night=mix(night,c*vec3(1.08,.98,.86),glow*.9);
 vec3 day=pow(c,vec3(.72))*vec3(1.12,1.06,.95)+vec3(.05,.045,.03);c=mix(c,night,uNight);c=mix(c,day,uWarm);
 if(uGround>.5){vec2 s=(vW.xz-uSh.xy)/uSh.zw+.5;float k=smoothstep(.12,.0,abs(vW.y));if(s.x>0.&&s.x<1.&&s.y>0.&&s.y<1.){float r=0.,wt=0.;for(int i=0;i<12;i++){float a=float(i)*2.399,q=sqrt(float(i)+.5)*.0042;r+=texture(uS,s+vec2(cos(a),sin(a))*q).r;wt+=1.;}c*=1.-.62*k*r/wt;}}
 float a=t.a;if(uHasA>.5){if(a<.02)discard;}else a=1.;o=vec4(c,a);}`;
const VS_Q=`#version 300 es
precision highp float;layout(location=0) in vec2 aP;out vec2 vUV;void main(){vUV=aP*.5+.5;gl_Position=vec4(aP,0.,1.);}`;
const FS_BRIGHT=`#version 300 es
precision highp float;in vec2 vUV;uniform sampler2D uT;uniform vec2 uD;uniform float uFirst;out vec4 o;void main(){vec3 s=vec3(0.);float w=0.;for(int i=-6;i<=6;i++){float k=exp(-float(i*i)/14.);vec3 c=texture(uT,vUV+uD*float(i)).rgb;if(uFirst>.5){float m=max(c.r,max(c.g,c.b));c*=smoothstep(.78,1.12,m);}s+=c*k;w+=k;}o=vec4(s/w,1.);}`;
const FS_POST=`#version 300 es
precision highp float;in vec2 vUV;uniform sampler2D uT,uBl;uniform float uBloom,uVig,uGrain,uTime,uSat,uCon,uFadeB,uAb;uniform vec3 uGrade;out vec4 o;
float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
void main(){vec2 d=vUV-.5;vec3 c;if(uAb>.0001){c=vec3(texture(uT,vUV+d*uAb).r,texture(uT,vUV).g,texture(uT,vUV-d*uAb).b);}else c=texture(uT,vUV).rgb;c+=texture(uBl,vUV).rgb*uBloom;
 c*=uGrade;float l=dot(c,vec3(.2126,.7152,.0722));c=mix(vec3(l),c,uSat);c=(c-.5)*uCon+.5;c=max(c,0.);c=mix(c,1.-exp(-c*1.6),smoothstep(.75,1.4,l)*.7);
 c*=1.-uVig*smoothstep(.32,.95,length(d*vec2(.86,1.05))*1.35);c+=(h(vUV*vec2(913.,1721.)+uTime)-.5)*uGrain;o=vec4(clamp(c*(1.-uFadeB),0.,1.),1.);}`;
const VS_F=`#version 300 es
precision highp float;layout(location=0) in vec2 aP;layout(location=1) in vec2 aUV;layout(location=2) in vec4 aX;out vec2 vUV;out vec4 vX;void main(){vUV=aUV;vX=aX;gl_Position=vec4(aP.x*2.-1.,aP.y*2.-1.,0.,1.);}`;
/* mode 0: ảnh gốc; 1: khoang miệng; 2: màn LED */
const FS_F=`#version 300 es
precision highp float;in vec2 vUV;in vec4 vX;uniform sampler2D uT;uniform float uMode,uOpen,uTongue,uFang,uShade;uniform vec3 uCol;out vec4 o;
float box(vec2 p,vec2 b,float r){vec2 q=abs(p)-b+r;return length(max(q,0.))+min(max(q.x,q.y),0.)-r;}
void main(){if(uMode<.5){vec4 t=texture(uT,vUV);o=vec4(t.rgb*(1.-uShade*vX.z),max(t.a,vX.w));return;}
 float s=vX.x,y=vX.y,z=vX.z;/* s ngang -1..1; y xuống từ môi trên; z lên từ môi dưới (theo bề rộng miệng) */
 vec3 c=mix(vec3(.20,.035,.045),vec3(.055,.008,.014),smoothstep(.0,.35,min(y,z)));
 float tg=smoothstep(.0,.03,(.30*uOpen+.06)*(1.-s*s*1.9)*(.55+.75*uTongue)-z);c=mix(c,mix(vec3(.70,.24,.26),vec3(.86,.40,.40),smoothstep(.02,.2,z)),tg*step(.03,uOpen));
 float cell=abs(fract((s*.5+.5)*(uFang>.5?7.:8.))-.5)*2.;float th=(uFang>.5?.10+.13*(1.-cell):.135*(1.-.35*s*s));
 float up=smoothstep(.0,.018,th-y)*step(abs(s),.94);vec3 tc=mix(vec3(.96,.94,.89),vec3(.78,.74,.68),smoothstep(.75,1.,cell)*.8+abs(s)*.35);c=mix(c,tc*(.72+.28*smoothstep(0.,.05,y)),up);
 float lth=(uFang>.5?.07+.10*(1.-cell):.07*(1.-.4*s*s))*smoothstep(.16,.4,uOpen);float lo=smoothstep(.0,.018,lth-z)*step(abs(s),.82)*(1.-up);c=mix(c,tc*.86,lo);
 c*=.62+.38*smoothstep(0.,.05,min(y,z));o=vec4(c,1.);}`;
function prog(gl,vs,fs){const p=gl.createProgram();for(const[t,s]of[[gl.VERTEX_SHADER,vs],[gl.FRAGMENT_SHADER,fs]]){const h=gl.createShader(t);gl.shaderSource(h,s);gl.compileShader(h);if(!gl.getShaderParameter(h,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(h));gl.attachShader(p,h)}gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));const u={},n=gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);for(let i=0;i<n;i++){const a=gl.getActiveUniform(p,i),k=a.name.replace('[0]','');u[k]=gl.getUniformLocation(p,a.name)}return{p,u}}
class Stage{
 constructor(canvas,o={}){this.canvas=canvas;const gl=this.gl=canvas.getContext('webgl2',{antialias:false,alpha:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});if(!gl)throw Error('Trình duyệt này chưa bật WebGL2');
  gl.getExtension('EXT_color_buffer_float');gl.getExtension('EXT_color_buffer_half_float');
  this.p={actor:prog(gl,VS_ACTOR,FS_ACTOR),set:prog(gl,VS_SET,FS_SET),blur:prog(gl,VS_Q,FS_BRIGHT),post:prog(gl,VS_Q,FS_POST),face:prog(gl,VS_F,FS_F)};
  this.actors=[];this.props=[];this.set=null;this.time=0;this.cam={eye:[0,1.35,6],at:[0,1.2,0],fov:34,roll:0,shift:[0,0]};
  this.light={key:V.norm([-.45,.6,.7]),keyC:[.62,.58,.52],amb:[.44,.45,.5],rim:[.55,.42,.3],night:0,warm:0};
  this.post={bloom:.55,vig:.42,grain:.025,sat:1.06,con:1.05,fade:0,ab:0,grade:[1,1,1]};this.dof=.55;this.focus=0;this.reflect=.3;
  this.quad=gl.createVertexArray();gl.bindVertexArray(this.quad);const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);gl.bindVertexArray(null);
  this.shadow=this.target(768,768,false);this.resize(o.w||canvas.width,o.h||canvas.height)}
 target(w,h,mip){const gl=this.gl,t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,w,h,0,gl.RGBA,gl.UNSIGNED_BYTE,null);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,mip?gl.LINEAR_MIPMAP_LINEAR:gl.LINEAR);for(const k of[gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,k,gl.CLAMP_TO_EDGE);const f=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t,0);gl.bindFramebuffer(gl.FRAMEBUFFER,null);return{t,f,w,h}}
 resize(w,h){const gl=this.gl;this.canvas.width=w;this.canvas.height=h;this.W=w;this.H=h;for(const k of['res','b1','b2'])if(this[k]){gl.deleteTexture(this[k].t);gl.deleteFramebuffer(this[k].f)}if(this.ms){gl.deleteFramebuffer(this.ms.f);gl.deleteRenderbuffer(this.ms.c);gl.deleteRenderbuffer(this.ms.d)}
  this.res=this.target(w,h);this.b1=this.target(w>>2,h>>2);this.b2=this.target(w>>2,h>>2);const s=Math.min(4,gl.getParameter(gl.MAX_SAMPLES)),f=gl.createFramebuffer(),c=gl.createRenderbuffer(),d=gl.createRenderbuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.bindRenderbuffer(gl.RENDERBUFFER,c);gl.renderbufferStorageMultisample(gl.RENDERBUFFER,s,gl.RGBA8,w,h);gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.RENDERBUFFER,c);gl.bindRenderbuffer(gl.RENDERBUFFER,d);gl.renderbufferStorageMultisample(gl.RENDERBUFFER,s,gl.DEPTH_COMPONENT24,w,h);gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,d);gl.bindFramebuffer(gl.FRAMEBUFFER,null);this.ms={f,c,d}}
 texture(img,mip=true){const gl=this.gl,t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,gl.RGBA,gl.UNSIGNED_BYTE,img);if(mip)gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,mip?gl.LINEAR_MIPMAP_LINEAR:gl.LINEAR);for(const k of[gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,k,gl.CLAMP_TO_EDGE);const x=gl.getExtension('EXT_texture_filter_anisotropic');if(x)gl.texParameterf(gl.TEXTURE_2D,x.TEXTURE_MAX_ANISOTROPY_EXT,4);return t}
 mesh(vb,ib){const gl=this.gl,a=gl.createVertexArray();gl.bindVertexArray(a);const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,vb,gl.STATIC_DRAW);const S=24;
  gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,4,gl.SHORT,false,S,0);gl.enableVertexAttribArray(1);gl.vertexAttribPointer(1,4,gl.BYTE,true,S,8);gl.enableVertexAttribArray(2);gl.vertexAttribIPointer(2,4,gl.UNSIGNED_BYTE,S,12);gl.enableVertexAttribArray(3);gl.vertexAttribPointer(3,4,gl.UNSIGNED_BYTE,true,S,16);gl.enableVertexAttribArray(4);gl.vertexAttribPointer(4,2,gl.UNSIGNED_SHORT,true,S,20);
  const e=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,e);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,ib,gl.STATIC_DRAW);gl.bindVertexArray(null);return{a,n:ib.length}}
 /* Bối cảnh: dựng lại hình học từ ảnh + độ sâu theo máy quay gốc, để máy quay di chuyển có thị sai thật. */
 async loadSet(id,base=''){const gl=this.gl,url=base+'rig/sets/'+encodeURIComponent(id)+'/',j=await(await fetch(url+'set.json')).json(),L=[];
  for(const l of j.lop){const img=await Stage.image(url+l.anh),buf=await(await fetch(url+l.luoi)).arrayBuffer(),nv=l.v,vb=new Float32Array(buf,0,nv*5),ib=new Uint32Array(buf,nv*20,l.i),a=gl.createVertexArray();gl.bindVertexArray(a);const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,vb,gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,3,gl.FLOAT,false,20,0);gl.enableVertexAttribArray(1);gl.vertexAttribPointer(1,2,gl.FLOAT,false,20,12);const e=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,e);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,ib,gl.STATIC_DRAW);gl.bindVertexArray(null);const t=this.texture(img);if(l.san)for(const k of[gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,k,gl.MIRRORED_REPEAT);L.push({...l,a,n:l.i,t})}
  if(this.set)for(const l of this.set.L){gl.deleteTexture(l.t);gl.deleteVertexArray(l.a)}
  this.set={...j,L};this.camHome();this.light={...this.light,...(j.den||{})};return this.set}
 camHome(){const c=this.set&&this.set.may;if(c)this.cam={eye:c.eye.slice(),at:[c.eye[0],c.eye[1],c.eye[2]-10],fov:c.fov,roll:0,shift:[0,c.shift]}}
 static image(u){return new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=()=>no(Error('Không nạp được '+u));i.src=u})}
 vp(){const c=this.cam;return M.mul(M.persp(c.fov,this.W/this.H,.08,120,c.shift[0],c.shift[1]),M.view(c.eye,c.at,c.roll))}
 screen(p){const q=M.apply(this.vp(),p);return[(q[0]*.5+.5)*this.W,(.5-q[1]*.5)*this.H,q[3]]}
 draw(){const gl=this.gl,P=this.p,VP=this.vp(),L=this.light,all=[...this.actors,...this.props].filter(a=>a.visible!==false&&a.ready);
  for(const a of all)if(a.drawFace)a.drawFace(this);
  // bóng đổ trên mặt sàn
  const s=this.shadow;let cx=0,cz=0;const g=all.filter(a=>a.shadow!==false);if(g.length){cx=g.reduce((v,a)=>v+a.pos[0],0)/g.length;cz=g.reduce((v,a)=>v+a.pos[2],0)/g.length}const ext=Math.max(3.4,...g.map(a=>2*(Math.abs(a.pos[0]-cx)+1.6)));this.shRect=[cx,cz,ext,ext];
  gl.bindFramebuffer(gl.FRAMEBUFFER,s.f);gl.viewport(0,0,s.w,s.h);gl.clearColor(0,0,0,1);gl.clear(gl.COLOR_BUFFER_BIT);gl.disable(gl.DEPTH_TEST);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);
  const top=new Float32Array([2/ext,0,0,0,0,0,0,0,0,2/ext,0,0,-2*cx/ext,-2*cz/ext,0,1]);gl.useProgram(P.actor.p);gl.uniform3f(P.actor.u.uSun,L.key[0]*-.42,0,L.key[2]*-.30-.12);
  this.shadowPass=true;for(const a of g)a.draw(this,{vp:top,mode:2,flat:1,sh:1});this.shadowPass=false;gl.disable(gl.BLEND);
  // khung chính
  gl.bindFramebuffer(gl.FRAMEBUFFER,this.ms.f);gl.viewport(0,0,this.W,this.H);const bg=this.bg||[.12,.14,.2];gl.clearColor(bg[0],bg[1],bg[2],1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  if(this.set)this.drawSet(VP,l=>!l.truoc);else if(this.floor!==false)this.drawFloor(VP);
  if(this.reflect>0&&this.floor!==false){gl.enable(gl.DEPTH_TEST);gl.clear(gl.DEPTH_BUFFER_BIT);gl.colorMask(false,false,false,false);for(const a of g)a.draw(this,{vp:VP,mode:1,mirror:1});gl.colorMask(true,true,true,true);gl.depthFunc(gl.LEQUAL);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);for(const a of g)a.draw(this,{vp:VP,mode:1,mirror:1,fade:this.reflect});gl.disable(gl.BLEND)}
  gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);gl.clear(gl.DEPTH_BUFFER_BIT);gl.enable(gl.SAMPLE_ALPHA_TO_COVERAGE);
  for(const a of all)a.draw(this,{vp:VP,mode:0});gl.disable(gl.SAMPLE_ALPHA_TO_COVERAGE);
  if(this.set)this.drawSet(VP,l=>l.truoc);
  gl.bindFramebuffer(gl.READ_FRAMEBUFFER,this.ms.f);gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER,this.res.f);gl.blitFramebuffer(0,0,this.W,this.H,0,0,this.W,this.H,gl.COLOR_BUFFER_BIT,gl.NEAREST);
  gl.disable(gl.DEPTH_TEST);gl.bindVertexArray(this.quad);const B=P.blur;gl.useProgram(B.p);gl.uniform1i(B.u.uT,0);gl.activeTexture(gl.TEXTURE0);
  const pass=(src,dst,dx,dy,f)=>{gl.bindFramebuffer(gl.FRAMEBUFFER,dst.f);gl.viewport(0,0,dst.w,dst.h);gl.bindTexture(gl.TEXTURE_2D,src.t);gl.uniform2f(B.u.uD,dx/dst.w,dy/dst.h);gl.uniform1f(B.u.uFirst,f);gl.drawArrays(gl.TRIANGLES,0,3)};
  pass(this.res,this.b1,1,0,1);pass(this.b1,this.b2,0,1,0);pass(this.b2,this.b1,2.6,0,0);pass(this.b1,this.b2,0,2.6,0);
  const O=P.post,p=this.post;gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.viewport(0,0,this.W,this.H);gl.useProgram(O.p);gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,this.b2.t);gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,this.res.t);gl.uniform1i(O.u.uT,0);gl.uniform1i(O.u.uBl,1);
  gl.uniform1f(O.u.uBloom,p.bloom);gl.uniform1f(O.u.uVig,p.vig);gl.uniform1f(O.u.uGrain,p.grain);gl.uniform1f(O.u.uTime,(this.time*7)%10);gl.uniform1f(O.u.uSat,p.sat);gl.uniform1f(O.u.uCon,p.con);gl.uniform1f(O.u.uFadeB,p.fade);gl.uniform1f(O.u.uAb,p.ab);gl.uniform3fv(O.u.uGrade,p.grade);gl.drawArrays(gl.TRIANGLES,0,3);gl.bindVertexArray(null)}
 drawSet(VP,pick){const gl=this.gl,S=this.p.set,L=this.light;gl.useProgram(S.p);gl.uniformMatrix4fv(S.u.uVP,false,VP);gl.uniform1i(S.u.uT,0);gl.uniform1i(S.u.uS,1);gl.uniform1f(S.u.uNight,L.night);gl.uniform1f(S.u.uWarm,L.warm||0);gl.uniform1f(S.u.uDof,this.dof);gl.uniform1f(S.u.uFocus,this.focus);gl.uniform4fv(S.u.uSh,this.shRect);gl.uniform3f(S.u.uOff,0,0,0);gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,this.shadow.t);gl.activeTexture(gl.TEXTURE0);
  for(const l of this.set.L){if(!pick(l)||l.an)continue;gl.enable(gl.DEPTH_TEST);if(!l.truoc)gl.clear(gl.DEPTH_BUFFER_BIT);gl.enable(gl.BLEND);gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.uniform1f(S.u.uHasA,l.trong?1:0);gl.uniform1f(S.u.uGround,l.san?1:0);gl.bindTexture(gl.TEXTURE_2D,l.t);gl.bindVertexArray(l.a);gl.drawElements(gl.TRIANGLES,l.n,gl.UNSIGNED_INT,0)}gl.disable(gl.BLEND)}
 drawFloor(VP){const gl=this.gl,S=this.p.set;if(!this._fl){const c=document.createElement('canvas');c.width=c.height=512;const x=c.getContext('2d'),g=x.createRadialGradient(256,256,20,256,256,256);g.addColorStop(0,'#4a5876');g.addColorStop(.55,'#2b3550');g.addColorStop(1,'#1a2035');x.fillStyle=g;x.fillRect(0,0,512,512);const a=gl.createVertexArray();gl.bindVertexArray(a);const b=gl.createBuffer(),q=9;gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-q,0,-q,0,0,q,0,-q,1,0,-q,0,q,0,1,q,0,-q,1,0,q,0,q,1,1,-q,0,q,0,1]),gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,3,gl.FLOAT,false,20,0);gl.enableVertexAttribArray(1);gl.vertexAttribPointer(1,2,gl.FLOAT,false,20,12);gl.bindVertexArray(null);this._fl={a,t:this.texture(c)}}
  gl.useProgram(S.p);gl.uniformMatrix4fv(S.u.uVP,false,VP);gl.uniform1i(S.u.uT,0);gl.uniform1i(S.u.uS,1);for(const k of['uNight','uWarm','uDof','uHasA'])gl.uniform1f(S.u[k],0);gl.uniform1f(S.u.uGround,1);gl.uniform4fv(S.u.uSh,this.shRect);gl.uniform3f(S.u.uOff,0,0,0);gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,this.shadow.t);gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,this._fl.t);gl.disable(gl.DEPTH_TEST);gl.bindVertexArray(this._fl.a);gl.drawArrays(gl.TRIANGLES,0,6)}
}
if(root.Stage&&root.Stage.paint)Stage.paint=root.Stage.paint;root.Stage=Stage;root.V3=V;root.Quat=Q;root.Mat=M;
})(typeof window==='undefined'?globalThis:window);
