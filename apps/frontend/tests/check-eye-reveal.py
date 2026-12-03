"""Offline Chromium checks with real helper and TSX/CSS fixtures (not live React/API)."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys, os, statistics, re, base64, mimetypes
root=Path(__file__).resolve().parents[1]; scenes=Path(sys.argv[1]).resolve()
css=(scenes/'scene.css').read_text()
assets={p.name:'data:'+mimetypes.guess_type(p)[0]+';base64,'+base64.b64encode(p.read_bytes()).decode() for p in (root/'public/assets').iterdir() if p.suffix in ('.webp','.svg','.png')}
def load(page,theme):
    html=(scenes/f'{theme}-scanning.html').read_text().replace('<link rel="stylesheet" href="/scene.css">','<style>'+css+'</style>')
    page.set_content(re.sub(r'/assets/([\w.-]+)',lambda m:assets[m.group(1)],html));page.add_script_tag(path=str(scenes/'eye-test.js'))
    page.evaluate('Promise.all([...document.images].map(i=>i.decode()))')
def transition(page,risk):
    theme='dark' if page.locator('.app').evaluate("e=>e.classList.contains('dark')") else 'light'
    state='idle' if risk=='safe' else risk
    target_html=re.sub(r'/assets/([\w.-]+)',lambda m:assets[m.group(1)],(scenes/f'{theme}-{state}.html').read_text())
    page.evaluate('''html=>{const doc=new DOMParser().parseFromString(html,'text/html');for(const selector of ['.center-stage','.input-area','.brand']) {const next=doc.querySelector(selector),current=document.querySelector(selector);if(next&&current)current.replaceWith(next);}const app=document.querySelector('.app');app.className=doc.querySelector('.app').className;const backdrop=document.querySelector('.wayang-backdrop');backdrop.querySelector('.idle-atmosphere')?.remove();const idle=doc.querySelector('.idle-atmosphere');if(idle)backdrop.append(idle);}''',target_html)
    page.evaluate('''risk=>{const q=s=>document.querySelector(s);const old=q('.wayang-artwork--active'),next=q(`[data-art-risk="${risk}"]`);old.classList.remove('wayang-artwork--active');next.classList.add('wayang-artwork--active');q('.app').classList.remove('theme-safe','theme-amber','theme-danger');q('.app').classList.add(risk==='suspicious'?'theme-amber':`theme-${risk}`);q('.guardian-orb--active').classList.remove('guardian-orb--active');q(`[data-orb-risk="${risk}"]`).classList.add('guardian-orb--active');window.cleanup=cernoEye.revealFromEye(q('.wayang-backdrop'),old,next,q('.wayang-eye-flash'));}''',risk)
    page.wait_for_function("document.querySelector('.wayang-eye-flash').classList.contains('wayang-eye-flash--active')")
def sample(page,t):
    return page.evaluate('''t=>{const q=s=>document.querySelector(s),root=q('.wayang-backdrop'),img=q('.wayang-artwork--active'),eye=q('.wayang-eye-flash'),g=cernoEye.eyeGeometry(root.clientWidth,root.clientHeight,parseFloat(getComputedStyle(img).objectPosition)/100,.5);const orb=q('.guardian-wrap').getBoundingClientRect(),r=root.getBoundingClientRect();const arrival=cernoEye.waveArrival(Math.hypot(orb.left+orb.width/2-r.left-g.x,orb.top+orb.height/2-r.top-g.y)/g.radius);for(const el of [img,eye,q('.guardian-orb--active'),q('.risk-heading'),q('.guardian-readout strong'),q('.idle-caption')].filter(Boolean))for(const a of el.getAnimations({subtree:el===eye})){a.pause();a.currentTime=t}return {x:parseFloat(eye.style.left),y:parseFloat(eye.style.top),gx:g.x,gy:g.y,radius:g.radius,arrival,clip:getComputedStyle(img).clipPath,under:getComputedStyle(q('.wayang-artwork--underlay')).visibility,eye:Number(getComputedStyle(eye).opacity),orb:Number(getComputedStyle(q('.guardian-orb--active')).opacity),mask:getComputedStyle(eye.firstElementChild).maskImage,heading:Number(getComputedStyle(q(".risk-heading")||q(".idle-caption")).opacity),orbLayers:[...document.querySelectorAll(".guardian-orb")].map(i=>({risk:i.dataset.orbRisk,opacity:Number(getComputedStyle(i).opacity)}))}}''',t)
def cleaned(page):
    return page.evaluate("getComputedStyle(document.querySelector('.wayang-artwork--active')).clipPath==='none' && !document.querySelector('.wayang-artwork--underlay') && !document.querySelector('.wayang-eye-flash--active') && [...document.querySelectorAll('.guardian-orb')].every(i=>!i.style.opacity&&!i.style.transition)")
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE','/usr/bin/chromium'),args=['--no-sandbox'])
    page=browser.new_page(); samples=[]; count=0
    for w,h in [(1658,856),(390,844),(1920,800)]:
      page.set_viewport_size({'width':w,'height':h})
      for theme in ['light','dark']:
        load(page,theme)
        for risk in ['suspicious','danger']:
          for target in [risk,'safe']:
            transition(page,target)
            a=sample(page,220);b=sample(page,520);c=sample(page,1200)
            assert abs(a['x']-a['gx'])<.1 and abs(a['y']-a['gy'])<.1 and a['clip'].startswith('circle(0px') and a['under']=='visible' and 'data:image/svg+xml' in a['mask'],a
            assert a['eye']>.95 and a['orb']<.01 and a['heading']<.01,(w,h,theme,target,a)
            assert len([i for i in a['orbLayers'] if i['opacity']>.99])==1 and all(i['risk']!=target for i in a['orbLayers'] if i['opacity']>.99),a
            assert abs(float(b['clip'].split('px')[0][7:])-a['radius']*.10)<.2,b
            assert float(c['clip'].split('px')[0][7:])>float(b['clip'].split('px')[0][7:]),c
            d=sample(page,min(a['arrival']+340,1590));assert d['orb']>.95,d
            if w==1658 and risk=='danger':
              sample(page,220);page.screenshot(path=str(scenes/f'{theme}-{target}-eye-220.png'),animations='allow')
              sample(page,760);page.screenshot(path=str(scenes/f'{theme}-{target}-eye-760.png'),animations='allow')
            page.evaluate('window.cleanup()');assert cleaned(page);count+=1
    page.set_viewport_size({'width':1658,'height':856})
    for theme in ['light','dark']:
      load(page,theme)
      for risk in ['danger','safe']:
        transition(page,risk)
        result=page.evaluate('''()=>new Promise(resolve=>{const img=document.querySelector('.wayang-artwork--active');const steps=[],times=[];const t0=performance.now();let last=t0;function tick(t){times.push(t-last);last=t;const clip=getComputedStyle(img).clipPath;if(clip.startsWith('circle('))steps.push(parseFloat(clip.slice(7)));if(t-t0<1750)requestAnimationFrame(tick);else resolve({steps,times:times.slice(1)})}requestAnimationFrame(tick)})''')
        assert len(set(result['steps']))>=3 and all(b>=a-.01 for a,b in zip(result['steps'],result['steps'][1:])),result['steps']
        assert cleaned(page);samples+=result['times']
    load(page,'dark');transition(page,'danger');sample(page,650);page.evaluate('window.cleanup()');transition(page,'safe');sample(page,220);page.evaluate('window.cleanup()');assert cleaned(page)
    page.emulate_media(reduced_motion='reduce');assert page.evaluate("!cernoEye.shouldReveal({dark:true,risk:'safe'},{dark:true,risk:'danger'},matchMedia('(prefers-reduced-motion: reduce)').matches)")
    assert page.evaluate("!cernoEye.shouldReveal({dark:true,risk:'safe'},{dark:false,risk:'danger'},false)")
    browser.close()
print(f'{count}/24 bidirectional checkpoints, 4/4 natural-duration transitions, interruption and reduced-motion checks passed. RAF median={statistics.median(samples):.1f}ms, p95={sorted(samples)[int(.95*len(samples))-1]:.1f}ms (headless fixture, not hardware FPS guarantee).')
