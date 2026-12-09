"""Offline PBR renderer for terralith-v8.glb (no WebGL, no GPU).

Numba per-pixel rasterizer with z-buffer:
- smooth (per-pixel interpolated) normals, perspective-correct UVs
- bilinear albedo sampling, tangent-space normal-map perturbation,
  roughness from the metallicRoughness texture (G channel)
- lighting: warm key + cool fill + rim + hemisphere ambient, Blinn-Phong
  specular driven by roughness, emissive lift for eyes/crystal
Views match render_v7.py framing exactly, for direct v7-vs-v8 comparison.
"""
import os
import sys

import numpy as np
import trimesh
from PIL import Image, ImageDraw, ImageFilter
from numba import njit

GLB = '/home/hatch/workspace/spirit-monster/terralith-v8.glb'
OUT = '/home/hatch/workspace/spirit-monster/renders-v8'
TEX_SIZE = 1024

SKY_TOP = np.array([176., 198., 214.])
SKY_BOT = np.array([226., 232., 236.])
GROUND = np.array([148., 168., 140.])

KEY_DIR = np.array([-0.30, 0.60, 0.74])   # upper-front-left, warm
FILL_DIR = np.array([0.55, 0.25, 0.55])   # front-right, cool
RIM_DIR = np.array([0.10, 0.55, -0.82])   # back-top rim
SKY_AMB = np.array([0.62, 0.68, 0.74])
GND_AMB = np.array([0.42, 0.44, 0.36])


def _tex_index(tex, cache, stack):
    if tex is None:
        return -1
    # dedup by content (trimesh reloads a fresh PIL object per material)
    small = tex.convert('RGB').resize((64, 64), Image.BILINEAR)
    import zlib
    key = (tex.size, zlib.crc32(small.tobytes()))
    if key in cache:
        return cache[key]
    arr = np.asarray(tex.convert('RGB').resize((TEX_SIZE, TEX_SIZE),
                                               Image.BILINEAR))
    stack.append(arr)
    cache[key] = len(stack) - 1
    return cache[key]


def collect():
    """Return triangle soup + materials + texture stack."""
    scene = trimesh.load(GLB, force='scene')
    stack, cache = [], {}
    mats = []  # dicts
    mat_id = {}
    tris = []  # (verts3, normals3, uv3, vcols3, mat_idx)
    for geom in scene.dump():
        if not isinstance(geom, trimesh.Trimesh):
            continue
        m = getattr(getattr(geom, 'visual', None), 'material', None)
        key = id(m) if m is not None else None
        if key not in mat_id:
            tint = np.array([1., 1., 1.])
            emiss = np.array([0., 0., 0.])
            alb = nrm = mr = -1
            rough = 0.9
            if m is not None:
                f = getattr(m, 'baseColorFactor', None)
                if f is not None:
                    f = np.array(f[:3], dtype=float)
                    tint = f / 255.0 if f.max() > 1.5 else f
                e = getattr(m, 'emissiveFactor', None)
                if e is not None:
                    emiss = np.array(e, dtype=float)
                alb = _tex_index(getattr(m, 'baseColorTexture', None),
                                 cache, stack)
                nrm = _tex_index(getattr(m, 'normalTexture', None),
                                 cache, stack)
                mr = _tex_index(getattr(m, 'metallicRoughnessTexture', None),
                                cache, stack)
                rough = float(getattr(m, 'roughnessFactor', 0.9) or 0.9)
            mats.append({'tint': tint, 'emiss': emiss, 'alb': alb,
                         'nrm': nrm, 'mr': mr, 'rough': rough})
            mat_id[key] = len(mats) - 1
        mid = mat_id[key]
        v = np.asarray(geom.vertices, dtype=np.float64)
        n = np.asarray(geom.vertex_normals, dtype=np.float64)
        f = np.asarray(geom.faces)
        # UVs
        uv = None
        vis = geom.visual
        if isinstance(vis, trimesh.visual.TextureVisuals) and \
                getattr(vis, 'uv', None) is not None:
            uv = np.asarray(vis.uv, dtype=np.float64)
        else:
            uv = np.zeros((len(v), 2))
        # vertex colours (moss, crystal, smile...): after a GLB round-trip
        # trimesh stores COLOR_0 in visual.vertex_attributes['color'] on a
        # TextureVisuals (no .vertex_colors attribute); fall back to the
        # material baseColorFactor, never to a hardcoded grey.
        vc = None
        try:
            va = getattr(vis, 'vertex_attributes', None)
            if va is not None and 'color' in va.keys():
                vc = np.asarray(va['color'])[:, :3].astype(float) / 255.0
        except Exception:
            vc = None
        if vc is None:
            try:
                if hasattr(vis, 'vertex_colors') and \
                        vis.vertex_colors is not None:
                    vc = np.asarray(vis.vertex_colors)[:, :3].astype(
                        float) / 255.0
            except Exception:
                vc = None
        if vc is None:
            vc = np.tile(mats[mid]['tint'], (len(v), 1))
        for face in f:
            tris.append((v[face], n[face], uv[face], vc[face], mid))
    print(f'triangles: {len(tris)}  materials: {len(mats)}  '
          f'textures: {len(stack)}')
    return tris, mats, np.stack(stack).astype(np.uint8) if stack else \
        np.zeros((1, TEX_SIZE, TEX_SIZE, 3), dtype=np.uint8)


