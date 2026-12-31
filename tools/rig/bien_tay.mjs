/* Đo xem mỗi cánh tay xoay được bao xa trước khi lớp ảnh bị kéo rách, rồi ghi giới hạn vào rig.json (trường "bien", tính bằng độ).
   node tools/rig/bien_tay.mjs [mã,mã…]     Chạy sau tools/rig/build.py. */
import{open,ROOT}from'../qa/browser.mjs';import fs from'node:fs';
const ds=process.argv[2]?.split(',')||fs.readdirSync(ROOT+'/rig').filter(d=>/^(NV|VT)/.test(d)),S=await open('studio/ban-thu.html',[200,200]);await S.pg.addScriptTag({url:'/tools/qa/keo-tay.js'});
for(const id of ds){const f=`${ROOT}/rig/${id}/rig.json`,r=JSON.parse(fs.readFileSync(f));if(r.loai!=='nguoi')continue;const o=await S.pg.evaluate(id=>KeoTay.gioiHan(id),id);r.bien={R:o.R.bien,L:o.L.bien};fs.writeFileSync(f,JSON.stringify(r));console.log(id,'R',o.R.bien,o.R.do.join(' '),'| L',o.L.bien,o.L.do.join(' '))}
await S.close();
