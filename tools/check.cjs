/* Run in repository root. Requires Node and @napi-rs/canvas. */
const {createCanvas,loadImage}=require('@napi-rs/canvas'),fs=require('fs'),assert=require('node:assert/strict'),sha=bytes=>require('node:crypto').createHash('sha256').update(bytes).digest('hex');
for(const lib of ['motion','effects','face','preview'])require('../studio/'+lib+'.js')
const read=p=>JSON.parse(fs.readFileSync('data/'+p+'.json'))
async function main(){
 const samples={},textures={},assets=read('assets'),tiles=read('tiles'),hashes=new Set(),mosaic=createCanvas(6*205,10*116),poses=createCanvas(8*168,9*107);
 const seen=new Set()
 for(let d of assets){
   let id=d.id,cut=tiles[id],path=cut?.file||['cast','sets','props'].map(f=>'art/'+f+'/'+id+'.webp').find(f=>fs.existsSync(f))
   if(!path)continue;
   let img=textures[path]??=await loadImage(path)
   let {x,y,w,h}=cut||{x:0,y:0,w:img.width,h:img.height}
   if(cut){assert.equal(cut.W,img.width);assert.equal(cut.H,img.height)}
   assert(w>=185&&h>=180&&x>=0&&y>=0&&x+w<=img.width&&y+h<=img.height,id)
   let b=createCanvas(w,h),ctx=b.getContext('2d');ctx.drawImage(img,x,y,w,h,0,0,w,h)
   let bytes=ctx.getImageData(0,0,w,h).data,hash=sha(bytes);assert(!hashes.has(hash),id);hashes.add(hash)
   let lit=0,edge=0;for(let i=0;i<w*h;i+=2){let light=(bytes[4*i]+bytes[4*i+1]+bytes[4*i+2])>300;if(light){lit++;if(i%w<2||i%w>=w-2||i<2*w||i>=w*(h-2))edge++}}
   assert(lit>.009*w*h,id);samples[id]={path,w,h,hash,edge};if(id.startsWith('BC')){let face=Object.values(Face(id));assert.equal(face.length,13);assert(face.every(v=>Number.isFinite(v)&&Math.abs(v)<=1));assert(!seen.has(face.join()));seen.add(face.join())}
 }
 const source=await loadImage('art/props/DK06.webp'),after=await loadImage('art/props/DK18.webp'),second=await loadImage('art/props/DC05.webp');
 for(let id of assets.map(x=>x.id).sort().filter(x=>/^(CD|FX|KD)/.test(x))){
  let n=Number(id.slice(2)),motion=id.startsWith('CD'),kd=id.startsWith('KD'),c=motion?Pose.clips[id]:null;
  let frames=[],vary=new Set(),i=kd?48+n-1:n-1
  if(motion){
   for(let j=0;j<=100;j++){
    let v=Pose.sample(id,c.sec*j/100);assert(Object.values(v).every(Number.isFinite))
    for(let scale of [.83,1.04])if(c.rig==='human'){
     const b=Pose.joints(v,scale);assert(Object.values(b).flat().every(Number.isFinite))
     for(let s of ['L','R'])for(let [p,q,l] of [['elbow','hand',24],['shoulder','elbow',26],['knee','heel',30]]){
      let [x,y]=b[p+s],[X,Y]=b[q+s];assert(Math.abs(Math.hypot(x-X,y-Y)-scale*l)<1e-5)
     }
    }
   }
  }
  for(let [w,h] of [[360,202],[180,320]]){
   let cv=createCanvas(w,h),ctx=cv.getContext('2d')
   for(let t of [.03,.2,.42,.55,.72,.95]){
    ctx.clearRect(0,0,w,h)
    if(motion)Preview(ctx,id,t,h>w?.83:1)
    else Stage.paint(ctx,id,t,{source:n===10?second:source,after,color:h>w?'#bb74ff':'#59e3d6',label:h>w?'Chào hai thành phố!':undefined})
    let data=ctx.getImageData(0,0,w,h).data,hash=sha(data);frames.push(hash);if(w>h)vary.add(hash)
    if(t===.55&&w>h){
     let sheet=motion?poses:mosaic,cc=sheet.getContext('2d'),cols=motion?8:6,dw=sheet.width/cols,dh=motion?107:116,x=i%cols*dw,y=Math.floor(i/cols)*dh;
     cc.fillStyle='#122039';cc.fillRect(x+1,y+1,dw-2,dh-2);cc.drawImage(cv,x,y,dw,dh);cc.font='11px sans-serif';cc.fillStyle='#eeeecc';cc.fillText(id,x+4,y+13)
    }
   }
  }
  const hash=sha(frames.join(''));assert(!hashes.has(hash),'trùng '+id);hashes.add(hash)
  if(vary.size<2)console.log('Fixed layout',id)
  if(!kd)assert(vary.size>=2,id)
  samples[id]={hash,vary:vary.size}
 }
 if(process.argv[2]){let dir=process.argv[2];fs.mkdirSync(dir,{recursive:true});for(let [name,s] of Object.entries({poses,mosaic}))fs.writeFileSync(dir+'/'+name+'.png',s.toBuffer('image/png'));fs.writeFileSync(dir+'/qa.json',JSON.stringify(samples))}
 console.log('Validated',Object.keys(samples).length,'visual / motion / effects / templates',hashes.size,'unique')
 console.log('Check tile margins',Object.entries(samples).filter(([k,d])=>d.edge>8&&tiles[k]).map(([k,d])=>k+'/'+d.edge).join(' '))
 assert.equal(hashes.size,475)
}
main().catch(e=>{console.error(e);process.exitCode=1})
