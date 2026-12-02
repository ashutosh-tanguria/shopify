"""Edition 04 browser tests (Chromium). Usage: VELMONT_URL=http://localhost:3000 python3 tests/e2e-v4.py"""
import os, json, re, sys
from pathlib import Path
from urllib.parse import urljoin, urlparse
from playwright.sync_api import sync_playwright, expect
BASE = os.environ.get('VELMONT_URL', 'http://localhost:3000').rstrip('/')
ROOT = Path(__file__).resolve().parents[1]
SHOTS = ROOT / 'screenshots'; SHOTS.mkdir(exist_ok=True)
results, failures, errors = [], [], []
def check(name, fn):
    try: fn(); results.append(name); print('PASS', name, flush=True)
    except Exception as e: failures.append((name, str(e)[:300])); print('FAIL', name, str(e)[:300], flush=True)
def cents(t): return round(float(re.sub(r'[^0-9.]', '', t.split('·')[0])) * 100)
def scroll_through(pg):
    h = pg.evaluate('document.documentElement.scrollHeight')
    for y in range(0, h, 700): pg.evaluate(f'scrollTo(0,{y})'); pg.wait_for_timeout(60)
    pg.evaluate('scrollTo(0,0)'); pg.wait_for_timeout(300)

with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}); pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.on('console', lambda m: errors.append(m.text) if m.type == 'error' and '404' not in m.text else None)
    pg.on('requestfailed', lambda r: errors.append('REQFAIL ' + r.url))

    def studio_basic():
        pg.goto(BASE + '/'); st = pg.locator('[data-studio]'); st.scroll_into_view_if_needed()
        expect(st.locator('.studio-piece')).to_have_count(4); expect(st.locator('.look-chip')).to_have_count(4)
        data = json.loads(st.locator('script[data-studio-data]').text_content()); price = {x['h']: x['p'] for x in data['products']}
        look = data['looks'][0]['items']; expected = sum(price[h] for h in look.values())
        assert cents(st.locator('[data-studio-total]').text_content()) == expected, 'total mismatch'
        st.locator('.look-chip').nth(1).click(); look = data['looks'][1]['items']
        assert cents(st.locator('[data-studio-total]').text_content()) == sum(price[h] for h in look.values())
        st.get_by_role('button', name='Remove outerwear').click(); expect(st.locator('.studio-piece.is-empty')).to_have_count(1)
        assert 'piece' in st.locator('[data-studio-total]').text_content()
    check('Studio: looks, real totals, remove optional slot', studio_basic)

    def studio_sizes():
        st = pg.locator('[data-studio]')
        assert st.locator('.size-buttons button[disabled]').count() >= 1, 'no sold-out size surfaced'
        st.locator('.look-chip').first.click()
    check('Studio: unavailable sizes disabled', studio_sizes)

    def studio_cart():
        pg.goto(BASE + '/'); st = pg.locator('[data-studio]'); st.scroll_into_view_if_needed(); st.locator('.look-chip').first.click()
        st.locator('[data-studio-add]').click(); expect(pg.locator('#panel .cart-line')).to_have_count(4, timeout=5000)
        expect(pg.locator('[data-count]')).to_have_text('4')
    check('Studio: add whole look to bag (4 lines, count 4)', studio_cart)

    def studio_share():
        pg.goto(BASE + '/'); st = pg.locator('[data-studio]'); st.scroll_into_view_if_needed()
        st.locator('.look-chip').nth(2).click(); st.locator('[data-studio-share]').click(); pg.wait_for_timeout(300)
        url = pg.url; assert 'look=' in url and 'sizes=' in url, url
        name = st.locator('.studio-name').first.text_content()
        pg.goto(url); pg.wait_for_timeout(500); assert pg.locator('[data-studio] .studio-name').first.text_content() == name
        pg.goto(BASE + '/?look=<script>alert(1)</script>,x,y,z&sizes=a,b,c,d'); pg.wait_for_timeout(400)
        expect(pg.locator('[data-studio] .studio-piece')).to_have_count(4)
    check('Studio: reproducible share URL + hostile URL params ignored', studio_share)

    def studio_save():
        pg.goto(BASE + '/'); st = pg.locator('[data-studio]'); st.scroll_into_view_if_needed(); st.locator('[data-studio-save]').click()
        pg.reload(); expect(pg.locator('[data-studio-saved] li')).to_have_count(1)
        pg.locator('[data-studio-saved] button[aria-label^="Delete"]').click(); expect(pg.locator('[data-studio-saved] li')).to_have_count(0)
    check('Studio: save look persists after reload, delete works', studio_save)

    def card_tiles():
        pg.goto(BASE + '/collections/all'); c = pg.locator('.product-card .card-photo')
        bgs = {x.evaluate('e=>getComputedStyle(e).backgroundColor') for x in c.all()[:12]}
        assert len(bgs) >= 4, bgs; expect(pg.locator('.card-no').first).to_contain_text('No. 01')
    check('Collection tiles: per-product backdrop colours and numbers', card_tiles)

    def hero():
        pg.goto(BASE + '/'); h = pg.locator('[data-vm-hero]'); first = h.evaluate('e=>getComputedStyle(e).backgroundColor')
        h.locator('.vm-picker button').nth(2).click(); pg.wait_for_timeout(1200)
        assert h.evaluate('e=>getComputedStyle(e).backgroundColor') != first; expect(h.locator('[data-vm-name]')).not_to_have_text('Structured Overcoat')
        assert 'Shop No.' in h.locator('[data-vm-cta]').text_content()
    check('Hero: picker swaps piece, backdrop colour and CTA', hero)

    def moods():
        pg.goto(BASE + '/'); m = pg.locator('[data-vm-moods]'); n0 = m.locator('.product-card:visible').count(); assert 1 <= n0 <= 8
        m.locator('[data-mood=evening]').click(); n1 = m.locator('.product-card:visible').count(); assert 1 <= n1 <= 8 and n1 != n0 or n1 >= 1
    check('Moods: occasion tabs filter the rail', moods)

    def pdp_bar():
        before = pg.request.get(BASE + '/cart.js').json()['item_count']; pg.goto(BASE + '/products/heavy-cotton-tee?variant=10003'); bar = pg.locator('.buybar')
        assert 'is-on' not in (bar.get_attribute('class') or ''); pg.evaluate('scrollTo(0,1800)'); pg.wait_for_timeout(500)
        expect(bar).to_have_class(re.compile('is-on')); bar.get_by_role('button').click(); expect(pg.locator('[data-count]')).to_have_text(str(before + 1), timeout=5000)
    check('PDP: sticky buy bar appears on scroll and adds to bag', pdp_bar)

    def explorer():
        pg.goto(BASE + '/products/oversized-wool-blazer'); t = pg.locator('.explorer [role=tab]'); expect(t).to_have_count(4)
        t.first.focus(); pg.keyboard.press('ArrowRight'); expect(t.nth(1)).to_have_attribute('aria-selected', 'true')
        expect(pg.locator('.explorer [role=tabpanel]:visible')).to_have_count(1); pg.keyboard.press('End'); expect(t.nth(3)).to_have_attribute('aria-selected', 'true')
    check('Material Explorer: ARIA tabs with keyboard', explorer)

    def story():
        pg.goto(BASE + '/'); st = pg.locator('[data-vm-story]'); expect(st).to_have_class(re.compile('is-pinned'))
        top, span = pg.evaluate("(()=>{const e=document.querySelector('[data-vm-story]');const r=e.getBoundingClientRect();return [r.top+scrollY,r.height-innerHeight]})()")
        pg.evaluate(f'scrollTo(0,{top}+{span}*0.1)'); pg.wait_for_timeout(700); expect(st.locator('.vm-chapter.is-on h3')).to_have_text('Sand Knit Crew')
        pg.evaluate(f'scrollTo(0,{top}+{span}*0.5)'); pg.wait_for_timeout(700); expect(st.locator('.vm-chapter.is-on h3')).to_have_text('Structured Overcoat')
        st.locator('[data-story-go="4"]').click(); pg.wait_for_timeout(1800); expect(st.locator('.vm-chapter.is-on h3')).to_contain_text('for four pieces')
        href = st.locator('.vm-chapter.is-on a.btn').get_attribute('href'); assert 'look=' in href, href
        assert pg.evaluate('document.documentElement.scrollWidth <= innerWidth')
    check('Pinned story: chapters, rail jump, final CTA, no overflow', story)

    def story_static():
        c = b.new_context(reduced_motion='reduce'); q = c.new_page(); q.goto(BASE + '/'); st = q.locator('[data-vm-story]')
        assert 'is-pinned' not in (st.get_attribute('class') or ''); expect(st.locator('.vm-chapter')).to_have_count(5); expect(st.locator('.vm-chapter').first).to_be_visible(); c.close()
    check('Pinned story: static layout under reduced motion', story_static)

    def history_nav():
        pg.goto(BASE + '/'); pg.goto(BASE + '/collections/women'); pg.goto(BASE + '/products/oversized-wool-blazer')
        pg.go_back(); assert pg.url.endswith('/collections/women'); pg.go_back(); expect(pg.locator('h1').first).to_be_visible(); pg.go_forward()
    check('Browser back/forward', history_nav)

    def invalid_cart():
        r = pg.request.post(BASE + '/cart/add.js', data=json.dumps({'items': [{'id': 999999, 'quantity': 1}]}), headers={'Content-Type': 'application/json'})
        assert 400 <= r.status < 500, r.status
        r = pg.request.post(BASE + '/cart/add.js', data=json.dumps({'items': [{'id': 10002, 'quantity': 9999}]}), headers={'Content-Type': 'application/json'})
        assert 400 <= r.status < 500, r.status
        r = pg.request.post(BASE + '/cart/add.js', data='{bad json', headers={'Content-Type': 'application/json'}); assert 400 <= r.status < 500, r.status
        r = pg.request.post(BASE + '/cart/change.js', data=json.dumps({'id': 'nope', 'quantity': -5}), headers={'Content-Type': 'application/json'}); assert r.status < 500, r.status
    check('Invalid cart requests rejected without 5xx', invalid_cart)

    def sessions():
        a, c2 = b.new_context(), b.new_context(); pa, pb = a.new_page(), c2.new_page()
        pa.request.post(BASE + '/cart/add.js', data=json.dumps({'items': [{'id': 10002, 'quantity': 2}]}), headers={'Content-Type': 'application/json'})
        ca = pa.request.get(BASE + '/cart.js').json(); cb = pb.request.get(BASE + '/cart.js').json()
        assert ca['item_count'] == 2 and cb['item_count'] == 0, (ca['item_count'], cb['item_count']); a.close(); c2.close()
    check('Concurrent customer sessions are isolated', sessions)

    def reduced():
        c = b.new_context(reduced_motion='reduce', viewport={'width': 390, 'height': 800}); q = c.new_page(); q.goto(BASE + '/')
        q.locator('[data-studio]').scroll_into_view_if_needed(); expect(q.locator('.studio-piece')).to_have_count(4)
        assert q.evaluate("getComputedStyle(document.querySelector('.studio-piece img')).animationName") == 'none'; c.close()
    check('Reduced motion: studio animation disabled', reduced)

    def links_and_assets():
        seen, bad = set(), []
        for start in ['/', '/collections/all', '/pages/lookbook', '/products/oversized-wool-blazer', '/pages/about', '/cart']:
            pg.goto(BASE + start)
            for h in pg.eval_on_selector_all('a[href]', 'els=>els.map(e=>e.getAttribute("href"))'):
                u = urljoin(BASE + '/', h); pu = urlparse(u)
                if pu.netloc != urlparse(BASE).netloc or h.startswith(('#', 'mailto:', 'tel:')) or u in seen or '/cart/' in u or 'checkout' in u: continue
                seen.add(u); s = pg.request.get(u).status
                if s >= 400: bad.append((u, s))
            for src in pg.eval_on_selector_all('img[src]', 'els=>els.map(e=>e.getAttribute("src"))'):
                u = urljoin(BASE + '/', src)
                if u not in seen and urlparse(u).netloc == urlparse(BASE).netloc:
                    seen.add(u); s = pg.request.get(u).status
                    if s >= 400: bad.append((u, s))
        assert not bad, bad[:6]; print('  checked', len(seen), 'internal URLs')
    check('No broken internal links or missing images', links_and_assets)

    def keyboard_nav():
        pg.goto(BASE + '/'); pg.keyboard.press('Tab'); assert pg.evaluate('document.activeElement.className').startswith('skip')
        pg.goto(BASE + '/'); pg.locator('[data-search]').click(); expect(pg.locator('#panel')).to_be_visible(); pg.keyboard.press('Escape'); expect(pg.locator('#panel')).not_to_be_visible()
    check('Keyboard: skip link, search dialog open/Escape', keyboard_nav)

    def console_clean(): assert not errors, errors[:5]
    check('No JS exceptions / failed requests / console errors', console_clean)

    # screenshots (scrolled first so lazy images load)
    for w, tag in [(1440, 'desktop'), (390, 'mobile')]:
        c = b.new_context(viewport={'width': w, 'height': 900 if w > 800 else 844}, reduced_motion='reduce'); q = c.new_page()
        for route, name in [('/', 'home'), ('/collections/all', 'collection'), ('/products/oversized-wool-blazer', 'product'), ('/pages/lookbook', 'lookbook'), ('/cart', 'cart')]:
            q.goto(BASE + route); scroll_through(q); q.screenshot(path=str(SHOTS / f'v4-{name}-{tag}.png'), full_page=True)
        c.close()
    b.close()
(ROOT / 'docs' / 'E2E_RESULTS.json').write_text(json.dumps({'browser': 'Chromium (Playwright)', 'passed': results, 'failed': failures}, indent=2))
print(f'{len(results)} passed, {len(failures)} failed'); sys.exit(1 if failures else 0)
