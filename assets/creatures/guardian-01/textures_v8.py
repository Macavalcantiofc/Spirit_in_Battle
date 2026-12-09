"""Procedural PBR textures for Terralith v8 (realistic version).

Stone 1024px: albedo (strata, branching cracks, mineral veins, grain,
lichen spots, warm/cool variation) + height map -> normal map (Sobel) +
roughness map. Armor 512px: cracked terracotta albedo + roughness.
All saved as JPEG in textures/ (normal map as high-quality JPEG; acceptable
loss for this use, ~10x smaller than PNG).
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUTDIR = '/home/hatch/workspace/spirit-monster/textures'
os.makedirs(OUTDIR, exist_ok=True)


def _lowfreq(size, seed, octaves=(64, 32, 16, 8)):
    """Smooth multi-octave noise in [-1, 1] via downscaled random + bilinear."""
    rng = np.random.default_rng(seed)
    acc = np.zeros((size, size))
    amp, total = 1.0, 0.0
    for cell in octaves:
        small = rng.normal(0, 1, (cell, cell)).astype(np.float32)
        img = Image.fromarray(((small - small.min()) /
                               (np.ptp(small) + 1e-9) * 255).astype(np.uint8))
        big = np.asarray(img.resize((size, size), Image.BILINEAR),
                         dtype=np.float32) / 127.5 - 1.0
        acc += big * amp
        total += amp
        amp *= 0.5
    return acc / total


def _cracks(d, size, rng, n, dark, wmax=3, steps=(14, 42)):
    for _ in range(n):
        x = float(rng.integers(0, size))
        y = float(rng.integers(0, size))
        ang = rng.uniform(0, 2 * np.pi)
        pts = [(x, y)]
        for _ in range(int(rng.integers(*steps))):
            ang += rng.normal(0, 0.5)
            st = rng.uniform(3, 9)
            x = float(np.clip(x + st * np.cos(ang), 0, size - 1))
            y = float(np.clip(y + st * np.sin(ang), 0, size - 1))
            pts.append((x, y))
        d.line(pts, fill=dark, width=int(rng.integers(1, wmax + 1)))


def make_stone(size=1024, seed=7):
    rng = np.random.default_rng(seed)
    # --- albedo base: warm/cool gray variation ---
    lf = _lowfreq(size, seed + 1)
    base = np.zeros((size, size, 3), dtype=np.float32)
    gray = 168 + lf * 14
    warm = np.clip(_lowfreq(size, seed + 2), -1, 1) * 8
    base[..., 0] = gray + warm
    base[..., 1] = gray + warm * 0.4
    base[..., 2] = gray - warm * 0.6
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    # --- height map (for normal map): strata steps + cracks + bumps ---
    height = (128 + lf * 26).astype(np.float32)
    overlay = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    # strata: wavy horizontal bands (tone + slight height step)
    y = 0
    while y < size:
        h = int(rng.integers(28, 70))
        tone = int(rng.integers(-16, 14))
        ph1, ph2 = rng.uniform(0, 6), rng.uniform(0, 6)
        top = [(x, y + int(7 * np.sin(x / 83.0 + ph1)))
               for x in range(0, size + 1, 16)]
        bot = [(x, y + h + int(7 * np.sin(x / 61.0 + ph2)))
               for x in range(size, -1, -16)]
        d.polygon(top + bot, fill=(168 + tone, 171 + tone, 178 + tone, 70))
        y += h
    # cracks (dark in albedo, deep in height) + light mineral veins
    _cracks(d, size, rng, 60, (46, 48, 54, 210), wmax=3)
    _cracks(d, size, rng, 26, (214, 217, 222, 130), wmax=2)
    # lichen spots: small olive/yellow-green blotches
    for _ in range(90):
        x, y = int(rng.integers(0, size)), int(rng.integers(0, size))
        rx, ry = int(rng.integers(4, 22)), int(rng.integers(3, 14))
        tone = int(rng.integers(-12, 12))
        d.ellipse([x - rx, y - ry, x + rx, y + ry],
                  fill=(150 + tone, 158 + tone, 96 + tone // 2, 90))
    img = Image.alpha_composite(img.convert('RGBA'), overlay).convert('RGB')
    # fine grain
    arr = np.asarray(img).astype(np.int16)
    arr += rng.integers(-7, 8, size=arr.shape)
    albedo = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    # height: cracks carved + strata + grain bumps
    himg = Image.fromarray(np.clip(height, 0, 255).astype(np.uint8), 'L')
    hov = Image.new('L', (size, size), 0)
    dh = ImageDraw.Draw(hov)
    _cracks(dh, size, np.random.default_rng(seed + 5), 60, 70, wmax=3)
    himg = Image.fromarray(np.clip(
        np.asarray(himg).astype(np.int16)
        - np.asarray(hov).astype(np.int16) * 0.9
        + rng.integers(-5, 6, size=(size, size)), 0, 255).astype(np.uint8))
    himg = himg.filter(ImageFilter.GaussianBlur(1.2))
    # normal map from height (Sobel, strength 2.2)
    h = np.asarray(himg).astype(np.float32) / 255.0
    gx = np.zeros_like(h)
    gy = np.zeros_like(h)
    gx[:, 1:-1] = (h[:, 2:] - h[:, :-2]) * 2.2
    gy[1:-1, :] = (h[2:, :] - h[:-2, :]) * 2.2
    n = np.stack([-gx, -gy, np.ones_like(h)], axis=-1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9
    normal = Image.fromarray(((n * 0.5 + 0.5) * 255).astype(np.uint8))
    # roughness: base ~0.88, worn smooth patches lower, cracks rougher
    rough = np.clip(225 + lf * 10 + rng.integers(-6, 7, size=(size, size)),
                    190, 248).astype(np.uint8)
    rough_img = Image.fromarray(rough, 'L')
    return albedo, normal, rough_img


def make_armor(size=512, seed=21):
    rng = np.random.default_rng(seed)
    lf = _lowfreq(size, seed + 3)
    base = np.zeros((size, size, 3), dtype=np.float32)
    base[..., 0] = 152 + lf * 12
    base[..., 1] = 82 + lf * 7
    base[..., 2] = 60 + lf * 5
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    overlay = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    for _ in range(40):
        x, y = int(rng.integers(0, size)), int(rng.integers(0, size))
        rx, ry = int(rng.integers(8, 40)), int(rng.integers(6, 26))
        tone = int(rng.integers(-32, 12))
        d.ellipse([x - rx, y - ry, x + rx, y + ry],
                  fill=(152 + tone, 82 + tone // 2, 60 + tone // 2, 75))
    _cracks(d, size, rng, 46, (70, 35, 25, 235), wmax=3)
    for _ in range(18):
        x, y = int(rng.integers(0, size)), int(rng.integers(0, size))
        d.ellipse([x - 4, y - 3, x + 4, y + 3], fill=(208, 148, 114, 160))
    img = Image.alpha_composite(img.convert('RGBA'), overlay).convert('RGB')
    arr = np.asarray(img).astype(np.int16)
    arr += rng.integers(-7, 8, size=arr.shape)
    albedo = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    rough = np.clip(215 + lf * 12 + rng.integers(-8, 9, size=(size, size)),
                    175, 245).astype(np.uint8)
    return albedo, Image.fromarray(rough, 'L')


if __name__ == '__main__':
    alb, nrm, rgh = make_stone(1024, 7)
    alb.save(f'{OUTDIR}/stone-1024.jpg', quality=88)
    # normal + roughness at 512px: enough detail, saves ~150 KB in the GLB
    nrm.resize((512, 512), Image.BILINEAR).save(f'{OUTDIR}/stone-normal.jpg',
                                                quality=92)
    rgh.resize((512, 512), Image.BILINEAR).save(f'{OUTDIR}/stone-rough.jpg',
                                                quality=88)
    aalb, argh = make_armor(512, 21)
    aalb.save(f'{OUTDIR}/armor-512.jpg', quality=88)
    argh.save(f'{OUTDIR}/armor-rough.jpg', quality=88)
    for f in sorted(os.listdir(OUTDIR)):
        print(f, os.path.getsize(f'{OUTDIR}/{f}'), 'bytes')
