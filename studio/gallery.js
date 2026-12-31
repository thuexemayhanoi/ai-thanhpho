'use strict';
const $=id=>document.getElementById(id);
const {items,episodes}=window.LibraryAI;
const links=new Map()
function url(p){
 if(!window.embedded?.[p])return p
 if(!links.has(p)){
  const [header,base]=window.embedded[p].split(',')
  const raw=atob(base),bytes=new Uint8Array(raw.length)
  for(let i=0;i<raw.length;i++)bytes[i]=raw.charCodeAt(i)
  links.set(p,URL.createObjectURL(new Blob([bytes],{type:header.slice(5,-7)})))
 }
 return links.get(p)
}
const categories={'Tất cả':[], 'Nhân vật':['NV','VT'],'Bối cảnh':['BM','NĐ','C0'],'Đạo cụ':['DC','DK','CT'],'Biểu cảm':['BC'],'Động tác':['CD'],'Kỹ xảo':['FX'],'Mẫu dựng':['KD'],'Tiếng động':['AT'],'Giọng Việt':['GT']};
const pilots={AI001:'Lời thề “có gì cũng chia đôi” vừa dứt, chiếc bánh cưới đã tách làm hai.',AI026:'Khách trả xe từ hôm qua. Ai thanh toán hai triệu năm bảo dưỡng?',AI225:'Cầu Đồng Bộ đòi tách hộ. Hóa ra cậu ấy chỉ muốn có bạn chơi cờ.'};
const mk=(tag,cl,text)=>{let o=document.createElement(tag);if(cl)o.className=cl;if(text!==undefined)o.textContent=text;return o};
function btn(parent,text,fn,cl){let el=mk('button',cl,text);el.onclick=fn;parent.append(el);return el}
function art(d,full=false){
 if(d.crop){
   let [x,y,w,h,W,H]=d.crop,z=mk('div','sprite');
   z.style.setProperty('--ratio',w+'/'+h);z.style.setProperty('--limit',Math.min(100,120*w/h)+'%');
   z.style.setProperty('--pos',100*x/(W-w)+'% '+100*y/(H-h)+'%');z.style.setProperty('--scale',100*W/w+'% '+100*H/h+'%');
   z.style.backgroundImage='url("'+url(d.file)+'")';z.setAttribute('role','img');z.setAttribute('aria-label',d.name);return z
 }
 let z=new Image();z.alt=d.name;z.decoding='async';z.loading=full?'eager':'lazy';z.src=url(d.file);return z
}
function controlLink(path,name,label){
 let link=mk('a',null,label);link.download=name;link.href=url(path);$('controls').append(link)
}
const byId=new Map(items.map(d=>[d.id,d]));
const first=['NV01','NV02','NV03','NV04','NV05','NV06','NV07','NV08','NV09','NV10','NV11','NV12','NV13','VT','BM','NĐ','C0','DK','DC','CT','BC','CD','FX','KD','AT','GT'];
const order=i=>first.findIndex(x=>i.startsWith(x))
items.sort((a,b)=>order(a.id)-order(b.id)||a.id.localeCompare(b.id));
let tab='Tất cả',shown=[],n=0,frame,playing=null,revision=0,coverId='AI001';
const current=()=>episodes[Number($('episode').value.slice(2))-1];
const plain=t=>t.trim().toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replaceAll('đ','d');
const cache=new Map()
async function source(id){
 let d=byId.get(id);if(!cache.has(id)){
  let img=art(d,true);cache.set(id,img.decode().then(()=>img))
 }
 return cache.get(id)
}
function setCover(id){
 coverId=id;$('cover').src=url('art/scenes/'+id+'.webp');$('cover').alt=pilots[id];$('intro').textContent=pilots[id];$('kicker').textContent='ẢNH PHÂN CẢNH  /  '+id;
 for(let b of $('featured').children)b.classList.toggle('on',b.dataset.id===id)
}
for(let id of Object.keys(pilots)){
 let b=btn($('featured'),id,()=>{setCover(id);$('query').value='';$('episode').value=id;tab='Tất cả';filter()});b.dataset.id=id
}
btn($('featured'),'Xem ảnh',()=>openItem({id:coverId,name:'Ảnh phân cảnh '+coverId,file:'art/scenes/'+coverId+'.webp',note:pilots[coverId],group:'Ảnh minh họa',size:'1672 × 941',episodes:[]}))
setCover(coverId)
const opt=(key,name)=>{let v=mk('option',null,name);v.value=key;$('episode').append(v)}
opt('','Tất cả 250 tập');for(let ep of episodes)opt(ep.id,ep.id+' · '+ep.name)
for(let name of Object.keys(categories)){
 let b=btn($('groups'),name,()=>{tab=name;filter()});b.dataset.group=name
}
function filter(){
 const q=plain($('query').value),ep=current(),ids=ep?new Set(ep.items):null,cat=categories[tab];
 shown=items.filter(d=>(!ids||ids.has(d.id))&&(!cat.length||cat.includes(d.id.slice(0,2)))&&(!q||plain(d.id+' '+d.name+' '+(d.line||'')).includes(q)));
 if(ep&&pilots[ep.id])setCover(ep.id)
 $('episodeInfo').textContent=ep?ep.name+'  ·  '+(ep.sceneCount?'8 phân cảnh':'Đề cương'):'';
 for(let b of $('groups').children)b.classList.toggle('on',b.dataset.group===tab)
 $('heading').textContent=tab==='Tất cả'?'Kho tài sản':tab;
 $('grid').replaceChildren();n=0;more();
}
const newCanvas=()=>{let c=mk('canvas');c.width=900;c.height=504;return c}
async function drawTools(d,canvas,big,token=0){
 let cd=d.id.startsWith('CD'),ctx=canvas.getContext('2d'),p=.57,paused=false,opts={},duration=cd?Pose.clips[d.id].sec:2.75,seek
 if(!cd){
  let duo=({FX10:['DC05','DK18'],FX05:['DK05','NV11'],FX13:['BM01','NĐ01'],KD06:['BM02','NĐ05'],FX41:['DK43','DK18'],FX43:['NV05','NV05'],FX42:['NV08','NV08'],FX44:['DK05','NV11'],FX23:['NV11','DK05'],FX46:['C01','C01'],FX28:['DC05','DK18'],KD11:['VT08','NV01']})[d.id]||['DK06','DK18'];
  // Use a single-image file for source layers loaded from disk.
  if(byId.get(duo[0]).crop)duo[0]='DC07'
  ;[opts.source,opts.after]=await Promise.all(duo.map(source))
 }
 if(big&&token!==revision)return;
 function draw(){
  ctx.clearRect(0,0,canvas.width,canvas.height);if(cd)Preview(ctx,d.id,p);else Stage.paint(ctx,d.id,p,opts)
 }
 draw();if(!big)return
 let controls=$('controls'),start=performance.now()
 const play=btn(controls,'Dừng',()=>{paused=!paused;play.textContent=paused?'Phát':'Dừng';start=performance.now()-p*duration*1000})
 seek=mk('input');seek.type='range';seek.min=0;seek.max=1000;seek.value=0;seek.setAttribute('aria-label','Vị trí phát');seek.oninput=()=>{paused=true;play.textContent='Phát';p=Number(seek.value)/1000;draw()};controls.append(seek);
 if(!cd){
   let color=mk('input');color.type='color';color.value='#57efd7';color.setAttribute('aria-label','Màu nhấn');color.oninput=()=>{opts.color=color.value;draw()};controls.append(color)
   if(d.id.startsWith('KD')||['FX26','FX01'].includes(d.id)){
    let label=mk('input');label.placeholder='Đổi dòng chữ…';label.maxLength=46;label.oninput=()=>{opts.label=label.value;draw()};controls.append(label)
   }
 }else $('extra').textContent=duration.toFixed(2)+' giây  ·  '+(Pose.clips[d.id].contact||'Mẫu khớp dùng chung')
 function tick(t){if(token!==revision)return;if(!paused){p=((t-start)/(duration*1000))%1;p=Math.max(0,p);seek.value=p*1000;draw()}frame=requestAnimationFrame(tick)}
 frame=requestAnimationFrame(tick)
}
function stop(){revision++;cancelAnimationFrame(frame);if(playing){playing.pause();playing=null}}
function openItem(d){
 stop();let token=revision;let display=$('display'),controls=$('controls');
 display.replaceChildren();controls.replaceChildren();$('extra').textContent='';$('code').textContent=[d.id,d.kind||d.group,d.score?d.score+'/10':'',d.size].filter(Boolean).join('   ·   ');$('title').textContent=d.name
 $('detail').textContent=[d.detail,d.note].filter(Boolean).join(' ');$('line').textContent=d.line?'“'+d.line+'”':''
 if(d.seconds){
   let audio=mk('audio');playing=audio;audio.controls=true;audio.src=url(d.file);display.append(audio);audio.play().catch(()=>{});controlLink(d.file,d.id+'.wav','Tải WAV')
 }else if(d.file.endsWith('js')){
   let c=newCanvas();display.append(c);drawTools(d,c,true,token).catch(showError)
 }else{
   display.append(art(d,true));
   if(!d.crop)controlLink(d.file,d.id+'.webp','Tải ảnh')
   else btn(controls,'Tải riêng '+d.id,async()=>{
    let img=new Image();img.src=url(d.file);await img.decode();let [x,y,w,h]=d.crop,c=mk('canvas');c.width=w;c.height=h;c.getContext('2d').drawImage(img,x,y,w,h,0,0,w,h);
    try{let a=mk('a');a.href=c.toDataURL('image/png');a.download=d.id+'.png';a.click()}catch{$('extra').textContent='Mở qua máy chủ cục bộ để tách ảnh. Có thể dùng tools/extract.cjs.';controlLink(d.file,d.id+'-board.webp','Tải cả bảng')}
   })
 }
 if(d.episodes.length)btn(controls,'Xem tập AI'+String(d.episodes[0]).padStart(3,'0'),()=>{$('modal').close();$('episode').value='AI'+String(d.episodes[0]).padStart(3,'0');$('query').value='';tab='Tất cả';filter()})
 $('modal').showModal()
}
function showError(e){console.error(e);$('extra').textContent='Không nạp được mẫu. Kiểm tra các tệp kèm theo.'}
function more(){
 let end=Math.min(n+36,shown.length)
 for(;n<end;n++){
  let d=shown[n],b=btn($('grid'),'',()=>openItem(d),'tile'),pic=mk('div','thumb');b.dataset.id=d.id;
  if(d.seconds){let w=mk('div','wave');w.append(mk('b',null,'▶'));let bars=Array.from({length:24},(_,i)=>{let h=7+Math.abs(Math.sin(i*2.5+Number(d.id.slice(2))))*31;return '<rect width="3" rx="1.5" x="'+5*i+'" y="'+(26-h/2)+'" height="'+h+'" fill="currentColor"/>'}).join('');w.insertAdjacentHTML('beforeend','<svg aria-hidden="true" viewBox="0 0 120 52">'+bars+'</svg>');w.append(mk('small',null,d.seconds.toFixed(2)+' giây'));pic.append(w)}
  else if(d.file.endsWith('js')){let c=newCanvas();c.width=390;c.height=219;pic.append(c);drawTools(d,c,false).catch(showError)}
  else pic.append(art(d))
  let cap=mk('div','caption'),meta=mk('div','meta',d.id);meta.append(mk('em',null,d.score+'/10'));cap.append(meta,mk('strong',null,d.name),mk('span','line',d.kind));b.append(pic,cap)
 }
 $('more').hidden=n>=shown.length;$('total').textContent=shown.length?'Đang xem '+n+' / '+shown.length+' mã':'Không tìm thấy mã phù hợp';
}
$('more').onclick=more;$('episode').onchange=filter;$('query').oninput=filter;$('clear').onclick=()=>{tab='Tất cả';$('episode').value='';$('query').value='';filter()}
$('close').onclick=()=>$('modal').close();$('modal').onclose=stop;
filter();
