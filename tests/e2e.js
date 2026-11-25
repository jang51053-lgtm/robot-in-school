// Drives a mission end to end — load, check, upload, run — and samples frames
// while the robot moves, so the animation work can be judged and errors caught.
const fs = require('fs');
const http = require('http');
const path = require('path');
const puppeteer = require('puppeteer');

const runDir = path.join(__dirname,'.run');
const outDir = process.argv[2] || path.join(__dirname,'shots','run');
const missionIndex = Number(process.argv[3] ?? 0);
const shotCount = Number(process.argv[4] ?? 5);
fs.mkdirSync(outDir, { recursive: true });

const types = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.wasm': 'application/wasm', '.json': 'application/json', '.zip': 'application/zip' };
const server = http.createServer((request, response) => {
  const target = path.join(runDir, decodeURIComponent(request.url.split('?')[0]));
  if (!target.startsWith(runDir) || !fs.existsSync(target) || fs.statSync(target).isDirectory()) return response.writeHead(404).end('no');
  response.writeHead(200, { 'Content-Type': types[path.extname(target)] || 'application/octet-stream' });
  fs.createReadStream(target).pipe(response);
});

(async () => {
  await new Promise(resolve => server.listen(8715, resolve));
  const browser = await puppeteer.launch({
    headless: true,
    args: ['--no-sandbox', '--disable-dev-shm-usage', '--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--hide-scrollbars'],
  });
  const page = await browser.newPage();
  const issues = [];
  page.on('pageerror', error => issues.push('pageerror: ' + error.message));
  page.on('console', message => { if (message.type() === 'error') issues.push('console: ' + message.text().slice(0, 180)); });
  await page.setViewport({ width: 1440, height: 900 });
  await page.goto('http://127.0.0.1:8715/index.html', { waitUntil: 'load' });
  await page.waitForSelector('#viewport canvas');

  // The run needs the Python engine, which loads from the vendored copy.
  await page.waitForFunction(() => $('pyStatus').textContent.includes('준비 완료'), { timeout: 180000 })
    .catch(() => issues.push('python engine never reported ready'));

  await page.evaluate(index => {
    if (!developerMode) toggleDeveloperMode();
    if (!$('schoolChooser').hidden) closeSchoolChooser();
    enterMission(index);
  }, missionIndex);
  await new Promise(resolve => setTimeout(resolve, 600));

  await page.evaluate(() => $('sample').click());
  await page.evaluate(() => $('compile').click());
  await page.waitForFunction(() => !$('upload').disabled, { timeout: 60000 })
    .catch(() => issues.push('code check never cleared the run gate'));
  await page.screenshot({ path: path.join(outDir, `m${missionIndex + 1}-00-checked.png`) });

  await page.evaluate(() => $('upload').click());
  const samples = [];
  for (let shot = 1; shot <= shotCount; shot++) {
    await new Promise(resolve => setTimeout(resolve, 520));
    samples.push(await page.evaluate(() => ({
      lean: +labRobot.rotation.x.toFixed(3),
      roll: +labRobot.rotation.z.toFixed(3),
      lift: +labRobot.position.y.toFixed(3),
      speech: $('robotSpeech').hidden ? null : $('robotSpeech').textContent.slice(0, 28),
      mood: robotMood,
      state: $('runState').textContent,
    })));
    await page.screenshot({ path: path.join(outDir, `m${missionIndex + 1}-${String(shot).padStart(2, '0')}.png`) });
  }
  await page.waitForFunction(() => !running, { timeout: 60000 }).catch(() => issues.push('run never finished'));
  await new Promise(resolve => setTimeout(resolve, 900));
  await page.screenshot({ path: path.join(outDir, `m${missionIndex + 1}-99-done.png`) });
  const finish = await page.evaluate(() => ({
    state: $('runState').textContent,
    mission: $('missionState').textContent,
    speech: $('robotSpeech').hidden ? null : $('robotSpeech').textContent.slice(0, 40),
    mood: robotMood,
    console: $('console').textContent.trim().split('\n').slice(-3),
  }));
  console.log('samples:', JSON.stringify(samples));
  console.log('finish :', JSON.stringify(finish, null, 1));
  console.log(issues.length ? 'ISSUES:\n  ' + [...new Set(issues)].join('\n  ') : 'no page errors');
  await browser.close();
  server.close();
})();
