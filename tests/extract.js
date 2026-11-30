// Pulls the Python bridge strings and mission table out of the single-file app
// so they can be exercised under plain CPython.
const fs = require('fs');
const path = require('path');

const file = process.argv[2] || path.join(__dirname,'..','index.html');
const outDir = process.argv[3] || path.join(__dirname,'extracted');
fs.mkdirSync(outDir, { recursive: true });

const lines = fs.readFileSync(file, 'utf8').split('\n');

function findDecl(name) {
  const needle = 'const ' + name + '=';
  const index = lines.findIndex(line => line.startsWith(needle));
  if (index === -1) throw new Error('not found: ' + name);
  return { index, expression: lines[index].slice(needle.length).replace(/;\s*$/, '') };
}

// schoolGrading is referenced by pythonBridge, so evaluate it first and keep it in scope.
const schoolGrading = eval(findDecl('schoolGrading').expression);
const pythonBridge = eval(findDecl('pythonBridge').expression);
const labBridge = eval(findDecl('labBridge').expression);

const missionLine = lines.findIndex(line => line.includes('const missions=[{'));
if (missionLine === -1) throw new Error('mission table not found');
const missionsExpression = lines[missionLine].match(/const missions=(\[.*\]);\s*$/);
if (!missionsExpression) throw new Error('mission table could not be delimited');
const missions = JSON.parse(missionsExpression[1]);

// The controller session is a String.raw template; the page runs it after the lab bridge's classes.
const source = lines.join('\n');
const pilotMatch = source.match(/const pilotSession=String\.raw`([\s\S]*?)`;/);
if (!pilotMatch) throw new Error('pilot session not found');
const pilotHead = labBridge.split(/\n+spec=json\.loads\(SCHOOL_SPEC\)/)[0];

fs.writeFileSync(path.join(outDir, 'pilot_session.py'), pilotHead + '\n' + pilotMatch[1]);
fs.writeFileSync(path.join(outDir, 'grid_bridge.py'), pythonBridge);
fs.writeFileSync(path.join(outDir, 'lab_bridge.py'), labBridge);
fs.writeFileSync(path.join(outDir, 'missions.json'), JSON.stringify(missions, null, 1));

console.log('missions:', missions.length);
console.log('grid bridge:', pythonBridge.length, 'chars');
console.log('lab bridge:', labBridge.length, 'chars');
