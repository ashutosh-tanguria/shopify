"""Adds the Edition 06 brand fields to catalog/products.json: number, backdrop colour, ghost word, moods.
Backdrop = the palette colour furthest (in Lab) from the garment's own colour, rotated for variety. Run after cutouts.py."""
import json, cv2, numpy as np
from pathlib import Path
R = Path(__file__).resolve().parents[1]; A = R / 'theme' / 'assets'
P = json.load(open(R / 'catalog' / 'products.json'))
PAL = ['#2b3a34', '#4a2a24', '#2f3b4a', '#3b2f28', '#524f33', '#5b2a2c', '#d9cfbd', '#c9b79c', '#b8856a', '#a9b3a0', '#cdd2d6', '#e6dfd0', '#8fa3b5', '#d8b4a6', '#a95c43', '#dcc08f', '#6f7f62']
def lab(h): return cv2.cvtColor(np.uint8([[[int(h[5:7], 16), int(h[3:5], 16), int(h[1:3], 16)]]]), cv2.COLOR_BGR2LAB)[0, 0].astype(float)
GHOST = {'Basics': 'ESSENTIAL', 'Shirts': 'SHIRTING', 'Knitwear': 'KNIT', 'Trousers': 'TAILORING', 'Outerwear': 'OUTER', 'Dresses & Tops': 'EVENING', 'Accessories': 'DETAIL'}
MOODS = {'work': ['Shirts', 'Trousers'], 'weekend': ['Basics'], 'layer': ['Outerwear', 'Knitwear'], 'evening': ['Dresses & Tops'], 'travel': ['Knitwear', 'Accessories']}
EXTRA = {'work': ['oversized-wool-blazer', 'structured-overcoat', 'studio-leather-belt'], 'weekend': ['straight-black-denim', 'boxy-cotton-overshirt', 'canvas-carryall', 'textured-work-jacket'], 'evening': ['fluid-satin-shirt', 'oversized-wool-blazer', 'studio-leather-belt'], 'travel': ['wide-utility-trouser', 'long-wrap-coat', 'canvas-carryall', 'relaxed-fleece-crew'], 'layer': ['textured-work-jacket', 'boxy-cotton-overshirt']}
for i, p in enumerate(P):
    im = cv2.imread(str(A / f"cut-{p['handle']}.webp"), cv2.IMREAD_UNCHANGED); a = im[:, :, 3] > 200
    g = np.median(im[:, :, :3][a], axis=0)[::-1]; gl = cv2.cvtColor(np.uint8([[g[::-1]]]), cv2.COLOR_BGR2LAB)[0, 0].astype(float)
    ok = [c for c in PAL if np.linalg.norm(lab(c) - gl) > 34] or PAL; pool = ok
    p['backdrop'] = pool[(i * 5 + i // 7) % len(pool)]; p['number'] = f'{i + 1:02d}'; p['ghost'] = GHOST.get(p['type'], p['type'].upper())
    p['moods'] = sorted({m for m, ts in MOODS.items() if p['type'] in ts} | {m for m, hs in EXTRA.items() if p['handle'] in hs})
    cut = f"/assets/cut-{p['handle']}.webp"
    if not p.get('photo'): p['photo'] = p['images'][0]  # original flat studio photo, kept for reference
    p['images'] = [cut] + [x for x in p['images'] if '/cut-' not in x and x != p['photo']]
    p['featured_image'] = {**p['featured_image'], 'src': cut, 'width': im.shape[1], 'height': im.shape[0]}
json.dump(P, open(R / 'catalog' / 'products.json', 'w'), indent=1, ensure_ascii=False)
print(len(P), P[0]['backdrop'], P[0]['moods'])
