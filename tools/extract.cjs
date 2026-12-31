// npm install --no-save @napi-rs/canvas@0.1.100
// node tools/extract.cjs DK45 output   OR   node tools/extract.cjs all output
const {createCanvas, loadImage}=require('@napi-rs/canvas'), fs=require('node:fs'),path=require('node:path'),tiles=require('../data/tiles.json');
async function run(){
 const id=process.argv[2],dir=process.argv[3]||'output',imgs={};
 const ids=id==='all'?Object.keys(tiles):[id];
 if(!ids.every(key=>Object.hasOwn(tiles,key)))throw Error('Chọn mã trong data/tiles.json hoặc dùng all');
 fs.mkdirSync(dir,{recursive:true});
 for(let key of ids){
   const {file,x,y,w,h}=tiles[key],img=imgs[file]??=await loadImage(path.join(__dirname,'..',file)),cv=createCanvas(w,h)
   cv.getContext('2d').drawImage(img,x,y,w,h,0,0,w,h);
   fs.writeFileSync(path.join(dir,key+'.png'),cv.toBuffer('image/png'),{flag:'wx'})
 }
 console.log('Đã xuất',ids.length,'mẫu')
}
run().catch(err=>{console.error(err.message);process.exitCode=1})
