"""Procedural, textured cinnamon roll (real size) -> GLB + USDZ.
Spiral of dough swept along an Archimedean spiral, baked texture, glaze drizzle.
Usage: python cinnamon_roll.py <out_dir> <name>
"""
import sys
from pathlib import Path

import numpy as np
import trimesh
from PIL import Image, ImageFilter
from pxr import Gf, Sdf, Usd, UsdGeom, UsdShade, UsdUtils

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
NAME = sys.argv[2] if len(sys.argv) > 2 else 'cinnamon-roll-large'
rng = np.random.default_rng(7)

# ---------- dough texture (u = along spiral, v = around the dough strip) ----------
TW, TH = 2048, 512
u = np.linspace(0, 1, TW)[None, :]
v = np.linspace(0, 1, TH)[:, None]
phi = v * 2 * np.pi - np.pi / 2  # v=0 bottom (seam hidden), then outward, top, inward


def noise(scale_x, scale_y, octaves=4):
    out = np.zeros((TH, TW))
    for o in range(octaves):
        sx, sy = int(scale_x * 2 ** o), int(scale_y * 2 ** o)
        small = rng.random((max(sy, 2), max(sx, 2)))
        img = Image.fromarray((small * 255).astype(np.uint8)).resize((TW, TH), Image.BICUBIC)
        out += (np.asarray(img) / 255.0 - 0.5) / (2 ** o)
    return out


golden = np.array([0.80, 0.55, 0.28])
crust = np.array([0.62, 0.36, 0.15])
cinnamon = np.array([0.36, 0.17, 0.07])
pale = np.array([0.90, 0.72, 0.47])

top = np.clip(np.sin(phi), 0, 1)                  # 1 on top
side = np.abs(np.cos(phi))                        # 1 on the sides facing the spiral gap
bottom = np.clip(-np.sin(phi), 0, 1)
n = noise(40, 6)
cin_band = np.clip(side ** 3 * 1.4 + n * 0.5, 0, 1)   # cinnamon sugar visible between layers
top_bake = np.clip(top * 0.7 + n * 0.6 + 0.2, 0, 1)

col = (golden[None, None, :] * (1 - top_bake[..., None]) + crust[None, None, :] * top_bake[..., None])
col = col * (1 - bottom[..., None] ** 2 * 0.4) + pale[None, None, :] * bottom[..., None] ** 2 * 0.4
col = col * (1 - cin_band[..., None]) + cinnamon[None, None, :] * cin_band[..., None]
speck = noise(160, 40, 2)
col = col * (1 + speck[..., None] * 0.25)
tex = Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
tex_path = OUT / f'{NAME}_dough.png'
tex.save(tex_path)

# ---------- spiral dough geometry ----------
R_IN, R_OUT, TURNS = 0.010, 0.052, 3.1
NS, NP = 700, 40
theta = np.linspace(0, TURNS * 2 * np.pi, NS)
pitch = (R_OUT - R_IN) / TURNS
r = R_IN + pitch * theta / (2 * np.pi)
s = theta / theta[-1]

verts, uvs = [], []
for i in range(NS):
    c, sn = np.cos(theta[i]), np.sin(theta[i])
    radial = np.array([c, 0, sn])
    # strip slightly thinner at both ends, outer layer a bit taller and rounder
    taper = np.clip(min(s[i] * 14, (1 - s[i]) * 6), 0.3, 1.0)
    half_w = pitch * 0.62 * taper
    h = (0.022 + 0.004 * s[i]) * (0.6 + 0.4 * taper)
    wob = 1 + 0.03 * np.sin(theta[i] * 5 + 1.3)
    tuck = pitch * 0.55 * np.clip((s[i] - 0.88) / 0.12, 0, 1) ** 1.5
    for j in range(NP):
        p = 2 * np.pi * j / NP - np.pi / 2
        x = half_w * np.cos(p) * wob
        y = h + h * np.sin(p) * (0.85 if np.sin(p) > 0 else 1.0)
        pos = radial * (r[i] - tuck + x)
        verts.append([pos[0], max(y, 0.0005), pos[2]])
        uvs.append([s[i] * 6 % 1 if False else s[i], j / NP])
verts = np.array(verts); uvs = np.array(uvs)
faces = []
for i in range(NS - 1):
    for j in range(NP):
        a, b = i * NP + j, i * NP + (j + 1) % NP
        c2, d = (i + 1) * NP + j, (i + 1) * NP + (j + 1) % NP
        faces += [[a, c2, b], [b, c2, d]]
# end caps
for end, sign in ((0, 1), (NS - 1, -1)):
    centre = verts[end * NP:(end + 1) * NP].mean(axis=0)
    ci = len(verts)
    verts = np.vstack([verts, centre]); uvs = np.vstack([uvs, [s[end], 0.25]])
    for j in range(NP):
        a, b = end * NP + j, end * NP + (j + 1) % NP
        faces.append([ci, b, a] if sign > 0 else [ci, a, b])
dough = trimesh.Trimesh(verts, np.array(faces), process=False)
dough.fix_normals()

