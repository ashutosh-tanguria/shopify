from playwright.sync_api import sync_playwright
from pathlib import Path
import urllib.request,re,base64,mimetypes,json,os
root=Path(__file__).resolve().parents[1]; base=os.environ.get('VELMONT_URL','http://localhost:3000'); out=root/'screenshots'; out.mkdir(exist_ok=True)
# Offline static rendering of actual HTTP response; no navigation or live JS/API tests.
def markup(route):
 html=urllib.request.urlopen(base+route).read().decode(); css=(root/'theme/assets/store.css').read_text(); html=re.sub(r'<link rel="stylesheet" href="/assets/store.css">',lambda _: '<style>'+css+'</style>',html);html=html.replace('<link rel="stylesheet" href="/assets/edition.css">','<style>'+(root/'theme/assets/edition.css').read_text()+'</style>');html=re.sub(r'<script[^>]*src="/assets/[^\"]+"[^>]*></script>','',html)
 def inline(m):
  path=root/'theme/assets'/m.group(1); data=base64.b64encode(path.read_bytes()).decode();return 'src="data:'+mimetypes.guess_type(path)[0]+';base64,'+data+'"'
 return re.sub(r'src="/assets/([^"/]+)"',inline,html)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']); page=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce'); report=[]
 routes={'home':'/','collection':'/collections/all','product':'/products/oversized-wool-blazer','cart-empty':'/cart'}; cache={k:markup(v) for k,v in routes.items()}
 for width in [320,375,390,768,1024,1280,1440,1920]:
  page.set_viewport_size({'width':width,'height':900 if width>600 else 844});
  for k,html in cache.items():
   page.set_content(html,wait_until='load'); overflow=page.evaluate('document.documentElement.scrollWidth - innerWidth'); report.append({'width':width,'route':routes[k],'overflow_px':overflow});
   if width in [390,1440]:page.screenshot(path=str(out/f'{k}-{width}-static.png'),full_page=False)
  print('static layout',width,'max overflow',max(r['overflow_px'] for r in report if r['width']==width),flush=True)
 b.close()
(root/'docs'/'STATIC_LAYOUT_RESULTS.json').write_text(json.dumps(report,indent=2));assert not any(r['overflow_px']>0 for r in report)
