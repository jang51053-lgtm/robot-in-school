// models/*.glb → index.html 안의 schoolKitData.  사용: node models/pack.js
// 위치(1/7500칸 단위 int16)와 삼각형만 담고, 법선은 게임이 불러올 때 계산한다.
const fs=require('fs'),path=require('path');
const page=path.join(__dirname,'..','index.html');
const step=1/7500,parts=[],models={};
for(const file of fs.readdirSync(__dirname).filter(f=>f.endsWith('.glb')).sort()){
  const glb=fs.readFileSync(path.join(__dirname,file));
  const jsonSize=glb.readUInt32LE(12);
  const gltf=JSON.parse(glb.toString('utf8',20,20+jsonSize));
  const bin=28+jsonSize;
  const read=index=>{
    const a=gltf.accessors[index],view=gltf.bufferViews[a.bufferView];
    const at=bin+(view.byteOffset||0)+(a.byteOffset||0);
    const width={SCALAR:1,VEC3:3}[a.type],out=[];
    const [size,get]={5126:[4,'readFloatLE'],5123:[2,'readUInt16LE'],5125:[4,'readUInt32LE'],5121:[1,'readUInt8']}[a.componentType];
    const stride=view.byteStride||size*width;
    for(let i=0;i<a.count;i++)for(let j=0;j<width;j++)out.push(glb[get](at+i*stride+j*size));
    return out;
  };
  const points=[],faces=[],slots=[];
  for(const primitive of gltf.meshes[0].primitives){
    const at=read(primitive.attributes.POSITION).map(v=>Math.round(v/step));
    const seen=new Map();
    const welded=read(primitive.indices).map(i=>{
      const p=at.slice(i*3,i*3+3),key=p.join();
      if(!seen.has(key)){seen.set(key,points.length/3);points.push(...p);}
      return seen.get(key);
    });
    let count=0;
    for(let i=0;i<welded.length;i+=3){
      const [a,b,c]=welded.slice(i,i+3);
      if(a===b||b===c||a===c)continue;
      faces.push(a,b,c);count++;
    }
    const [name,color]=gltf.materials[primitive.material].name.split('#');
    slots.push([name,color.slice(0,6),count]);
  }
  if(points.some(v=>Math.abs(v)>32767))throw Error(file+': 모델이 너무 큼');
  models[file.slice(0,-4)]=[points.length/3,slots];
  parts.push(Buffer.from(Int16Array.from(points).buffer),Buffer.from(Uint16Array.from(faces).buffer));
}
const line='const schoolKitData='+JSON.stringify({models,data:Buffer.concat(parts).toString('base64')})+';';
const html=fs.readFileSync(page,'utf8');
const marker=/^const schoolKitData=.*$/m;
if(!marker.test(html))throw Error('index.html에 const schoolKitData= 줄이 없음');
fs.writeFileSync(page,html.replace(marker,()=>line));
console.log(Object.keys(models).length+'개 모델, '+Math.round(line.length/1024)+'KB');
