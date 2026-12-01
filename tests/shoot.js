// Screenshots a set of app states so map and robot work can be judged by eye.
const fs = require('fs');
const http = require('http');
const path = require('path');
const puppeteer = require('puppeteer');

const runDir = path.join(__dirname,'.run');
const outDir = process.argv[2] || path.join(__dirname,'shots','');
const only = process.argv.slice(3);
fs.mkdirSync(outDir, { recursive: true });

const types = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.wasm': 'application/wasm', '.json': 'application/json', '.zip': 'application/zip' };

const server = http.createServer((request, response) => {
  const target = path.join(runDir, decodeURIComponent(request.url.split('?')[0]));
  if (!target.startsWith(runDir) || !fs.existsSync(target) || fs.statSync(target).isDirectory()) {
    response.writeHead(404).end('no');
    return;
  }
  response.writeHead(200, { 'Content-Type': types[path.extname(target)] || 'application/octet-stream' });
  fs.createReadStream(target).pipe(response);
});

// Each shot names a viewport and the page work that puts the app in that state.
const shots = [
  { name: 'title-desktop', size: [1440, 900], setup: '' },
  { name: 'title-laptop', size: [1280, 720], setup: '' },
  { name: 'title-ipad-land', size: [1024, 768], setup: '' },
  { name: 'title-ipad-port', size: [820, 1180], setup: '' },
  { name: 'title-phone', size: [390, 844], setup: '' },
  { name: 'intro', size: [1440, 900], intro: true },
  { name: 'm01-grid-entrance', size: [1440, 900], mission: 0 },
  { name: 'm03-grid-classroom', size: [1440, 900], mission: 2 },
  { name: 'm09-grid-science', size: [1440, 900], mission: 8 },
  { name: 'm11-grid-art', size: [1440, 900], mission: 10 },
  { name: 'm12-grid-lockers', size: [1440, 900], mission: 11 },
  { name: 'm13-controller', size: [1440, 900], mission: 12 },
  { name: 'm16-motor-entrance', size: [1440, 900], mission: 15 },
  { name: 'm19-motor-gym', size: [1440, 900], mission: 18 },
  { name: 'm31-motor-crossing', size: [1440, 900], mission: 30 },
  { name: 'm22-motor-library', size: [1440, 900], mission: 21 },
  { name: 'm27-motor-courtyard', size: [1440, 900], mission: 26 },
  { name: 'm37-motor-charge', size: [1440, 900], mission: 36 },
  { name: 'm42-motor-signs', size: [1440, 900], mission: 41 },
  { name: 'm49-motor-sort', size: [1440, 900], mission: 48 },
  { name: 'm51-school-life', size: [1440, 900], mission: 50 },
  { name: 'lab-free', size: [1440, 900], lab: true },
  { name: 'chooser', size: [1440, 900], chooser: true },
  { name: 'ipad-land-m31', size: [1024, 768], mission: 30 },
  { name: 'ipad-port-m22', size: [820, 1180], mission: 21 },
  { name: 'narrow-m16', size: [430, 900], mission: 15 },
];

(async () => {
  await new Promise(resolve => server.listen(8711, resolve));
  const browser = await puppeteer.launch({
    headless: true,
    args: ['--no-sandbox', '--disable-dev-shm-usage', '--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--hide-scrollbars'],
  });
  const problems = [];
  for (const shot of shots) {
    if (only.length && !only.some(piece => shot.name.includes(piece))) continue;
    const page = await browser.newPage();
    const pageIssues = [];
    page.on('pageerror', error => pageIssues.push('pageerror: ' + error.message));
    page.on('console', message => {
      if (message.type() === 'error') pageIssues.push('console: ' + message.text().slice(0, 200));
    });
    await page.setViewport({ width: shot.size[0], height: shot.size[1], deviceScaleFactor: 1 });
    await page.goto('http://127.0.0.1:8711/index.html', { waitUntil: 'load' });
    await page.waitForSelector('#viewport canvas');
    await new Promise(resolve => setTimeout(resolve, 450));
    if (shot.intro) { await page.click('[data-title-action="intro"]'); await new Promise(r => setTimeout(r, 600)); }
    if (shot.mission !== undefined || shot.lab || shot.chooser) {
      await page.evaluate(index => {
        if (!developerMode) toggleDeveloperMode();
        if (!$('schoolChooser').hidden) closeSchoolChooser();
        enterMission(index === null ? 0 : index);
      }, shot.mission ?? 0);
      if (shot.lab) await page.evaluate(() => missionSet(labId));
      if (shot.chooser) await page.evaluate(() => openSchoolChooser());
      await new Promise(resolve => setTimeout(resolve, 700));
    }
    await page.screenshot({ path: path.join(outDir, shot.name + '.png') });
    if (pageIssues.length) problems.push([shot.name, [...new Set(pageIssues)].slice(0, 4)]);
    await page.close();
  }
  await browser.close();
  server.close();
  if (problems.length) {
    console.log('--- page problems ---');
    for (const [name, issues] of problems) console.log(name + '\n  ' + issues.join('\n  '));
  } else {
    console.log('no page errors');
  }
})();
