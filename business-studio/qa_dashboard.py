"""Local browser regression: no external calls or live website changes."""
import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE","studio.settings")
import django
django.setup()
from django.contrib.auth import get_user_model
from playwright.sync_api import sync_playwright
from pathlib import Path
import io,re
from PIL import Image
from core.models import Page, ContentBlock
from uuid import uuid4
from django.contrib.auth.models import Permission
User=get_user_model()
username="browser-"+uuid4().hex[:10]
password=uuid4().hex+uuid4().hex
user=User.objects.create_superuser(username,"qa@example.test",password)
limited=User.objects.create_user(username+"-limited",password=password,is_staff=True)
limited.user_permissions.add(Permission.objects.get(content_type__app_label="core",codename="view_page"))
fixture=Page.objects.create(title="QA Visual Draft",slug="qa-visual-"+uuid4().hex[:10],kind="blog",seo_title="QA visual",seo_description="QA description")
ContentBlock.objects.create(page=fixture,kind="text",heading="First section",text="First paragraph",position=10)
ContentBlock.objects.create(page=fixture,kind="text",heading="Second section",text="Second paragraph",position=20)
imported=Page.objects.filter(slug="zebra-blinds",imported_at__isnull=False).first()
imported_pk=imported.pk if imported else None
imported_count=imported.blocks.count() if imported else 0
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
            page.wait_for_load_state("domcontentloaded")
            page.wait_for_function("document.getElementById('wf-nav-details').open === (innerWidth > 900)",timeout=5000)
            assert page.locator("#wf-nav-details").evaluate("(el)=>el.open")== (width>900)
            page.screenshot(path=str(out/f"overview-{width}.png"),full_page=True)
            if width<=900:
                page.locator("#wf-nav-details summary").click()
            page.locator(".wf-studio-sidebar a",has_text="Content pages").click()
            page.locator("#result_list").wait_for()
            assert page.locator('.wf-nav-link.is-active',has_text="Content pages").count()==1
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2"),f"list overflow {width}"
            if width==1440:
                page.locator(".action-select").first.check()
                page.locator("#selected-actions a",has_text="Delete").wait_for()
                page.locator("#selected-actions a",has_text="Edit").wait_for()
                page.locator(".action-select").first.uncheck()
            page.locator("#result_list tbody th a").first.click()
            page.locator("#ve-document h1").wait_for()
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2"),f"visual editor overflow {width}"
            page.goto(base+f"/admin/content/{fixture.pk}/edit/")
            page.locator("#ve-document h1").wait_for()
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2"),f"visual fixture overflow {width}"
            page.screenshot(path=str(out/f"visual-editor-{width}.png"),full_page=False)
            if width==1440:
                page.locator("#ve-document h1").fill("Updated visual guide")
                page.locator('[data-block-index="0"] .doc-copy').fill("Edited from the canvas")
                page.locator('[data-block-index="0"] .doc-heading').click()
                page.get_by_role("button",name="↓ Down",exact=True).click()
                assert page.locator('[data-block-index="0"] .doc-heading').inner_text()=="Second section"
                page.get_by_role("button",name="Page",exact=True).click()
                page.locator('select[aria-label="Theme"]').select_option("light")
                assert page.locator("#ve-document").get_attribute("data-theme")=="light"
                slider=page.locator('input[aria-label="Default block spacing"]')
                slider.evaluate("(e)=>{e.value=38;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))}")
                assert page.locator("#ve-document").evaluate("e=>e.style.getPropertyValue('--doc-gap')")=="38px"
                page.get_by_role("button",name="Add block",exact=False).first.click()
                page.locator("#ve-inserter").get_by_role("button",name=re.compile("Separator")).click()
                assert page.locator("#ve-document .doc-separator").count()==1
                page.locator("#ve-add").click()
                page.locator("#ve-inserter").get_by_role("button",name=re.compile("Image")).click()
                page.locator("#ve-media").wait_for(state="visible")
                page.locator("#ve-upload-toggle").click()
                buf=io.BytesIO();Image.new("RGB",(320,240),"#a99d89").save(buf,"PNG")
                page.locator("#ve-upload-form input[name=image]").set_input_files({"name":"qa-room.png","mimeType":"image/png","buffer":buf.getvalue()})
                page.locator("#ve-upload-form input[name=title]").fill("QA image")
                page.locator("#ve-upload-form input[name=alt]").fill("A sample room")
                page.locator("#ve-upload-form input[name=license]").fill("QA synthetic image")
                page.locator("#ve-upload-form input[name=rights]").check()
                page.get_by_role("button",name="Upload and use image").click()
                page.locator("#ve-media").wait_for(state="hidden")
                page.locator("#ve-document .doc-photo").wait_for()
                page.get_by_role("button",name="Save draft",exact=True).click()
                page.wait_for_function("document.querySelector('#ve-status').textContent.includes('saved') && document.querySelector('#ve-save').disabled")
                page.reload()
                page.locator("#ve-document h1").wait_for()
                assert page.locator("#ve-document h1").inner_text()=="Updated visual guide"
                assert page.locator("#ve-document").get_attribute("data-theme")=="light"
                assert page.locator("#ve-document .doc-separator").count()==1
                assert page.locator("#ve-document .doc-photo").count()==1
                assert page.locator('[data-block-index="0"] .doc-heading').inner_text()=="Second section"
                page.get_by_role("button",name="Mobile",exact=True).click()
                assert page.locator("#ve-canvas").get_attribute("data-device")=="mobile"
                page.get_by_role("button",name="Preview layout",exact=True).click()
                assert page.locator("#ve-workspace").evaluate("e=>e.classList.contains('is-preview')")
                page.goto(base+f"/admin/content/{fixture.pk}/preview/")
                assert page.locator(".wf-document").get_attribute("data-theme")=="light"
                assert page.locator(".doc-separator").count()==1
                assert page.locator(".doc-photo").count()==1
                page.locator(".doc-photo").scroll_into_view_if_needed()
                page.wait_for_function("document.querySelector('.doc-photo').naturalWidth>0")
                page.screenshot(path=str(out/"visual-saved-preview.png"),full_page=True)
                # Real imported content: visual canvas displays complete ordered blocks.
                if imported_pk:
                    page.goto(base+f"/admin/content/{imported_pk}/edit/")
                    page.locator("#ve-document h1").wait_for()
                    assert page.locator(".doc-block[data-block-index]").count()==imported_count
                    page.screenshot(path=str(out/"visual-imported-article.png"),full_page=False)
                    page.locator("#ve-document h1").fill("Unsaved QA example")
                    page.locator("#ve-exit").click()
                    page.locator("#exit-confirm").wait_for()
                    page.locator("#discard-exit").click()
                    page.wait_for_url(base+"/admin/content/")
                    page.goto(base+"/admin/content/new/")
                    page.locator('input[value="copy"]').check()
                    page.locator("#id_source").select_option(str(imported_pk))
                    assert page.locator("#preview-source").is_visible()
                    page.goto(base+"/admin/core/menulink/")
                    assert page.locator("#rows .item").count()==6
                    quote=page.locator("#sample header > nav a.nb-primary",has_text="Get Quote")
                    assert quote.count()==1
                    assert quote.evaluate("el=>getComputedStyle(el).backgroundColor")=="rgb(196, 20, 27)"
                    quote.click()
                    assert page.locator("#type").input_value()=="whatsapp"
                    assert page.locator("#appearance").input_value()=="primary"
                    assert page.locator("#new-tab").is_checked()
                    assert page.locator("#contact-value").input_value().startswith("+")
                    page.locator("#link-dialog [data-close]").click()
                    # Saved previews use the real destination while the builder edits.
                    page.goto(base+f"/admin/content/{fixture.pk}/preview/")
                    quote=page.locator("header > nav a.nb-primary",has_text="Get Quote")
                    assert quote.get_attribute("href").startswith("https://wa.me/")
                    assert quote.get_attribute("target")=="_blank"
                    page.goto(base+"/admin/core/menulink/")
                    checks+=7
                    page.locator('[data-area="drawer"]').click()
                    assert page.locator("#rows .item").count()==14
                    page.locator('[data-area="footer"]').click()
                    assert page.locator("#rows .item").count()==9
                    page.locator("#setting-footer_style").select_option("columns")
                    page.locator("#setting-footer_position").select_option("right")
                    page.locator("#rows .item").first.get_by_text("Hide",exact=True).click()
                    assert page.locator("#sample footer nav a").count()==8
                    page.locator("#save-nav").click()
                    page.get_by_text("Saved for all CMS pages").wait_for(timeout=6000)
                    page.reload()
                    page.locator('[data-area="footer"]').click()
                    assert page.locator("#sample footer").get_attribute("data-style")=="columns"
                    page.locator("#rows .item").first.get_by_text("Show",exact=True).click()
                    page.locator("#setting-footer_style").select_option("line")
                    page.locator("#setting-footer_position").select_option("left")
                    page.locator("#save-nav").click()
                    page.get_by_text("Saved for all CMS pages").wait_for(timeout=6000)
                    page.get_by_role("button",name="Extra menu",exact=True).click()
                    page.locator("#add-link").click()
                    page.locator("#label").fill("Test footer link")
                    page.locator("#appearance").select_option("outline")
                    page.locator("#page").select_option(str(fixture.pk))
                    page.get_by_text("Apply to preview").click()
                    assert page.locator("#sample .nb-extra a.nb-outline").inner_text()=="Test footer link"
                    page.locator('[data-area="header"]').click()
                    page.locator("#setting-header_logo").select_option(label=page.locator("#setting-header_logo option",has_text="QA image").first.inner_text())
                    page.wait_for_function("document.querySelector('#sample header img')?.naturalWidth>0",timeout=5000)
                    page.once("dialog",lambda d:d.accept())
                    page.locator("#reset-nav").click()
                    assert page.locator("#sample .nb-extra").count()==0
                    checks+=8
                    page.goto(base+"/admin/core/category/")
                    page.locator(".wf-row-action",has_text="Delete").first.wait_for()
                checks+=9
            checks+=1
            assert not errors,errors
            page.goto(base+"/admin/core/menulink/")
            page.locator("#rows .item").first.wait_for()
            page.locator('[data-width="375px"]').click()
            page.locator('[data-area="drawer"]').click()
            assert page.locator("#sample details").evaluate("e=>e.open")
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2"),f"menu overflow {width}"
            page.screenshot(path=str(out/f"navigation-{width}.png"))
            checks+=2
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
            if imported_pk:
                page.goto(base+"/admin/content/?p=5&size=30&sort=recent")
                assert page.locator(".studio-pages strong").first.inner_text()=="5"
                page.locator('.studio-pages a[aria-label="Page 1"]').last.click()
                assert page.locator(".studio-pages strong").first.inner_text()=="1"
                assert "sort=recent" in page.url
                assert fixture.slug in page.locator(".studio-list tbody tr").first.inner_text()
                page.screenshot(path=str(out/f"studio-list-{width}.png"))
                checks+=4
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
    fixture.delete()
    User.objects.filter(pk__in=[user.pk,limited.pk]).delete()
