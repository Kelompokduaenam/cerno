const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const ts = require('./helpers/compiler.cjs');
const root = path.resolve(__dirname, '..');
function compile(file, overrides = {}) {
  const source = fs.readFileSync(path.join(root, file), 'utf8').replaceAll('import.meta.env', '__env');
  const out = ts.transpileModule(source, { compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022, jsx: ts.JsxEmit.ReactJSX } }).outputText;
  const exports = {};
  new Function('exports','require','__env','document','fetch',out)(exports, name => name === './contracts' ? contracts : name === './scene' ? compile('src/lib/scene.ts') : require(name), { BASE_URL: '/', VITE_API_BASE: '/api/v1' }, overrides.document, overrides.fetch);
  return exports;
}
const contracts = compile('src/lib/contracts.ts');
const base = {id:'test',created_at:'2026-12-02',expires_at:'2027-01-01',input_type:'text',redacted_input:'test',risk_score:22,risk_level:'low',evidence:[],checks:{},url_results:[],limitations:[],recommendations:[],version:'test'};
test('three backend levels map to three UI states, independent of numeric score',()=>{
  for (const [risk_level, expected] of [['low','safe'],['medium','suspicious'],['high','danger']]) assert.equal(contracts.riskOf(contracts.validateAnalysis({...base,risk_level})),expected);
  assert.throws(()=>contracts.validateAnalysis({...base,risk_level:'unknown'})); assert.throws(()=>contracts.validateAnalysis({...base,risk_score:101}));
});
test('text, URL, and reviewed OCR payloads match API',()=>{
  assert.deepEqual(contracts.analysisPayload('text',' hi '),{input_type:'text',text:'hi'});
  assert.deepEqual(contracts.analysisPayload('url','https://example.org'),{input_type:'url',url:'https://example.org'});
  const job={id:'job',access_token:'token',status:'completed',expires_at:'2099-01-01'};
  assert.deepEqual(contracts.analysisPayload('screenshot',' edited ',job),{input_type:'screenshot',text:'edited',ocr_job_id:'job',ocr_access_token:'token'});
  for(const invalid of ['ftp://example.org','https://user:secret@example.org','']) assert.throws(()=>contracts.analysisPayload('url',invalid));
  assert.throws(()=>contracts.analysisPayload('screenshot','hi',{...job,status:'processing'})); assert.throws(()=>contracts.analysisPayload('screenshot','hi',{...job,expires_at:'2000-01-01'}));
});
test('policy copy does not misrepresent AI evidence as hybrid score',()=>{
  assert.match(contracts.policyTitle(base),/aturan$/);
  assert.match(contracts.policyTitle({...base,ai_signals:[{}]}),/terpisah/);
  assert.match(contracts.policyTitle({...base,score_breakdown:{}}),/gabungan/);
});
test('favicon follows all results, scanning and reset; local assets exist',()=>{
  let link; const doc={title:'',querySelector:()=>link,createElement:()=>({getAttribute(k){return this[k]}}),head:{append(l){link=l}}};
  const {updateBrand}=compile('src/lib/branding.ts',{document:doc});
  for(const state of ['idle','scanning','safe','suspicious','danger','idle']) {updateBrand(state); const expected=['idle','scanning'].includes(state)?'safe':state; assert.equal(link.href,`/assets/favicon-${expected}.svg`); assert.ok(fs.statSync(path.join(root,'public',link.href)).size>0);assert.ok(doc.title.includes('CERNO'));}
});
test('API requests preserve headers, same-origin cookies, and multipart boundaries',async()=>{
  const seen=[]; const {api}=compile('src/lib/api.ts',{fetch:async(url,opts)=>{seen.push({url,opts});return new Response('{"ok":true}')}});
  assert.deepEqual(await api('/analyses',{method:'POST',headers:{'X-CSRF-Token':'token'},body:'{}'}),{ok:true});
  assert.equal(seen[0].url,'/api/v1/analyses'); assert.equal(seen[0].opts.credentials,'same-origin'); assert.equal(seen[0].opts.headers.get('X-CSRF-Token'),'token');assert.equal(seen[0].opts.headers.get('Content-Type'),'application/json');
  await api('/ocr-jobs',{method:'POST',body:new FormData()});assert.equal(seen[1].opts.headers.get('Content-Type'),null);
});
test('API rejects malformed JSON, distinguishes rate limits and preserves aborts',async()=>{
  for(const [response,status] of [[new Response('bad',{status:200}),200],[new Response('{}',{status:429}),429],[new Response('{}',{status:503}),503]]){const {api}=compile('src/lib/api.ts',{fetch:async()=>response});await assert.rejects(api('/analyses'),e=>e.status===status);}
  const {api}=compile('src/lib/api.ts',{fetch:async()=>{throw new DOMException('Aborted','AbortError')}});await assert.rejects(api('/analyses'),e=>e.name==='AbortError');
});
test('recursive TypeScript/TSX syntax check',()=>{
  const files=fs.readdirSync(path.join(root,'src'),{recursive:true}).filter(f=>/\.tsx?$/.test(f));
  for(const file of files){const result=ts.transpileModule(fs.readFileSync(path.join(root,'src',file),'utf8'),{fileName:file,reportDiagnostics:true,compilerOptions:{jsx:ts.JsxEmit.ReactJSX,module:ts.ModuleKind.ESNext,target:ts.ScriptTarget.ES2022}});assert.deepEqual(result.diagnostics.filter(d=>d.category===ts.DiagnosticCategory.Error),[],file);}
});

