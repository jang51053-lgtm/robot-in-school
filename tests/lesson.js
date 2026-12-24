// 중급(13~28): walks through the explained lessons of 13~15, then clears every mission with the buttons.
// From 16 the sticks of the 3D controller are held in 0.1 s slices, exactly as in the game.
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
  else if(k=l.match(/drive\(180, 180, (\d+)\)/))steps.push(['천천히',k[1]*2/1000]);else if(/drive\(460/.test(l))steps.push(['곡선',4],['곡선',1]);};
 for(let i=0;i<L.length;i++){const f=L[i].match(/^(\s*)for _ in range\((\d+)\)/);if(f){for(let n=0;n<+f[2];n++)one(L[i+1]);i++;}else one(L[i]);}
 return [m.id,steps];}));
for(const [id,steps] of demo){
 await p.evaluate(i=>{startChosenStage(i)},id-1);
 if(await p.evaluate(()=>mission)!==id-1){failed++;console.log(id,'LOCKED');continue;}
 const remoteOn=id>=16;
 if(remoteOn){
  await p.waitForFunction(()=>remote.on&&!pilot.making&&pilot.names.length,{timeout:30000}).catch(()=>console.log(id,'no controller'));
  await p.evaluate(()=>{$('remoteCard').hidden=true;});
 }else{
  let guard=0;
  while(!(await p.evaluate(()=>lesson.driving))&&guard++<20){
   const at=await p.evaluate(()=>[lesson.at,lesson.step,lessonStep().kind,Boolean(lessonStep().run),Boolean(lessonNow().timed)]);
   if(at[2]==='press')for(const ms of [300,900]){const r=await p.evaluate(()=>{const b=document.querySelector('.lessonPad').getBoundingClientRect();return [b.x+b.width/2,b.y+b.height/2]});await p.mouse.move(...r);await p.mouse.down();await wait(ms);await p.mouse.up();}
   if(at[3]){
    await p.waitForFunction(()=>lesson.trying&&!pilot.making,{timeout:60000});
    await p.evaluate(async timed=>{const label=lessonNow().label;if(!timed)return pilotGo(label);setTimeout(()=>pilotRelease(label),900);await pilotHold(label);},at[4]);
    const sum=await p.evaluate(()=>$('lessonSum').textContent);if(at[4]&&(sum=>{const [,sec,mm]=sum.match(/([\d.]+)초.*?(\d+)mm$/)??[];return !sec||Math.abs(sec*250-mm)>.6;})(sum)){failed++;console.log(id,'WRONG SUM',sum);}
    if(/그대로/.test(sum)&&!/집기|놓기/.test(await p.evaluate(()=>lessonNow().label))){failed++;console.log(id,'NOTHING MOVED',sum);}
   }
   if(await p.evaluate(()=>$('lessonGo').disabled)){failed++;console.log(id,'STUCK',at);break;}
   await p.click('#lessonGo');
  }
  await p.waitForFunction(()=>lesson.driving&&!pilot.making&&pilot.names.length,{timeout:30000}).catch(()=>console.log(id,'no buttons'));
 }
 const res=await p.evaluate(async([steps,remoteOn])=>{
  const miss=steps.filter(([n])=>!pilot.names.includes(n)).map(x=>x[0]),play=playLabFrame,glide=remoteGlide;
  const won=()=>remoteOn?remote.won:lesson.won;
  playLabFrame=async f=>{renderLabFrame(f)};
  let left=0;remoteGlide=async(a,f)=>{renderLabFrame(f);if(--left<=0)pilot.held=null;};
  for(const [n,s] of steps){if(won())break;if(s){left=Math.round(s*10);await pilotHold(n);}else await pilotGo(n);}
  playLabFrame=play;remoteGlide=glide;
  return {won:won(),miss,note:$('pilotNote').textContent,read:$('pilotReadout').textContent,names:pilot.names.join(),at:[labFrame.x,labFrame.y,labFrame.heading],done:completed.has(mission)};
 },[steps,remoteOn]);
 if(!res.won)failed++;
 console.log(id,res.won?'ok':'FAIL '+JSON.stringify(res));
}
// The robot moves while the button is still down, also when another button takes over.
{await p.evaluate(()=>enterMission(16));await p.waitForFunction(()=>remote.on&&!pilot.making&&pilot.names.length,{timeout:60000});
 const feel=await p.evaluate(async()=>{
  const main=renderer.render,eye=cameraRenderer.render;renderer.render=cameraRenderer.render=()=>{};
  await new Promise(r=>setTimeout(r,300));talkClose();$('remoteCard').hidden=true;$('pilotReset').onclick();
  const at=()=>[labRobot.position.x,labRobot.position.z,labRobot.rotation.y].join(),wait=ms=>new Promise(r=>setTimeout(r,ms));
  const moved=async press=>{const old=at(),t=performance.now();press();while(at()===old&&performance.now()-t<2000)await new Promise(requestAnimationFrame);return Math.round(performance.now()-t);};
  const go=await moved(()=>pilotStart('뒤')),held=pilot.held==='뒤';await wait(300);
  const turnFrom=labRobot.rotation.y,t=performance.now();pilotStart('왼쪽');while(labRobot.rotation.y===turnFrom&&performance.now()-t<2000)await new Promise(requestAnimationFrame);
  const turn=Math.round(performance.now()-t);await wait(800);const on=pilot.held==='뒤'||$('pilotNote').textContent;pilotRelease('뒤');await wait(400);
  renderer.render=main;cameraRenderer.render=eye;return {go,held,turn,on,idle:!pilot.busy};});
 const ok=feel.go<200&&feel.held&&feel.turn<400&&feel.on===true&&feel.idle;if(!ok)failed++;console.log('moves at once',ok?'ok':'FAIL',JSON.stringify(feel));}
