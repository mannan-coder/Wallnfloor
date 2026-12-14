"""Check the real responsive candidate and daily article image correspondence."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1];BASE='http://127.0.0.1:8765/'
out=[]
with sync_playwright() as p:
    b=p.chromium.launch()
    for width in [375,1440]:
        c=b.new_context(viewport={'width':width,'height':900},device_scale_factor=1,reduced_motion='reduce')
        c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(BASE) else r.abort())
        c.add_init_script("localStorage.setItem('wf_consent_v3',JSON.stringify({choice:'essential',at:Date.now()}));")
        page=c.new_page()
        for f,sel in [('blog.html','.wf-journal-lead img'),('blog-kids-suede-vinyl.html','.blog-main-img'),('flooring-calculator.html','.wf-calculator-hero img')]:
            page.goto(BASE+f)
            if f=='blog.html':page.wait_for_function("document.querySelector('.wf-journal-lead .wf-journal-eyebrow')?.textContent.startsWith('Today')")
            img=page.locator(sel).first;img.wait_for(state='visible');img.evaluate("i=>i.decode()")
            data=img.evaluate("i=>({current:i.currentSrc,src:i.getAttribute('src'),srcset:i.getAttribute('srcset'),naturalWidth:i.naturalWidth})")
            assert data['srcset'] and data['naturalWidth']>0,(f,data)
            if width==375:assert '/responsive/' in data['current'],(f,data)
            if f=='blog.html':
                assert page.evaluate("""()=>[...document.querySelectorAll('.wf-journal-feature a')].every(a=>{const card=[...document.querySelectorAll('.blog-post-card')].find(c=>c.getAttribute('href')===a.getAttribute('href'));return card&&a.querySelector('img').getAttribute('srcset')===card.querySelector('img').getAttribute('srcset')})""")
            out.append({'page':f,'width':width,**data})
        c.close()
    b.close()
(ROOT/'batch06-responsive-report.json').write_text(json.dumps(out,indent=2))
print(json.dumps(out,indent=2))
