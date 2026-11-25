// Makes an offline copy of the app for headless testing: CDN scripts become
// local vendored copies so the page renders without network access.
const fs = require('fs');
const path = require('path');

const source = process.argv[2] || path.join(__dirname,'..','index.html');
const runDir = path.join(__dirname,'.run');
fs.mkdirSync(path.join(runDir, 'vendor'), { recursive: true });

for (const [from, to] of [
  [path.join(__dirname,'..','node_modules','three/build/three.min.js'), 'vendor/three.min.js'],
  [path.join(__dirname,'..','node_modules','three/examples/js/controls/OrbitControls.js'), 'vendor/OrbitControls.js'],
]) {
  fs.copyFileSync(from, path.join(runDir, to));
}

const pyodideDir = path.join(__dirname,'..','node_modules','pyodide');
const hasPyodide = fs.existsSync(path.join(pyodideDir, 'pyodide.js'));

let html = fs.readFileSync(source, 'utf8')
  .replace('https://cdn.jsdelivr.net/npm/three@0.128.0/build/three.min.js', 'vendor/three.min.js')
  .replace('https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js', 'vendor/OrbitControls.js');

if (hasPyodide) {
  if (!fs.existsSync(path.join(runDir, 'vendor', 'pyodide'))) {
    fs.cpSync(pyodideDir, path.join(runDir, 'vendor', 'pyodide'), { recursive: true });
  }
  html = html
    .replace('https://cdn.jsdelivr.net/pyodide/v0.27.7/full/pyodide.js', 'vendor/pyodide/pyodide.js')
    .replace("indexURL:'https://cdn.jsdelivr.net/pyodide/v0.27.7/full/'", "indexURL:'vendor/pyodide/'");
}

fs.writeFileSync(path.join(runDir, 'index.html'), html);
console.log('built tests/.run/index.html', hasPyodide ? '(with local pyodide)' : '(no pyodide — visuals only)');
