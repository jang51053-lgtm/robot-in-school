// Tablets: look-alike characters become plain Python, the symbol row types into the editor,
// and the editor still fits with the row showing. Emulated touch only, not a real iPad.
const fs=require('fs'),http=require('http'),path=require('path'),puppeteer=require('puppeteer');
const runDir=path.join(__dirname,'.run'),shots=process.argv[2];
const types={'.html':'text/html','.js':'text/javascript','.mjs':'text/javascript','.wasm':'application/wasm','.json':'application/json','.zip':'application/zip'};
const server=http.createServer((rq,rs)=>{const t=path.join(runDir,decodeURIComponent(rq.url.split('?')[0]));
if(!t.startsWith(runDir)||!fs.existsSync(t)||fs.statSync(t).isDirectory())return rs.writeHead(404).end('no');
rs.writeHead(200,{'Content-Type':types[path.extname(t)]||'application/octet-stream'});fs.createReadStream(t).pipe(rs);});
let failed=0;const check=(name,got,want)=>{const ok=JSON.stringify(got)===JSON.stringify(want);if(!ok)failed++;console.log(ok?'ok  ':'FAIL',name,ok?'':JSON.stringify(got)+' != '+JSON.stringify(want));};
(async()=>{await new Promise(r=>server.listen(8723,r));
const b=await puppeteer.launch({headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--use-gl=swiftshader','--enable-unsafe-swiftshader','--hide-scrollbars']});
const p=await b.newPage(),errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.setViewport({width:1180,height:820,hasTouch:true});
await p.goto('http://127.0.0.1:8723/index.html',{waitUntil:'load'});
await p.waitForSelector('#viewport canvas');
await p.waitForFunction(()=>$('pyStatus').textContent.includes('준비 완료'),{timeout:180000});
await p.evaluate(()=>{if(!developerMode)toggleDeveloperMode();titleActions.start();});
const plain=s=>p.evaluate(s=>plainPython(s),s);
for(const [from,to] of [
 ['print(“안녕”)','print("안녕")'],['print(‘안녕’)',"print('안녕')"],['print("안녕”)','print("안녕")'],['print(“안녕")','print("안녕")'],
 ['f("a”, "b")','f("a", "b")'],['print("그는 “안녕”이라고 했다")','print("그는 “안녕”이라고 했다")'],['print("it’s")','print("it’s")'],
 ['# “메모” ：','# “메모” ：'],['if a＞３：\n　b（）','if a>3:\n b()'],['robot.move(—1)','robot.move(-1)'],['x=“””가\n나”””','x="""가\n나"""'],['print("５×３")','print("５×３")'],
])check('plain '+JSON.stringify(from),await plain(from),to);
check('mission code unchanged',await p.evaluate(()=>missions.filter(m=>[m.code,m.starter].some(s=>s&&plainPython(s)!==s)).map(m=>m.id)),[]);
const fresh=(value='',at=value.length)=>p.evaluate((v,at)=>{enterMission(0);codeEditor.value=v;codeEditor.focus();codeEditor.setSelectionRange(at,at);updateNums();closeSuggestions();},value,at);
const now=()=>p.evaluate(()=>codeEditor.value.slice(0,codeEditor.selectionStart)+'|'+codeEditor.value.slice(codeEditor.selectionStart));
const cdp=await p.createCDPSession();
// insertText has no keydown, just like a tablet's on-screen keyboard.
const soft=async text=>{for(const c of text)await cdp.send('Input.insertText',{text:c});};
await fresh();await soft('print(“안녕”)');check('curly quotes typed',await now(),'print("안녕")|');
await fresh();await soft('print(‘안녕’)');check('single curly typed',await now(),"print('안녕')|");
await fresh();await p.keyboard.type('print("hi")');check('normal keyboard',await now(),'print("hi")|');
await fresh('robot.move(1)');await cdp.send('Input.insertText',{text:'\nprint(“둘”)'});check('pasted text',await now(),'robot.move(1)\nprint("둘")|');
const tap=async(...faces)=>{for(const f of faces){const h=await p.evaluateHandle(f=>[...$('codeKeys').children].find(x=>x.textContent.replace('\n','')===f),f);await h.evaluate(x=>x.scrollIntoView({inline:'nearest'}));await h.tap();}};
await fresh();await tap('robot.');check('robot. key',await now(),'robot.|');check('robot. opens the list',await p.evaluate(()=>!completionMenu.hidden),true);
await fresh('print');await tap('(','"');check('pair keys',await now(),'print("|")');await tap('"',')');check('closing keys step over',await now(),'print("")|');
await fresh('for i in range(3)');await tap(':');await p.keyboard.press('Enter');check('colon then Enter indents',await now(),'for i in range(3):\n    |');
await tap('내어쓰기');check('outdent',await now(),'for i in range(3):\n|');await tap('들여쓰기');check('indent',await now(),'for i in range(3):\n    |');
await fresh('ab\ncd',4);await tap('들여쓰기');check('indent moves the line',await now(),'ab\n    c|d');
check('focus stays',await p.evaluate(()=>document.activeElement===codeEditor),true);
await fresh();await p.evaluate(()=>{codeEditor.value='print(“출발!”)\nrobot.move(１)';});
check('old saved code passes the check',await p.evaluate(async()=>{await checkCode();return [compiled===codeEditor.value,codeEditor.value];}),[true,'print("출발!")\nrobot.move(1)']);
for(const [w,h] of [[1366,1024],[1180,820],[1080,810],[1024,768],[1280,800],[820,1180],[768,1024]]){
 await p.setViewport({width:w,height:h,hasTouch:true});await new Promise(r=>setTimeout(r,300));
 for(const id of [1,33]){
  const fit=await p.evaluate(i=>{enterMission(i-1);const box=x=>$(x).getBoundingClientRect(),k=$('codeKeys'),wrap=document.querySelector('.editorWrap').getBoundingClientRect();
   return {low:['upload','console'].filter(x=>box(x).bottom>innerHeight+1),editor:Math.round(wrap.height),hidden:k.scrollWidth-k.clientWidth,wide:document.documentElement.scrollWidth-innerWidth,key:Math.round(k.children[3].getBoundingClientRect().width)};},id);
  const ok=(w<851||!fit.low.length)&&fit.hidden<=0&&fit.editor>=96&&fit.wide<=0;if(!ok)failed++;console.log(ok?'ok  ':'FAIL','fit',w+'x'+h,id,JSON.stringify(fit));
  if(shots)await p.screenshot({path:path.join(shots,'touch'+id+'_'+w+'.png')});
 }
}
const mouse=await b.newPage();await mouse.goto('http://127.0.0.1:8723/index.html',{waitUntil:'load'});
check('no symbol row with a mouse',await mouse.evaluate(()=>getComputedStyle($('codeKeys')).display),'none');
console.log(errs.length?'PAGE ERRORS: '+errs.join(' | '):'no page errors');
await b.close();server.close();process.exitCode=failed||errs.length?1:0;})();
