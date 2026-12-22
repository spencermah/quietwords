const {chromium}=require('playwright');const http=require('http'),fs=require('fs');
const D=__dirname+'/dist';const srv=http.createServer((q,r)=>{const f=D+(q.url==='/'?'/index.html':q.url.split('?')[0]);if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':f.endsWith('html')?'text/html':f.endsWith('js')?'text/javascript':f.endsWith('png')?'image/png':'application/json'});r.end(fs.readFileSync(f))}).listen(0);
fs.mkdirSync(__dirname+'/screenshots',{recursive:true});process.chdir(__dirname);const assert=require('assert');
(async()=>{const b=await chromium.launch();const U='http://localhost:'+srv.address().port+'/';
{const p=await b.newPage({viewport:{width:512,height:512}});await p.goto('file://'+__dirname+'/icon.html');await p.screenshot({path:D+'/icon.png'});await p.close()}
const mk=async(w,h,lv)=>{const c=await b.newContext({viewport:{width:w,height:h},deviceScaleFactor:1,hasTouch:true});const p=await c.newPage();p.errs=[];p.on('pageerror',e=>p.errs.push(e.message));p.on('console',m=>m.type()==='error'&&p.errs.push(m.text()));
 if(lv!=null)await p.addInitScript(l=>{if(!localStorage['quiet-words-v1'])localStorage['quiet-words-v1']=JSON.stringify({level:l,sound:false})},lv);await p.goto(U);return p};
const st=p=>p.evaluate(()=>JSON.parse(localStorage['quiet-words-v1']||'{}'));
const pos=(p,w)=>p.evaluate(w=>{const u=[];const L=[...document.querySelectorAll('.ltr')];return [...w].map(ch=>{const i=L.findIndex((e,i)=>e.textContent.toLowerCase()===ch&&!u.includes(i));u.push(i);const r=document.getElementById('wheel').getBoundingClientRect();return [r.left+parseFloat(L[i].style.left)/100*r.width,r.top+parseFloat(L[i].style.top)/100*r.height]})},w);
const swipe=async(p,w)=>{const q=await pos(p,w);await p.mouse.move(...q[0]);await p.mouse.down();for(const a of q.slice(1))await p.mouse.move(...a);await p.mouse.up()};
const words=(p,n)=>p.evaluate(n=>LEVELS[n%LEVELS.length].split(';')[1].split(',').map(t=>t.slice(0,-3)),n);
const job={
 async play(){const p=await mk(820,1180);
  for(let n=0;n<3;n++){for(const w of await words(p,n)){if((await st(p)).found?.includes(w))continue;await swipe(p,w);assert((await st(p)).found.includes(w),w+' '+n)}
   await p.waitForSelector('#done:not([hidden])');if(n==0)await p.screenshot({path:'screenshots/s_done.png'});await p.click('#next');assert.equal((await st(p)).level,n+1)}
  // reload keeps place
  const w3=await words(p,3);await swipe(p,w3[0]);await p.reload();assert((await st(p)).found.includes(w3[0]));assert(await p.locator('.cell.on').count()===w3[0].length);
  // repeat + wrong + extra
  await swipe(p,w3[0]);assert.equal(await p.textContent('#word'),'Already found');
  const ex=await p.evaluate(()=>LEVELS[3].split(';')[2].split(',')[0]);await swipe(p,ex);assert((await p.textContent('#word')).includes('extra'));
  // hints alone finish a puzzle
  for(let k=0;k<60&&await p.isHidden('#done');k++){await p.click('#hint',{timeout:2000}).catch(()=>{});if(await p.locator('.cell:empty').count()===0)await p.waitForTimeout(1500)}
  assert(await p.isVisible('#done'));await p.click('#next');assert.equal((await st(p)).level,4);
  assert.deepEqual(p.errs,[]);console.log('play ok')},
 async taps(){const p=await mk(820,1180,20);for(const w of await words(p,20)){if((await st(p)).found?.includes(w))continue;const q=await pos(p,w);for(const a of q)await p.touchscreen.tap(...a);
   if(!(await st(p)).found?.includes(w)){await p.screenshot({path:'screenshots/s_tap.png'});await p.click('#enter')}assert((await st(p)).found.includes(w),w)}
  await p.waitForSelector('#done:not([hidden])');await p.click('#next');
  const q=await pos(p,(await words(p,21))[0]);await p.touchscreen.tap(...q[0]);await p.touchscreen.tap(...q[1]);await p.touchscreen.tap(...q[1]);assert.equal((await p.textContent('#word')).length,1);await p.click('#clear');assert.equal(await p.textContent('#word'),'');
  assert.deepEqual(p.errs,[]);console.log('taps ok')},
 async family(){const p=await mk(820,1180,2);await p.click('#menu');await p.click('#hold');assert(await p.isHidden('#family'));const r=await p.locator('#hold').boundingBox();await p.mouse.move(r.x+50,r.y+20);await p.mouse.down();await p.waitForTimeout(2200);await p.mouse.up();await p.fill('#name','Sample');await p.fill('#jump','1001');await p.screenshot({path:'screenshots/s_opts.png'});await p.click('#save');assert.equal((await st(p)).level,1000);assert.equal(await p.textContent('#title'),'Puzzle 1001');assert.deepEqual(p.errs,[]);console.log('family ok')},
 async fit(){let min=[1e9];for(const [w,h] of [[744,1133],[820,1180],[1024,1366],[1133,744],[1180,820],[1366,1024],[390,760]]){const p=await mk(w,h,0);const r=await p.evaluate(()=>{const out=[];let m=1e9,ml=0;for(let n=0;n<LEVELS.length;n+=1){const a=LEVELS[n].split(';')[1].split(',');let c=0,r=0;for(const t of a){const L=t.length-3,[x,y,d]=[...t.slice(-3)].map(Number);c=Math.max(c,d?x+1:x+L);r=Math.max(r,d?y+L:y+1)}const b=document.getElementById('board');const s=Math.min(b.clientWidth/c,b.clientHeight/r,92);if(s<m){m=s;ml=n}}
   const R=i=>document.getElementById(i).getBoundingClientRect();return{m:Math.round(m),ml,wheel:Math.round(R('wheel').width),bottom:Math.round(R('play').bottom),hintR:Math.round(R('hint').right),scroll:document.documentElement.scrollWidth}});console.log(w,h,JSON.stringify(r));await p.close()}},
 async shots(){const Z=[[820,1180,0],[820,1180,7],[820,1180,12],[820,1180,17],[1180,820,22],[1180,820,27],[1180,820,32],[820,1180,37],[390,760,60]];await Promise.all(Z.map(async([w,h,l],i)=>{const p=await mk(w,h,l);const ws=await words(p,l);await swipe(p,ws[0]);await swipe(p,ws[1]);await p.waitForTimeout(1700);await p.click('#hint');if(i%2){const q=await pos(p,ws[0]);await p.mouse.move(...q[0]);await p.mouse.down();for(const a of q.slice(1,4))await p.mouse.move(...a)}await p.waitForTimeout(700);await p.screenshot({path:`screenshots/s${i}.png`});assert.deepEqual(p.errs,[])}))}
,async offline(){const p=await mk(820,1180);await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForTimeout(500);await p.reload();await p.context().setOffline(true);await p.reload();assert.equal(await p.textContent('#title'),'Puzzle 1');assert(await p.locator('.cell').count()>5);console.log('offline ok')}
};
const r=await Promise.allSettled(Object.values(job).map(f=>f()));r.forEach((x,i)=>x.status=='rejected'&&(process.exitCode=1,console.log('FAIL',Object.keys(job)[i],x.reason.message.slice(0,500))));
await b.close();srv.close()})();
