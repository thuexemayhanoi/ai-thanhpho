/* Mở Chrome không giao diện (SwiftShader, chỉ CPU) với máy chủ tĩnh trên máy. */
import http from 'node:http';import fs from 'node:fs';import path from 'node:path';import{createRequire}from'node:module';import{fileURLToPath}from'node:url';
export const ROOT=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..');
const T={'.html':'text/html','.js':'text/javascript','.json':'application/json','.webp':'image/webp','.wav':'audio/wav','.css':'text/css'};
export async function open(page='studio/ban-thu.html',size=[540,960]){const req=createRequire(import.meta.url);let pw;for(const p of['playwright','/opt/npm-tools/node_modules/playwright','playwright-core'])try{pw=req(p);break}catch{}
 const srv=http.createServer((q,s)=>{const f=path.join(ROOT,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{if(e){s.writeHead(404);return s.end()}s.writeHead(200,{'content-type':T[path.extname(f)]||'application/octet-stream'});s.end(d)})});await new Promise(r=>srv.listen(0,'127.0.0.1',r));
 const exe=['/usr/bin/google-chrome','/usr/bin/chromium'].find(f=>fs.existsSync(f));const b=await pw.chromium.launch({executablePath:exe,args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox']});
 const pg=await b.newPage({viewport:{width:size[0],height:size[1]}}),errors=[];pg.on('pageerror',e=>errors.push(String(e)));pg.on('console',m=>{if(m.type()==='error'&&!/favicon/.test(m.text()+m.location().url))errors.push(m.text()+' '+m.location().url)});
 await pg.goto(`http://127.0.0.1:${srv.address().port}/${page}`);await pg.waitForFunction('window.ready===true',null,{timeout:120000});return{pg,errors,close:async()=>{await b.close();srv.close()}}}
export const save=(u,f)=>fs.writeFileSync(f,Buffer.from(u.split(',')[1],'base64'));