# ---------- glaze: a sheet that follows the top of the roll + rounded edge + drips ----------
from scipy.spatial import Delaunay
caster = trimesh.ray.ray_triangle.RayMeshIntersector(dough)

def surface_y(xz):
    o = np.column_stack([xz[:, 0], np.full(len(xz), 0.2), xz[:, 1]])
    d = np.tile([0, -1.0, 0], (len(xz), 1))
    loc, idx_ray, _ = caster.intersects_location(o, d, multiple_hits=False)
    y = np.full(len(xz), np.nan)
    if len(idx_ray):
        y[idx_ray] = np.asarray(loc).reshape(-1, 3)[:, 1]
    return y

def edge_radius(a):
    return 0.040 + 0.004 * np.sin(3 * a + 0.5) + 0.003 * np.sin(7 * a + 2.0) + 0.002 * np.sin(11 * a)

NA, NRING = 160, 26
pts2 = [[0.0, 0.0]]
for k in range(1, NRING + 1):
    f = k / NRING
    for a in np.linspace(0, 2 * np.pi, NA, endpoint=False):
        rr = edge_radius(a) * f
        pts2.append([rr * np.cos(a), rr * np.sin(a)])
pts2 = np.array(pts2)
ys = surface_y(pts2)
ys = np.where(np.isnan(ys), np.nanmax(ys), ys)
# smooth the glaze a little so it bridges the grooves like real icing
tri = Delaunay(pts2)
ys = np.maximum(ys, np.nanpercentile(ys, 40))
nbr = [set() for _ in range(len(pts2))]
for a_, b_, c_ in tri.simplices:
    nbr[a_] |= {b_, c_}; nbr[b_] |= {a_, c_}; nbr[c_] |= {a_, b_}
for _ in range(6):
    ys = np.array([0.5 * ys[i] + 0.5 * np.mean([ys[j] for j in nbr[i]]) for i in range(len(ys))])
ys = ys + 0.0022
sheet = trimesh.Trimesh(np.column_stack([pts2[:, 0], ys, pts2[:, 1]]), tri.simplices, process=False)
sheet.fix_normals()
if sheet.face_normals[:, 1].mean() < 0:
    sheet.invert()

def tube(points, radius, sections=14, flat=0.55):
    pts = np.asarray(points, dtype=float)
    vs, fs = [], []
    for i, p in enumerate(pts):
        t = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        t /= np.linalg.norm(t) + 1e-9
        a = np.cross(t, [0, 1, 0])
        a = a / np.linalg.norm(a) if np.linalg.norm(a) > 1e-6 else np.array([1.0, 0, 0])
        b = np.cross(t, a)
        rr = radius[i] if np.ndim(radius) else radius
        for k in range(sections):
            ang = 2 * np.pi * k / sections
            vs.append(p + rr * (np.cos(ang) * a + flat * np.sin(ang) * b))
    for i in range(len(pts) - 1):
        for k in range(sections):
            a1, b1 = i * sections + k, i * sections + (k + 1) % sections
            fs += [[a1, a1 + sections, b1], [b1, a1 + sections, b1 + sections]]
    m = trimesh.Trimesh(np.array(vs), np.array(fs), process=False)
    m.fix_normals()
    return m

ring_idx = np.arange(1 + (NRING - 1) * NA, 1 + NRING * NA)
edge_pts = np.column_stack([pts2[ring_idx, 0], ys[ring_idx] - 0.0004, pts2[ring_idx, 1]])
edge_pts = np.vstack([edge_pts, edge_pts[:1]])
parts = [sheet, tube(edge_pts, 0.0022, flat=0.8)]

# drips that hug the outer side of the roll
def side_radius(a, y):
    o = np.array([[0.2 * np.cos(a), y, 0.2 * np.sin(a)]])
    d = np.array([[-np.cos(a), 0, -np.sin(a)]])
    loc, _, _ = caster.intersects_location(o, d, multiple_hits=False)
    loc = np.asarray(loc).reshape(-1, 3)
    return np.hypot(loc[0, 0], loc[0, 2]) if len(loc) else None

for a, length in [(0.5, 0.010), (2.2, 0.013), (3.7, 0.007), (5.3, 0.009)]:
    rr0 = edge_radius(a)
    top_y = ys[ring_idx][int(round(a / (2 * np.pi) * NA)) % NA]
    path = []
    for t in np.linspace(0, 1, 10):            # across the top edge to the rim
        rr = rr0 + (R_OUT - 0.002 - rr0) * t
        yy = surface_y(np.array([[rr * np.cos(a), rr * np.sin(a)]]))[0]
        path.append([rr * np.cos(a), (top_y if np.isnan(yy) else yy) + 0.0018, rr * np.sin(a)])
    y_start = path[-1][1]
    for y in np.linspace(y_start - 0.002, y_start - length, 10):   # down the side
        sr = side_radius(a, y)
        if sr is None:
            break
        path.append([(sr + 0.0009) * np.cos(a), y, (sr + 0.0009) * np.sin(a)])
    n_ = len(path)
    radii = np.full(n_, 0.0020)
    radii[-3:] = [0.0026, 0.0024, 0.0010]      # rounded drop at the end
    parts.append(tube(path, radii, flat=0.4))
