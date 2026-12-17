"""Verify coverage selector UI, totals, invalidation and responsive geometry."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
BASE='http://127.0.0.1:8765/'
issues=[];checks=[]
def verify(page,name,fn):
    try:fn();checks.append(name)
    except Exception as e:issues.append(name+': '+str(e))
def open_page(page,path):
    page.goto(BASE+path,wait_until='domcontentloaded')
    consent=page.get_by_role('button',name='Essential only',exact=True)
    if consent.count() and consent.first.is_visible():consent.first.click()
def fill(page,prefix,values):
    for k,v in values.items():page.locator('#'+prefix+'-'+k).fill(str(v))
def calculate(page,prefix,expected):
    page.locator('#'+prefix+'-calc-btn').click()
    total=page.locator('#m-total' if prefix=='m' else '#wf-report-total')
    total.wait_for(state='visible',timeout=6000)
    assert expected in total.inner_text(),total.inner_text()
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+2'),'horizontal overflow'
def select_count(page,scope,n):
    page.locator('#'+scope+'-count').select_option(str(n))
def dimensions(page,scope,index,l,w):
    page.locator('#'+scope+'-row-'+str(index)+'-length').fill(str(l))
    page.locator('#'+scope+'-row-'+str(index)+'-second').fill(str(w))
with sync_playwright() as p:
    browser=p.chromium.launch()
    for width in (375,1440):
        ctx=browser.new_context(viewport={'width':width,'height':900},reduced_motion='reduce')
        ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith(BASE) else r.abort())
        page=ctx.new_page()
        def quick():
            open_page(page,'interior-cost-calculator.html');fill(page,'m',{'length':14,'width':12,'height':9})
            page.locator('[data-cat="wallpaper"]').click()
            for i in (2,3,4):page.locator('#m-scope-wallpaper-wall-'+str(i)).uncheck()
            calculate(page,'m','11,500')
            page.locator('[data-cat="flooring"]').click()
            select_count(page,'m-scope-flooring',2);dimensions(page,'m-scope-flooring',1,10,10)
            calculate(page,'m','72,565')
            assert '295' in page.locator('#m-lines').inner_text()
            page.locator('#m-scope-wallpaper-wall-1').uncheck()
            assert page.locator('#m-box').is_hidden()
            page.locator('#m-calc-btn').click()
            assert page.locator('#m-error').is_visible() and page.locator('#m-box').is_hidden()
        verify(page,f'{width}: quick single wall + two floors and invalid selection',quick)
        def wallpaper():
            open_page(page,'wallpaper-calculator.html');fill(page,'c',{'length':14,'width':12,'height':9})
            calculate(page,'c','34,500')
            for i in (2,3,4):page.locator('#c-scope-wallpaper-wall-'+str(i)).uncheck()
            calculate(page,'c','11,500')
            page.locator('#c-scope-wallpaper [data-mode="custom"]').click()
            select_count(page,'c-scope-wallpaper',2)
            dimensions(page,'c-scope-wallpaper',0,14,9);dimensions(page,'c-scope-wallpaper',1,12,8)
            page.locator('#c-scope-wallpaper-row-0-openings').fill('20')
            calculate(page,'c','20,125')
            assert 'Net wall area' in page.locator('#wf-report-quantity').inner_text()
        verify(page,f'{width}: wallpaper full, selected and mixed-height walls',wallpaper)
        for cat,values,second,expected in [
          ('flooring',{'length':14,'width':12},(10,10),'61,065'),
          ('ceiling',{'length':14,'width':12},(10,10),'40,200'),
          ('wall-panel',{'length':10,'height':8},(6,9),'44,400'),
          ('curtains',{'length':6,'width':8},(4,7),'34,960')]:
            def multi(cat=cat,values=values,second=second,expected=expected):
                open_page(page,cat+'-calculator.html');fill(page,'c',values)
                select_count(page,'c-scope-'+cat,2);dimensions(page,'c-scope-'+cat,1,*second)
                calculate(page,'c',expected)
            verify(page,f'{width}: {cat} multiple measured surfaces',multi)
        def moulding():
            open_page(page,'moulding-calculator.html');fill(page,'c',{'length':14,'width':12})
            for i in (3,4):page.locator('#c-scope-moulding-wall-'+str(i)).uncheck()
            calculate(page,'c','2,088')
        verify(page,f'{width}: moulding two trim runs',moulding)
        def blinds():
            open_page(page,'blinds-calculator.html');fill(page,'c',{'length':2,'width':2,'qty':2,'minimum-area':10})
            calculate(page,'c','3,960')
            page.locator('#c-scope-blinds [data-mode="custom"]').click()
            select_count(page,'c-scope-blinds',2);dimensions(page,'c-scope-blinds',0,2,2);dimensions(page,'c-scope-blinds',1,4,5)
            calculate(page,'c','5,940')
        verify(page,f'{width}: blinds identical and distinct windows',blinds)
        ctx.close()
    browser.close()
report={'checks':checks,'issues':issues}
Path('calculator-scope-report.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
if issues:raise SystemExit(1)
