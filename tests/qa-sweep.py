import sys, json, os
from playwright.sync_api import sync_playwright
BASE=os.environ.get('BASE','http://localhost:3111'); OUT=os.environ.get('OUT','/tmp/shots'); os.makedirs(OUT,exist_ok=True)
PAGES=['/','/collections/all','/collections/women','/products/oversized-wool-blazer','/pages/lookbook','/pages/wishlist','/cart','/search?q=wool','/pages/about','/pages/contact','/pages/faq','/pages/size-guide','/pages/shipping','/pages/returns','/pages/order-tracking','/pages/privacy','/pages/terms','/nope']
W=[320,360,375,390,430,768,1024,1280,1440,1920,2560]
res={'overflow':[],'console':[],'status':{}}
with sync_playwright() as p:
    b=p.chromium.launch()
    for w in W:
        ctx=b.new_context(viewport={'width':w,'height':900}); pg=ctx.new_page()
        pg.on('console',lambda m:res['console'].append((w,pg.url,m.text)) if m.type=='error' else None)
        pg.on('pageerror',lambda e:res['console'].append((w,pg.url,str(e))))
        pg.on('requestfailed',lambda r:res['console'].append((w,'REQFAIL',r.url)))
        for u in PAGES:
            r=pg.goto(BASE+u,wait_until='load'); res['status'][u]=r.status
            pg.wait_for_timeout(250)
            ov=pg.evaluate("document.documentElement.scrollWidth-document.documentElement.clientWidth")
            if ov>0: res['overflow'].append((w,u,ov))
            if w in(390,1440) and u in('/','/collections/women','/products/oversized-wool-blazer','/pages/lookbook'):
                pg.screenshot(path=f"{OUT}/{u.strip('/').replace('/','_') or 'home'}-{w}.png",full_page=True)
        ctx.close()
    b.close()
print(json.dumps({'status':{k:v for k,v in res['status'].items() if v!=200},'overflow':res['overflow'][:40],'n_overflow':len(res['overflow']),'console':res['console'][:15],'n_console':len(res['console'])},indent=1))
