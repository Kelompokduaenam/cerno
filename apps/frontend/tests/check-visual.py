"""Offline browser tests using real TSX markup, CSS and WAAPI rotation helper.
Phase changes preserve the persistent elements, simulating React's DOM reconciliation.
"""
from playwright.sync_api import sync_playwright
from pathlib import Path
import mimetypes, sys, os, base64, re
root=Path(sys.argv[1]).resolve(); assets=Path(__file__).resolve().parents[1]/'public/assets'
fail=[]; total=0; cycles=0; idle_cases=0
states=['idle','scanning','safe','suspicious','danger']
css=(root/'scene.css').read_text()
encoded={p.name:'data:'+mimetypes.guess_type(p)[0]+';base64,'+base64.b64encode(p.read_bytes()).decode() for p in assets.iterdir() if p.suffix in ('.webp','.svg')}
def load(page,theme,state):
 html=(root/f'{theme}-{state}.html').read_text().replace('<link rel="stylesheet" href="/scene.css">','<style>'+css+'</style>')
 page.set_content(re.sub(r'src="/assets/([^"]+)"',lambda m:'src="'+encoded[m.group(1)]+'"',html));page.evaluate('Promise.all([...document.images].map(i=>i.decode()))')
def box(page):return page.locator('.guardian-wrap').bounding_box()
def same(a,b):return all(abs(a[k]-b[k])<.5 for k in ['x','y','width','height'])
patch='''({state,html})=>{window.eyeCleanup?.();const previous=document.querySelector('.wayang-artwork--active');const next=new DOMParser().parseFromString(html,'text/html');const q=s=>document.querySelector(s),n=s=>next.querySelector(s);for(const s of ['.app','.center-stage','.guardian','.input-area'])q(s).className=n(s).className;for(const s of ['.wayang-artwork','.guardian-orb']){const t=[...next.querySelectorAll(s)];[...document.querySelectorAll(s)].forEach((e,i)=>e.className=t[i].className)}const incoming=q('.wayang-artwork--active');if(previous!==incoming&&['safe','suspicious','danger'].includes(state)&&!matchMedia('(prefers-reduced-motion: reduce)').matches)window.eyeCleanup=window.cernoEye.revealFromEye(q('.wayang-backdrop'),previous,incoming,q('.wayang-eye-flash'));for(const s of ['.guardian-arrival','.risk-heading','.evidence-cloud','.scan-caption','.idle-caption','.idle-atmosphere','.idle-orbits']){q(s)?.remove();const e=n(s);if(e)q('.'+e.parentElement.classList[0]).append(e.cloneNode(true))}for(const s of ['.guardian-readout','.input-area'])q(s).innerHTML=n(s).innerHTML;window.cernoMotion.syncOrbRotation(q('.orb-rotor'),state,matchMedia('(prefers-reduced-motion: reduce)').matches);}'''
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE','/usr/bin/chromium'),args=['--no-sandbox']);page=browser.new_page(reduced_motion='reduce')
 for w,h in [(1549,960),(971,602),(1658,856),(1366,768),(390,844),(320,568),(1920,800)]:
  page.set_viewport_size({'width':w,'height':h})
  for theme in ['light','dark']:
   anchor=None
   load(page,theme,"idle");page.add_script_tag(path=str(root/"motion-test.js"))
   for state in states:
    page.evaluate(patch,{"html":(root/f"{theme}-{state}.html").read_text(),"state":state});page.wait_for_timeout(20);total+=1
    issues=page.evaluate('''()=>{const q=s=>document.querySelector(s),rect=s=>q(s).getBoundingClientRect(),issues=[];const stage=rect('.stage'),o=rect('.guardian-wrap'),controls=rect('.input-area'),rail=rect('.rail'),bg=q('.wayang-artwork--active'),orb=q('.guardian-orb--active');if(!bg.complete||bg.naturalWidth!==2724||!orb.complete||orb.naturalWidth!==275)issues.push('asset');if(getComputedStyle(bg).filter!=='none')issues.push('filter');if(rect('.brand-wordmark').right>rect('.brand-logo').left+1)issues.push('logo order');if(document.documentElement.scrollWidth>innerWidth)issues.push('overflow');if(o.bottom>controls.top)issues.push('orb overlaps input');if(q('.idle-caption')&&rect('.idle-caption').bottom>controls.top)issues.push('idle caption overlaps input');const intersects=(a,b)=>a.left<b.right&&a.right>b.left&&a.top<b.bottom&&a.bottom>b.top;if(q('.risk-heading')){if(rect('.risk-heading').bottom>o.top+o.height*.1)issues.push('heading overlaps orb');for(const el of document.querySelectorAll('.evidence-cloud > span')){const c=el.getBoundingClientRect();if(c.left<0||c.right>stage.right||c.bottom>controls.top||intersects(c,rail))issues.push('chip outside usable area')}}if(innerWidth===1549||innerWidth===1658){if(Math.abs((o.x+o.width/2)/innerWidth-.30045)>.002||Math.abs((o.y+o.height/2)/stage.height-.51495)>.002||Math.abs(o.width/innerWidth-.20185)>.002)issues.push('reference geometry')}return issues}''')
    current=box(page)
    if anchor is None:anchor=current
    elif not same(anchor,current):issues.append('anchor moved')
    if issues:fail.append((w,h,theme,state,issues))
    if (w,h)==(1658,856) and state in ['idle','danger']:page.screenshot(path=str(root/f'{w}-{theme}-{state}.png'))
 page.emulate_media(reduced_motion='no-preference')
 for w,h in [(1658,856),(390,844)]:
  page.set_viewport_size({'width':w,'height':h})
  for theme in ['light','dark']:
   for risk in states[2:]:
    load(page,theme,'idle');page.add_script_tag(path=str(root/'motion-test.js'));page.add_script_tag(path=str(root/'eye-test.js'));anchor=box(page);issues=[]
    page.evaluate(patch,{'html':(root/f'{theme}-scanning.html').read_text(),'state':'scanning'});page.wait_for_timeout(130)
    a=page.evaluate("getComputedStyle(document.querySelector('.orb-rotor')).transform");page.wait_for_timeout(140);b=page.evaluate("getComputedStyle(document.querySelector('.orb-rotor')).transform")
    if a==b or b=='none':issues.append('rotation stopped')
    if not same(anchor,box(page)):issues.append('scan moved anchor')
    page.evaluate(patch,{'html':(root/f'{theme}-{risk}.html').read_text(),'state':risk});page.wait_for_timeout(230)
    if risk!='safe':
     clip=page.evaluate("getComputedStyle(document.querySelector('.wayang-artwork--active')).clipPath")
     if not clip.startswith('circle('):issues.append(f'no spatial reveal {clip}')
    if not same(anchor,box(page)):issues.append('result moved anchor')
    if w==1658 and theme=='dark' and risk=='danger':page.screenshot(path=str(root/'transition.png'))
    page.wait_for_timeout(1150)
    result=page.evaluate('''()=>{const q=s=>document.querySelector(s),op=s=>+getComputedStyle(q(s)).opacity;const names=s=>q(s).getAnimations({subtree:true}).filter(a=>a.playState==='running').map(a=>a.animationName);return {bg:op('.wayang-artwork--active'),orb:op('.guardian-orb--active'),previous:[...document.querySelectorAll('.wayang-artwork:not(.wayang-artwork--active)')].map(e=>getComputedStyle(e).visibility==='visible'),rotation:getComputedStyle(q('.orb-rotor')).transform,score:op('.guardian-readout strong'),chips:names('.evidence-cloud'),guardian:names('.guardian'),wayang:names('.wayang-backdrop')}}''')
    if result['bg']!=1 or result['orb']!=1 or any(result['previous']):issues.append('background/orb did not settle')
    if result['rotation'] not in ('none','matrix(1, 0, 0, 1, 0, 0)'):issues.append('rotation did not settle')
    if result['score']!=1:issues.append('score invisible')
    if 'indicator-drift' not in result['chips'] or not {'crystal-breathe','crystal-sheen'}<=set(result['guardian']) or 'wayang-breathe' not in result['wayang']:issues.append('micro-animation stopped')
    page.evaluate(patch,{'html':(root/f'{theme}-idle.html').read_text(),'state':'idle'})
    if not same(anchor,box(page)) or page.locator('.guardian-readout strong').count():issues.append('reset moved anchor or retained score')
    if issues:fail.append((w,h,theme,risk,issues))
    cycles+=1
 page.emulate_media(reduced_motion='reduce');load(page,'dark','idle');page.add_script_tag(path=str(root/'motion-test.js'));page.evaluate(patch,{'html':(root/'dark-scanning.html').read_text(),'state':'scanning'});page.evaluate(patch,{'html':(root/'dark-danger.html').read_text(),'state':'danger'});page.wait_for_timeout(100)
 if page.evaluate("getComputedStyle(document.querySelector('.orb-rotor')).transform!=='none'||+getComputedStyle(document.querySelector('.wayang-artwork--active')).opacity!==1||+getComputedStyle(document.querySelector('.guardian-readout strong')).opacity!==1"):fail.append(('reduced motion','phase animation not skipped'))
 for theme in ['light','dark']:
  page.emulate_media(reduced_motion='no-preference');load(page,theme,'idle');page.wait_for_timeout(200);idle_cases+=1
  before=page.evaluate("getComputedStyle(document.querySelector('.idle-orbit--outer')).transform");page.wait_for_timeout(200);after=page.evaluate("getComputedStyle(document.querySelector('.idle-orbit--outer')).transform")
  names=page.evaluate("[...document.querySelector('.stage').getAnimations({subtree:true})].filter(a=>a.playState==='running').map(a=>a.animationName)")
  if before==after or not {'idle-orbit-spin','idle-pulse-out','idle-glint','idle-flow','idle-crystal-breathe'}<=set(names):fail.append((theme,'idle motion not running'))
  page.emulate_media(reduced_motion='reduce');page.wait_for_timeout(80)
  if page.locator('.idle-orbits').is_visible() or page.locator('.idle-atmosphere').is_visible():fail.append((theme,'idle reduced motion not respected'))
 browser.close()
print('Geometry:',total,'Motion cycles:',cycles,'Reduced-motion: 1','Idle motion:',idle_cases,'Issues:',fail,flush=True)
if fail:raise SystemExit(1)
