# Product and editorial media

The original five editorial JPGs, favicon, wordmark, and their supplied provenance notes are retained. `catalog/media/generated-contact-sheet.png` is an original AI-generated 30-item concept contact sheet produced for this fictional store. The 30 cells were mapped to canonical product handles, cropped to 4:5 portrait frames, and exported as 560 × 700 JPEGs. Each also has a separately labeled close-up crop from that same concept photograph (not a second photo or back view).

## What is supplied
- 30 distinct front concept images and 30 close-up crops in `theme/assets/product-*.jpg`.
- Five original editorial photographs in `theme/assets/editorial-*.jpg`.
- `catalog/media-manifest.csv` maps each product, media position, filename and alt text.
- `scripts/catalog.py` regenerates canonical data, CSV and the local concept photos from the contact sheet. Python 3 and Pillow are needed only for regeneration; the website itself requires neither.

## Before a real launch
The product photographs are **fictional generated concepts**, not proof of actual merchandise. The original contact sheet is low resolution per cell; the 560px export is upscaled, not a high-resolution studio capture. Replace with merchant-approved 1200–1800px photographs of the exact product, ideally 3–5 per color: front, back, model/lifestyle, fabric detail, variant. All 30 products currently lack independent back/model views and any second-color photography. Verify fabric and fit against real garments. The lookbook is campaign inspiration rather than proof of the precise listed garment. Do not sell actual items based only on these fictional visuals.

## Shopify import
1. Upload the theme ZIP (the included sample-media fallback will show front concept assets for the exact sample handles until real product media is uploaded).
2. Import `catalog/shopify-products.csv`. By default, image URL fields are blank because Shopify CSV cannot import a relative local path. Either assign the supplied JPEGs from the media manifest manually to each imported product, or host those files at a public HTTPS media base and run `python3 scripts/media-csv.py https://your-public-media.example/path` to generate `catalog/shopify-products-with-media.csv` with both image URLs per product. Confirm that each URL is publicly accessible, then import into Shopify. Upload detail crops as position 2 manually if necessary; see manifest.
3. Verify all product pages, AJAX JSON images, variant image associations, alt text and channels. Disable **Brand → Show included concept media** after real product media is in place.

## Edition 03 addition
`theme/assets/editorial-edition03.jpg` is a new original generated fictional fashion campaign image created for this iteration. It shows two models on architectural stairs; it is editorial inspiration, not exact product proof. Product images are retained from Edition 02. A generated UI reference was not used as product photography.
