// Reports clipped or overflowing UI across the viewports a classroom actually
// uses, plus any element that spills horizontally.
const fs = require('fs');
const http = require('http');
const path = require('path');
const puppeteer = require('puppeteer');

const runDir = path.join(__dirname,'.run');
const types = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.wasm': 'application/wasm', '.json': 'application/json', '.zip': 'application/zip' };
const server = http.createServer((request, response) => {
  const target = path.join(runDir, decodeURIComponent(request.url.split('?')[0]));
  if (!target.startsWith(runDir) || !fs.existsSync(target) || fs.statSync(target).isDirectory()) return response.writeHead(404).end('no');
  response.writeHead(200, { 'Content-Type': types[path.extname(target)] || 'application/octet-stream' });
  fs.createReadStream(target).pipe(response);
});

const viewports = [
  ['desktop 1440x900', 1440, 900],
  ['laptop 1280x800', 1280, 800],
  ['ipad land 1024x768', 1024, 768],
  ['ipad port 820x1180', 820, 1180],
  ['phone 430x900', 430, 900],
];

(async () => {
  await new Promise(resolve => server.listen(8716, resolve));
  const browser = await puppeteer.launch({
    headless: true,
    args: ['--no-sandbox', '--disable-dev-shm-usage', '--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--hide-scrollbars'],
  });
  for (const [label, width, height] of viewports) {
    const page = await browser.newPage();
    await page.setViewport({ width, height });
    await page.goto('http://127.0.0.1:8716/index.html', { waitUntil: 'load' });
    await page.waitForSelector('#viewport canvas');
    await new Promise(resolve => setTimeout(resolve, 350));
    await page.evaluate(() => {
      if (!developerMode) toggleDeveloperMode();
      if (!$('schoolChooser').hidden) closeSchoolChooser();
      enterMission(30);
      benchClose(); // the editor under the sensor bench; tests/bench.js checks the bench itself
    });
    await new Promise(resolve => setTimeout(resolve, 550));
    const report = await page.evaluate(() => {
      const panel = document.querySelector('.panel.right');
      const must = ['stop', 'upload', 'compile', 'console', 'runState', 'code'];
      // Anything reaching past the bottom of the window needs a scroll to see.
      const clipped = must.filter(id => $(id).getBoundingClientRect().bottom > window.innerHeight + 1);
      const wide = [...document.querySelectorAll('body *')].filter(el => {
        const box = el.getBoundingClientRect();
        return box.width > 0 && (box.right > window.innerWidth + 1 || box.left < -1);
      }).map(el => el.tagName + '#' + el.id + '.' + String(el.className).slice(0, 18)).slice(0, 5);
      return {
        clipped,
        wide,
        pageOverflow: document.documentElement.scrollHeight - window.innerHeight,
        rightOverflow: Math.max(0, panel.scrollHeight - panel.clientHeight),
        consoleTop: Math.round($('console').getBoundingClientRect().top),
        panel: Math.round(panel.getBoundingClientRect().height),
        parts: [...panel.children].map(el => (el.className || el.tagName) + ':' + Math.round(el.getBoundingClientRect().height)),
      };
    });
    console.log(`${label.padEnd(20)} clipped=${JSON.stringify(report.clipped)} rightOverflow=${report.rightOverflow}px pageOverflow=${report.pageOverflow}px wide=${JSON.stringify(report.wide)}\n    panel=${report.panel} parts=${report.parts.join(' ')}`);
    // The robot lesson and the mission map have to fit as well.
    const lessonClip = await page.evaluate(() => {
      toggleDeveloperMode();
      startChosenStage(14);
      const low = ['lessonGo', 'lessonTrack'].filter(id => $(id).getBoundingClientRect().bottom > window.innerHeight + 1);
      openSchoolChooser();
      chooserLevel = 3;
      browseChapters();
      const map = $('schoolChooser');
      return { low, mapScroll: Math.max(0, map.scrollHeight - map.clientHeight), mapBottom: Math.round(document.querySelector('.levelMap').getBoundingClientRect().bottom - window.innerHeight) };
    });
    console.log(`    lesson clipped=${JSON.stringify(lessonClip.low)} map past window=${lessonClip.mapBottom}px`);
    await page.close();
  }
  await browser.close();
  server.close();
})();
