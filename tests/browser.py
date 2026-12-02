from playwright.sync_api import sync_playwright, expect
from pathlib import Path
import os,json
base=os.environ.get('VELMONT_URL','http://localhost:3000'); out=Path(__file__).resolve().parents[1]/'screenshots'; out.mkdir(exist_ok=True)
results=[]
def check(name,fn):
 fn();results.append(name);print('PASS',name,flush=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--no-sandbox']); c=b.new_context(viewport={'width':1440,'height':900},reduced_motion='reduce'); page=c.new_page(); errors=[]; page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(base);expect(page.locator('h1')).to_contain_text('Thirty pieces');page.screenshot(path=str(out/'01-home-desktop.png'),full_page=True)
 check('homepage renders',lambda:expect(page.locator('.product-card:visible').first).to_be_visible())
 def browse():
  page.goto(base+'/collections/all');expect(page.locator('.listing-top')).to_contain_text('30 pieces');expect(page.locator('.product-card')).to_have_count(12);page.screenshot(path=str(out/'02-collection-desktop.png'),full_page=True)
 check('collection catalogue and pagination',browse)
 def filter_sort():
  page.locator('input[name="filter.v.option.color"][value="Olive"]').check();page.get_by_role('button',name='Apply filters').click();expect(page.locator('.listing-top')).to_contain_text('4 pieces');page.locator('[data-sort]').select_option('price-descending');expect(page.locator('.product-card').first).to_contain_text('Sculpted Midi Dress');expect(page.locator('.chip')).to_contain_text('Olive')
 check('shareable filter and sorting',filter_sort)
 def search():
  page.locator('[data-search]').click();page.locator('#panel [data-predictive]').fill('wool');expect(page.locator('#panel .suggestions a').first).to_be_visible(timeout=5000);page.locator('#panel .suggestions a').first.click();expect(page.locator('.pdp-copy h1')).to_be_visible();page.goto(base+'/search?q=linen');expect(page.locator('.product-card').first).to_be_visible()
 check('predictive search and search results',search)
 def product():
  page.goto(base+'/products/heavy-cotton-tee');expect(page.locator('[data-variant="10001"]')).to_be_disabled();page.locator('[data-variant="10003"]').click();expect(page.locator('[data-variant="10003"]')).to_have_attribute('aria-pressed','true');assert 'variant=10003' in page.url;page.screenshot(path=str(out/'03-product-desktop.png'),full_page=True);page.locator('[data-zoom]').click();expect(page.locator('.zoom-dialog')).to_be_visible();page.locator('.zoom-dialog button').click();expect(page.locator('.zoom-dialog')).to_have_count(0)
 check('variant selection, unavailable variant and image zoom',product)
 def wishlist():
  page.locator('.pdp-copy [data-save]').click();expect(page.locator('.pdp-copy [data-save]')).to_have_attribute('aria-pressed','true');page.goto(base+'/pages/wishlist');expect(page.locator('[data-wishlist-grid] .product-card')).to_have_count(1);page.reload();expect(page.locator('[data-wishlist-grid] .product-card')).to_have_count(1);page.locator('[data-wishlist-grid] [data-save]').click();expect(page.locator('[data-wishlist-grid] .empty')).to_be_visible()
 check('wishlist save, persistence, remove',wishlist)
 def cart():
  page.goto(base+'/products/heavy-cotton-tee?variant=10003');page.locator('[data-add-button]').click();expect(page.locator('#panel .cart-line')).to_have_count(1);expect(page.locator('[data-count]')).to_have_text('1');page.locator('#panel [data-line]').fill('2');page.locator('#panel [data-line]').press('Tab');expect(page.locator('[data-count]')).to_have_text('2');page.locator('#panel [data-close]').click();page.goto(base+'/cart');expect(page.locator('.cart-summary')).to_contain_text('$118.00');page.screenshot(path=str(out/'04-cart-desktop.png'),full_page=True);page.reload();expect(page.locator('[data-count]')).to_have_text('2');page.goto(base+'/checkout');expect(page.locator('.notice')).to_contain_text('No payment');page.goto(base+'/cart');page.locator('[data-remove]').click();expect(page.locator('.empty')).to_be_visible()
 check('cart add, update, persistence, checkout, remove',cart)
 def quick():
  page.goto(base+'/collections/all');page.locator('.product-card').first.hover();page.locator('.product-card [data-quick]').first.click();expect(page.locator('#panel select')).to_be_visible();page.locator('#panel select').select_option('10002');page.locator('#panel [data-add-form] button').click();expect(page.locator('#panel .cart-line')).to_have_count(1);page.keyboard.press('Escape');expect(page.locator('#panel')).not_to_be_visible()
 check('quick-add and escape dialog',quick)
 def forms():
  page.goto(base+'/pages/contact');page.locator('[name=name]').fill('Demo tester');page.locator('[name=email]').fill('test@example.com');page.locator('[name=message]').fill('This is a demo test');page.locator('.contact-form button').click();expect(page.locator('#status')).to_contain_text('Demo submission received');page.goto(base+'/');page.locator('#mail').fill('test@example.com');page.locator('.mail-row button').click();expect(page.locator('#status')).to_contain_text('Demo submission received')
 check('contact and newsletter demo states',forms)
 def viewport():
  for width in [320,375,390,768,1024,1280,1440,1920]:
   page.set_viewport_size({'width':width,'height':850});
   for route in ['/','/collections/all','/products/oversized-wool-blazer','/cart']:
    page.goto(base+route);assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),(width,route,page.evaluate('document.documentElement.scrollWidth'))
   print('PASS viewport',width,flush=True)
  page.set_viewport_size({'width':390,'height':844});page.goto(base);page.screenshot(path=str(out/'05-home-mobile.png'),full_page=True);page.locator('[data-menu]').click();expect(page.locator('#panel .mobile-links')).to_be_visible();page.keyboard.press('Escape');page.goto(base+'/collections/all');page.locator('[data-filter-toggle]').click();expect(page.locator('.filter-form')).to_be_visible();page.locator('[data-filter-toggle]').click();page.screenshot(path=str(out/'06-collection-mobile.png'),full_page=True);page.goto(base+'/products/oversized-wool-blazer');page.screenshot(path=str(out/'07-product-mobile.png'),full_page=True);page.locator('[data-cart]').click();expect(page.locator('#panel .cart-line')).to_be_visible();page.screenshot(path=str(out/'08-cart-drawer-mobile.png'))
 check('8 responsive widths x 4 routes, mobile menu/filter/cart',viewport)
 assert not errors,errors
 check('no browser JS exceptions',lambda:None)
 b.close()
(out.parent/'docs'/'BROWSER_RESULTS.json').write_text(json.dumps({'passed':results,'browser':'Chromium','viewport_widths':[320,375,390,768,1024,1280,1440,1920]},indent=2))
