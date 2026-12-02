# Asset provenance

| Asset | Origin | Status |
|---|---|---|
| `theme/assets/editorial-*.jpg` (6) | Supplied with the project; AI-generated editorial concept photography (see `docs/editorial-imagery.md`) | Concept only; replace with licensed or commissioned photography before launch |
| `theme/assets/product-*.jpg` (30 front) | AI-generated concept contact sheet, cropped by `scripts/catalog.py` | Concept only; 560×700, upscaled from low-resolution cells |
| `theme/assets/product-*-detail.jpg` (30) | Crops of the same concept images | Not independent photographs |
| `strip-*.jpg`, `detail-*.jpg` (6) | Crops of the supplied editorial photographs, native resolution, made by `scripts/assets.py` | Same provenance as the editorial source |
| Product images (re-export) | 2x Lanczos + light sharpening of the concept images | Smoother, but no new detail was created |
| `cut-*.webp` (30) | Programmatic cutouts of the product concept images (`scripts/cutouts.py`) | Derived; edges are good, not studio-perfect (slip dress, some trouser gaps) |
| `vm-*.woff` (4) | Inter / Inter Display (SIL OFL 1.1) and Crimson Text Italic (SIL OFL 1.1), subsetted to Latin | OK to ship; keep the licences |
| `favicon.svg`, wordmark | Original, supplied | OK |
| Edition 04 code, CSS, copy | Written for this delivery; no third-party libraries or images added | OK |

Nothing in Editions 04–05 added or generated new photography: no image generation was available in this environment, and no stock imagery was used.

## What is still missing (precise briefs)
Per product, shot in one studio setup (soft overhead key, 5600K, warm stone paper backdrop, 4:5, 2400px long edge, export WebP + JPEG):
1. Front, garment on a form, natural fabric fall. 2. Back view. 3. Model view in the architectural environment used by the campaign (limestone stair, pale plaster). 4. Fabric macro at 1:1 showing weave and stitching. 5. One image per additional colour.
Garment 3D: capture or commission one optimised GLB per hero product (≤3 MB, Draco-compressed), upload as Shopify 3D model media. Until then the Material Explorer is a photographic close-up and says so.
Only one colour exists per product in the sample catalogue, so the Studio and Explorer show a single colour.
