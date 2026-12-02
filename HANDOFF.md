# HANDOFF — resume point

## Done (Edition 04)
Wardrobe Studio; Material Explorer; sticky buy bar; card hover photo; PDP gallery rework; heading tracking fix; Liquid ports of all of the above; CSV metafield columns; new tests; docs; packages.
New files: `theme/assets/velmont.js`, `theme/assets/velmont.css`, `theme/snippets/material-explorer.liquid`, `tests/e2e-v4.py`, `tests/qa-sweep.py`.
Edited: `preview/views.js` (studio(), card, product, layout), `theme/sections/edition-lab.liquid` (now Wardrobe Studio, same section type so `index.json` still works), `main-product.liquid`, `product-card.liquid`, `layout/theme.liquid`, `store.js` (exposes `window.VELMONT`), `store.css`/`edition.css` (tracking only), `catalog/shopify-products.csv`.
Demo and theme share `store.js`, `edition.js`, `velmont.js`, all CSS. Studio data is a JSON script tag in both.

## Edition 6.1
Pinned story done without GSAP (see CHANGELOG). To use real GSAP later, add gsap + ScrollTrigger and replace initStory in theme/assets/velmont.js.

## Edition 06
Cutouts + backdrops + numbering, new homepage (vm-* sections), Inter/Crimson type. Re-run `python3 scripts/cutouts.py && python3 scripts/brand.py` if source images change. Shopify metafields to create: custom.backdrop_color, custom.index_number, custom.moods (single-line text).

## Edition 05
Lookbook, collection header/filters, material imagery and image re-export done (see CHANGELOG 5.0.0).

## Pending, highest value first
1. **Photography**: replace concept images (see `docs/ASSET_PROVENANCE.md`). This is the largest remaining gap to “agency” quality; code cannot fix it.
2. Run `shopify theme check` and upload to a development store; verify `edition-lab` JSON build, `material-explorer` metafields, `product-card` hover image. Create metafield definitions `custom.fabric`, `custom.fit`, `custom.care` before importing the CSV.
3. Bundle GSAP + ScrollTrigger locally (`npm install --no-save gsap && npm run enable:gsap`); add pinned storytelling and horizontal collection motion. Not done: no network here.
4. Lookbook: chapters/hotspots from Edition 03 retained, not redesigned. Mega menu is still link-based with one image.
5. Real GLB garment viewer once models exist.
6. Run Lighthouse, Firefox, WebKit and a real-device pass.
7. Studio on mobile: add a sticky total/Add bar.

## Commands
`npm test` · `npm run build` · `npm run dev` · `npm run test:browser` (needs Python Playwright + Chromium) · `npm run package`.
Gotcha: `preview/views.js` and `theme/assets/*.js|css` are partly minified; edit with targeted replacements.
