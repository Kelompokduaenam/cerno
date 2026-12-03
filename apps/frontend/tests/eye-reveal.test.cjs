const test=require('node:test'), assert=require('node:assert/strict'), fs=require('node:fs'),path=require('node:path'),ts=require('typescript');
const root=path.resolve(__dirname,'..');
const exportsObject={};new Function('exports',ts.transpileModule(fs.readFileSync(path.join(root,'src/lib/eyeReveal.ts'),'utf8'),{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2022}}).outputText)(exportsObject);
const {eyeGeometry,shouldReveal,waveArrival,REVEAL_STOPS,EYE_IGNITION_MS,EYE_REVEAL_MS}=exportsObject;
test('eye origin tracks cover and crop, and reveal radius covers all four corners',()=>{
 for(const [w,h,p] of [[2724,1689,.5],[1658,856,.5],[1920,800,.5],[390,844,.72],[320,720,.72],[971,602,.5]]){
  const g=eyeGeometry(w,h,p),scale=Math.max(w/2724,h/1689);assert.ok(Math.abs(g.x-((w-2724*scale)*p+1948*scale))<.001);assert.ok(Math.abs(g.y-((h-1689*scale)*.5+615*scale))<.001);
  for(const [x,y] of [[0,0],[w,0],[0,h],[w,h]])assert.ok(g.radius>Math.hypot(g.x-x,g.y-y));
 }
});
test('risk changes reveal in both directions, but not theme changes, unchanged risk, or reduced motion',()=>{
 for(const dark of [false,true]) for(const from of ['safe','suspicious','danger']) for(const to of ['safe','suspicious','danger']) {
  const old={dark,risk:from},next={dark,risk:to};
  assert.equal(shouldReveal(old,next,false),from!==to);
  assert.equal(shouldReveal(old,{...next,dark:!dark},false),false);
  assert.equal(shouldReveal(old,next,true),false);
 }
});
test('ignition holds the old scene, then the wave reaches points in monotonic order',()=>{
 assert.ok(EYE_IGNITION_MS>=300);assert.equal(REVEAL_STOPS[1].fraction,0);
 assert.equal(waveArrival(0),EYE_IGNITION_MS);assert.equal(waveArrival(1),EYE_REVEAL_MS);
 for(const stop of REVEAL_STOPS.slice(1)) assert.equal(waveArrival(stop.fraction),stop.ms);
 let last=0;for(let i=0;i<=100;i++){const t=waveArrival(i/100);assert.ok(t>=last);last=t;}
});
test('local eye trace preserves original path and no full-stage animated filter is present',()=>{
 const asset=n=>fs.readFileSync(path.join(root,'public/assets',n),'utf8');const d=s=>s.match(/\sd="([^"]+)"/)[1];assert.equal(d(asset('wayang-eye-trace.svg')),d(asset('wayang-eye-local.svg')));
 const css=fs.readFileSync(path.join(root,'src/index.css'),'utf8');assert.doesNotMatch(css,/wayang-eye-(?:core|bloom|sweep|trace)\s*\{/);assert.doesNotMatch(css,/\.wayang-artwork--active\s*\{[^}]*transition/);
});

test("eye glow is a local baked alpha texture; ignition animates only opacity",()=>{const css=fs.readFileSync(path.join(root,"src/index.css"),"utf8");const block=css.slice(css.indexOf("/* Pre-rendered contour glow"),css.indexOf("/* Avoid recomputing backdrop blur"));assert.doesNotMatch(block,/\b(?:filter|box-shadow|border-radius)\s*:/);assert.match(block,/mask-image:var\(--eye-glow-mask\)/);const png=fs.readFileSync(path.join(root,"public/assets/wayang-eye-glow.png"));assert.equal(png.readUInt32BE(16),528);assert.equal(png.readUInt32BE(20),352);assert.ok(png.length<40*1024);});
