/* VELMONT Edition 04 layer: Wardrobe Studio, PDP buy bar, Material Explorer.
   Progressive enhancement only. All DOM built with textContent/attributes (no innerHTML with data). */
(() => {
  'use strict';
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const root = (document.body.dataset.root || '/').replace(/\/$/, '');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  const money = (c) => new Intl.NumberFormat(document.documentElement.lang || 'en', { style: 'currency', currency: document.body.dataset.currency || 'USD' }).format(Number(c || 0) / 100);
  const h = (tag, attrs = {}, ...kids) => {
    const el = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) { if (v === false || v == null) continue; if (k === 'class') el.className = v; else if (k === 'text') el.textContent = v; else el.setAttribute(k, v === true ? '' : v); }
    kids.flat().forEach((c) => c != null && el.append(c.nodeType ? c : document.createTextNode(c)));
    return el;
  };
  const store = {
    get(k) { try { const v = JSON.parse(localStorage.getItem(k) || '[]'); return Array.isArray(v) ? v : []; } catch { return []; } },
    set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch { return false; } }
  };

  /* ---------- Wardrobe Studio ---------- */
  const SLOTS = [
    { id: 'top', label: '01 / Top', types: ['Basics', 'Shirts', 'Knitwear', 'Dresses & Tops'], required: true },
    { id: 'bottom', label: '02 / Trousers', types: ['Trousers'], required: true },
    { id: 'outer', label: '03 / Outerwear', types: ['Outerwear'] },
    { id: 'acc', label: '04 / Accessory', types: ['Accessories'] }
  ];
  const LOOKS_KEY = 'velmont-looks-v1';

  function initStudio(el) {
    if (el.dataset.ready) return; el.dataset.ready = '1';
    let data; try { data = JSON.parse($('script[data-studio-data]', el).textContent); } catch { return; }
    const products = new Map(data.products.map((p) => [p.h, p]));
    const pool = Object.fromEntries(SLOTS.map((s) => [s.id, data.products.filter((p) => s.types.includes(p.ty))]));
    const state = { sel: {}, size: {} };
    const stage = $('[data-studio-stage]', el), panel = $('[data-studio-panel]', el), totalEl = $('[data-studio-total]', el), msg = $('[data-studio-msg]', el), looksEl = $('[data-studio-looks]', el), savedEl = $('[data-studio-saved]', el);
    const say = (t) => { msg.textContent = t; };
    const pick = (slot, handle) => {
      const p = products.get(handle);
      state.sel[slot] = p && pool[slot].includes(p) ? handle : (SLOTS.find((s) => s.id === slot).required ? (pool[slot][0] || {}).h : null);
      if (state.sel[slot]) { const p2 = products.get(state.sel[slot]); if (!p2.v.some((v) => v.s === state.size[state.sel[slot]] && v.a)) state.size[state.sel[slot]] = (p2.v.find((v) => v.s === 'M' && v.a) || p2.v.find((v) => v.a) || {}).s; }
    };
    const apply = (items, sizes = {}) => { SLOTS.forEach((s) => { if (sizes[items[s.id]]) state.size[items[s.id]] = sizes[items[s.id]]; pick(s.id, items[s.id]); }); render(); };
    const chosen = () => SLOTS.map((s) => products.get(state.sel[s.id])).filter(Boolean);
    const variantFor = (p) => p.v.find((v) => v.s === state.size[p.h] && v.a);

    function render() {
      stage.replaceChildren(...SLOTS.map((s, i) => {
        const p = products.get(state.sel[s.id]);
        return h('figure', { class: 'studio-piece' + (p ? '' : ' is-empty'), 'data-slot': s.id },
          p ? h('img', { src: p.img, alt: p.t + ' in ' + p.c, width: 560, height: 700, loading: 'lazy' }) : h('span', { class: 'studio-empty', text: 'No ' + s.label.split('/ ')[1].toLowerCase() + ' selected' }),
          h('figcaption', {}, h('b', { text: String(i + 1).padStart(2, '0') }), ' ', p ? p.t : 'Optional'));
      }));
      panel.replaceChildren(...SLOTS.map((s) => {
        const list = pool[s.id], cur = state.sel[s.id], p = products.get(cur), idx = list.findIndex((x) => x.h === cur);
        const step = (d) => { const n = list[(idx + d + list.length) % list.length]; pick(s.id, n.h); render(); };
        const nav = h('div', { class: 'studio-nav' },
          h('button', { type: 'button', 'aria-label': 'Previous ' + s.label.split('/ ')[1].toLowerCase(), onclick: null }, '←'),
          h('span', { class: 'studio-name', 'aria-live': 'polite', text: p ? p.t : 'None' }),
          h('button', { type: 'button', 'aria-label': 'Next ' + s.label.split('/ ')[1].toLowerCase() }, '→'));
        const [prev, , next] = nav.children; prev.addEventListener('click', () => step(-1)); next.addEventListener('click', () => step(1));
        const row = h('div', { class: 'studio-row' }, h('p', { class: 'studio-label', text: s.label }), list.length ? nav : h('p', { text: 'No pieces in catalogue' }));
        if (!s.required) row.append(h('button', { type: 'button', class: 'line-link', 'aria-pressed': String(!cur), text: cur ? 'Remove ' + s.label.split('/ ')[1].toLowerCase() : 'Add ' + s.label.split('/ ')[1].toLowerCase() }));
        if (!s.required) row.lastChild.addEventListener('click', () => { if (cur) { state.sel[s.id] = null; } else pick(s.id, list[0].h); render(); });
        if (p) {
          row.append(h('p', { class: 'studio-meta' }, p.c + ' · ', h('span', { text: money(p.p) }), ' · ', h('a', { class: 'line-link', href: p.u, text: 'Details ↗' })));
          const sizes = h('div', { class: 'size-buttons', role: 'group', 'aria-label': 'Size for ' + p.t });
          p.v.forEach((v) => { const b = h('button', { type: 'button', 'aria-pressed': String(state.size[p.h] === v.s), disabled: !v.a, text: v.s, 'aria-label': v.s + (v.a ? '' : ' sold out') }); b.addEventListener('click', () => { state.size[p.h] = v.s; render(); }); sizes.append(b); });
          row.append(sizes);
        }
        return row;
      }));
      const items = chosen(), total = items.reduce((n, p) => n + p.p, 0);
      totalEl.textContent = money(total) + ' · ' + items.length + (items.length === 1 ? ' piece' : ' pieces');
      const url = new URL(location.href); url.searchParams.set('look', SLOTS.map((s) => state.sel[s.id] || '-').join(',')); url.searchParams.set('sizes', SLOTS.map((s) => (state.sel[s.id] && state.size[state.sel[s.id]]) || '-').join(','));
      el.dataset.shareUrl = url.toString();
    }

    /* curated looks */
    data.looks.forEach((l) => { const b = h('button', { type: 'button', class: 'look-chip', text: l.name }); b.addEventListener('click', () => { apply(l.items); say('Showing the look “' + l.name + '”.'); }); looksEl.append(b); });

    /* actions */
    $('[data-studio-shuffle]', el).addEventListener('click', () => { SLOTS.forEach((s) => { const l = pool[s.id]; if (!l.length) return; if (s.required || Math.random() > .4) pick(s.id, l[Math.floor(Math.random() * l.length)].h); else state.sel[s.id] = null; }); render(); say('New pairing.'); });
    $('[data-studio-share]', el).addEventListener('click', async () => {
      try { history.replaceState(null, '', el.dataset.shareUrl); } catch {}
      try { await navigator.clipboard.writeText(el.dataset.shareUrl); say('Link copied. It reopens this exact look.'); } catch { say('Copy this address from your browser bar to share the look.'); }
    });
    function renderSaved() {
      const saved = store.get(LOOKS_KEY).filter((x) => x && typeof x.n === 'string' && x.i && typeof x.i === 'object');
      savedEl.replaceChildren(...saved.map((x, i) => {
        const load = h('button', { type: 'button', class: 'line-link', text: x.n }), del = h('button', { type: 'button', 'aria-label': 'Delete saved look ' + x.n, text: '×' });
        load.addEventListener('click', () => { apply(x.i, x.z || {}); say('Loaded “' + x.n + '”.'); });
        del.addEventListener('click', () => { const all = store.get(LOOKS_KEY); all.splice(i, 1); store.set(LOOKS_KEY, all); renderSaved(); });
        return h('li', {}, load, del);
      }));
      savedEl.hidden = !saved.length;
    }
    $('[data-studio-save]', el).addEventListener('click', () => {
      const all = store.get(LOOKS_KEY); if (all.length >= 12) all.shift();
      const z = {}; chosen().forEach((p) => { z[p.h] = state.size[p.h]; });
      const ok = store.set(LOOKS_KEY, [...all, { n: 'Look ' + (all.length + 1) + ' · ' + money(chosen().reduce((n, p) => n + p.p, 0)), i: Object.fromEntries(SLOTS.map((s) => [s.id, state.sel[s.id] || null])), z }]);
      say(ok ? 'Saved on this device.' : 'Your browser is blocking local storage, so the look could not be saved.'); renderSaved();
    });
    let busy = false;
    $('[data-studio-add]', el).addEventListener('click', async (e) => {
      if (busy) return;
      const btn = e.currentTarget;
      const items = chosen(), lines = [], missing = [];
      items.forEach((p) => { const v = variantFor(p); v ? lines.push({ id: v.i, quantity: 1 }) : missing.push(p.t); });
      if (missing.length) return say('Choose an available size for: ' + missing.join(', ') + '.');
      busy = true; btn.disabled = true; say('Adding to your bag…');
      try {
        const r = await fetch(root + '/cart/add.js', { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify({ items: lines }) });
        const j = await r.json().catch(() => ({})); if (!r.ok) throw new Error(j.description || j.message || 'Could not add this look to your bag.');
        say('Look added to your bag.'); window.VELMONT?.refresh?.(); window.VELMONT?.showCart?.();
      } catch (err) { say(err.message); } finally { busy = false; btn.disabled = false; }
    });

    /* initial state: shared URL > first curated look */
    const q = new URLSearchParams(location.search), shared = (q.get('look') || '').split(','), sz = (q.get('sizes') || '').split(',');
    if (shared.length === SLOTS.length && shared.some((x) => products.has(x))) {
      const items = {}, sizes = {}; SLOTS.forEach((s, i) => { items[s.id] = shared[i]; if (sz[i] && sz[i] !== '-') sizes[shared[i]] = sz[i]; });
      apply(items, sizes); if (!reduce.matches) el.scrollIntoView({ block: 'start' });
    } else apply(data.looks[0]?.items || {});
    renderSaved();
  }

  /* ---------- PDP sticky buy bar ---------- */
  function initBuyBar() {
    const form = $('.pdp form[data-add-form]'), addBtn = form && $('[data-add-button]', form);
    if (!addBtn || $('.buybar')) return;
    const title = $('.pdp-copy h1'), price = $('[data-variant-price]');
    const bar = h('div', { class: 'buybar', 'aria-hidden': 'true' }, h('div', {}, h('b', { text: title ? title.textContent : '' }), h('span', { 'data-bar-price': '', text: price ? price.textContent : '' })), h('button', { type: 'button', class: 'btn dark', tabindex: '-1' }));
    const btn = $('button', bar), sync = () => { btn.textContent = addBtn.textContent; btn.disabled = addBtn.disabled; if (price) $('[data-bar-price]', bar).textContent = price.textContent; };
    sync(); btn.addEventListener('click', () => form.requestSubmit(addBtn));
    new MutationObserver(sync).observe(addBtn, { attributes: true, childList: true, characterData: true, subtree: true });
    if (price) new MutationObserver(sync).observe(price, { childList: true, characterData: true, subtree: true });
    document.body.append(bar);
    if ('IntersectionObserver' in window) new IntersectionObserver(([e]) => { const show = !e.isIntersecting && e.boundingClientRect.top < 0; bar.classList.toggle('is-on', show); bar.setAttribute('aria-hidden', String(!show)); btn.tabIndex = show ? 0 : -1; }).observe(addBtn);
  }

  /* ---------- Material Explorer tabs ---------- */
  function initExplorer(el) {
    if (el.dataset.ready) return; el.dataset.ready = '1';
    const tabs = $$('[role=tab]', el), panels = $$('[role=tabpanel]', el); if (!tabs.length) return;
    el.classList.add('is-tabbed');
    const show = (i, focus) => { tabs.forEach((t, k) => { t.setAttribute('aria-selected', String(k === i)); t.tabIndex = k === i ? 0 : -1; }); panels.forEach((p, k) => { p.hidden = k !== i; }); if (focus) tabs[i].focus(); };
    tabs.forEach((t, i) => { t.addEventListener('click', () => show(i)); t.addEventListener('keydown', (e) => { const n = { ArrowRight: (i + 1) % tabs.length, ArrowLeft: (i - 1 + tabs.length) % tabs.length, Home: 0, End: tabs.length - 1 }[e.key]; if (n == null) return; e.preventDefault(); show(n, true); }); });
    show(0);
    const fig = $('.explorer-photo', el);
    if (fig && matchMedia('(hover:hover) and (pointer:fine)').matches && !reduce.matches) {
      fig.addEventListener('pointermove', (e) => { const r = fig.getBoundingClientRect(); fig.style.setProperty('--zx', ((e.clientX - r.left) / r.width * 100) + '%'); fig.style.setProperty('--zy', ((e.clientY - r.top) / r.height * 100) + '%'); });
    }
  }


  /* ---------- Home: featured-piece hero, mood filter, shelf preview ---------- */
  function initHero(el) {
    if (el.dataset.ready) return; el.dataset.ready = '1';
    let data; try { data = JSON.parse($('[data-vm-hero-data]', el).textContent); } catch { return; }
    const piece = $('[data-vm-piece]', el), img = $('img', piece), ghost = $('[data-vm-ghost]', el), cta = $('[data-vm-cta]', el), nm = $('[data-vm-name]', el), sub = $('[data-vm-sub]', el), tabs = $$('.vm-picker button', el);
    let i = 0, timer = null, paused = false;
    data.slice(1).forEach((d) => { const im = new Image(); im.src = d.img; });
    function show(n) {
      if (n === i) return; i = n; const d = data[n];
      piece.classList.add('is-out');
      const done = () => piece.classList.remove('is-out');
      img.onload = done; img.src = d.img; img.alt = d.alt; setTimeout(done, 900);
      el.style.setProperty('--bd', d.bd); ghost.textContent = d.g; cta.textContent = 'Shop No. ' + d.n + ' · ' + d.pr + ' →'; cta.href = d.u; nm.textContent = d.t; sub.textContent = d.sub;
      tabs.forEach((t, k) => t.setAttribute('aria-selected', String(k === n)));
    }
    tabs.forEach((t, k) => t.addEventListener('click', () => { stop(); show(k); }));
    function stop() { clearInterval(timer); timer = null; }
    function start() { if (reduce.matches || timer) return; timer = setInterval(() => { if (!paused && !document.hidden) show((i + 1) % data.length); }, 6500); }
    el.addEventListener('pointerenter', () => { paused = true; }); el.addEventListener('pointerleave', () => { paused = false; });
    el.addEventListener('focusin', () => { paused = true; }); el.addEventListener('focusout', () => { paused = false; });
    start();
    if (matchMedia('(hover:hover) and (pointer:fine)').matches && !reduce.matches) {
      el.addEventListener('pointermove', (e) => { const r = el.getBoundingClientRect(); piece.style.setProperty('--ry', ((e.clientX - r.left) / r.width - .5) * 14 + 'deg'); piece.style.setProperty('--rx', (.5 - (e.clientY - r.top) / r.height) * 8 + 'deg'); });
      el.addEventListener('pointerleave', () => { piece.style.setProperty('--ry', '0deg'); piece.style.setProperty('--rx', '0deg'); });
    }
  }
  function initMoods(el) {
    if (el.dataset.ready) return; el.dataset.ready = '1';
    const tabs = $$('[data-mood]', el), cards = $$('.product-card', el);
    const show = (m) => { let n = 0; cards.forEach((c) => { const ok = (c.dataset.moods || '').split(' ').includes(m) && n < 8; c.hidden = !ok; if (ok) n++; }); tabs.forEach((t) => t.setAttribute('aria-selected', String(t.dataset.mood === m))); };
    tabs.forEach((t, k) => { t.addEventListener('click', () => show(t.dataset.mood)); t.addEventListener('keydown', (e) => { const n = { ArrowRight: (k + 1) % tabs.length, ArrowLeft: (k - 1 + tabs.length) % tabs.length }[e.key]; if (n == null) return; e.preventDefault(); tabs[n].focus(); show(tabs[n].dataset.mood); }); });
    show(tabs[0].dataset.mood);
  }
  function initShelves(el) {
    if (el.dataset.ready) return; el.dataset.ready = '1';
    const rows = $$('.vm-shelf', el), imgs = $$('.vm-shelf-photo img', el), box = $('.vm-shelf-photo', el);
    const on = (k) => { rows.forEach((r, j) => r.classList.toggle('is-on', j === k)); imgs.forEach((m, j) => m.classList.toggle('is-on', j === k)); if (imgs[k]) box.style.setProperty('--bd', imgs[k].dataset.bd); };
    rows.forEach((r, k) => { r.addEventListener('pointerenter', () => on(k)); r.addEventListener('focus', () => on(k)); });
  }

  /* ---------- Pinned story: scroll-driven, no library, no scroll hijack ---------- */
  function initStory(el) {
    if (el.dataset.ready) return; el.dataset.ready = '1';
    if (reduce.matches || !('IntersectionObserver' in window)) return; /* static layout */
    const pin = $('.vm-story-pin', el), chapters = $$('[data-chapter]', el), pieces = $$('[data-story-piece]', el), ghost = $('[data-story-ghost]', el), bar = $('[data-story-bar]', el), go = $$('[data-story-go]', el);
    const N = pieces.length, S = chapters.length; if (!N || S < 2) return;
    el.classList.add('is-pinned');
    const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ease = (t) => 1 - Math.pow(1 - t, 3), smooth = (t) => t * t * (3 - 2 * t);
    let ticking = false, visible = false, cur = -1;
    function frame() {
      ticking = false;
      const r = el.getBoundingClientRect(), span = Math.max(1, r.height - innerHeight), p = clamp(-r.top / span), s = p * S * 0.9999, ch = Math.min(S - 1, Math.floor(s)), u = s - ch;
      if (ch !== cur) {
        cur = ch; chapters.forEach((c, i) => c.classList.toggle('is-on', i === ch));
        pin.style.setProperty('--bd', chapters[ch].dataset.bd); ghost.textContent = chapters[ch].dataset.ghost;
        go.forEach((b, i) => b.setAttribute('aria-current', String(i === ch)));
      }
      bar.style.transform = 'scaleX(' + p.toFixed(4) + ')';
      const w = pieces[0].parentElement.clientWidth;
      pieces.forEach((f, k) => {
        let o = 0, x = 0, y = 0, sc = 1, rot = 0;
        if (ch === k) { const e = ease(clamp(u / .28)), x2 = smooth(clamp((u - .8) / .2)); o = e * (1 - x2); x = (1 - e) * w * .18 - x2 * w * .05; y = -x2 * 30; sc = .94 + .06 * e; rot = (1 - e) * 4; }
        else if (ch === S - 1) { const e = ease(clamp(u * 2.4 - k * .2)), unit = w * .235; const im = f.firstElementChild, wide = im && im.naturalHeight && im.naturalWidth / im.naturalHeight > 1.3; o = e; x = (k - (N - 1) / 2) * unit + (1 - e) * 40; y = (1 - e) * 40 + (wide ? w * .06 : 0); sc = wide ? Math.min(.56, unit * 1.5 / Math.max(1, im.offsetWidth)) : .56; }
        f.style.opacity = o.toFixed(3); f.style.transform = 'translate3d(' + x.toFixed(1) + 'px,' + y.toFixed(1) + 'px,0) scale(' + sc.toFixed(3) + ') rotate(' + rot.toFixed(2) + 'deg)';
      });
      ghost.style.transform = 'translateX(calc(-50% + ' + (2.5 - u * 5).toFixed(2) + 'vw))';
    }
    const req = () => { if (!ticking && visible) { ticking = true; requestAnimationFrame(frame); } };
    const io = new IntersectionObserver(([e]) => { visible = e.isIntersecting; if (visible) req(); }, { rootMargin: '120px' }); io.observe(el);
    addEventListener('scroll', req, { passive: true }); addEventListener('resize', req);
    go.forEach((b, i) => b.addEventListener('click', () => { const r = el.getBoundingClientRect(), span = r.height - innerHeight; scrollTo({ top: scrollY + r.top + span * ((i + .5) / S), behavior: 'smooth' }); }));
    el.addEventListener('shopify:section:unload', () => { io.disconnect(); removeEventListener('scroll', req); removeEventListener('resize', req); });
    visible = true; frame(); visible = false;
  }

  function init(scope = document) { $$('[data-studio]', scope).forEach(initStudio); $$('[data-explorer]', scope).forEach(initExplorer); $$('[data-vm-hero]', scope).forEach(initHero); $$('[data-vm-moods]', scope).forEach(initMoods); $$('[data-vm-shelves]', scope).forEach(initShelves); $$('[data-vm-story]', scope).forEach(initStory); initBuyBar(); }
  init();
  document.addEventListener('shopify:section:load', (e) => init(e.target));
})();