@njit(cache=True)
def _sample(tex, tx_idx, u, v):
    """Bilinear sample of texture stack (uint8 -> float 0..1)."""
    h = 1024
    x = (u - np.floor(u)) * (h - 1)
    y = (v - np.floor(v)) * (h - 1)
    x0 = int(np.floor(x))
    y0 = int(np.floor(y))
    x1 = x0 + 1 if x0 < h - 1 else x0
    y1 = y0 + 1 if y0 < h - 1 else y0
    fx = x - x0
    fy = y - y0
    r = np.zeros(3)
    for c in range(3):
        t00 = tex[tx_idx, y0, x0, c]
        t10 = tex[tx_idx, y0, x1, c]
        t01 = tex[tx_idx, y1, x0, c]
        t11 = tex[tx_idx, y1, x1, c]
        r[c] = ((t00 * (1 - fx) + t10 * fx) * (1 - fy) +
                (t01 * (1 - fx) + t11 * fx) * fy) / 255.0
    return r


@njit(cache=True)
def _rasterize(sxy, zc, wn, wuv, wvc, wpos, tang, bitang, mid,
               mat_alb, mat_nrm, mat_mr, mat_tint, mat_emiss, mat_rough,
               tex, img, zbuf, cam, W, H):
    ntri = sxy.shape[0]
    key = np.empty(3)
    key[0] = -0.30
    key[1] = 0.60
    key[2] = 0.74
    kl = np.sqrt(key[0] ** 2 + key[1] ** 2 + key[2] ** 2)
    key /= kl
    fil = np.empty(3)
    fil[0] = 0.55
    fil[1] = 0.25
    fil[2] = 0.55
    fl = np.sqrt(fil[0] ** 2 + fil[1] ** 2 + fil[2] ** 2)
    fil /= fl
    rim = np.empty(3)
    rim[0] = 0.10
    rim[1] = 0.55
    rim[2] = -0.82
    rl = np.sqrt(rim[0] ** 2 + rim[1] ** 2 + rim[2] ** 2)
    rim /= rl
    back = np.empty(3)
    back[0] = 0.25
    back[1] = 0.45
    back[2] = -0.85
    bl2 = np.sqrt(back[0] ** 2 + back[1] ** 2 + back[2] ** 2)
    back /= bl2
    for t in range(ntri):
        x0 = sxy[t, 0, 0]
        y0 = sxy[t, 0, 1]
        x1 = sxy[t, 1, 0]
        y1 = sxy[t, 1, 1]
        x2 = sxy[t, 2, 0]
        y2 = sxy[t, 2, 1]
        minx = int(np.floor(min(x0, min(x1, x2))))
        maxx = int(np.ceil(max(x0, max(x1, x2))))
        miny = int(np.floor(min(y0, min(y1, y2))))
        maxy = int(np.ceil(max(y0, max(y1, y2))))
        if maxx < 0 or minx >= W or maxy < 0 or miny >= H:
            continue
        if minx < 0:
            minx = 0
        if miny < 0:
            miny = 0
        if maxx >= W:
            maxx = W - 1
        if maxy >= H:
            maxy = H - 1
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(den) < 1e-9:
            continue
        iw0 = 1.0 / zc[t, 0]
        iw1 = 1.0 / zc[t, 1]
        iw2 = 1.0 / zc[t, 2]
        mi = mid[t]
        for py in range(miny, maxy + 1):
            for px in range(minx, maxx + 1):
                w0 = ((y1 - y2) * (px - x2) + (x2 - x1) * (py - y2)) / den
                w1 = ((y2 - y0) * (px - x2) + (x0 - x2) * (py - y2)) / den
                w2 = 1.0 - w0 - w1
                if w0 < -0.001 or w1 < -0.001 or w2 < -0.001:
                    continue
                # perspective-correct interpolation
                ws = w0 * iw0 + w1 * iw1 + w2 * iw2
                if ws <= 0:
                    continue
                z = 1.0 / ws
                if z >= zbuf[py, px]:
                    continue
                a0 = w0 * iw0 / ws
                a1 = w1 * iw1 / ws
                a2 = w2 * iw2 / ws
                # world position + normal
                px_ = a0 * wpos[t, 0, 0] + a1 * wpos[t, 1, 0] + a2 * wpos[t, 2, 0]
                py_ = a0 * wpos[t, 0, 1] + a1 * wpos[t, 1, 1] + a2 * wpos[t, 2, 1]
                pz_ = a0 * wpos[t, 0, 2] + a1 * wpos[t, 1, 2] + a2 * wpos[t, 2, 2]
                nx = a0 * wn[t, 0, 0] + a1 * wn[t, 1, 0] + a2 * wn[t, 2, 0]
                ny = a0 * wn[t, 0, 1] + a1 * wn[t, 1, 1] + a2 * wn[t, 2, 1]
                nz = a0 * wn[t, 0, 2] + a1 * wn[t, 1, 2] + a2 * wn[t, 2, 2]
                nl = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-9
                nx /= nl
                ny /= nl
                nz /= nl
                u = a0 * wuv[t, 0, 0] + a1 * wuv[t, 1, 0] + a2 * wuv[t, 2, 0]
                v = a0 * wuv[t, 0, 1] + a1 * wuv[t, 1, 1] + a2 * wuv[t, 2, 1]
                # albedo
                if mat_alb[mi] >= 0:
                    alb = _sample(tex, mat_alb[mi], u, v)
                    alb = alb * mat_tint[mi]
                else:
                    alb = np.empty(3)
                    alb[0] = a0 * wvc[t, 0, 0] + a1 * wvc[t, 1, 0] + a2 * wvc[t, 2, 0]
                    alb[1] = a0 * wvc[t, 0, 1] + a1 * wvc[t, 1, 1] + a2 * wvc[t, 2, 1]
                    alb[2] = a0 * wvc[t, 0, 2] + a1 * wvc[t, 1, 2] + a2 * wvc[t, 2, 2]
                # normal map perturbation (tangent space)
                if mat_nrm[mi] >= 0:
                    nm = _sample(tex, mat_nrm[mi], u, v)
                    tx_ = nm[0] * 2.0 - 1.0
                    ty_ = nm[1] * 2.0 - 1.0
                    tz_ = nm[2] * 2.0 - 1.0
                    # TBN: tangent/bitangent per triangle, orthonormalized
                    txv = tang[t, 0]
                    tyv = tang[t, 1]
                    tzv = tang[t, 2]
                    tl = np.sqrt(txv * txv + tyv * tyv + tzv * tzv) + 1e-9
                    txv /= tl
                    tyv /= tl
                    tzv /= tl
                    d = txv * nx + tyv * ny + tzv * nz
                    txv -= d * nx
                    tyv -= d * ny
                    tzv -= d * nz
                    tl = np.sqrt(txv * txv + tyv * tyv + tzv * tzv) + 1e-9
                    txv /= tl
                    tyv /= tl
                    tzv /= tl
                    bxv = bitang[t, 0]
                    byv = bitang[t, 1]
                    bzv = bitang[t, 2]
                    bl = np.sqrt(bxv * bxv + byv * byv + bzv * bzv) + 1e-9
                    bxv /= bl
                    byv /= bl
                    bzv /= bl
                    nx = txv * tx_ + bxv * ty_ + nx * tz_
                    ny = tyv * tx_ + byv * ty_ + ny * tz_
                    nz = tzv * tx_ + bzv * ty_ + nz * tz_
                    nl = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-9
                    nx /= nl
                    ny /= nl
                    nz /= nl
                # roughness
                rough = mat_rough[mi]
                if mat_mr[mi] >= 0:
                    mrv = _sample(tex, mat_mr[mi], u, v)
                    rough = mrv[1]
                # view direction
                vx = cam[0] - px_
                vy = cam[1] - py_
                vz = cam[2] - pz_
                vl = np.sqrt(vx * vx + vy * vy + vz * vz) + 1e-9
                vx /= vl
                vy /= vl
                vz /= vl
                # diffuse: key (warm) + fill (cool) + hemisphere ambient
                dk = nx * key[0] + ny * key[1] + nz * key[2]
                if dk < 0:
                    dk = 0.0
                df = nx * fil[0] + ny * fil[1] + nz * fil[2]
                if df < 0:
                    df = 0.0
                dr = nx * rim[0] + ny * rim[1] + nz * rim[2]
                if dr < 0:
                    dr = 0.0
                db = nx * back[0] + ny * back[1] + nz * back[2]
                if db < 0:
                    db = 0.0
                hemi = 0.5 + 0.5 * ny
                amb_r = 0.42 + (0.62 - 0.42) * hemi
                amb_g = 0.44 + (0.68 - 0.44) * hemi
                amb_b = 0.36 + (0.74 - 0.36) * hemi
                col_r = alb[0] * (dk * 0.72 + df * 0.22 + db * 0.38 + amb_r * 0.38)
                col_g = alb[1] * (dk * 0.68 + df * 0.22 + db * 0.38 + amb_g * 0.38)
                col_b = alb[2] * (dk * 0.62 + df * 0.24 + db * 0.42 + amb_b * 0.38)
                # rim light
                ndv = nx * vx + ny * vy + nz * vz
                if ndv < 0:
                    ndv = 0.0
                rimf = (1.0 - ndv) ** 3 * 0.22
                col_r += rimf * 0.75
                col_g += rimf * 0.80
                col_b += rimf * 0.85
                # Blinn-Phong specular, shininess from roughness
                hx = key[0] + vx
                hy = key[1] + vy
                hz = key[2] + vz
                hl = np.sqrt(hx * hx + hy * hy + hz * hz) + 1e-9
                hx /= hl
                hy /= hl
                hz /= hl
                ndh = nx * hx + ny * hy + nz * hz
                if ndh < 0:
                    ndh = 0.0
                shin = 8.0 + (1.0 - rough) * 90.0
                spec = (ndh ** shin) * 0.15 * (1.0 - rough) * (dk * 0.7 + 0.3)
                col_r += spec
                col_g += spec
                col_b += spec
                # emissive (eyes, crystal): keep the amber deep, no wash-out
                em = mat_emiss[mi]
                if em[0] > 0.05 or em[1] > 0.05 or em[2] > 0.05:
                    col_r = alb[0] * (0.30 + 0.45 * dk) + em[0] * 0.30
                    col_g = alb[1] * (0.30 + 0.45 * dk) + em[1] * 0.30
                    col_b = alb[2] * (0.30 + 0.45 * dk) + em[2] * 0.30
                # contact darkening near the ground
                if py_ < 0.30:
                    f = 0.82 + 0.18 * (py_ / 0.30)
                    col_r *= f
                    col_g *= f
                    col_b *= f
                zbuf[py, px] = z
                img[py, px, 0] = min(max(col_r, 0.0), 1.0)
                img[py, px, 1] = min(max(col_g, 0.0), 1.0)
                img[py, px, 2] = min(max(col_b, 0.0), 1.0)