glaze = trimesh.util.concatenate(parts)

# ---------- export GLB ----------
dough.visual = trimesh.visual.TextureVisuals(
    uv=uvs, material=trimesh.visual.material.PBRMaterial(baseColorTexture=tex, roughnessFactor=0.75, metallicFactor=0.0))
glaze.visual = trimesh.visual.TextureVisuals(
    material=trimesh.visual.material.PBRMaterial(baseColorFactor=[0.96, 0.93, 0.86, 1.0], roughnessFactor=0.25, metallicFactor=0.0))
scene = trimesh.Scene()
scene.add_geometry(dough, node_name='dough')
scene.add_geometry(glaze, node_name='glaze')
scene.export(OUT / f'{NAME}.glb')

# ---------- export USDZ (UsdPreviewSurface + texture) ----------
usdc = OUT / f'{NAME}.usdc'
stage = Usd.Stage.CreateNew(str(usdc))
UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.y)
UsdGeom.SetStageMetersPerUnit(stage, 1.0)
root = UsdGeom.Xform.Define(stage, '/Root'); stage.SetDefaultPrim(root.GetPrim())


def add_mesh(path, m, uv=None, texture=None, color=None, rough=0.6):
    mesh = UsdGeom.Mesh.Define(stage, path)
    mesh.CreatePointsAttr([Gf.Vec3f(*map(float, p)) for p in m.vertices])
    mesh.CreateFaceVertexCountsAttr([3] * len(m.faces))
    mesh.CreateFaceVertexIndicesAttr([int(x) for x in m.faces.flatten()])
    mesh.CreateSubdivisionSchemeAttr('none')
    mesh.CreateNormalsAttr([Gf.Vec3f(*map(float, nn)) for nn in m.vertex_normals])
    mesh.SetNormalsInterpolation('vertex')
    mat = UsdShade.Material.Define(stage, f'{path}Mat')
    sh = UsdShade.Shader.Define(stage, f'{path}Mat/pbr')
    sh.CreateIdAttr('UsdPreviewSurface')
    sh.CreateInput('roughness', Sdf.ValueTypeNames.Float).Set(rough)
    sh.CreateInput('metallic', Sdf.ValueTypeNames.Float).Set(0.0)
    if texture:
        st = UsdGeom.PrimvarsAPI(mesh).CreatePrimvar('st', Sdf.ValueTypeNames.TexCoord2fArray, UsdGeom.Tokens.vertex)
        st.Set([Gf.Vec2f(float(a), float(b)) for a, b in uv])
        reader = UsdShade.Shader.Define(stage, f'{path}Mat/stReader')
        reader.CreateIdAttr('UsdPrimvarReader_float2')
        reader.CreateInput('varname', Sdf.ValueTypeNames.Token).Set('st')
        tx = UsdShade.Shader.Define(stage, f'{path}Mat/diffuseTex')
        tx.CreateIdAttr('UsdUVTexture')
        tx.CreateInput('file', Sdf.ValueTypeNames.Asset).Set(texture)
        tx.CreateInput('st', Sdf.ValueTypeNames.Float2).ConnectToSource(reader.ConnectableAPI(), 'result')
        tx.CreateInput('wrapS', Sdf.ValueTypeNames.Token).Set('repeat')
        tx.CreateInput('wrapT', Sdf.ValueTypeNames.Token).Set('repeat')
        tx.CreateOutput('rgb', Sdf.ValueTypeNames.Float3)
        sh.CreateInput('diffuseColor', Sdf.ValueTypeNames.Color3f).ConnectToSource(tx.ConnectableAPI(), 'rgb')
    else:
        sh.CreateInput('diffuseColor', Sdf.ValueTypeNames.Color3f).Set(Gf.Vec3f(*color))
    mat.CreateSurfaceOutput().ConnectToSource(sh.ConnectableAPI(), 'surface')
    UsdShade.MaterialBindingAPI.Apply(mesh.GetPrim()).Bind(mat)


# texture flipped for USD's bottom-left UV origin
tex.transpose(Image.FLIP_TOP_BOTTOM).save(OUT / 'dough_usd.png')
add_mesh('/Root/dough', dough, uv=uvs, texture='dough_usd.png', rough=0.75)
add_mesh('/Root/glaze', glaze, color=(0.96, 0.93, 0.86), rough=0.25)
stage.GetRootLayer().Save()

import os
cwd = os.getcwd(); os.chdir(OUT)
UsdUtils.CreateNewUsdzPackage(Sdf.AssetPath(usdc.name), f'{NAME}.usdz')
os.chdir(cwd)
usdc.unlink(); (OUT / 'dough_usd.png').unlink(); tex_path.unlink()
print('ok', NAME, len(dough.vertices), 'dough verts', len(glaze.vertices), 'glaze verts')