// Nothing sways on its own while a controller is out: the view stays put until a button is pressed.
{const drift=await p.evaluate(async()=>{const o=[];
  const eye=()=>{labRobot.updateMatrixWorld(true);return [...cameraAnchor.matrixWorld.elements,...Object.values(labArms).map(a=>a.arm.rotation.x)];};
  const watch=async ms=>{const from=eye();let most=0;const end=performance.now()+ms;while(performance.now()<end){await new Promise(requestAnimationFrame);most=Math.max(most,...eye().map((v,i)=>Math.abs(v-from[i])));}return +most.toFixed(4);};
  pilotHalt();await new Promise(r=>setTimeout(r,800));o.push(await watch(2500));playGesture('cheer',900);o.push(await watch(900));return o;});
 const ok=drift.every(v=>v<.0005);if(!ok)failed++;console.log('stands still',ok?'ok':'FAIL',drift.join());}
// Editing the controller in the middle of a mission keeps the robot and its load, and the change lasts.
{await p.evaluate(()=>enterMission(24));await p.waitForFunction(()=>remote.on&&!pilot.making&&pilot.names.length,{timeout:60000});
 const edit=await p.evaluate(async()=>{
  talkClose();$('remoteCard').hidden=true;const play=playLabFrame,glide=remoteGlide;playLabFrame=async f=>{renderLabFrame(f)};
  await pilotGo('집기');await pilotGo('왼쪽');
  const at=()=>JSON.stringify([labFrame.x,labFrame.y,labFrame.heading,labFrame.held,labFrame.boxes]),before=at();
  const pick=name=>[...document.querySelectorAll('.kitPick')].find(b=>b.textContent===name).click();
  $('remoteEdit').click();pick('앞');const r=document.querySelector('.kitTune input');r.value=500;r.dispatchEvent(new Event('input'));
  pick('인사');const w=document.querySelector('.kitText input');w.value='비켜 주세요';w.dispatchEvent(new Event('input'));
  $('kitSave').click();const same=at()===before&&!kit.open,y=labFrame.y;
  let left=3;remoteGlide=async(a,f)=>{renderLabFrame(f);if(--left<=0)pilot.held=null;};await pilotHold('앞');
  const far=Math.round(y-labFrame.y);await pilotGo('인사');const said=$('pilotReadout').textContent;
  // A mistake is shown and changes nothing on the controller.
  $('remoteEdit').click();document.querySelector('.kitNew').click();const c=$('kitCode');c.value='def 내동작1():\n    print("짠"';c.dispatchEvent(new Event('input'));$('kitSave').click();
  const caught=kit.open&&Boolean($('kitNote').textContent);kitClose();playLabFrame=play;remoteGlide=glide;
  return {same,far,said,caught,fits:remoteActs().length};});
 await p.evaluate(()=>enterMission(25));await p.waitForFunction(()=>remote.on&&!pilot.making&&pilot.names.length,{timeout:60000});
 const kept=await p.evaluate(()=>{talkClose();const b=readButtons(pilotSaved());return b.get('앞').includes('500')&&b.get('인사').includes('비켜')&&b.has('천천히')&&b.has('곡선');});
 const ok=edit.same&&edit.far===150&&edit.said.includes('비켜 주세요')&&edit.caught&&edit.fits===8&&kept;if(!ok)failed++;console.log('controller editing',ok?'ok':'FAIL',JSON.stringify({...edit,kept}));
 await p.evaluate(()=>{for(const key of Object.keys(localStorage))if(/myController|mySlots/.test(key))localStorage.removeItem(key);});}
