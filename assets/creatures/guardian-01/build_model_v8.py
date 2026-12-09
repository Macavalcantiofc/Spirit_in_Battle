"""Build Terralith v8 (guardian-01) as a REALISTIC .glb — compare vs faceted v7.

v8 changes vs v7 (user asked: is a realistic finish possible?):
- GEOMETRY: v7 base shapes subdivided heavily (icosphere subdiv 2) and
  displaced with SMOOTH multi-scale sine noise, SMOOTH vertex normals —
  no flat shading, no visible prism planes. Stone reads as weathered rock:
  rounded forms, soft bumps, eroded edges, same silhouette. Crystal stays
  a faceted cut gem (real gems are faceted); armor stays cracked plates
  but smoothed. Face (curved smile, two-block brow, amber eyes), crystal,
  armor, moss, proportions and punch pivots are kept from v7.
- TEXTURES (PBR, real): 1024px stone albedo (strata, cracks, veins, grain,
  lichen) + matching normal map (from a height map) + roughness map; armor
  512px albedo + roughness. Embedded as JPEG in the GLB; materials use
  baseColorTexture + normalTexture + metallicRoughnessTexture.
- Moss: leaf tufts kept + smooth moss clump blobs (bumpy flattened
  spheres, varied greens) at the main moss spots.
- Output: terralith-v8.glb (does NOT overwrite v6/v7).
"""
import os
import sys

import numpy as np
import trimesh
from PIL import Image

STONE = (142, 145, 152)
STONE_DARK = (110, 113, 120)
STONE_LIGHT = (174, 177, 184)
ARMOR = (152, 82, 60)
ARMOR_DARK = (118, 58, 44)
AMBER = (255, 170, 40)
MOSS = (96, 140, 70)
MOSS_LIGHT = (122, 162, 84)
MOSS_DEEP = (74, 120, 58)

OUTDIR = '/home/hatch/workspace/spirit-monster'
TEXDIR = os.path.join(OUTDIR, 'textures')


def _load(name):
    return Image.open(os.path.join(TEXDIR, name))


def _mr_texture(rough_img, metallic=0.05):
    """metallicRoughnessTexture: R unused, G = roughness, B = metallic."""
    r = np.asarray(rough_img.convert('L')).astype(np.uint8)
    b = np.full_like(r, int(round(metallic * 255)))
    return Image.fromarray(np.stack([np.full_like(r, 255), r, b], axis=-1))


STONE_ALB = _load('stone-1024.jpg')
STONE_NRM = _load('stone-normal.jpg')
STONE_MR = _mr_texture(_load('stone-rough.jpg'), metallic=0.02)
ARMOR_ALB = _load('armor-512.jpg')
ARMOR_MR = _mr_texture(_load('armor-rough.jpg'), metallic=0.05)

# (albedo, normal, metallicRoughness, tint) per part colour
TEXSET = {
    STONE: (STONE_ALB, STONE_NRM, STONE_MR, 0.85),
    STONE_DARK: (STONE_ALB, STONE_NRM, STONE_MR, 0.66),
    STONE_LIGHT: (STONE_ALB, STONE_NRM, STONE_MR, 0.95),
    ARMOR: (ARMOR_ALB, None, ARMOR_MR, 1.0),
    ARMOR_DARK: (ARMOR_ALB, None, ARMOR_MR, 0.80),
}
SMILE_DARK = (72, 74, 80)


def mat(color, emissive=None, metal=0.05, rough=0.9):
    rgba = (*color, 255)
    m = trimesh.visual.material.PBRMaterial(
        baseColorFactor=rgba, metallicFactor=metal, roughnessFactor=rough)
    if emissive is not None:
        m.emissiveFactor = emissive
    return m


