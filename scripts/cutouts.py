"""Cut each product concept image out of its studio background -> transparent WebP (theme/assets/cut-<handle>.webp).
Method: OpenCV GrabCut seeded from a colour-distance mask, then eroded + feathered alpha to drop the light halo.
Run: python3 scripts/cutouts.py [handle ...]   (needs opencv-python, numpy, Pillow)"""
import sys, json, cv2, numpy as np
from pathlib import Path
R = Path(__file__).resolve().parents[1]; A = R / 'theme' / 'assets'
P = json.load(open(R / 'catalog' / 'products.json'))
want = set(sys.argv[1:])
def cut(path, fill=False):
    bgr = cv2.imread(str(path)); h, w = bgr.shape[:2]
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
    # background model: per-row median of the outer 4% columns (handles the soft vertical gradient)
    m = max(8, int(w * .04)); side = np.concatenate([lab[:, :m], lab[:, -m:]], axis=1)
    bg = np.median(side, axis=1)[:, None, :]
    d = np.linalg.norm(lab - bg, axis=2); d = cv2.GaussianBlur(d, (0, 0), 1.2)
    thr = max(7.0, np.percentile(d[:m * 2, :], 99) * 1.6)
    seed = np.full((h, w), cv2.GC_PR_BGD, np.uint8)
    seed[d > thr] = cv2.GC_PR_FGD; seed[d > thr * 2.4] = cv2.GC_FGD
    if (seed == cv2.GC_FGD).sum() < 200: seed[d >= np.percentile(d, 96)] = cv2.GC_FGD
    if (seed == cv2.GC_PR_FGD).sum() < 200: seed[d >= np.percentile(d, 90)] = cv2.GC_PR_FGD
    seed[:int(h * .02)] = cv2.GC_BGD; seed[-int(h * .02):] = cv2.GC_BGD; seed[:, :int(w * .02)] = cv2.GC_BGD; seed[:, -int(w * .02):] = cv2.GC_BGD
    small = cv2.resize(bgr, (w // 2, h // 2)); sm = cv2.resize(seed, (w // 2, h // 2), interpolation=cv2.INTER_NEAREST)
    bgd = np.zeros((1, 65), np.float64); fgd = np.zeros((1, 65), np.float64)
    cv2.grabCut(small, sm, None, bgd, fgd, 4, cv2.GC_INIT_WITH_MASK)
    mask = np.where((sm == cv2.GC_FGD) | (sm == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    mask = cv2.resize(mask, (w, h), interpolation=cv2.INTER_LINEAR)
    n, lbl, st, _ = cv2.connectedComponentsWithStats((mask > 127).astype(np.uint8))
    if n > 1:  # keep largest blob, fill holes
        k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); mask = np.where(lbl == k, 255, 0).astype(np.uint8)
        inv = 255 - mask; cnt, l2, s2, _ = cv2.connectedComponentsWithStats((inv > 0).astype(np.uint8))
        for i in range(1, cnt):
            x, y, ww, hh, a = s2[i]
            if a < h * w * .02 and x > 0 and y > 0 and x + ww < w and y + hh < h and d[l2 == i].mean() > thr * .75: mask[l2 == i] = 255
    if fill:  # tops are near-symmetric: mirror the silhouette about the hem-row axis to restore pale edges lost against the pale backdrop
        ys = np.where(mask.any(axis=1))[0]; r0, r1 = ys[0] + int((ys[-1] - ys[0]) * .62), ys[0] + int((ys[-1] - ys[0]) * .86)
        cs = [(np.where(mask[r] > 0)[0][[0, -1]].sum() / 2) for r in range(r0, r1) if mask[r].any()]
        cx = float(np.median(cs)); shift = int(round(w - 2 * cx))
        flip = cv2.flip(mask, 1); flip = np.roll(flip, -shift, axis=1) if shift else flip
        if shift > 0: flip[:, -shift:] = 0
        elif shift < 0: flip[:, :-shift] = 0
        mask = cv2.bitwise_or(mask, flip)
    mask = cv2.medianBlur(mask, 11)  # smooth speckled GrabCut edges
    mask = cv2.erode(mask, np.ones((3, 3), np.uint8), iterations=4)
    alpha = cv2.GaussianBlur(mask, (0, 0), 1.1)
    inner = cv2.erode(mask, np.ones((3, 3), np.uint8), iterations=7) > 0
    acc = bgr.astype(np.float32) * inner[..., None]; wgt = inner.astype(np.float32)
    for _ in range(10):
        a2 = cv2.blur(acc, (5, 5)); w2 = cv2.blur(wgt, (5, 5)); known = wgt > .5
        acc = np.where(known[..., None], acc, a2); wgt = np.where(known, wgt, w2)
    rim = (mask > 0) & ~inner; fixed = (acc / np.maximum(wgt, 1e-3)[..., None]).astype(np.uint8)
    bgr = np.where(rim[..., None] & (wgt[..., None] > .02), fixed, bgr)
    out = np.dstack([bgr, alpha]); ys, xs = np.where(alpha > 8)
    pad = int(w * .03); x0, x1, y0, y1 = max(xs.min() - pad, 0), min(xs.max() + pad, w), max(ys.min() - pad, 0), min(ys.max() + pad, h)
    out = out[y0:y1, x0:x1]
    # the concept sheet stretched its last pixel row on tall garments: trim that vertical smear and fade the new hem
    rgb = out[:, :, :3].astype(np.float32); op = out[:, :, 3] > 200; H = out.shape[0]
    rows = np.where(op.sum(axis=1) > 8)[0]; last = int(rows[-1]) if len(rows) else H - 1; cut_rows = 0
    for r in range(last, int(H * .78), -1):
        cols = op[r] & op[r - 1]
        if cols.sum() < 8 or np.abs(rgb[r][cols] - rgb[r - 1][cols]).mean() > 1.2: break
        cut_rows += 1
    if cut_rows > 6:  # trim the smear, then fade the new hem into transparency
        end = last - cut_rows; fade = max(12, int(H * .03)); out = out[:end + 1].copy(); H = out.shape[0]
        ramp = np.linspace(1, 0, min(fade, H)) ** .8; out[H - len(ramp):, :, 3] = (out[H - len(ramp):, :, 3] * ramp[:, None]).astype(np.uint8)
    return out, (mask > 127).mean()
rep = []
for p in P:
    if want and p['handle'] not in want: continue
    src = A / Path(p.get('photo') or p['featured_image']['src']).name
    out, cov = cut(src, p['type'] in ('Basics', 'Shirts', 'Knitwear', 'Dresses & Tops'))
    rgba = cv2.cvtColor(out, cv2.COLOR_BGRA2RGBA)
    from PIL import Image
    Image.fromarray(rgba).save(A / f"cut-{p['handle']}.webp", quality=90, method=5, exact=True)
    rep.append((p['handle'], round(cov, 2), out.shape[1], out.shape[0]))
print(len(rep), 'cutouts'); print([r for r in rep if r[1] < .12 or r[1] > .7])
