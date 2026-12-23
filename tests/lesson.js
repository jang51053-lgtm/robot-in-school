// 중급(13~28): goes through every robot lesson with the on-screen tiles, then drives each mission
// with the buttons that were just made and checks that it is judged as cleared.
const fs=require('fs'),http=require('http'),path=require('path'),puppeteer=require('puppeteer');
const runDir=path.join(__dirname,'.run');
const types={'.html':'text/html','.js':'text/javascript','.mjs':'text/javascript','.wasm':'application/wasm','.json':'application/json','.zip':'application/zip'};
const server=http.createServer((rq,rs)=>{const t=path.join(runDir,decodeURIComponent(rq.url.split('?')[0]));
if(!t.startsWith(runDir)||!fs.existsSync(t)||fs.statSync(t).isDirectory())return rs.writeHead(404).end('no');
rs.writeHead(200,{'Content-Type':types[path.extname(t)]||'application/octet-stream'});fs.createReadStream(t).pipe(rs);});
const wait=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{await new Promise(r=>server.listen(8719,r));
const b=await puppeteer.launch({headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--use-gl=swiftshader','--enable-unsafe-swiftshader','--hide-scrollbars']});
const p=await b.newPage();const errs=[];let failed=0;
p.on('pageerror',e=>errs.push(e.message));
await p.setViewport({width:1440,height:900});
await p.goto('http://127.0.0.1:8719/index.html',{waitUntil:'load'});
await p.waitForSelector('#viewport canvas');
await p.waitForFunction(()=>$('pyStatus').textContent.includes('준비 완료'),{timeout:180000});
await p.evaluate(()=>titleActions.start());
const demo=await p.evaluate(()=>missions.slice(12,28).map(m=>{
 if(m.pilotDemo)return [m.id,m.pilotDemo.map(x=>typeof x==='string'?[x,null]:x)];
 const steps=[];const L=m.code.split('\n');const has=(lessonPlan[m.id]??[]).map(x=>x.label);
 const one=l=>{l=l.trim();let k;if(k=l.match(/robot\.move\((-?\d+)\)/)){let s=Math.abs(k[1])/250;while(s>0){steps.push([+k[1]<0?'뒤':'앞',Math.min(4,s)]);s-=4;}}
  else if(k=l.match(/turn\((-?\d+)\)/)){const n=+k[1];if(Math.abs(n)===180)steps.push(['오른쪽',null],['오른쪽',null]);else steps.push([n<0?'왼쪽':'오른쪽',null]);}
  else if(k=l.match(/grip\("(left|right)", (True|False)\)/)){const on=k[2]==='True';if(m.id===24){if(k[1]==='left')steps.push([on?'둘다 집기':'둘다 놓기',null]);}else steps.push([on?'집기':'놓기',null]);}
  else if(/interact|heading/.test(l))steps.push([has[0],null]);
  else if(/robot\.attach/.test(l))steps.push(['카트 연결',null]);else if(/detach/.test(l))steps.push(['카트 분리',null]);
  else if(/drive\(180/.test(l))steps.push(['천천히',1]);else if(/drive\(460/.test(l))steps.push(['곡선',4],['곡선',1]);};
 for(let i=0;i<L.length;i++){const f=L[i].match(/^(\s*)for _ in range\((\d+)\)/);if(f){for(let n=0;n<+f[2];n++)one(L[i+1]);i++;}else one(L[i]);}
 return [m.id,steps];}));
for(const [id,steps] of demo){
 await p.evaluate(i=>{startChosenStage(i)},id-1);
 if(await p.evaluate(()=>mission)!==id-1){failed++;console.log(id,'LOCKED');continue;}
 let guard=0;
 while(!(await p.evaluate(()=>lesson.driving))&&guard++<20){
  const k=await p.evaluate(()=>lessonStep().kind);
  if(k==='press')await p.evaluate(()=>lessonAdvance());
  else if(k==='try'){await p.evaluate(()=>{const st=lessonStep();const w=st.want??st.options.at(-1)[0];[...document.querySelectorAll('.lessonPicks button')][st.options.findIndex(o=>o[0]===w)].click();});
   await p.waitForFunction(()=>lesson.trying&&!pilot.making,{timeout:60000});
   for(let n=0;n<(await p.evaluate(()=>lessonStep().presses??1));n++){await p.evaluate(()=>{resetMap();return pilotGo(lessonNow().label,lessonStep().timed?1:null)});}
   const rd=await p.evaluate(()=>[lesson.ready,$('lessonSum').textContent]);if(!rd[0])console.log(id,'TRY NOT READY',rd);await p.click('#lessonGo');}
  else {await p.evaluate(()=>{const a=[...lessonFill(lessonStep().code,lessonNow(),lesson.picked).matchAll(/\[([^\]]*)\]/g)].map(m=>m[1]);for(const w of a)[...document.querySelectorAll('.lessonTiles button')].find(b=>b.textContent===w).click();});
   const was=await p.evaluate(()=>lesson.at+'.'+lesson.step);await p.click('#lessonGo');await wait(500);
   if(await p.evaluate(w=>!lesson.driving&&lesson.at+'.'+lesson.step===w,was)){console.log(id,'STUCK',await p.evaluate(()=>$('lessonSay').textContent));break;}}
 }
 await p.waitForFunction(()=>lesson.driving&&!pilot.making&&pilot.names.length,{timeout:30000}).catch(()=>console.log(id,'no buttons'));
 const res=await p.evaluate(async steps=>{const real=window.setTimeout;const miss=steps.filter(([n])=>!pilot.names.includes(n)).map(x=>x[0]);const o=playLabFrame;playLabFrame=async f=>{renderLabFrame(f)};for(const [n,s] of steps){if(lesson.won)break;await pilotGo(n,s);}playLabFrame=o;return {won:lesson.won,miss,note:$('pilotNote').textContent,read:$('pilotReadout').textContent,names:pilot.names.join(),done:completed.has(mission)}},steps);
 if(!res.won)failed++;
 console.log(id,res.won?'ok':'FAIL '+JSON.stringify(res));
}
console.log(errs.length?'PAGE ERRORS: '+errs.join(' | '):'no page errors');
await b.close();server.close();
process.exitCode=failed||errs.length?1:0;})();
