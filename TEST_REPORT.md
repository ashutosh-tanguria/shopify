# Test report — Edition 04

Environment: Linux container, Node 22, Playwright (Python) with **Chromium only**, no network. Every result below was produced by running the command shown; nothing is estimated.

| Check | Command | Result |
|---|---|---|
| Node HTTP / canonical data tests | `npm test` | 15 / 15 pass |
| Static structure (45 JSON/schema files, template/section/snippet refs, 30 products, 60 media assets, JS syntax) | `npm run build` | pass |
| Legacy journey suite: collection, filter+sort, predictive search, variants, wishlist, cart, quick shop, forms, 8 widths × 4 routes, mobile menu, no JS exceptions | `python3 tests/browser.py` (`VELMONT_URL=… CHROMIUM=…`) | 10 / 10 pass |
| Edition 04 suite: Studio totals/sizes/add-to-bag/share URL/hostile params/save-delete, card hover image, sticky bar, Explorer keyboard tabs, back/forward, invalid cart requests, concurrent sessions, reduced motion, 102 internal URLs and images, skip link + search dialog, console errors | `python3 tests/e2e-v4.py` | 15 / 15 pass |
| Layout sweep: 18 routes × 11 widths (320, 360, 375, 390, 430, 768, 1024, 1280, 1440, 1920, 2560) | `python3 tests/qa-sweep.py` | 0 horizontal overflow; only console noise is the expected 404 on `/nope` |

Defects found by testing and fixed during this delivery: hero/footer tracking collisions and 320px footer overflow; PDP two-column grid overriding the mobile layout at 320px; Explorer min-content overflow at 320px; Studio `currentTarget` null error after await.

## Not tested / not available
- **Firefox and WebKit**: not installed in this environment.
- **Lighthouse and Core Web Vitals**: not run. No scores are claimed. Run Lighthouse against the deployed demo.
- **Shopify runtime**: Liquid was not rendered and `shopify theme check` was not run (no CLI, no network, no store). The new Liquid (`edition-lab`, `material-explorer`, `product-card`, `main-product`) is structurally checked by `npm run build` only. Treat it as unverified until uploaded to a development store.
- **Theme Editor lifecycle**: new JS handles `shopify:section:load`, but this was not exercised in a real editor.
- **Screen readers, real touch devices, iOS Safari**: not tested.
- **GSAP/ScrollTrigger**: not bundled (no network to fetch the package). Motion uses CSS and Web Animations; the optional GSAP hook from Edition 03 is unchanged.

## Edition 05 re-check
After the layout/asset pass: `npm test` 15/15, `npm run build` pass, `tests/browser.py` all pass, `tests/e2e-v4.py` 15/15; lookbook, collection, home and product pages measured at 320, 360, 375, 390, 430 and 768px with no horizontal overflow. Lighthouse, Firefox, WebKit and a real Shopify store were not available.

## Edition 06 re-check
`npm test` 15/15, `npm run build` pass, `tests/browser.py` all pass, `tests/e2e-v4.py` 17/17 (adds hero picker, tile colours, mood filter), 18 routes x 11 widths with 0 horizontal overflow. The new Shopify sections (`vm-*`) are structurally verified only; not rendered in Shopify.

## Edition 6.1 re-check
`npm test` 15/15, build pass, journey suite pass, `tests/e2e-v4.py` 19/19 (adds pinned-story chapters, rail jump, final CTA, reduced-motion fallback), 0 overflow across 18 routes x 11 widths. `vm-story` Liquid is structurally verified only. Chromium only.
