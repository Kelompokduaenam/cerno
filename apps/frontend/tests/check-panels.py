"""Responsive browser checks for real compiled TSX panel fixtures (offline)."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys, os, re, base64
root=Path(sys.argv[1]).resolve(); assets=Path(__file__).resolve().parents[1]/'public/assets'
css=(root/'scene.css').read_text()
def load(page,theme,risk,panel):
    html=(root/f'{theme}-{risk}-{panel}.html').read_text().replace('<link rel="stylesheet" href="/scene.css">','<style>'+css+'</style>')
    html=re.sub(r'src="/assets/([^\"]+)"',lambda m:'src="data:image/svg+xml;base64,'+base64.b64encode((assets/m.group(1)).read_bytes()).decode()+'"',html)
    page.set_content(html)
    page.evaluate('Promise.all([...document.images].map(i=>i.decode()))')
    page.evaluate("document.fonts.ready.then(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))))")
issues=[]; cases=0
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE','/usr/bin/chromium'),args=['--no-sandbox']); page=browser.new_page(reduced_motion='reduce')
    for width,height in [(1440,900),(1024,768),(390,844),(320,568)]:
        page.set_viewport_size({'width':width,'height':height})
        for theme in ['light','dark']:
            for risk in ['safe','suspicious','danger']:
                for panel in ['detail','auth']:
                    load(page,theme,risk,panel); cases+=1
                    errors=page.evaluate('''()=>{const q=s=>document.querySelector(s),r=s=>q(s).getBoundingClientRect(),issues=[];if(document.documentElement.scrollWidth>innerWidth)issues.push('page overflow');const panel=r('.sheet'),header=r('.sheet-header'),body=r('.sheet-body');if(panel.top<-.5||panel.bottom>innerHeight+.5||body.top<header.bottom-.5||body.bottom>panel.bottom+.5)issues.push('panel bounds');if(q('.sheet-body').scrollWidth>q('.sheet-body').clientWidth+2)issues.push('body overflow');if(q('.detail-overview')){const children=[...q('.sheet-body').children];for(let i=1;i<children.length;i++)if(children[i].getBoundingClientRect().top-children[i-1].getBoundingClientRect().bottom<13)issues.push('section gap');if(document.querySelectorAll('.decision-block button[aria-pressed="true"]').length)issues.push('assumed answer');if(!q('.feedback-card button[type="submit"]').disabled)issues.push('feedback default');if(q('.detail-disclosure').open)issues.push('technical disclosure default');}else if(!q('.auth-logo img').naturalWidth)issues.push('logo');return issues}''')
                    if panel=='detail':
                        header=page.locator('.sheet-header').bounding_box(); page.locator('.detail-disclosure summary').first.click(); assert page.locator('.detail-disclosure').evaluate('(e)=>e.open'); page.locator('.sheet-body').evaluate('(e)=>e.scrollTop=e.scrollHeight');
                        if any(abs(page.locator('.sheet-header').bounding_box()[k]-header[k])>0.5 for k in header):errors.append('header moves on scroll')
                        if not page.locator('.detail-end .button').is_visible(): errors.append('end unavailable')
                    if errors:issues.append((width,height,theme,risk,panel,errors))
                    if (width,height)==(1440,900) and risk=='danger' and theme=='dark':
                        page.locator('.sheet-body').evaluate('(e)=>e.scrollTop=0'); page.screenshot(path=str(root/f'{theme}-{risk}-{panel}-desktop.png'))
    browser.close()
print('Panel scenarios:',cases,'Issues:',issues)
if issues:raise SystemExit(1)
