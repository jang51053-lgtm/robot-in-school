// 고급(29~52): the sensor bench. Mounts the sensor, checks that the starting values fail with a report,
// then sets working values and checks that the mission is cleared. The working values live only here.
const fs=require('fs'),http=require('http'),path=require('path'),puppeteer=require('puppeteer');
const runDir=path.join(__dirname,'.run'),shots=process.argv[2];
const types={'.html':'text/html','.js':'text/javascript','.mjs':'text/javascript','.wasm':'application/wasm','.json':'application/json','.zip':'application/zip'};
const server=http.createServer((rq,rs)=>{const t=path.join(runDir,decodeURIComponent(rq.url.split('?')[0]));
if(!t.startsWith(runDir)||!fs.existsSync(t)||fs.statSync(t).isDirectory())return rs.writeHead(404).end('no');
rs.writeHead(200,{'Content-Type':types[path.extname(t)]||'application/octet-stream'});fs.createReadStream(t).pipe(rs);});
const fixes={
 29:{first:{},then:{near:80}},
 30:{first:{op:' > '},then:{near:300,step:250}},
 31:{first:{who:' is not None'},then:{ms:3000}},
 32:{first:{who:' is not None'},then:{n:5}},
 34:{first:{who:' is not None',wait:' is not None'},then:{side:420}},
 35:{first:{who:' is not None'},then:{n:2,step:650}},
 38:{first:{op:' != ',color:'green'},then:{step:50}},
 39:{first:{op:' < '},then:{low:50}},
 42:{first:{read:'camera.read',what:'place',way:'-90'},then:{n:4}},
 46:{first:{a:'training',b:'observe'},then:{n:7}},
 47:{first:{a:'observe',b:'training'},then:{a:'training',b:'observe'}}
};
(async()=>{await new Promise(r=>server.listen(8721,r));
const b=await puppeteer.launch({headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--use-gl=swiftshader','--enable-unsafe-swiftshader','--hide-scrollbars']});
const p=await b.newPage(),errs=[];let failed=0;
p.on('pageerror',e=>errs.push(e.message));
await p.setViewport({width:1440,height:900});
await p.goto('http://127.0.0.1:8721/index.html',{waitUntil:'load'});
await p.waitForSelector('#viewport canvas');
await p.waitForFunction(()=>$('pyStatus').textContent.includes('준비 완료'),{timeout:180000});
await p.evaluate(()=>{if(!developerMode)toggleDeveloperMode();titleActions.start();window.quick=playLabFrame;});
const shot=async n=>{if(shots)await p.screenshot({path:path.join(shots,n+'.png')});};
const set=values=>p.evaluate(values=>{for(const [id,v] of Object.entries(values)){
 const range=document.querySelector('#benchStage input[data-slot="'+id+'"]');
 if(range){range.value=v;range.dispatchEvent(new Event('input'));}
 else [...document.querySelectorAll('#benchStage button[data-slot="'+id+'"]')].find(x=>x.dataset.value===v).click();}},values);
const run=()=>p.evaluate(async()=>{playLabFrame=async f=>{renderLabFrame(f)};makeSpeechQueue;const speak=playSpeech;playSpeech=async()=>{};$('benchGo').click();
 await new Promise(r=>setTimeout(r,50));while(running)await new Promise(r=>setTimeout(r,30));playLabFrame=window.quick;playSpeech=speak;
 return {won:bench.won,step:bench.step,say:$('benchSay').textContent};});
for(const id of [29,30,31,32,34,35,36,38,39,42,43,44,45,46,47,48,49,50,51,52]){
 await p.evaluate(i=>enterMission(i),id-1);await new Promise(r=>setTimeout(r,250));
 const bad=[];
 const mount=await p.evaluate(()=>{const need=bench.plan.need,wrong=Object.keys(benchSensors).find(k=>!need.includes(k)),card=k=>document.querySelector('#bench [data-sensor="'+k+'"]');
  const locked=$('benchGo').disabled;card(wrong).click();const refused=bench.on.size===0;for(const k of need)card(k).click();return {locked,refused,ready:!$('benchGo').disabled};});
 if(!mount.locked||!mount.refused||!mount.ready)bad.push('mount '+JSON.stringify(mount));
 if(id===29||id===48)await shot('b'+id+'_mount');
 await p.click('#benchGo');
 if(!fixes[id]){
  const outline=await p.evaluate(()=>({closed:!bench.open&&$('bench').hidden,lines:$('code').value.split('\n').filter(l=>l.startsWith('#')).length}));
  if(!outline.closed||outline.lines<2)bad.push('outline '+JSON.stringify(outline));
  if(id===48)await shot('b48_outline');
 }else{
  await set(fixes[id].first);
  if(id===29||id===34)await shot('b'+id+'_code');
  const one=await run();
  if(one.won||one.step!=='fix')bad.push('starting values do not fail');
  await shot('b'+id+'_fail');
  await set(fixes[id].then);
  const two=await run();
  if(!two.won)bad.push('not cleared: '+two.say);
  if(id===29)await shot('b29_won');
  console.log(id,'|',one.say.replace(/\n/g,' / '),'|',two.won?'cleared':two.say);
 }
 if(bad.length)failed++;console.log(id,bad.length?'FAIL '+bad.join(' | '):'ok');
}
// The editor must not show the answer in grey behind the bench.
const ghost=await p.evaluate(()=>{enterMission(28);benchClose();$('code').value='';updateNums();return $('ghostCode').hidden;});
if(!ghost)failed++;console.log('no answer in the editor',ghost?'ok':'FAIL');
await p.evaluate(()=>{enterMission(30);});
// Leaving in the middle of a run and coming back keeps the sensors and the values.
const back=await p.evaluate(async()=>{enterMission(28);const kept=bench.on.has('distance')&&bench.values.near===80;enterMission(30);enterMission(0);return kept&&!bench.open&&$('bench').hidden;});
if(!back)failed++;console.log('keeps values',back?'ok':'FAIL');
for(const [w,h] of [[1440,900],[1366,700],[1180,820],[1024,768]]){
 await p.setViewport({width:w,height:h});await new Promise(r=>setTimeout(r,300));
 for(const id of [30,34]){
  const fit=await p.evaluate(i=>{enterMission(i);const foot=$('benchGo').getBoundingClientRect(),stage=$('benchStage');
   return {foot:foot.bottom<=innerHeight+1&&foot.right<=innerWidth+1,page:document.documentElement.scrollHeight-innerHeight,scroll:stage.scrollHeight-stage.clientHeight,wide:stage.scrollWidth-stage.clientWidth,room:stage.clientHeight};},id-1);
  const ok=fit.foot&&fit.page<=1&&fit.wide<=0&&fit.room>150;if(!ok)failed++;console.log('fit',w+'x'+h,id,ok?'ok':'FAIL',JSON.stringify(fit));
  await shot('fit'+id+'_'+w);
 }
}
console.log(errs.length?'PAGE ERRORS: '+errs.join(' | '):'no page errors');
await b.close();server.close();process.exitCode=failed||errs.length?1:0;})();