def _background(W, H):
    img = np.zeros((H, W, 3))
    for y in range(H):
        t = y / H
        img[y, :, :] = SKY_TOP + (SKY_BOT - SKY_TOP) * t
    ground_y = int(H * 0.88)
    img[ground_y:, :, :] = GROUND
    return img, ground_y


def _shadow(img, W, H, ground_y):
    sh = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(sh)
    d.ellipse([W * 0.22, ground_y - 14, W * 0.78, ground_y + 26], fill=110)
    sh = sh.filter(ImageFilter.GaussianBlur(8))
    a = np.asarray(sh).astype(float) / 255.0
    img[:, :, :] *= (1.0 - a[..., None] * 0.45)
    return img


def render(tris, mats, tex, view, out_path, size=(760, 940),
           target=(0, 1.22, 0), dist=5.2, fov_deg=34, zoom=1.0):
    W, H = size
    img, ground_y = _background(W, H)
    img = _shadow(img, W, H, ground_y)
    az, el = view
    ca, sa = np.cos(az), np.sin(az)
    ce, se = np.cos(el), np.sin(el)
    cam = np.array([sa * ce, se, ca * ce]) * dist + np.array(target, dtype=float)
    fwd = np.array(target, dtype=float) - cam
    fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, np.array([0, 1, 0], dtype=float))
    right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    f = (H / 2) / np.tan(np.radians(fov_deg) / 2) * zoom

    T = len(tris)
    sxy = np.zeros((T, 3, 2), dtype=np.float64)
    zc = np.zeros((T, 3), dtype=np.float64)
    wn = np.zeros((T, 3, 3), dtype=np.float64)
    wuv = np.zeros((T, 3, 2), dtype=np.float64)
    wvc = np.zeros((T, 3, 3), dtype=np.float64)
    wpos = np.zeros((T, 3, 3), dtype=np.float64)
    tang = np.zeros((T, 3), dtype=np.float64)
    bitang = np.zeros((T, 3), dtype=np.float64)
    mid = np.zeros(T, dtype=np.int64)
    keep = []
    for i, (verts, nrm, uv, vc, mi) in enumerate(tris):
        rel = verts - cam
        z = rel @ fwd
        if (z <= 0.15).any():
            continue
        xc = rel @ right
        yc = rel @ up
        sx = W / 2 + (xc / z) * f
        sy = H / 2 - (yc / z) * f
        keep.append(i)
        k = len(keep) - 1
        sxy[k] = np.stack([sx, sy], axis=1)
        zc[k] = z
        wn[k] = nrm
        wuv[k] = uv
        wvc[k] = vc
        wpos[k] = verts
        mid[k] = mi
        # tangent from positions + uvs
        e1 = verts[1] - verts[0]
        e2 = verts[2] - verts[0]
        d1 = uv[1] - uv[0]
        d2 = uv[2] - uv[0]
        det = d1[0] * d2[1] - d2[0] * d1[1]
        if abs(det) > 1e-9:
            fct = 1.0 / det
            tang[k] = fct * (d2[1] * e1 - d1[1] * e2)
            bitang[k] = fct * (-d2[0] * e1 + d1[0] * e2)
    K = len(keep)
    sxy, zc, wn, wuv, wvc, wpos = (a[:K] for a in (sxy, zc, wn, wuv, wvc, wpos))
    tang, bitang, mid = tang[:K], bitang[:K], mid[:K]
    mat_alb = np.array([m['alb'] for m in mats], dtype=np.int64)
    mat_nrm = np.array([m['nrm'] for m in mats], dtype=np.int64)
    mat_mr = np.array([m['mr'] for m in mats], dtype=np.int64)
    mat_tint = np.array([m['tint'] for m in mats], dtype=np.float64)
    mat_emiss = np.array([m['emiss'] for m in mats], dtype=np.float64)
    mat_rough = np.array([m['rough'] for m in mats], dtype=np.float64)
    zbuf = np.full((H, W), np.inf)
    _rasterize(sxy, zc, wn, wuv, wvc, wpos, tang, bitang, mid,
               mat_alb, mat_nrm, mat_mr, mat_tint, mat_emiss, mat_rough,
               tex, img, zbuf, cam.astype(np.float64), W, H)
    Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(out_path)
    print('wrote', out_path, f'({K} tris projected)')


def main():
    os.makedirs(OUT, exist_ok=True)
    tris, mats, tex = collect()
    render(tris, mats, tex, (0.0, 0.06), f'{OUT}/front.png')
    render(tris, mats, tex, (np.pi, 0.06), f'{OUT}/back.png')
    render(tris, mats, tex, (0.65, 0.10), f'{OUT}/three-quarter.png')
    render(tris, mats, tex, (0.12, 0.02), f'{OUT}/closeup-chest-head.png',
           target=(0, 1.55, 0.1), dist=3.4, fov_deg=30)
    render(tris, mats, tex, (0.05, 0.02), f'{OUT}/closeup-face.png',
           target=(0, 2.02, 0.15), dist=2.5, fov_deg=30)
    render(tris, mats, tex, (0.05, 0.02), f'{OUT}/closeup-crystal.png',
           target=(0, 1.32, 0.35), dist=2.7, fov_deg=30)


if __name__ == '__main__':
    main()