const scene = compile('src/lib/scene.ts');
test('all six backgrounds use distinct local WebP assets and three original vector orbs',()=>{
  const used = new Set();
  for (const dark of [false,true]) for (const risk of ['safe','suspicious','danger']) {
    const file=scene.backgroundAsset(dark,risk); assert.equal(file,`assets/background-${dark?'dark':'light'}-${risk}.webp`);
    const data=fs.readFileSync(path.join(root,'public',file)); assert.equal(data.toString('ascii',0,4),'RIFF'); assert.equal(data.toString('ascii',8,12),'WEBP');
    used.add(file); const svg=fs.readFileSync(path.join(root,'public',scene.orbAsset(risk)),'utf8'); assert.match(svg,/viewBox="0 0 275 275"/); assert.doesNotMatch(svg,/<text[\s>]/);
  }
  assert.equal(used.size,6);
  for (const dark of [false,true]) for (const state of ['idle','scanning']) assert.equal(scene.backgroundAsset(dark,state),scene.backgroundAsset(dark,'safe'));
  assert.equal(scene.orbAsset('idle'),scene.orbAsset('safe'));
});
test('visual indicators are derived from actual analysis and never infer a trusted domain from low risk',()=>{
  const example={...base,checks:{text_rules:'completed',url_reputation:'not_checked'}};
  assert.deepEqual(scene.sceneIndicators(example),[{text:'Tidak ada pola aturan terdeteksi',symbol:'✓'},{text:'Reputasi URL belum diperiksa',symbol:'·'}]);
  assert.equal(scene.sceneIndicators({...example,evidence:[{title:'Permintaan kredensial',weight:40}]})[0].symbol,'!');
  const items=scene.sceneIndicators({...example,evidence:[{title:'A',weight:5},{title:'A',weight:5},{title:'B',weight:0}],ai_signals:[{status:'completed',task:'text',label:'phishing'},{status:'error',task:'url'}]});
  assert.deepEqual(items,[{text:'A',symbol:'!'},{text:'B',symbol:'·'},{text:'AI teks: phishing',symbol:'·'}]);
  assert.deepEqual(scene.sceneIndicators(base),[{text:'Lihat rincian pemeriksaan',symbol:'·'}]);
});
test('scan pacing delays only a fast successful request; reduced motion skips delay',()=>{
  const motion=compile('src/lib/motion.ts');
  assert.equal(motion.scanDelay(100,100,false),1050);
  assert.equal(motion.scanDelay(100,600,false),550);
  assert.equal(motion.scanDelay(100,2000,false),0);
  assert.equal(motion.scanDelay(100,100,true),0);
});
