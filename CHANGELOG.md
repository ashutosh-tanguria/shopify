# Changelog

## 6.1.0 — Pinned scroll story
- New homepage section "A look in four moves": the screen pins while you scroll, four real products (Top, Trousers, Outerwear, Detail) enter one by one on changing backdrops with ghost type and parallax, then lock into a lineup with the real total and a link that opens that exact look in the Wardrobe Studio.
- Built without GSAP (no network here to fetch it): ~60 lines of rAF scroll-progress code, passive listeners, IntersectionObserver gating, `position: sticky` (natural scrolling, no hijack). Reduced motion or no JS gets a plain stacked layout. Rail buttons jump between chapters. Shopify: section `vm-story` with chapter blocks.

## 6.0.0 — Edition 06 (art direction from the DESI CRUNCH reference)
- **Cutout system**: every product is now a transparent cutout (`scripts/cutouts.py`: GrabCut + symmetry fill for pale tops, smear trim and soft hem fade, edge colour clean-up) shown on a per-product colour backdrop with a number (`scripts/brand.py`). Same tile logic on cards, product gallery, hero, shelves.
- **Homepage rebuilt**: featured-piece hero (ghost type, tilt, picker that swaps piece/backdrop/CTA), product marquee, statement + facts, occasion filter (Work, Weekend, Layering, Evening, Travel), shelf list with live preview. Existing editorial, Wardrobe Studio, Material and newsletter sections kept.
- **Type**: Inter Display + Inter (display/body) with Crimson Text Italic accents, bundled as subsetted WOFF (all OFL).
- **Shopify**: new sections `vm-hero`, `vm-marquee`, `vm-statement`, `vm-moods`, `vm-shelves`; card/gallery read metafields `custom.backdrop_color`, `custom.index_number`, `custom.moods`; CSV carries them.

## 5.0.0 — layout and asset pass
- Lookbook rebuilt as an asymmetric editorial composition (one tall look, two stacked) with labelled hotspots that show the real product name and price; touch-friendly.
- Collections open with a cinematic editorial strip; filters are shorter (size and colour open, the rest collapsed, two-column options) and the filter column stays in view on desktop.
- Material story on the homepage now uses native-resolution detail crops from the editorial photographs instead of blurred product crops.
- New assets (`scripts/assets.py`): 3 wide editorial strips and 3 garment-detail crops cut from the supplied campaign photographs; all 60 product images re-exported at 2x with light sharpening.
- Wardrobe Studio on phones keeps a compact four-piece board pinned while you choose.

## 4.0.0 — Edition 04 (this delivery)
Added
- **Wardrobe Studio** replaces the two-select Wardrobe Lab: four slots (top, trousers, outerwear, accessory), curated looks, per-piece size picker showing real availability, real totals from catalogue prices, add the whole look to the bag in one cart request, save looks on-device, share a reproducible `?look=&sizes=` URL (handles validated against the catalogue). Honest label: 2D styling board, not a virtual fitting. Shopify: merchant-editable looks via section blocks.
- **Material Explorer** on every product page: accessible tabs (Fabric, Fit, Care, Colour), close-up photograph with pointer inspection. Shopify: driven by `custom.fabric/fit/care` metafields; the import CSV now carries those columns.
- **Sticky purchase bar** on product pages (appears when the main Add to Bag leaves the screen; mirrors price, state and sold-out).
- Product cards swap to the second photograph on hover (pointer devices only).
- Product gallery: desktop thumbnail rail, sticky gallery, calmer scale; the duplicate visible variant `<select>` is removed from view and assistive technology (buttons remain the single control; `<select>` still carries the form value).
- `window.VELMONT` exposes the cart helpers so new modules reuse the existing cart drawer.
- `tests/e2e-v4.py` (15 browser checks) and `tests/qa-sweep.py` (18 routes × 11 widths).
- `velmont-source.zip` and `velmont-screenshots.zip` in `dist/`.

Fixed
- Display headings used letter-spacing of −0.067 to −0.08em, which made glyphs collide (visible in the hero “art”). Tracking is now −0.045 to −0.055em.
- Footer wordmark re-sized so it cannot overflow at 320px after the tracking change.
- Wardrobe Studio add handler no longer dereferences `currentTarget` after an `await` (caught by the new tests).

Unchanged: catalogue data, cart/session API, checkout handoff, search, filters, Edition 03 hero/chapters, lookbook, information pages.