def _rot_x(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def _rot_y(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def _rot_z(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def _apply_rot(mesh, rot):
    R = _rot_z(rot[2]) @ _rot_y(rot[1]) @ _rot_x(rot[0])
    mesh.apply_transform(np.vstack([np.hstack([R, np.zeros((3, 1))]),
                                    [0, 0, 0, 1]]))


def _smooth_noise(dirs, rng, amp):
    """Smooth multi-scale displacement: sum of sines over direction.
    dirs: (N,3) unit directions. Continuous -> no cracks/tears."""
    out = np.zeros(len(dirs))
    for freq, a in ((1.3, 0.55), (2.3, 0.30), (4.1, 0.12), (7.0, 0.05)):
        w = rng.normal(size=3)
        w /= np.linalg.norm(w)
        ph = rng.uniform(0, 2 * np.pi)
        out += a * np.sin(freq * (dirs @ w) + ph)
    # a couple of low-freq bumps for weathered asymmetry
    for _ in range(3):
        w = rng.normal(size=3)
        w /= np.linalg.norm(w)
        ph = rng.uniform(0, 2 * np.pi)
        out += 0.25 * np.sin(1.0 * (dirs @ w) + ph)
    return amp * out


def _displace_smooth(mesh, seed, amp):
    """Displace vertices radially with smooth noise; keep shared vertices
    so trimesh computes SMOOTH vertex normals."""
    rng = np.random.default_rng(seed)
    v = mesh.vertices.copy()
    c = v.mean(axis=0)
    d = v - c
    n = np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    dirs = d / n
    v = c + d * (1.0 + _smooth_noise(dirs, rng, amp))[:, None]
    mesh.vertices = v
    return mesh


def _spherical_uv(mesh):
    """Continuous UVs from direction (no per-face seams)."""
    v = mesh.vertices
    c = v.mean(axis=0)
    d = v - c
    n = np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    dirs = d / n
    u = np.arctan2(dirs[:, 2], dirs[:, 0]) / (2 * np.pi) + 0.5
    vv = 0.5 - np.arcsin(np.clip(dirs[:, 1], -1, 1)) / np.pi
    return np.stack([u, vv], axis=1)


def _planar_uv_smooth(mesh):
    """Per-vertex planar UVs on the dominant normal axis (for plates)."""
    v = mesh.vertices
    n = mesh.vertex_normals
    ax = np.argmax(np.abs(n), axis=1)
    uv = np.zeros((len(v), 2))
    for i in range(len(v)):
        a, b = [j for j in range(3) if j != ax[i]]
        uv[i] = [v[i, a] * 0.85, v[i, b] * 0.85]
    return uv % 1.0


def _smooth_finish(mesh, color, emissive, rough, rng, texset=None,
                   uv_mode='spherical'):
    """Smooth-shaded mesh with PBR textures (or plain vertex colours)."""
    if texset is not None:
        alb, nrm, mr, tint = texset
        uv = _spherical_uv(mesh) if uv_mode == 'spherical' else \
            _planar_uv_smooth(mesh)
        m = trimesh.visual.material.PBRMaterial(
            baseColorFactor=(tint, tint, tint, 1.0),
            metallicFactor=1.0, roughnessFactor=1.0)
        m.baseColorTexture = alb
        if nrm is not None:
            m.normalTexture = nrm
        m.metallicRoughnessTexture = mr
        if emissive is not None:
            m.emissiveFactor = emissive
        mesh.visual = trimesh.visual.TextureVisuals(uv=uv, material=m)
    else:
        base = np.array(color, dtype=float)
        jit = rng.uniform(-0.06, 0.06, size=(len(mesh.vertices), 1))
        vcols = np.clip(base[None, :] * (1.0 + jit), 0, 255).astype(np.uint8)
        mesh.visual.vertex_colors = np.hstack(
            [vcols, np.full((len(vcols), 1), 255, dtype=np.uint8)])
        mesh.visual.material = mat(tuple(np.clip(base, 0, 255).astype(int)),
                                   emissive=emissive, rough=rough)
    return mesh


def _planar_uv(verts, faces, normals, scale, offset):
    """Per-face planar UVs (kept from v7 for the flat-shaded parts)."""
    uv = np.zeros((len(verts), 2), dtype=float)
    for i, f in enumerate(faces):
        ax = int(np.argmax(np.abs(normals[i])))
        a, b = [j for j in range(3) if j != ax]
        tri = verts[f]
        uv[f, 0] = tri[:, a] * scale + offset[0]
        uv[f, 1] = tri[:, b] * scale + offset[1]
    return uv % 1.0


def _core_finish(mesh, face_cols, emissive, rough, rng, texture=None,
                 tex_factor=1.0):
    """Flat-shaded finish (v7): unshare vertices, colour each face."""
    faces = mesh.faces
    verts = mesh.vertices[faces].reshape(-1, 3)
    new_faces = np.arange(len(verts)).reshape(-1, 3)
    out = trimesh.Trimesh(vertices=verts, faces=new_faces, process=False)
    out.vertex_normals = np.repeat(mesh.face_normals, 3, axis=0)
    if texture is not None:
        uv = _planar_uv(verts, new_faces, mesh.face_normals, 0.85,
                        rng.uniform(0, 1, 2))
        f = int(round(255 * tex_factor))
        m = mat((f, f, f), emissive=emissive, rough=rough)
        m.baseColorTexture = texture
        out.visual = trimesh.visual.TextureVisuals(uv=uv, material=m)
    else:
        vcols = np.repeat(np.clip(face_cols, 0, 255).astype(np.uint8), 3,
                          axis=0)
        out.visual.vertex_colors = np.hstack(
            [vcols, np.full((len(vcols), 1), 255, dtype=np.uint8)])
        mean_col = tuple(np.clip(face_cols.mean(axis=0), 0, 255).astype(int))
        out.visual.material = mat(mean_col, emissive=emissive, rough=rough)
    return out


def _finish(mesh, color, emissive, rough, rng, texture=None, tex_factor=1.0):
    base = np.array(color, dtype=float)
    jit = rng.uniform(-0.09, 0.09, size=(len(mesh.faces), 1))
    face_cols = base[None, :] * (1.0 + jit)
    return _core_finish(mesh, face_cols, emissive, rough, rng, texture,
                        tex_factor)


def rock(seed, scale, pos, color, subdiv=2, jitter=0.06, rot=(0, 0, 0),
         emissive=None, rough=0.9, tex=True):
    """REALISTIC rock: subdivided icosphere, smooth multi-scale displacement,
    smooth normals, PBR stone textures with spherical UVs."""
    rng = np.random.default_rng(seed)
    mesh = trimesh.creation.icosphere(subdivisions=subdiv, radius=1.0)
    _displace_smooth(mesh, seed + 1000, jitter)
    mesh.apply_scale(scale)
    _apply_rot(mesh, rot)
    mesh.apply_translation(pos)
    t = TEXSET.get(tuple(color)) if tex else None
    return _smooth_finish(mesh, color, emissive, rough, rng, texset=t)


def plate(seed, scale, pos, color, subdiv=1, jitter=0.05, rot=(0, 0, 0),
          emissive=None, tex=True):
    """Armor plate: smoothed icosahedron, PBR armor texture, planar UVs."""
    rng = np.random.default_rng(seed)
    mesh = trimesh.creation.icosahedron(radius=1.0)
    _displace_smooth(mesh, seed + 2000, jitter)
    mesh.apply_scale(scale)
    _apply_rot(mesh, rot)
    mesh.apply_translation(pos)
    t = TEXSET.get(tuple(color)) if tex else None
    return _smooth_finish(mesh, color, emissive, 0.85, rng, texset=t,
                          uv_mode='planar')


def flat_rock(seed, scale, pos, color, subdiv=1, jitter=0.09, rot=(0, 0, 0),
             emissive=None, rough=0.9):
    """Faceted rock (v7 style) for parts that must stay angular: the brow
    and head cap. Smooth shading turned them into soft sausages."""
    rng = np.random.default_rng(seed)
    mesh = trimesh.creation.icosphere(subdivisions=subdiv, radius=1.0)
    v = mesh.vertices.copy()
    noise = 1.0 + rng.uniform(-jitter, jitter, size=len(v))
    mesh.vertices = v * noise[:, None]
    mesh.apply_scale(scale)
    _apply_rot(mesh, rot)
    mesh.apply_translation(pos)
    return _finish(mesh, color, emissive, rough, rng)


def ball(seed, radius, pos, color, scale=(1, 1, 1), subdiv=2, emissive=None):
    rng = np.random.default_rng(seed)
    mesh = trimesh.creation.icosphere(subdivisions=subdiv, radius=radius)
    _displace_smooth(mesh, seed + 3000, 0.03)
    mesh.apply_scale(scale)
    mesh.apply_translation(pos)
    return _smooth_finish(mesh, color, emissive, 0.6, rng)


def leaf_tuft(seed, pos, n=7, size=0.09):
    """Moss leaf tufts (v7) + smooth moss clump blobs mixed in."""
    rng = np.random.default_rng(seed)
    greens = [MOSS, MOSS_LIGHT, MOSS_DEEP, (110, 150, 80)]
    parts, ranges = [], []
    for i in range(n):
        leaf = trimesh.creation.icosahedron(radius=1.0)
        L = size * rng.uniform(0.7, 1.3)
        leaf.apply_scale((L * 0.55, L * 0.22, L * 0.75))
        _apply_rot(leaf, (rng.uniform(0.7, 1.5),
                          rng.uniform(0, 2 * np.pi),
                          rng.uniform(0, 2 * np.pi)))
        off = np.array([rng.uniform(-0.05, 0.05), rng.uniform(-0.01, 0.04),
                        rng.uniform(-0.05, 0.05)])
        leaf.apply_translation(np.array(pos) + off)
        parts.append(leaf)
        ranges.append((len(leaf.faces), greens[i % len(greens)]))
    # 3 fuzzy clump blobs: smooth bumpy spheres, flattened, bigger
    for j in range(3):
        blob = trimesh.creation.icosphere(subdivisions=1, radius=1.0)
        _displace_smooth(blob, seed + 4000 + j, 0.16)
        blob.apply_scale((size * 1.2, size * 0.9, size * 1.2))
        blob.apply_translation(np.array(pos) + np.array(
            [rng.uniform(-0.04, 0.04), 0.01, rng.uniform(-0.04, 0.04)]))
        parts.append(blob)
        ranges.append((len(blob.faces), greens[(j + 1) % len(greens)]))
    raw = trimesh.util.concatenate(parts)
    face_cols = []
    for count, col in ranges:
        base = np.array(col, dtype=float)
        jit = rng.uniform(-0.10, 0.10, size=(count, 1))
        face_cols.append(base[None, :] * (1.0 + jit))
    face_cols = np.vstack(face_cols)
    return _core_finish(raw, face_cols, None, 0.95, rng)


def cut_gem(seed, pos, radius=0.22):
    """Cut gem, unchanged from v7 (real gems ARE faceted)."""
    rng = np.random.default_rng(seed)
    pav = trimesh.creation.cone(radius=radius * 0.92, height=0.12, sections=6)
    _apply_rot(pav, (np.pi, 0, 0))
    gir = trimesh.creation.cylinder(radius=radius, height=0.05, sections=6)
    gir.apply_translation([0, 0, 0.025])
    crown = trimesh.creation.cone(radius=radius, height=0.10, sections=6)
    crown.apply_translation([0, 0, 0.05])
    table = trimesh.creation.cylinder(radius=0.075, height=0.012, sections=6)
    table.apply_translation([0, 0, 0.15])
    raw = trimesh.util.concatenate([pav, gir, crown, table])
    raw.apply_translation(pos)
    cents = raw.vertices[raw.faces].mean(axis=1)
    zmin, zmax = raw.vertices[:, 2].min(), raw.vertices[:, 2].max()
    t = np.clip((cents[:, 2] - zmin) / (zmax - zmin + 1e-9), 0, 1)
    deep = np.array([185., 90., 8.])
    bright = np.array([255., 180., 60.])
    face_cols = deep[None, :] + (bright - deep)[None, :] * t[:, None]
    jit = rng.uniform(-0.05, 0.05, size=(len(raw.faces), 1))
    face_cols = face_cols * (1.0 + jit)
    return _core_finish(raw, face_cols, (1.0, 0.55, 0.08), 0.35, rng)


def node(scene, name, pos, parent='world'):
    T = np.eye(4)
    T[:3, 3] = pos
    scene.graph.update(frame_to=name, frame_from=parent, matrix=T)


def add(scene, mesh, name, parent='world'):
    scene.add_geometry(mesh, node_name=name, parent_node_name=parent)


scene = trimesh.Scene()

# ---------------- legs / feet (world space) ----------------
add(scene, rock(11, (0.24, 0.30, 0.24), (-0.25, 0.48, 0), STONE, subdiv=2),
    'leg_L')
add(scene, rock(12, (0.24, 0.30, 0.24), (0.25, 0.48, 0), STONE, subdiv=2),
    'leg_R')
add(scene, rock(13, (0.20, 0.10, 0.28), (-0.26, 0.10, 0.05), STONE_DARK,
                subdiv=2), 'foot_L')
add(scene, rock(14, (0.20, 0.10, 0.28), (0.26, 0.10, 0.05), STONE_DARK,
                subdiv=2), 'foot_R')
# toes: 3 faceted toes per foot, front edge
for i, dx in enumerate((-0.11, 0.0, 0.11)):
    add(scene, rock(20 + i, (0.07, 0.07, 0.09), (-0.26 + dx, 0.08, 0.30),
                    STONE, subdiv=0), f'toe_L{i}')
    add(scene, rock(24 + i, (0.07, 0.07, 0.09), (0.26 + dx, 0.08, 0.30),
                    STONE, subdiv=0), f'toe_R{i}')
# moss tufts on feet (leaves, not discs)
add(scene, leaf_tuft(30, (-0.26, 0.20, 0.02), n=6, size=0.08), 'moss_foot_L')
add(scene, leaf_tuft(31, (0.26, 0.20, -0.04), n=6, size=0.08), 'moss_foot_R')

# ---------------- torso (world space) ----------------
add(scene, rock(40, (0.50, 0.36, 0.36), (0, 0.92, 0.02), STONE,
                subdiv=2, jitter=0.08), 'belly')
add(scene, rock(41, (0.60, 0.52, 0.38), (0, 1.32, 0), STONE, subdiv=2,
                jitter=0.08), 'torso')
# back plates: lighter rocks breaking up the back
add(scene, rock(47, (0.34, 0.28, 0.10), (0, 1.38, -0.32), STONE_LIGHT,
                subdiv=2, rot=(0.1, 0, 0)), 'back_plate_top')
add(scene, rock(48, (0.30, 0.26, 0.10), (0, 0.98, -0.30), STONE_LIGHT,
                subdiv=2, rot=(-0.1, 0, 0)), 'back_plate_bottom')
# small stones on the back / torso sides
add(scene, rock(150, (0.09, 0.07, 0.07), (0.42, 0.78, 0.28), STONE_DARK,
                subdiv=0), 'stone_belly_R')
add(scene, rock(151, (0.09, 0.07, 0.07), (-0.42, 0.82, 0.26), STONE_DARK,
                subdiv=0), 'stone_belly_L')
add(scene, rock(152, (0.08, 0.07, 0.06), (0.18, 1.15, -0.36), STONE_LIGHT,
                subdiv=0), 'stone_back_R')
add(scene, rock(153, (0.08, 0.07, 0.06), (-0.15, 1.55, -0.35), STONE_LIGHT,
                subdiv=0), 'stone_back_L')
# chest plates flanking the crystal (overlapping slabs)
add(scene, rock(42, (0.30, 0.34, 0.12), (-0.30, 1.42, 0.27), STONE_LIGHT,
                subdiv=2, rot=(0.15, 0.25, 0.30)), 'chest_plate_L')
add(scene, rock(43, (0.30, 0.34, 0.12), (0.30, 1.42, 0.27), STONE_LIGHT,
                subdiv=2, rot=(0.15, -0.25, -0.30)), 'chest_plate_R')
# crystal core: LARGE cut gem, hexagonal, protruding, front only
add(scene, cut_gem(44, (0, 1.30, 0.34), radius=0.22), 'crystal_core')
# small stones framing the crystal top/bottom
add(scene, rock(45, (0.10, 0.07, 0.08), (0, 1.56, 0.30), STONE_DARK,
                subdiv=0), 'crystal_frame_top')
add(scene, rock(46, (0.10, 0.07, 0.08), (0, 1.04, 0.30), STONE_DARK,
                subdiv=0), 'crystal_frame_bottom')

# ---------------- shoulder armor: angular terracotta slabs ----------------
add(scene, plate(50, (0.40, 0.20, 0.32), (-0.64, 1.70, 0), ARMOR,
                 rot=(0.10, 0.0, 0.52)), 'armor_L')
add(scene, plate(51, (0.40, 0.20, 0.32), (0.64, 1.70, 0), ARMOR,
                 rot=(0.10, 0.0, -0.52)), 'armor_R')
add(scene, plate(52, (0.30, 0.13, 0.26), (-0.68, 1.56, 0.03), ARMOR_DARK,
                 rot=(0.05, 0.0, 0.65)), 'armor_pad_L')
add(scene, plate(53, (0.30, 0.13, 0.26), (0.68, 1.56, 0.03), ARMOR_DARK,
                 rot=(0.05, 0.0, -0.65)), 'armor_pad_R')
# moss leaf tufts on top of the armor + neck
add(scene, leaf_tuft(54, (-0.66, 1.90, 0.05), n=10, size=0.11), 'moss_armor_L')
add(scene, leaf_tuft(55, (0.66, 1.90, -0.02), n=10, size=0.11), 'moss_armor_R')
add(scene, leaf_tuft(56, (-0.32, 1.68, 0.18), n=8, size=0.09), 'moss_neck_L')
add(scene, leaf_tuft(57, (0.32, 1.68, 0.16), n=8, size=0.09), 'moss_neck_R')

# ---------------- arms: pivot hierarchy (local coords) ----------------
for side, sx in (('L', -1), ('R', 1)):
    px = sx * 0.60
    node(scene, f'shoulder_{side}', (px, 1.60, 0))
    add(scene, rock(60 + (0 if side == 'L' else 10), (0.19, 0.28, 0.19),
                    (0, -0.24, 0), STONE, subdiv=2),
        f'arm_upper_{side}', parent=f'shoulder_{side}')
    node(scene, f'elbow_{side}', (0, -0.48, 0), parent=f'shoulder_{side}')
    add(scene, rock(70 + (0 if side == 'L' else 10), (0.22, 0.26, 0.22),
                    (0, -0.20, 0), STONE_DARK, subdiv=2),
        f'arm_fore_{side}', parent=f'elbow_{side}')
    add(scene, rock(80 + (0 if side == 'L' else 10), (0.24, 0.10, 0.24),
                    (0, -0.04, 0), STONE, subdiv=2),
        f'arm_plate_{side}', parent=f'elbow_{side}')
    node(scene, f'fist_{side}', (0, -0.44, 0), parent=f'elbow_{side}')
    add(scene, rock(90 + (0 if side == 'L' else 10), (0.24, 0.22, 0.24),
                    (0, -0.10, 0), STONE, subdiv=2),
        f'fist_mesh_{side}', parent=f'fist_{side}')
    for i, dx in enumerate((-0.13, 0.0, 0.13)):
        add(scene, rock(100 + i + (0 if side == 'L' else 10),
                        (0.08, 0.08, 0.08), (dx, -0.02, 0.20), STONE_LIGHT,
                        subdiv=0), f'knuckle_{side}{i}', parent=f'fist_{side}')
    # stone chips on the fist
    add(scene, rock(115 + (0 if side == 'L' else 2), (0.05, 0.04, 0.05),
                    (0.12, 0.08, 0.10), STONE_LIGHT, subdiv=0),
        f'chip_{side}0', parent=f'fist_{side}')
    add(scene, rock(116 + (0 if side == 'L' else 2), (0.05, 0.04, 0.05),
                    (-0.12, 0.06, 0.12), STONE_LIGHT, subdiv=0),
        f'chip_{side}1', parent=f'fist_{side}')
    # moss leaf tuft on the forearm
    add(scene, leaf_tuft(110 + (0 if side == 'L' else 10), (0, -0.30, 0.20),
                         n=5, size=0.07), f'moss_arm_{side}',
        parent=f'elbow_{side}')

# ---------------- head: own node group, LARGE, low between shoulders ----------------
node(scene, 'head', (0, 1.98, 0))
# head rock, slightly larger than v6 so the face reads at phone size
add(scene, rock(120, (0.40, 0.36, 0.33), (0, 0.06, 0), STONE, subdiv=2,
                jitter=0.08), 'head_mesh', parent='head')
add(scene, rock(121, (0.32, 0.13, 0.28), (0, -0.16, 0.05), STONE,
                subdiv=2), 'jaw', parent='head')
# heavy brow: TWO separate ridges angled DOWN toward the centre
# (faceted, like v7 — smooth shading made them soft sausages)
add(scene, flat_rock(122, (0.19, 0.09, 0.12), (-0.15, 0.18, 0.23), STONE,
                     subdiv=1, rot=(-0.28, 0, -0.35)), 'brow_L', parent='head')
add(scene, flat_rock(1221, (0.19, 0.09, 0.12), (0.15, 0.18, 0.23), STONE,
                     subdiv=1, rot=(-0.28, 0, 0.35)), 'brow_R', parent='head')
# dark sockets, then glowing amber eyes set inside them
add(scene, ball(135, 0.068, (-0.14, 0.07, 0.255), STONE_DARK,
                scale=(1, 0.85, 0.5), subdiv=2), 'socket_L', parent='head')
add(scene, ball(136, 0.068, (0.14, 0.07, 0.255), STONE_DARK,
                scale=(1, 0.85, 0.5), subdiv=2), 'socket_R', parent='head')
add(scene, ball(123, 0.048, (-0.14, 0.06, 0.27), AMBER,
                scale=(1.0, 0.8, 0.7), subdiv=2,
                emissive=(1.0, 0.55, 0.08)), 'eye_L', parent='head')
add(scene, ball(124, 0.048, (0.14, 0.06, 0.27), AMBER,
                scale=(1.0, 0.8, 0.7), subdiv=2,
                emissive=(1.0, 0.55, 0.08)), 'eye_R', parent='head')
# WIDE CURVED smile: arc of dark beads following the face curve.
# The smile sits ON the jaw rock (centre (0,-0.16,0.05), radii
# (0.32,0.13,0.28)), so bead z is computed from the jaw ellipsoid
# (+0.015 proud) — v7.1 buried the beads behind the jaw and the smile
# was invisible.
for i, x in enumerate(np.linspace(-0.18, 0.18, 11)):
    y = -0.155 + 0.9 * x * x
    q = 1 - ((y + 0.16) / 0.13) ** 2 - (x / 0.32) ** 2
    z = 0.05 + 0.28 * np.sqrt(max(q, 0.05)) + 0.015
    # small overlapping beads -> one continuous curved line, not teeth
    add(scene, rock(140 + i, (0.030, 0.013, 0.018), (float(x), float(y), float(z)),
                    SMILE_DARK, subdiv=0, jitter=0.02, tex=False),
        f'smile_{i}', parent='head')
# corner dimples where the smile turns up (on the jaw surface too)
add(scene, rock(147, (0.026, 0.02, 0.02), (-0.205, -0.118, 0.26), SMILE_DARK,
                subdiv=0, jitter=0.02, tex=False), 'smile_dimple_L',
    parent='head')
add(scene, rock(148, (0.026, 0.02, 0.02), (0.205, -0.118, 0.26), SMILE_DARK,
                subdiv=0, jitter=0.02, tex=False), 'smile_dimple_R',
    parent='head')
# cheek bulges + cheek rocks (big rounded cheek boulders, like the concept)
add(scene, rock(131, (0.13, 0.11, 0.10), (-0.26, -0.04, 0.14), STONE_LIGHT,
                subdiv=0), 'cheek_L', parent='head')
add(scene, rock(132, (0.13, 0.11, 0.10), (0.26, -0.04, 0.14), STONE_LIGHT,
                subdiv=0), 'cheek_R', parent='head')
add(scene, rock(1331, (0.15, 0.13, 0.12), (-0.22, -0.06, 0.15), STONE_LIGHT,
                subdiv=2), 'cheek_bulge_L', parent='head')
add(scene, rock(1332, (0.15, 0.13, 0.12), (0.22, -0.06, 0.15), STONE_LIGHT,
                subdiv=2), 'cheek_bulge_R', parent='head')
# single flat faceted head cap (concept has no crown spikes)
add(scene, flat_rock(128, (0.30, 0.12, 0.28), (0, 0.36, -0.02), STONE,
                     subdiv=1, rot=(0.05, 0, 0)), 'head_cap', parent='head')
# moss leaf tufts on the head cap
add(scene, leaf_tuft(133, (-0.20, 0.40, 0.05), n=5, size=0.06), 'moss_head',
    parent='head')
add(scene, leaf_tuft(134, (0.22, 0.38, 0.0), n=3, size=0.05), 'moss_head_R',
    parent='head')


out = os.path.join(OUTDIR, 'terralith-v8.glb')
scene.export(out)

loaded = trimesh.load(out, force='scene')
geoms = list(loaded.geometry.values())
n_faces = sum(len(g.faces) for g in geoms)
n_verts = sum(len(g.vertices) for g in geoms)
print(f'Wrote {out}')
print(f'Nodes: {len(list(loaded.graph.nodes))}  Geometries: {len(geoms)}')
print(f'Faces: {n_faces}  Vertices: {n_verts}')
print(f'Bounds: min {loaded.bounds[0].round(2)}  max {loaded.bounds[1].round(2)}')
print(f'Size: {os.path.getsize(out)} bytes')
for name in ('shoulder_R', 'elbow_R', 'fist_R', 'shoulder_L', 'elbow_L',
             'fist_L', 'head'):
    T, _ = loaded.graph.get(frame_to=name)
    print(f'  pivot {name}: {np.round(T[:3, 3], 2)}')
n_tex = n_nrm = n_mr = 0
for g in geoms:
    vis = getattr(g, 'visual', None)
    m = getattr(vis, 'material', None) if vis is not None else None
    if m is None:
        continue
    if getattr(m, 'baseColorTexture', None) is not None:
        n_tex += 1
    if getattr(m, 'normalTexture', None) is not None:
        n_nrm += 1
    if getattr(m, 'metallicRoughnessTexture', None) is not None:
        n_mr += 1
print(f'Textured: baseColor {n_tex} / normal {n_nrm} / MR {n_mr} of {len(geoms)}')
