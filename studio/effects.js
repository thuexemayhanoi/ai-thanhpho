/* Reusable transparent Canvas layers. Coordinates are relative to a 1000 × 560 stage.
   paint(ctx,id,progress,{source,after,color,label,x,y,scale,sub,value}) 0 ≤ progress ≤ 1 */
(function(root){
const clamp=x=>Math.max(0,Math.min(1,x)),P=Math.PI,cos=Math.cos,sin=Math.sin;
function paint(c,id,time,o={}){
 const n=+id.slice(2),p=clamp(time),e=p*p*(3-2*p),a=p*2*P;
 const neon=o.color||'#57efd7',hot='#ffc369',cream='#fff3d6',dark='#06172a',W=c.canvas.width,H=c.canvas.height;
 c.save();const sc=Math.min(W/1000,H/560)*(o.scale||1);c.translate(W/2+(o.x||0),H/2+(o.y||0));c.scale(sc,sc);c.translate(-500,-280);
 c.lineJoin=c.lineCap='round';
 const rand=i=>{let t=sin(i*37.141+1)*15835.19;return t-Math.floor(t)};
 function at(x,y,r,f,opacity=1,s=1){c.save();c.translate(x,y);c.rotate(r);c.scale(s,s);c.globalAlpha*=clamp(opacity);f();c.restore()}
 function path(xs,col,l=4){c.beginPath();c.strokeStyle=col;c.lineWidth=l;xs.forEach(([x,y],i)=>i?c.lineTo(x,y):c.moveTo(x,y));c.stroke()}
 function box(x,y,w,h,r,col,b){c.beginPath();c.roundRect(x,y,w,h,r);if(col){c.fillStyle=col;c.fill()}if(b){c.strokeStyle=b;c.lineWidth=3;c.stroke()}}
 function orb(x,y,r,col,b=null,ry=r){c.beginPath();c.ellipse(x,y,Math.abs(r),Math.abs(ry),0,0,2*P);if(col){c.fillStyle=col;c.fill()}if(b){c.strokeStyle=b;c.lineWidth=3;c.stroke()}}
 function txt(str,x,y,size=42,col=cream,w=840){c.font='bold '+size+'px "DejaVu Sans", Arial, sans-serif';c.fillStyle=col;c.textAlign='center';c.textBaseline='middle';c.fillText(str,x,y,w)}
 function glow(x,y,r,color){let g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,color);g.addColorStop(1,'rgba(8,18,41,0)');orb(x,y,r,g)}
 const image=(x=500,y=280,w=296,h=296,b=o.source,opacity=1)=>{
 if(!b)return;const f=Math.min(w/b.width,h/b.height);c.save();c.globalAlpha*=clamp(opacity);c.drawImage(b,x-b.width*f/2,y-b.height*f/2,b.width*f,b.height*f);c.restore()}
 const clip=(x,y,w,h,f)=>{c.save();c.beginPath();c.rect(x,y,w,h);c.clip();f();c.restore()}
 const parts=(num,fn)=>{for(let i=0;i<num;i++)fn(i,rand(i),rand(i+150),rand(i+307))}
 const card=(x=500,y=280,w=475,h=290)=>{box(x-w/2,y-h/2,w,h,18,'rgba(4,19,38,.94)',neon);path([[x-w/2+24,y-h/2+27],[x-w/2+83,y-h/2+27]],hot,6)}
 const label=o.label||'CẦU ĐỒNG BỘ',sub=o.sub||'Hai thành phố AI',num=o.value??10;
 const fx={
 1(){card(298,280,340,354);card(702,280,340,354);[...label].forEach((ch,i)=>{let q=clamp(p*1.8-i/label.length*.78);txt(ch,171+i*21+407*q,290-110*sin(P*q)+sin(6*a+i)*5,27,neon)})},
 2(){image();let x=260+480*p;glow(x,280,164,'#ff7542');path([[x+41,63],[x-41,491]],hot,11);path([[x+41,63],[x-41,491]],'white',3);parts(50,(i,r,b,d)=>orb(x+38-76*r-b*125,74+416*r,3*d+1,hot))},
 3(){for(let s of [-1,1])at(500+s*121*e,276+e*22,s*.16*e,()=>clip(s<0?-255:0,-205,255,410,()=>image(0,0,474,365)))},
 4(){orb(500,449,180,'#073947',neon,23);glow(500,345,192,'#0ad6c8');image(500,262+sin(a)*12,280,270,o.source,.68);for(let y=125+p*9;y<400;y+=9)path([[359,y],[639,y]],'#89ffff66',2);path([[365,115+p*296],[635,115+p*296]],neon,5)},
 5(){for(let s of [-1,1])at(500+s*(1-e)*180,274,0,()=>clip(s<0?-215:0,-180,215,360,()=>image(0,0,421,330)),1-clamp((p-.65)*4));image(500,272,344,374,o.after,clamp((p-.59)*3.5));glow(500,280,160*sin(P*p)+.1,neon+'99')},
 6(){parts(12,(i,r,b)=>{const x=320+i%4*90,y=145+90*Math.floor(i/4);at((1-e)*(r-.5)*630,(1-e)*(b-.5)*370,0,()=>clip(x,y,91,91,()=>image(500,280,360,270)))})},
 7(){glow(500,280,265,'#1f7fea');for(let j=0;j<7;j++)at(500,280,a+j*.23,()=>{orb(0,0,116+j*17,null,j%2?neon:hot,100+j*15);orb(116+17*j,0,7,cream)});parts(54,(i,r,b)=>orb(500+cos(a+r*7)*b*235,280+sin(a+r*7)*b*235,1+4*r,cream))},
 8(){for(let i=2;i>=0;i--){let q=(p*6)%1;at(500,280-(i?i*8:136*q),i?0:-.34*q,()=>{box(-122,-124,244,249,18,cream);box(-122,-124,244,53,14,'#bf493e');txt(String(31-Math.floor(p*6)-(i?1:0)),0,28,110,dark)},i?1:1-.30*q)}},
 9(){let f=q=>[85+824*q,403-241*sin(P*q)-89*q];path(Array.from({length:45},(_,i)=>f(i*p/44)),neon,3);at(...f(p),Math.atan2(-755*cos(P*p)-89,824),()=>{c.fillStyle=cream;c.beginPath();c.moveTo(62,0);c.lineTo(-45,35);c.lineTo(-24,0);c.lineTo(-45,-35);c.fill();path([[-24,0],[57,0]],'#448192',3)})},
 10(){image(500,280,484,343);clip(245,95,510*e,369,()=>{c.filter='sepia(75%) contrast(115%)';image(500,280,484,343,o.after||o.source);c.filter='none'});path([[245+510*e,96],[245+510*e,466]],hot,4)},
 11(){orb(500,280,169,dark,neon);parts(31,i=>{let t=(i/30-.5)*4.9;orb(500+147*sin(t),280-147*cos(t),i%5?2:5,cream)});at(500,280,(p-.5)*4.85,()=>path([[0,0],[0,-112]],hot,6));txt(String(Math.round(num*p)),500,362,42,cream)},
 12(){glow(500,179,287,neon+'88');orb(500,460,159,null,neon,19);image(500,78+269*(1-(1-p)**3),210,211);parts(32,(i,r,b)=>path([[389+r*222,21],[389+r*222,(p*450+b*440)%440]],'#acefff55',1.3))},
 13(){for(let i=0;i<2;i++){let x=500+(i?1:-1)*(127+83*e);card(x,280,375,302);image(x,273,350,244,i?o.after||o.source:o.source);txt(i?'B':'A',x,395,23,i?hot:neon)}},
 14(){image(383,280,350,350);for(let i=0;i<3;i++)at(560+i*88,280,0,()=>path([[-29,-60],[27,0],[-29,60]],neon,21),.45+sin(a-i)*.42)},
 15(){clip(306,95,386*p,371,()=>image(500,280,385,365));let x=306+p*386,y=280+sin(a*3)*114;glow(x,y,69,hot);path([[x,y],[x+58,y-91]],cream,10);orb(x,y,6,neon)},
 16(){parts(39,(i,r,b,d)=>at(72+r*844+sin(a+b*10)*39,30+((d+p*(.5+b))%1)*500,a+i,()=>{orb(0,0,7+11*b,hot,null,5+3*b);path([[-14,0],[11,0]],'#a65924',2)}))},
 17(){for(let j=0;j<5;j++){let t=(p+j/5)%1;at(500,320,0,()=>orb(0,0,374*t,null,neon,98*t),1-t)}},
 18(){let h=329*Math.max(.02,e);box(184,280-h/2,632,h,14,'#0c293e',neon);clip(186,280-h/2,629,h,()=>{image(500,280,626,326);path([[190,280-h/2],[810,280-h/2]],cream,5)})},
 19(){for(let i=0;i<5;i++){let q=clamp(5*p-i);image(155+172*i,274,148*q,189*q,o.source,q)}},
 20(){for(let k=0;k<3;k++){let pts=Array.from({length:32},(_,i)=>[131+i*24,280+sin(i/4+a)*53+(rand(i+k*32+Math.floor(p*15)*77)-.5)*86]);path(pts,'#00beff66',13);path(pts,k?neon:cream,3)}},
 21(){at(500,281,0,()=>{glow(0,0,243,'#2377aa');for(let i=0;i<3;i++){let k=191-20*i;path([[0,-k],[-k*.85,-k*.62],[-k*.72,k*.42],[0,k],[k*.72,k*.42],[k*.85,-k*.62],[0,-k]],i===1?hot:neon,4)}},1,.6+.4*e)},
 22(){txt('∩',510,301,188,hot);for(let i=1;i<=4;i++)orb(500,280,80+i*61+sin(a)*11,null,'#55eedd88',58+i*26);parts(30,(i,r,b)=>{let d=1-(p+b)%1;orb(500+cos(r*7)*391*d,280+sin(r*7)*228*d,4,neon)})},
 23(){for(let i=4;i>=0;i--)image(225+p*488-i*37,280+sin(a)*29,250,337,o.source,1/(1+i*2.5))},
 24(){parts(145,(i,r,b,d)=>{let f=(p*1.4+r)%1;at(280+b*440+sin(a+r*20)*30,475-350*f*(.4+d*.6),0,()=>glow(0,0,64*(1-f)+8,i%4?'#ff5718':'#ffe045'),1-f)})},
 25(){parts(44,(i,r,b,d)=>{let y=28+(b+p*(.8+.4*d))%1*502,x=70+r*860;orb(x,y,5+14*Math.abs(cos(a*2+i)),hot,cream,17);path([[x,y-6],[x,y+6]],'#af7119',3)})},
 26(){txt([...label].map((ch,i)=>i<p*label.length?ch:String.fromCharCode(65+Math.floor(rand(i+Math.floor(p*44))*26))).join(''),500,277,69,neon)},
 27(){parts(33,(i,r,b,d)=>{let x=94+812*r+sin(a+i)*17,y=524-(p*.8+d)%1*489,k=9+23*b;orb(x,y,k,'#6fcaf12a',neon);orb(x-k*.31,y-k*.4,3,cream)})},
 28(){at(500,414-274*e,e*P,()=>image(0,0,217,217));parts(25,(i,r,b)=>orb(100+800*r,508-(b+p)%1*464,3,neon))},
 29(){image(500,280,403-326*e,403-326*e)},
 30(){image(500,280,87+367*e,67+365*e)},
 31(){image(500,280,425,393,o.source,1-e*.97);parts(80,(i,r,b)=>orb(300+393*r,135+320*b,2+3*sin(P*p)**2,'#8cd8ee77'))},
 32(){image();parts(50,(i,r,b,d)=>{if(r>p)return;at(354+b*292,134+d*292,a/10+r,()=>{for(let j=0;j<6;j++)path([[0,0],[cos(P*j/3)*23,sin(P*j/3)*23]],'#c7faffbb',2)})})},
 33(){parts(66,(i,r,b,d)=>{let t=(p*.82+d*.3)%1;at(500+(b-.5)*475*t,443-t*342*r,0,()=>glow(0,0,32+72*t,'#b0cbd8'),1-t)})},
 34(){parts(102,(i,r,b,d)=>orb(500+(r-.5)*750*p,423-655*p*(1-p)*b,2+d*10*(1-p),'#d7b590b0'))},
 35(){parts(64,(i,r,b,d)=>{let x=(r+p*2)%1*1000,y=50+b*460;path([[x,y],[x+45+d*143,y]],i%3?neon:hot,1+3*d)})},
 36(){parts(153,(i,r,b,d)=>{let y=(b+p*1.7)%1*575,x=r*1050-80*y/560;path([[x,y],[x-5-5*d,y+18+d*28]],'#b5d4ff99',1.5)})},
 37(){parts(52,(i,r,b,d)=>glow((1000*r+p*210)%1000,90+b*167+sin(a+d*4)*18,50+d*136,i%4?'#4a6388':'#7f8ec9'));if(sin(19*a)>.91)path([[500,124],[458,267],[514,233],[429,455]],cream,5)},
 38(){for(let i=0;i<16;i++)at(500,280,.15*i+a,()=>orb(0,0,91+i*9,null,i%3?hot:neon,33+i*7),.38);orb(500,280,98,'#000312',cream)},
 39(){parts(12,(i,r,b,d)=>{let q=(b+p)%1,x=r*800+372-500*q,y=28+494*q;path([[x,y],[x+93,y-91]],'#ffe1b380',5);glow(x,y,34,hot);orb(x,y,5,cream)})},
 40(){let x=153+709*e;glow(x,175,242,'#fff3c3');path([[54,175],[963,175]],'#ffe3b8a6',2);for(let i=1;i<7;i++)orb(x+(497-x)*i*.41,175+i*39,6+i*5,'#e6d2a21f')},
 41(){image(500,387,248,196);parts(5,(i,r)=>path(Array.from({length:27},(_,j)=>[423+38*i+sin(j*.27+a+r*4)*14,291-j*6]),'#edf4ff77',4))},
 42(){c.save();c.filter='brightness(0)';image(490+203*e,303,236,357,o.source,.73);c.restore();image(490-e*101,279,236,357)},
 43(){image(330+sin(a)*25,286,289,337);c.save();c.translate(1000,0);c.scale(-1,1);image(330+sin(a)*25,286,289,337,o.source,.78);c.restore();path([[500,69],[500,495]],neon,5)},
 44(){card();image(500,278,409,228);parts(33,(i,r,b)=>orb(318+r*366,171+((p+b)%1)*202,2+sin(a+i),cream));path([[287+426*p,169],[287+426*p,392]],hot,2)},
 45(){parts(69,(i,r,b,d)=>orb(500+cos(r*7)*b*269*p,280+sin(r*7)*b*195*p,6+74*d*e,'#241035df'))},
 46(){let pts=Array.from({length:61},(_,i)=>[82+14*i,315+sin(i/19)*77]);path(pts,'#1c7584',11);pts.forEach(([x,y],i)=>orb(x,y,3,cream));glow(...pts[Math.floor(p*60)],72,hot)},
 47(){parts(86,(i,r,b,d)=>orb(500+(r-.5)*761*p,452-1121*p*(1-p)*b-70*p,2+d*7,i%2?neon:'#b6e6ff'));orb(500,452,180*p+9,null,neon,24*p+2)},
 48(){parts(94,(i,r,b,d)=>at(37+914*r,25+((p*.88+b)%1)*526,a*2+i,()=>box(-5,-10,10,20,2,[neon,hot,'#f7718c','#cbc9ff'][i%4])))}
 };
 const kd={
 1(){at(500,281,0,()=>{txt(sub,0,-64,26,hot);txt(label,0,9,73,cream);path([[-172,83],[172,83]],neon,5)},clamp(p*6),.89+e*.11)},
 2(){box(0,0,1000*e,560,0,'#291034dd');clip(0,0,1000*e,560,()=>{txt(o.label||'Bên kia biên giới…',500,249,49);txt(o.sub||'NỬA ĐÊM',500,327,33,'#e8a9ff')})},
 3(){at(80+32*e,421,0,()=>{box(0,-44,456,98,14,dark,neon);txt(o.label||'Claude',225,-8,34,cream,400);txt(o.sub||'Kỹ sư • Bình Minh',225,27,21,neon,400)},clamp(5*p))},
 4(){box(96,153,504,103,34,dark,neon);txt(o.label||'Ai đang giữ nhẫn?',348,205,30,cream,448);at(640,337,0,()=>{box(-258,-47,516,94,34,neon);txt(o.sub||'Cây cầu vừa nuốt rồi!',0,0,29,dark,455)},clamp(5*(p-.24)))},
 5(){box(218,52,564,456,18,cream);txt(o.label||'ĐƠN TÁCH HỘ',500,138,39,dark,481);txt(o.sub||'Người nộp đơn là Cầu Đồng Bộ',500,210,25,dark,458);for(let i=0;i<3;i++)path([[295,252+33*i],[706,252+33*i]],'#819097',2);at(635,397,-.25,()=>{orb(0,0,67,null,'#aa3432');txt('ĐÃ NHẬN',0,0,18,'#aa3432')},clamp(p*4-1))},
 6(){for(let k=0;k<2;k++){let x=274+k*451;image(x,254,428,324,k?o.after||o.source:o.source);txt(k?o.sub||'Nửa Đêm':o.label||'Bình Minh',x,447,35,k?hot:neon,398)}path([[500,83],[500,405]],cream,3)},
 7(){orb(500,274,175,dark,neon);txt(String(Math.ceil(num*(1-p))).padStart(2,'0'),500,276,132,hot,300);txt(o.sub||'GIÂY',500,388,20);c.beginPath();c.arc(500,274,155,-P/2,-P/2+2*P*(1-p));c.lineWidth=8;c.strokeStyle=hot;c.stroke()},
 8(){card();txt(o.label||'VÉ XUYÊN THỜI GIAN',500,218,31,cream,436);txt((o.value||50)+' '+(o.sub||'năm / lượt'),500,309,45,hot,424);path([[345,367],[655,367]],neon,5)},
 9(){card();txt(o.label||'BÌNH MINH',389,219,24,neon,196);txt(o.sub||'NỬA ĐÊM',613,219,24,hot,196);txt((o.value??2)+'   –   '+(o.right??1),500,322,90)},
 10(){box(85,392,830,97,24,'#051329df');let words=(o.label||'Tôi cũng muốn có nhà riêng mà.').split(' ');txt(words.join(' '),500,437,36,cream,779);path([[115,474],[115+768*p,474]],neon,3)},
 11(){image(500,274,742,456);at(542,395,-.09,()=>{box(-345,-48,690,96,5,hot);txt(o.label||'KHOAN! AI KÝ VẬY?',0,0,49,dark,651)},clamp(7*p))},
 12(){txt(o.label||'HẾT TẬP',500,237,83,hot);txt(o.sub||'Hẹn gặp ở đầu cầu!',500,347,32,cream);orb(500,113,13+sin(a)*4,neon)}
 };
 try{(id.startsWith('KD')?kd:fx)[n]()}finally{c.restore()}
}
root.Stage={paint}
})(typeof window==='undefined'?globalThis:window);

