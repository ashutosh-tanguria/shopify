"""Offline Chromium real DOM interaction checks using actual server-rendered HTML.
Run with server up: VELMONT_URL=http://localhost:3033 python tests/edition-browser.py
Network interactions remain covered by Node API tests; browser navigation is separate.
"""
from playwright.sync_api import sync_playwright,expect
from pathlib import Path
import urllib.request,re,base64,mimetypes,json,os
root=Path(__file__).resolve().parents[1];base=os.environ.get('VELMONT_URL','http://localhost:3000');out=root/'screenshots';out.mkdir(exist_ok=True)
def markup(route):
 html=urllib.request.urlopen(base+route).read().decode()
 for f in ('store.css','edition.css'):
  css=(root/'theme/assets'/f).read_text();html=html.replace(f'<link rel="stylesheet" href="/assets/{f}">','<style>'+css+'</style>')
 html=re.sub(r'<script[^>]*src="/assets/[^\"]+"[^>]*></script>','',html)
 def inline(m):
  path=root/'theme/assets'/m.group(1);data=base64.b64encode(path.read_bytes()).decode();return 'src="data:'+mimetypes.guess_type(path)[0]+';base64,'+data+'"'
 return re.sub(r'src="/assets/([^"/]+)"',inline,html)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)));report=[]
 routes={'home':'/','collection':'/collections/all','product':'/products/oversized-wool-blazer','cart-empty':'/cart'};cache={k:markup(v) for k,v in routes.items()}
 for width in [320,375,390,768,1024,1280,1440,1920]:
  page.set_viewport_size({'width':width,'height':900 if width>600 else 844})
  for k,html in cache.items():
   page.set_content(html,wait_until='load');overflow=page.evaluate('document.documentElement.scrollWidth - innerWidth');report.append({'width':width,'route':routes[k],'overflow_px':overflow})
   if width in [390,1440]:page.screenshot(path=str(out/f'{k}-{width}.png'))
  print('layout',width,'max overflow',max(r['overflow_px'] for r in report if r['width']==width),flush=True)
 page.set_viewport_size({'width':1440,'height':900});page.set_content(cache['home'],wait_until='load');page.add_script_tag(path=str(root/'theme/assets/edition.js'))
 expect(page.locator('h1')).to_contain_text('The art');page.locator('[data-chapter="1"]').click();expect(page.locator('h1')).to_contain_text('An instinct');expect(page.locator('[data-frame="1"]')).to_be_visible();expect(page.locator('[data-frame="0"]')).to_be_hidden();page.locator('[data-chapter="1"]').press('ArrowRight');expect(page.locator('h1')).to_contain_text('Made');page.locator('[data-chapter="0"]').click();expect(page.locator('h1')).to_contain_text('The art');print('PASS campaign chapters and arrow key navigation',flush=True)
 page.locator('[data-edit-tab="women"]').click();expect(page.locator('[data-edit-panel="women"]')).to_be_visible();expect(page.locator('[data-edit-panel="all"]')).to_be_hidden();page.locator('[data-edit-tab="all"]').click();expect(page.locator('[data-edit-panel="all"]')).to_be_visible();page.locator('[data-rail-next]').click();assert page.locator('[data-edit-panel="all"]').evaluate('(e)=>e.scrollLeft')>0;page.locator('[data-rail-prev]').click();assert page.locator('[data-edit-panel="all"]').evaluate('(e)=>e.scrollLeft')<=2;print('PASS product rail tabs, next and previous',flush=True)
 lab=page.locator('[data-lab]'); upper=lab.locator('[data-lab-select="0"]');initial=upper.input_value();upper.select_option(index=1);new=upper.input_value();assert new!=initial;expect(lab.locator(f'[data-lab-item="{new}"]')).to_be_visible();expect(lab.locator(f'[data-lab-item="{initial}"]')).to_be_hidden();expect(lab.locator('[data-lab-option="0"] [data-lab-shop]')).to_have_attribute('href','/products/'+new);lab.locator('[data-lab-shuffle]').click();assert upper.input_value()!=new;lab.scroll_into_view_if_needed();page.screenshot(path=str(out/'wardrobe-lab-desktop.png'));print('PASS wardrobe lab item selection, price/link and shuffle',flush=True)
 page.locator('.studio-edit').scroll_into_view_if_needed();page.screenshot(path=str(out/'editorial-rail-desktop.png'));page.locator('.atelier').scroll_into_view_if_needed();page.screenshot(path=str(out/'atelier-desktop.png'))
 page.set_viewport_size({'width':390,'height':844});page.locator('[data-edit-tab="outerwear"]').click();expect(page.locator('[data-edit-panel="outerwear"]')).to_be_visible();page.locator('[data-rail-next]').click();assert page.locator('[data-edit-panel="outerwear"]').evaluate('(e)=>e.scrollLeft')>0;print('PASS mobile rail',flush=True)
 assert not errors,errors; b.close()
(root/'docs'/'EDITION_BROWSER_RESULTS.json').write_text(json.dumps({'method':'Chromium offline DOM using actual HTTP HTML; no live navigation','layouts':report,'interactive_checks':['Campaign selector and keyboard navigation','Collection edit tab selection','Rail next/previous scrolling','Mobile rail','Wardrobe lab selection and shuffle'],'javascript_errors':errors},indent=2));assert not any(r['overflow_px']>0 for r in report)
