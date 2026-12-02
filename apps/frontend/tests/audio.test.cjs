const {test}=require('node:test'); const assert=require('node:assert/strict');
const fs=require('node:fs'); const ts=require('typescript'); const path=require('node:path');
const source=fs.readFileSync(path.join(__dirname,'../src/lib/resultAudio.ts'),'utf8');
const js=ts.transpileModule(source,{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2022}}).outputText;
function runtime({blocked=false, hidden=false, storageThrows=false}={}) {
 const store=new Map(), contexts=[];
 class Audio { constructor(){this.state='suspended';this.destination={};this.currentTime=10;this.oscillators=[];contexts.push(this)}
  resume(){if(blocked)return Promise.reject(new Error('blocked'));this.state='running';return Promise.resolve()}
  close(){this.state='closed';return Promise.resolve()}
  createGain(){return {gain:{value:0,setValueAtTime(){},exponentialRampToValueAtTime(){}},connect(){},disconnect(){}}}
  createOscillator(){const node={frequency:{value:0},connect(){},disconnect(){},starts:[],stops:[],start(t){this.starts.push(t)},stop(t){this.stops.push(t)}};this.oscillators.push(node);return node}
 }
 const exports={}, document={hidden}; const localStorage={getItem(k){if(storageThrows)throw Error();return store.get(k)??null},setItem(k,v){if(storageThrows)throw Error();store.set(k,v)}};
 new Function('exports','window','document','localStorage',js)(exports,{AudioContext:Audio},document,localStorage);
 return {exports,contexts,store,document};
}
test('sound is opt-out, persists preference, and tolerates storage denial',()=>{const {exports:e}=runtime();assert.equal(e.soundPreference(),true);e.persistSoundPreference(false);assert.equal(e.soundPreference(),false);e.persistSoundPreference(true);assert.equal(e.soundPreference(),true);const denied=runtime({storageThrows:true}).exports;assert.equal(denied.soundPreference(),true);assert.doesNotThrow(()=>denied.persistSoundPreference(false))});
test('no audio context before gesture, each risk has a short distinct original cue',()=>{const {exports:e,contexts}=runtime();const a=new e.ResultAudio();assert.equal(a.play('safe'),false);assert.equal(contexts.length,0);a.arm();assert.equal(contexts.length,1);for(const risk of ['safe','suspicious','danger']){const old=contexts[0].oscillators.length;assert.equal(a.play(risk),true);const created=contexts[0].oscillators.slice(old);assert.equal(created.length,e.RESULT_CUES[risk].length*3);assert.ok(created.every(o=>o.starts.length===1&&o.stops[0]-10<1));}assert.ok(e.RESULT_CUES.safe.at(-1).hz>e.RESULT_CUES.safe[0].hz);assert.ok(e.RESULT_CUES.danger.at(-1).hz<e.RESULT_CUES.danger[0].hz);a.stop();assert.ok(contexts[0].oscillators.every(o=>o.stops.length>=2));a.dispose();assert.equal(contexts[0].state,'closed')});
test('blocked audio and hidden tabs never interrupt analysis',async()=>{for(const opts of [{blocked:true},{hidden:true}]){const {exports:e}=runtime(opts);const a=new e.ResultAudio();a.arm();assert.equal(a.play('danger'),false);a.dispose();await Promise.resolve()}});
test('only new analysis plays sound; cancel and mute stop active cue',()=>{const app=fs.readFileSync(path.join(__dirname,'../src/App.tsx'),'utf8');assert.equal((app.match(/resultAudio\.play\(/g)||[]).length,1);assert.match(app,/if \(!controller\.signal\.aborted\) \{ showResult\(valid\); if \(soundEnabledRef\.current\) resultAudio\.play\(riskOf\(valid\)\)/);assert.match(app,/const cancelAnalysis = \(\) => \{ resultAudio\.stop\(\)/);assert.match(app,/else resultAudio\.stop\(\)/)});
