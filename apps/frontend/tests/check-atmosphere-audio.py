"""Browser checks for smooth fog edges at multiple animation phases and real Web Audio scheduling.
Requires Playwright, Chromium, Pillow, and TypeScript. Uses actual project CSS/TS.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image, ImageChops
import io, os, subprocess, json
root=Path(__file__).resolve().parents[1]
css=(root/'src/index.css').read_text()
css='\n'.join(l for l in css.splitlines() if not l.startswith('@import'))
js=subprocess.check_output(['node','-e',"const fs=require('fs'),ts=require('./tests/helpers/compiler.cjs');process.stdout.write(ts.transpileModule(fs.readFileSync('src/lib/resultAudio.ts','utf8'),{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2022}}).outputText)"],cwd=root,text=True)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE','/usr/bin/chromium'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':882,'height':721})
    phases=0; max_step=0
    for width,height in [(882,721),(390,844),(1658,856)]:
      page.set_viewport_size({'width':width,'height':height})
      for dark in (False,True):
        page.set_content(f'<style>{css}\nhtml,body{{margin:0;background:#000}}.fog-test{{position:fixed;inset:0;background:black;overflow:hidden}}</style><div class="fog-test {"dark" if dark else ""}"><div class="idle-atmosphere"><div class="idle-light-flow"></div></div></div>')
        for t in [0,2400,5100,8500,11900,15300,19500,23000]:
          page.evaluate('(t)=>{for(const a of document.getAnimations()){a.pause();a.currentTime=t}}',t)
          image=Image.open(io.BytesIO(page.screenshot())).convert('L')
          # A moving layer boundary would cause a sharp one-pixel luminance jump.
          x=ImageChops.difference(image.crop((0,0,width-1,height)),image.crop((1,0,width,height))).getextrema()[1]
          y=ImageChops.difference(image.crop((0,0,width,height-1)),image.crop((0,1,width,height))).getextrema()[1]
          max_step=max(max_step,x,y); assert max(x,y)<=3,(width,height,dark,t,x,y)
          phases+=1
    page.set_content('<button id="start">Start</button>')
    page.evaluate('''()=>{window.resultExports={};}''')
    page.add_script_tag(content='(()=>{const exports=window.resultExports;'+js+'})();')
    page.evaluate('''()=>{window.audio=new resultExports.ResultAudio();document.querySelector('#start').onclick=()=>audio.arm()}''')
    page.click('#start');page.wait_for_function("audio.context?.state === 'running'")
    for risk in ['safe','suspicious','danger']:
      assert page.evaluate('(risk)=>audio.play(risk)',risk),risk
      page.wait_for_timeout(1100)
      assert page.evaluate('audio.voices.size')==0,risk
    assert page.evaluate("audio.play('danger')")
    page.evaluate('audio.stop()');assert page.evaluate('audio.voices.size')==0
    page.evaluate('audio.dispose()');assert page.evaluate('audio.context===null')
    browser.close()
print(f'{phases}/48 fog animation samples passed; max adjacent luminance delta {max_step}/255. Real Web Audio: 3/3 cues and stop/dispose passed.')
