"""Local browser regression: no external calls or live website changes."""
import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE","studio.settings")
import django
django.setup()
from django.contrib.auth import get_user_model
from playwright.sync_api import sync_playwright
from pathlib import Path
from uuid import uuid4
from django.contrib.auth.models import Permission
User=get_user_model()
username="browser-"+uuid4().hex[:10]
password=uuid4().hex+uuid4().hex
user=User.objects.create_superuser(username,"qa@example.test",password)
limited=User.objects.create_user(username+"-limited",password=password,is_staff=True)
limited.user_permissions.add(Permission.objects.get(content_type__app_label="core",codename="view_page"))
out=Path("qa-screenshots");out.mkdir(exist_ok=True)
base="http://127.0.0.1:8090"
checks=0
try:
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get("STUDIO_QA_CHROMIUM"))
        for width,height in [(1440,900),(1024,768),(768,1024),(375,812),(320,720)]:
            ctx=browser.new_context(viewport={"width":width,"height":height},reduced_motion="reduce")
            ctx.route("**/*",lambda route:route.continue_() if route.request.url.startswith(base+"/") else route.abort())
            page=ctx.new_page()
            errors=[]
            page.on("pageerror",lambda e:errors.append(str(e)))
            page.goto(base+"/admin/")
            page.locator("#id_username").fill(username)
            page.locator("#id_password").fill(password)
            page.locator('input[type="submit"]').click()
            page.locator(".wf-metrics").wait_for()
            assert page.locator(".wf-metric").count()==6
            assert page.locator(".wf-module-card").count()==16
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2"), f"dashboard overflow {width}: " + str(page.evaluate("({innerWidth, width:document.documentElement.clientWidth, mobile:matchMedia('(max-width:767px)').matches, header:getComputedStyle(document.querySelector('#header')).display, heading:getComputedStyle(document.querySelector('.wf-dashboard-heading')).display})")) + str(page.evaluate("Array.from(document.querySelectorAll('*')).filter(x=>x.getBoundingClientRect().right>innerWidth+2).slice(0,15).map(x=>[x.tagName,x.id,x.className,x.getBoundingClientRect().right])"))
            assert page.locator("#wf-nav-details").evaluate("(el)=>el.open")== (width>900)
            page.screenshot(path=str(out/f"overview-{width}.png"),full_page=True)
            if width<=900:
                page.locator("#wf-nav-details summary").click()
            page.locator(".wf-studio-sidebar a",has_text="Content pages").click()
            page.locator("#result_list").wait_for()
            assert page.locator('.wf-nav-link.is-active',has_text="Content pages").count()==1
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2"),f"list overflow {width}"
            page.locator("#result_list tbody th a").first.click()
            page.locator("#id_title").wait_for()
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2"),f"form overflow {width}"
            assert not errors,errors
            page.goto(base+"/admin/monetization/")
            page.get_by_role("heading",name="Advertisement Manager").wait_for()
            assert page.locator("#wf-ad-page").is_visible()
            page.locator("#wf-ad-page").select_option("home")
            page.get_by_role("button",name="Preview plan").click()
            assert "Available slots: 0" in page.locator("#content").inner_text()
            page.screenshot(path=str(out/f"advertisements-{width}.png"),full_page=True)
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2"),f"ads overflow {width}"
            page.goto(base+"/admin/content/")
            page.get_by_role("heading",name="Content Studio",exact=True).last.wait_for()
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2"),f"CMS overflow {width}"
            href=page.locator(".wf-ad-table a",has_text="Preview").first.get_attribute("href")
            page.goto(base+href)
            assert page.locator(".preview").is_visible()
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2"),f"CMS preview overflow {width}"
            page.screenshot(path=str(out/f"cms-preview-{width}.png"),full_page=True)
            checks+=6
            ctx.close()
        ctx=browser.new_context(viewport={"width":1280,"height":800})
        page=ctx.new_page()
        page.goto(base+"/admin/")
        page.locator("#id_username").fill(limited.username)
        page.locator("#id_password").fill(password)
        page.locator('input[type="submit"]').click()
        page.locator(".wf-metrics").wait_for()
        assert page.locator(".wf-module-card").count()==1
        assert page.locator(".wf-metric").count()==3
        assert page.goto(base+"/admin/core/adnetwork/").status==403
        checks+=1
        ctx.close()
        browser.close()
    print(f"{checks} browser regression checks passed")
finally:
    User.objects.filter(pk__in=[user.pk,limited.pk]).delete()
