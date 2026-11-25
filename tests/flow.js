// Clicks through the title menu like a student would and reports what each
// button opened, plus the failure report a wrong program produces.
const fs = require('fs');
const http = require('http');
const path = require('path');
const puppeteer = require('puppeteer');

const runDir = path.join(__dirname,'.run');
const outDir = path.join(__dirname,'shots','flow');
fs.mkdirSync(outDir, { recursive: true });
const types = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.wasm': 'application/wasm', '.json': 'application/json', '.zip': 'application/zip' };
const server = http.createServer((request, response) => {
  const target = path.join(runDir, decodeURIComponent(request.url.split('?')[0]));
  if (!target.startsWith(runDir) || !fs.existsSync(target) || fs.statSync(target).isDirectory()) return response.writeHead(404).end('no');
  response.writeHead(200, { 'Content-Type': types[path.extname(target)] || 'application/octet-stream' });
  fs.createReadStream(target).pipe(response);
});
const wait = ms => new Promise(resolve => setTimeout(resolve, ms));
const visible = page => page.evaluate(() => ['titleScreen', 'homeScreen', 'schoolChooser', 'missionWorkspace']
  .filter(id => !$(id).hidden).join(',') + ' | title=' + titleOpen + ' | mission=' + ($('missionWorkspace').hidden ? '-' : $('missionTitle').textContent));

(async () => {
  await new Promise(resolve => server.listen(8718, resolve));
  const browser = await puppeteer.launch({
    headless: true,
    args: ['--no-sandbox', '--disable-dev-shm-usage', '--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--hide-scrollbars'],
  });
  const page = await browser.newPage();
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  await page.setViewport({ width: 1440, height: 900 });
  await page.goto('http://127.0.0.1:8718/index.html', { waitUntil: 'load' });
  await page.waitForSelector('#titleScreen:not([hidden])');
  await wait(300);
  console.log('load            :', await visible(page), '| continue disabled=', await page.evaluate(() => $('titleContinue').disabled));
  console.log('progress note   :', await page.evaluate(() => $('titleProgress').textContent));

  const click = async (selector, label) => {
    await page.click(selector);
    await wait(500);
    console.log(label.padEnd(16), ':', await visible(page));
  };
  await click('[data-title-action="start"]', 'start');
  await click('#closeSchoolChooser', 'chooser back');
  await click('[data-title-action="intro"]', 'intro');
  console.log('intro header nav:', await page.evaluate(() => !$('homeNav').hidden && $('homeNav').textContent));
  await click('#homeNav', 'header 처음 화면');
  await click('[data-title-action="sandbox"]', 'sandbox');
  await click('#homeNav', 'back to title');
  await click('#titleTeacher', 'teacher on');
  await click('#closeSchoolChooser', 'chooser back');
  console.log('teacher label   :', await page.evaluate(() => $('titleTeacher').textContent));

  // Play mission 1 with progress saved, so "이어하기" has something to resume.
  await page.click('#titleTeacher'); await wait(400);
  console.log('teacher off     :', await visible(page));
  await page.waitForFunction(() => $('pyStatus').textContent.includes('준비 완료'), { timeout: 180000 });
  await click('[data-title-action="start"]', 'start again');
  await page.evaluate(() => startChosenStage(0)); await wait(600);
  console.log('mission goal    :', await page.evaluate(() => $('schoolGoal').innerText.replace(/\n/g, ' / ')));

  // A program that stops short: the gutter should mark the last line run.
  await page.evaluate(() => { $('code').value = 'print("출발!")\nrobot.turn_left()'; $('code').dispatchEvent(new Event('input')); $('compile').click(); });
  await page.waitForFunction(() => !$('upload').disabled, { timeout: 60000 });
  await page.evaluate(() => $('upload').click());
  await page.waitForFunction(() => !running && $('runState').textContent !== '로봇 업로드 중', { timeout: 60000 });
  await wait(400);
  console.log('short console   :', await page.evaluate(() => $('console').textContent.trim().split('\n').slice(-3).join(' / ')));
  console.log('short mark      :', await page.evaluate(() => [...document.querySelectorAll('.lineMark')].map(el => el.textContent + ':' + el.className).join(',')));

  // A program that breaks: the gutter should mark the broken line.
  await page.evaluate(() => { $('code').value = 'print("출발!")\n\nrobt.move(1)'; $('code').dispatchEvent(new Event('input')); $('compile').click(); });
  await page.waitForFunction(() => !$('upload').disabled, { timeout: 60000 });
  console.log('mark cleared    :', await page.evaluate(() => document.querySelectorAll('.lineMark').length === 0));
  await page.evaluate(() => $('upload').click());
  await page.waitForFunction(() => !running && $('runState').textContent !== '로봇 업로드 중', { timeout: 60000 });
  await wait(400);
  console.log('error console   :', await page.evaluate(() => $('console').textContent.trim().split('\n').slice(-3).join(' / ')));
  console.log('error mark      :', await page.evaluate(() => [...document.querySelectorAll('.lineMark')].map(el => el.textContent + ':' + el.className).join(',')));
  await page.screenshot({ path: path.join(outDir, 'error-mark.png') });

  // A syntax slip is caught at check time and points at its line.
  await page.evaluate(() => { $('code').value = 'print("출발!")\nrobot.move(1'; $('code').dispatchEvent(new Event('input')); $('compile').click(); });
  await wait(1500);
  console.log('syntax console  :', await page.evaluate(() => $('console').textContent.trim().split('\n').join(' / ')));
  console.log('syntax mark     :', await page.evaluate(() => [...document.querySelectorAll('.lineMark')].map(el => el.textContent).join(',')));

  // Five misses in a row light up the example button.
  await page.evaluate(() => { for (let i = 0; i < 4; i++) finishSchoolResult(false, ''); });
  console.log('nudge after 5   :', await page.evaluate(() => $('sample').classList.contains('nudge')));
  await page.evaluate(() => $('sample').click());
  console.log('nudge cleared   :', await page.evaluate(() => !$('sample').classList.contains('nudge')));

  // Solve it, go home, and resume.
  await page.evaluate(() => { $('code').value = 'print("출발!")\nrobot.move(1)'; $('code').dispatchEvent(new Event('input')); $('compile').click(); });
  await page.waitForFunction(() => !$('upload').disabled, { timeout: 60000 });
  await page.evaluate(() => $('upload').click());
  await page.waitForFunction(() => !running && $('runState').textContent.includes('성공'), { timeout: 60000 });
  await click('#homeNav', 'home after win');
  console.log('resume note     :', await page.evaluate(() => $('titleProgress').textContent + ' | disabled=' + $('titleContinue').disabled));
  await click('[data-title-action="continue"]', 'continue');
  console.log(errors.length ? 'PAGE ERRORS: ' + errors.join(' | ') : 'no page errors');
  await browser.close();
  server.close();
})();
