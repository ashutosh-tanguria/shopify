"""Edition 05 asset pass: art-directed crops of the supplied editorial photographs (native resolution, no upscaling)
and a sharper 2x re-export of the product concept images. Run: python3 scripts/assets.py  (needs Pillow)."""
from pathlib import Path
from PIL import Image, ImageFilter
A = Path(__file__).resolve().parents[1] / 'theme' / 'assets'
CROPS = {  # output: (source, box)
    'strip-stairs.jpg': ('editorial-campaign', (0, 20, 1774, 620)),
    'strip-couple.jpg': ('editorial-hero', (0, 20, 1920, 660)),
    'strip-pair.jpg': ('editorial-edition03', (0, 20, 1536, 532)),
    'detail-linen.jpg': ('editorial-women', (60, 400, 700, 1040)),
    'detail-denim.jpg': ('editorial-men', (80, 420, 720, 1060)),
    'detail-leather.jpg': ('editorial-unisex', (120, 330, 760, 970)),
}
for out, (src, box) in CROPS.items():
    Image.open(A / f'{src}.jpg').convert('RGB').crop(box).save(A / out, quality=90, optimize=True, progressive=True)
n = 0
for p in sorted(A.glob('product-*.jpg')):
    im = Image.open(p).convert('RGB')
    if im.width >= 1000: continue  # already processed
    im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.6, percent=70, threshold=2))
    im.save(p, quality=86, optimize=True, progressive=True); n += 1
print('crops', len(CROPS), 'products re-exported', n)