// People stay on open floor along their whole route, and everyone who talks is in that mission.
for(let i=15;i<28;i++){await p.evaluate(i=>enterMission(i),i);await wait(300);
const bad=await p.evaluate(()=>{const id=schoolMission().id,bad=[];
const ok=(x,y)=>folkFits(x,y)||(folkFits(x-130,y)&&folkFits(x+130,y))||(folkFits(x,y-130)&&folkFits(x,y+130));
for(const r of schoolRounds[id]){const pts=r.path??[r.at,...r.then??[]];for(let k=0;k<pts.length;k++){const [a,b]=[pts[k],pts[k+1]??pts[k]];if(!folkFits(...a))bad.push(r.who+' point '+a);const n=Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1])/40)||1;for(let j=0;j<=n;j++){const x=a[0]+(b[0]-a[0])*j/n,y=a[1]+(b[1]-a[1])*j/n;if(!ok(x,y)){bad.push(r.who+' line '+Math.round(x)+','+Math.round(y));break;}}}}
const who=new Set(schoolRounds[id].map(r=>r.who));for(const part of ['open','done'])for(const l of schoolTalk[id][part]){for(const w of Array.isArray(l)?[l[0]]:l.ask.map(a=>a[1]))if(w!=='robot'&&!who.has(w))bad.push('no speaker '+w);}
return bad.join(' | ');});
 if(bad)failed++;console.log('people',i+1,bad||'ok');}
await p.waitForFunction(()=>remote.on&&!pilot.making,{timeout:30000});await p.evaluate(()=>talkClose());
// The labels and touch areas must sit on the 3D controls, also after a long message changes the height.
for(const [w,h] of [[1440,900],[1366,700],[1180,820],[1024,768],[820,1180]]){
 await p.setViewport({width:w,height:h});
 for(const long of [false,true]){
  await p.evaluate(long=>remoteSay(long?'긴 힌트 문장이에요. '.repeat(20):'짧은 말'),long);await wait(500);
  const off=await p.evaluate(()=>{const v=view.getBoundingClientRect(),c=cameraRenderer.domElement.getBoundingClientRect();let worst=0;
   remote.keys.forEach((g,i)=>{const n=document.querySelectorAll('.remoteKey')[i];if(!n)return;const r=n.getBoundingClientRect(),q=g.position.clone().setZ(.07).project(remote.camera);
    worst=Math.max(worst,Math.abs(r.x+r.width/2-c.x-(q.x+1)/2*c.width),Math.abs(r.y+r.height/2-c.y-(1-q.y)/2*c.height));});
   return {worst:Math.round(worst*10)/10,buffer:Math.abs(remote.camera.aspect-c.width/c.height)<.02,over:document.documentElement.scrollHeight-innerHeight};});
  const ok=off.worst<2.5&&off.buffer;if(!ok)failed++;console.log('align',w+'x'+h,long?'long':'short',ok?'ok':'FAIL',JSON.stringify(off));
 }
}
console.log(errs.length?'PAGE ERRORS: '+errs.join(' | '):'no page errors');
await b.close();server.close();
process.exitCode=failed||errs.length?1:0;})();
