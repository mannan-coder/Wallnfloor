import copy, io, json, tempfile, zipfile
from pathlib import Path
from PIL import Image
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, Client, override_settings
from django.urls import reverse
from .models import Page, ContentBlock, MediaAsset, PageRevision
from .visual_editor import document, token
from .editor_design import BLOCK_DEFAULTS, sanitize_inline

class VisualEditorTests(TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.override=override_settings(STUDIO_SITE_ROOT=Path(self.tmp.name),MEDIA_ROOT=Path(self.tmp.name)/'uploads')
        self.override.enable();self.addCleanup(self.override.disable)
        self.user=get_user_model().objects.create_superuser('visual-owner','editor@example.test','local-password')
        self.client.force_login(self.user)
        self.page=Page.objects.create(title='Visual guide',slug='visual-guide',kind='blog',seo_title='Visual title',seo_description='Description',body='Intro')
        self.one=ContentBlock.objects.create(page=self.page,kind='text',heading='First',text='First paragraph',position=10)
        self.two=ContentBlock.objects.create(page=self.page,kind='text',heading='Second',text='Second paragraph',position=20)
    def route(self,name): return reverse('studio:cms_visual'+name,args=[self.page.pk])
    def post(self,doc,t=None): return self.client.post(self.route('_save'),data=json.dumps({'token':t or token(self.page),'document':doc}),content_type='application/json')
    def test_visual_default_and_advanced_form(self):
        url=reverse('studio:core_page_change',args=[self.page.pk])
        self.assertRedirects(self.client.get(url),self.route(''),fetch_redirect_response=False)
        r=self.client.get(self.route(''))
        self.assertContains(r,'visual-state')
        self.assertContains(r,'Visual editor')
        self.assertContains(r,'First paragraph')
        self.assertContains(self.client.get(url+'?advanced=1'),'id_title')
    def test_order_style_and_rich_text_persist_in_export(self):
        d=document(self.page)
        d['blocks'].reverse()
        d['design'].update({'theme':'light','font':'serif','gap':34,'text_size':19,'width':850,'section_lines':False})
        d['blocks'][0]['design'].update({'align':'center','gap':40,'size':22,'image_width':70})
        d['blocks'][0]['rich']='<b>Bold</b> <em>italic</em><a href="https://example.test">Link</a><script>evil()</script><a href="javascript:evil()">Unsafe</a>'
        d['blocks'].append({'id':None,'kind':'separator','heading':'','text':'','rich':'','image':None,'target':None,'design':{**BLOCK_DEFAULTS,'line':'accent'}})
        r=self.post(d);self.assertEqual(r.status_code,200,r.content)
        self.page.refresh_from_db();self.assertEqual(self.page.appearance['gap'],34)
        self.assertEqual(list(self.page.blocks.values_list('pk',flat=True))[:2],[self.two.pk,self.one.pk])
        self.two.refresh_from_db();self.assertIn('<strong>Bold</strong>',self.two.rich_text);self.assertNotIn('javascript:',self.two.rich_text)
        self.assertEqual(self.two.appearance['gap'],40)
        preview=self.client.get(reverse('studio:cms_preview',args=[self.page.pk]))
        self.assertContains(preview,'data-theme="light"');self.assertContains(preview,'--block-gap:40px');self.assertContains(preview,'--doc-width:850px');self.assertContains(preview,'<strong>Bold</strong>',html=True)
        self.client.post(reverse('studio:cms_workflow',args=[self.page.pk]),{'action':'review'})
        self.client.post(reverse('studio:cms_workflow',args=[self.page.pk]),{'action':'approve'})
        response=self.client.get(reverse('studio:cms_export',args=[self.page.pk]))
        self.assertEqual(response.status_code,200,response.content[:300])
        html=zipfile.ZipFile(io.BytesIO(response.content)).read('visual-guide.html')
        self.assertIn(b'--block-gap:40px',html);self.assertIn(b'data-line="accent"',html)
        self.assertIn(b'<strong>Bold</strong>',html);self.assertNotIn(b'javascript:evil',html)
    def test_conflict_and_atomic_validation(self):
        current=token(self.page);d=document(self.page)
        d['title']='Changed';r=self.post(d,current);self.assertEqual(r.status_code,200,r.content)
        d['title']='Concurrent';self.assertEqual(self.post(d,current).status_code,409)
        self.page.refresh_from_db();d=document(self.page);d['design']['font']='url(evil)'
        self.assertEqual(self.post(d).status_code,400)
        self.page.refresh_from_db();self.assertEqual(self.page.title,'Changed')
        self.assertEqual(self.page.blocks.count(),2)
    def test_cross_page_id_rejected(self):
        another=Page.objects.create(title='Other',slug='other')
        stolen=ContentBlock.objects.create(page=another,text='Other')
        d=document(self.page);d['blocks'][0]['id']=stolen.pk
        self.assertEqual(self.post(d).status_code,400)
        self.assertEqual(self.page.blocks.count(),2);self.assertEqual(another.blocks.count(),1)
    def test_read_only_and_csrf(self):
        viewer=get_user_model().objects.create_user('readonly',password='test-password',is_staff=True)
        viewer.user_permissions.add(*Permission.objects.filter(content_type__app_label='core',codename__in=['view_page','view_mediaasset','view_menulink','view_category']))
        self.client.force_login(viewer)
        self.assertEqual(self.client.get(self.route('')).status_code,200)
        self.assertEqual(self.post(document(self.page)).status_code,403)
        client=Client(enforce_csrf_checks=True);client.force_login(self.user)
        self.assertEqual(client.post(self.route('_save'),data='{}',content_type='application/json').status_code,403)
    def test_upload_pick_and_draft_validation(self):
        stream=io.BytesIO();Image.new('RGB',(40,30),'#bca887').save(stream,'PNG')
        endpoint=reverse('studio:cms_visual_upload')
        r=self.client.post(endpoint,{'image':SimpleUploadedFile('sample.png',stream.getvalue(),content_type='image/png'),'title':'Room','alt':'A room','rights':'1','license':'Own photo'})
        self.assertEqual(r.status_code,201,r.content)
        item=r.json()['item'];self.assertEqual(self.client.get(item['url']).status_code,200)
        d=document(self.page);d['hero']=item['id']
        d['blocks'].append({'id':None,'kind':'image','heading':'','text':'Caption','rich':'','image':None,'target':None,'design':BLOCK_DEFAULTS})
        self.assertEqual(self.post(d).status_code,200)
        self.client.post(reverse('studio:cms_workflow',args=[self.page.pk]),{'action':'review'})
        self.page.refresh_from_db();self.assertEqual(self.page.status,'draft')
        d=document(self.page);d['blocks'][-1]['image']=item['id']
        self.assertEqual(self.post(d).status_code,200)
        self.assertEqual(self.client.get(reverse('studio:cms_visual_media')+'?q=Room').json()['items'][0]['id'],item['id'])
    def test_simple_page_creation(self):
        url=reverse('studio:cms_visual_new')
        r=self.client.post(url,{'title':'New room ideas','kind':'blog','slug':'','category':''})
        page=Page.objects.get(slug='blog-new-room-ideas')
        self.assertRedirects(r,reverse('studio:cms_visual',args=[page.pk]),fetch_redirect_response=False)
        self.assertEqual(page.seo_title,'New room ideas')
        r=self.client.post(url,{'title':'New room ideas','kind':'blog','slug':'','category':''})
        self.assertEqual(r.status_code,200)
        self.assertEqual(Page.objects.filter(slug='blog-new-room-ideas').count(),1)
    def test_sanitize_inline(self):
        safe=sanitize_inline('<img src=x onerror=alert(1)><b onclick="x">Hi</b><svg><script>x</script></svg><a href="javascript:x">bad</a><a href="flooring.html">Flooring</a>')
        self.assertEqual(safe,'<strong>Hi</strong>bad<a href="https://www.wallnfloor.com/flooring.html">Flooring</a>')
        self.assertEqual(sanitize_inline(safe),safe)
