# Coffee X drinks, v2: realistic procedural models (made by us), GLB + USDZ, metres, Y up.
# Textured crema / latte art / foam / citrus wheels / mint leaves, shaped handles, rounded ice.
import os, numpy as np, cv2, trimesh
import trimesh.creation as tc
from PIL import Image
from trimesh.visual.material import PBRMaterial
from pxr import Usd, UsdGeom, UsdShade, Sdf, Gf, UsdUtils

OUT = '/home/claude/drinks/out2'; os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(11)
UP = trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0])  # Z-up -> Y-up

# ---------------------------------------------------------------- textures
def vnoise(S, cells, seed):
    r = np.random.default_rng(seed).random((cells, cells)).astype(np.float32)
    return cv2.resize(r, (S, S), interpolation=cv2.INTER_CUBIC)

def fbm(S, seed, octaves=5, base=4):
    out = np.zeros((S, S), np.float32); a = 1.0; tot = 0
    for o in range(octaves):
        out += a * vnoise(S, base * 2 ** o, seed + o); tot += a; a *= 0.5
    return out / tot

def polar(S):
    y, x = np.mgrid[0:S, 0:S].astype(np.float32)
    x = (x - S / 2) / (S / 2); y = (y - S / 2) / (S / 2)
    return x, y, np.sqrt(x * x + y * y), np.arctan2(y, x)

def to_img(rgb):  # float 0..1 HxWx3
    return Image.fromarray(np.clip(rgb * 255, 0, 255).astype(np.uint8))

def mix(a, b, t): t = np.clip(t, 0, 1)[..., None]; return np.asarray(a) * (1 - t) + np.asarray(b) * t

def bubbles(img, S, n, rmin, rmax, light, dark, seed, mask=None):
    r = np.random.default_rng(seed); out = (img * 255).astype(np.uint8).copy()
    for _ in range(n):
        cx, cy = r.integers(0, S, 2)
        if mask is not None and not mask[cy, cx]: continue
        rad = int(r.uniform(rmin, rmax))
        cv2.circle(out, (int(cx), int(cy)), rad, [int(c * 255) for c in dark], -1, cv2.LINE_AA)
        cv2.circle(out, (int(cx), int(cy)), max(1, rad - 1), [int(c * 255) for c in light], -1, cv2.LINE_AA)
        cv2.circle(out, (int(cx - rad * 0.3), int(cy - rad * 0.3)), max(1, rad // 3), [255, 255, 255], -1, cv2.LINE_AA)
    return out.astype(np.float32) / 255

def tex_crema(S=1024, seed=1, center=(0.66, 0.43, 0.22), rim=(0.36, 0.19, 0.07), patchy=0.0):
    x, y, r, a = polar(S)
    n = fbm(S, seed); tiger = fbm(S, seed + 9, 4, 16)
    col = mix(center, rim, (r ** 1.6) + (n - 0.5) * 0.5)
    col = mix(col, (0.30, 0.15, 0.05), np.clip((tiger - 0.62) * 4, 0, 1) * 0.55)
    if patchy: col = mix(col, (0.20, 0.10, 0.04), np.clip((fbm(S, seed + 3, 4, 3) - 0.55) * 6, 0, 1) * patchy)
    col = bubbles(col, S, 160, 2, 7, (0.72, 0.52, 0.32), (0.40, 0.22, 0.10), seed, r < 0.95)
    return to_img(col)

def tex_latte_art(S=1024, seed=2):
    x, y, r, a = polar(S)
    base = mix((0.62, 0.40, 0.22), (0.42, 0.24, 0.10), r ** 2 + (fbm(S, seed) - 0.5) * 0.4)
    art = np.zeros((S, S), np.uint8)
    # rosetta: stacked crescents getting smaller towards the top + a pulled stem
    for i in range(7):
        cy = int(S * (0.70 - i * 0.065)); w = int(S * (0.30 - i * 0.032)); h = int(S * (0.075 - i * 0.004))
        cv2.ellipse(art, (S // 2, cy), (w, h), 0, 0, 180, 255, -1, cv2.LINE_AA)
        cv2.ellipse(art, (S // 2, cy - int(h * 0.45)), (int(w * 0.92), int(h * 0.8)), 0, 0, 180, 0, -1, cv2.LINE_AA)
    cv2.circle(art, (S // 2, int(S * 0.27)), int(S * 0.05), 255, -1, cv2.LINE_AA)
    cv2.line(art, (S // 2, int(S * 0.24)), (S // 2, int(S * 0.80)), 255, max(3, S // 120), cv2.LINE_AA)
    art = cv2.GaussianBlur(art.astype(np.float32) / 255, (0, 0), S / 300)
    art *= np.clip(0.85 + (fbm(S, seed + 5, 4, 24) - 0.5) * 0.6, 0, 1)
    col = mix(base, (0.96, 0.92, 0.84), art)
    return to_img(col)

def tex_foam(S=1024, seed=3, tint=(0.97, 0.94, 0.88), dust=0.0):
    x, y, r, a = polar(S)
    col = mix(tint, (0.88, 0.82, 0.72), (fbm(S, seed) - 0.3) * 0.8 + r ** 4 * 0.5)
    col = bubbles(col, S, 900, 2, 9, (0.99, 0.97, 0.93), (0.80, 0.74, 0.64), seed)
    if dust:
        d = (np.random.default_rng(seed).random((S, S)) < dust * np.clip(1 - r, 0, 1)).astype(np.float32)
        d = cv2.GaussianBlur(d, (0, 0), 1.2) * 3
        col = mix(col, (0.36, 0.20, 0.10), d)
    return to_img(col)

def tex_hot_choc(S=1024, seed=4):
    x, y, r, a = polar(S)
    swirl = fbm(S, seed, 5, 3)
    col = mix((0.27, 0.13, 0.06), (0.17, 0.08, 0.04), swirl + r * 0.4)
    d = (np.random.default_rng(seed).random((S, S)) < 0.004 * (1 - r)).astype(np.float32)
    col = mix(col, (0.45, 0.28, 0.16), cv2.GaussianBlur(d, (0, 0), 1.5) * 3)
    return to_img(col)

def tex_tea_top(S=1024, seed=5):
    x, y, r, a = polar(S)
    col = mix((0.62, 0.32, 0.05), (0.45, 0.22, 0.03), r + (fbm(S, seed) - 0.5) * 0.3)
    ring = (r > 0.55) & (r < 0.98)
    col = bubbles(col, S, 650, 2, 9, (0.86, 0.66, 0.34), (0.55, 0.32, 0.08), seed, ring)
    col = bubbles(col, S, 80, 2, 6, (0.86, 0.66, 0.34), (0.55, 0.32, 0.08), seed + 1, r < 0.55)
    return to_img(col)

def tex_juice_top(S=1024, seed=6, c1=(0.99, 0.60, 0.10), c2=(0.95, 0.48, 0.04), foam=(0.99, 0.80, 0.45)):
    x, y, r, a = polar(S)
    col = mix(c1, c2, fbm(S, seed) + r * 0.3)
    pulp = (np.random.default_rng(seed).random((S, S)) < 0.01).astype(np.float32)
    pulp = cv2.dilate(pulp, np.ones((3, 7), np.uint8)); pulp = cv2.GaussianBlur(pulp, (0, 0), 1.2)
    col = mix(col, (1.0, 0.75, 0.30), pulp * 0.8)
    col = bubbles(col, S, 500, 2, 8, foam, tuple(np.array(c2) * 0.9), seed, r > 0.7)
    return to_img(col)

def tex_lemonade_top(S=1024, seed=7):
    x, y, r, a = polar(S)
    col = mix((0.96, 0.93, 0.62), (0.88, 0.84, 0.48), fbm(S, seed))
    col = bubbles(col, S, 400, 2, 7, (1, 1, 0.92), (0.80, 0.78, 0.50), seed)
    return to_img(col)

def tex_body_layers(stops, H=1024, W=512, seed=8, marble=0.08):
    """Vertical texture for a liquid body (v=0 bottom .. 1 top): list of (v, rgb)."""
    v = np.linspace(1, 0, H)[:, None] * np.ones((1, W))  # image row 0 = top
    n = cv2.resize(fbm(512, seed, 5, 4), (W, H)) - 0.5
    vv = np.clip(v + n * marble, 0, 1)
    vs = np.array([s[0] for s in stops]); cs = np.array([s[1] for s in stops])
    col = np.stack([np.interp(vv, vs, cs[:, k]) for k in range(3)], -1)
    return to_img(col)

def tex_citrus(S=1024, peel=(0.96, 0.52, 0.04), flesh=(0.99, 0.62, 0.12), pith=(0.99, 0.93, 0.80), n=10, seed=9):
    x, y, r, a = polar(S)
    col = np.ones((S, S, 3), np.float32) * np.array(flesh)
    seg = ((a + np.pi) / (2 * np.pi) * n) % 1.0
    sacs = fbm(S, seed, 3, 40)
    col = mix(col, np.array(flesh) * 0.78, np.clip(sacs - 0.4, 0, 1) * 1.6)              # juice sacs
    col = mix(col, (1.0, 0.85, 0.55), np.clip(np.abs(np.sin(r * 90 + sacs * 6)), 0, 1) * 0.12)
    memb = np.clip(1 - np.minimum(seg, 1 - seg) * n * 5.5, 0, 1) * (r > 0.08)            # membranes
    col = mix(col, pith, memb * 0.85)
    col = mix(col, pith, (r < 0.08).astype(np.float32))                                  # centre
    col = mix(col, pith, ((r > 0.84) & (r <= 0.92)).astype(np.float32))                  # pith ring
    col = mix(col, peel, (r > 0.92).astype(np.float32))                                  # peel
    col = mix(col, np.array(peel) * 0.8, np.clip((r - 0.97) * 30, 0, 1))
    return to_img(col)

def tex_leaf(S=512, seed=10):
    y, x = np.mgrid[0:S, 0:S].astype(np.float32) / S  # x along leaf (u), y across (v)
    col = mix((0.22, 0.52, 0.18), (0.12, 0.36, 0.10), fbm(S, seed, 4, 6) * 0.9 + np.abs(y - 0.5))
    rib = np.exp(-((y - 0.5) / 0.012) ** 2)
    col = mix(col, (0.55, 0.78, 0.45), rib * 0.9)
    for k in range(9):
        x0 = 0.1 + k * 0.09
        for side in (-1, 1):
            d = np.abs((y - 0.5) * side - (x - x0) * 0.9)
            vein = np.exp(-(d / 0.007) ** 2) * ((y - 0.5) * side > 0) * (x > x0)
            col = mix(col, (0.40, 0.66, 0.32), vein * 0.6)
    return to_img(col)

def tex_speckle(S=1024, seed=12, base=(0.93, 0.89, 0.80)):
    col = mix(base, np.array(base) * 0.9, fbm(S, seed, 4, 8))
    d = (np.random.default_rng(seed).random((S, S)) < 0.004).astype(np.float32)
    col = mix(col, (0.35, 0.28, 0.22), cv2.GaussianBlur(d, (0, 0), 0.8) * 3)
    return to_img(col)

def tex_stripes(S=512, c1=(1, 1, 1), c2=(0.95, 0.75, 0.10)):
    y, x = np.mgrid[0:S, 0:S].astype(np.float32) / S
    t = ((x * 6 + y * 3) % 1.0) < 0.5
    return to_img(mix(c1, c2, t.astype(np.float32)))

def tex_gold_band(W=1024, H=128):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    col = np.ones((H, W, 3), np.float32) * np.array([0.85, 0.66, 0.26])
    pat = (np.abs(np.sin(x / W * np.pi * 24)) * (H * 0.7) < (H - y) * 0.9) & (y > H * 0.25)
    col = mix(col, (0.55, 0.36, 0.10), pat.astype(np.float32) * 0.5)
    col = mix(col, (0.55, 0.36, 0.10), ((y < 6) | (y > H - 7)).astype(np.float32))
    return to_img(col)

# ---------------------------------------------------------------- geometry
def revolve(pts, sections=96):
    m = tc.revolve(np.asarray(pts, float), sections=sections); m.apply_transform(UP); return m

def cyl_uv(m, y0=None, y1=None):
    v = m.vertices; y0 = v[:, 1].min() if y0 is None else y0; y1 = v[:, 1].max() if y1 is None else y1
    u = (np.arctan2(v[:, 2], v[:, 0]) / (2 * np.pi) + 0.5); w = (v[:, 1] - y0) / max(y1 - y0, 1e-6)
    return np.c_[u, w]

def planar_uv(m, r):
    v = m.vertices; return np.c_[v[:, 0] / (2 * r) + 0.5, 0.5 - v[:, 2] / (2 * r)]

def shell(profile, thick=0.003, sections=96, lip=True):
    """Wall of a cup/glass from outer profile (r, y) bottom->top, with a floor and a rounded lip."""
    p = np.array(profile, float)
    inner = p.copy(); inner[:, 0] = np.maximum(inner[:, 0] - thick, 0.0005); inner[0, 1] += thick * 1.6
    top = p[-1]; lipr = []
    if lip:
        for t in np.linspace(0, np.pi, 7)[1:-1]:
            lipr.append([top[0] - thick / 2 + np.cos(t) * thick / 2, top[1] + np.sin(t) * thick * 0.45])
    pts = np.vstack([[0, p[0, 1]], p, lipr if lip else np.empty((0, 2)), inner[::-1], [0, inner[0, 1]]])
    return revolve(pts, sections)

def liquid_body(profile, level, thick=0.003, bottom=None, sections=96):
    p = np.array(profile, float)
    y0 = p[0, 1] + thick * 1.6 + 0.0003 if bottom is None else bottom
    ys = np.linspace(y0, level, 16)
    r = np.interp(ys, p[:, 1], p[:, 0]) - thick - 0.0004
    m = revolve(np.vstack([[0, y0], np.c_[r, ys], [0, level]]), sections)
    return m, float(r[-1])

def top_disc(radius, y, meniscus=0.0012, rings=24, sections=96):
    """Liquid surface with a slight meniscus at the wall; planar UVs."""
    rr = np.linspace(0, radius, rings)
    pts2 = np.c_[rr, y + meniscus * (rr / radius) ** 6]
    m = revolve(np.vstack([pts2, [radius, y - 0.0005]]), sections)
    keep = (m.vertices[m.faces][:, :, 1] > y - 0.0002).all(1)
    m.update_faces(keep); m.remove_unreferenced_vertices()
    if (m.face_normals[:, 1] < 0).mean() > 0.5: m.invert()
    return m

def tube(path, radius_fn, sides=20):
    """Sweep an ellipse along a 3D polyline; radius_fn(t) -> (rw, rh)."""
    path = np.asarray(path, float); n = len(path); verts = []; faces = []
    for i in range(n):
        tng = path[min(i + 1, n - 1)] - path[max(i - 1, 0)]; tng /= np.linalg.norm(tng)
        side = np.array([0, 0, 1.0]); nrm = np.cross(side, tng); nrm /= np.linalg.norm(nrm)
        rw, rh = radius_fn(i / (n - 1))
        for k in range(sides):
            a = 2 * np.pi * k / sides
            verts.append(path[i] + nrm * np.cos(a) * rh + side * np.sin(a) * rw)
    for i in range(n - 1):
        for k in range(sides):
            a, b = i * sides + k, i * sides + (k + 1) % sides; c, d = a + sides, b + sides
            faces += [[a, c, b], [b, c, d]]
    m = trimesh.Trimesh(np.array(verts), np.array(faces), process=True)
    for end, rng_ in ((0, range(sides)), (n - 1, range((n - 1) * sides, n * sides))):
        pass
    return m

def cup_handle(x0, y_lo, y_hi, reach, thick=(0.0045, 0.0028)):
    th = np.linspace(np.pi / 2 + 0.25, -np.pi / 2 - 0.25, 48)
    yc = (y_hi + y_lo) / 2; hh = (y_hi - y_lo) / 2 / np.cos(0.25) * 0.98
    x = x0 - 0.0035 + reach * np.cos(th) ** 0.85 * np.sign(np.cos(th)) + 0.0035 * (np.abs(th) > np.pi / 2)
    y = yc + hh * np.sin(th) * (1 + 0.08 * np.cos(th))
    path = np.c_[x, y, np.zeros_like(x)]
    return tube(path, lambda s: (thick[0] * (1 - 0.15 * np.sin(s * np.pi)), thick[1]))

def rounded_box(size, radius_frac=0.18, seed=0):
    b = tc.box([1, 1, 1]).subdivide().subdivide().subdivide()
    v = b.vertices; k = 0.5 - radius_frac
    c = np.clip(v, -k, k); d = v - c; n = np.linalg.norm(d, axis=1, keepdims=True); n[n == 0] = 1
    b.vertices = c + d / n * radius_frac
    b.vertices += np.random.default_rng(seed).normal(0, 0.008, b.vertices.shape)
    b.apply_scale(size); b.apply_transform(trimesh.transformations.random_rotation_matrix(np.random.default_rng(seed + 5).random(3)))
    return b

def leaf_mesh(L=0.022, W=0.010, seed=0):
    from shapely.geometry import Polygon
    t = np.linspace(0, 1, 60)
    w = W / 2 * np.sin(np.pi * t) ** 0.75 * (1 - 0.35 * t) * (1 + 0.07 * np.sign(np.sin(t * 46)) * (t > 0.08))
    outline = np.r_[np.c_[t * L, w], np.c_[t[::-1] * L, -w[::-1]]]
    v2, f = tc.triangulate_polygon(Polygon(outline).buffer(0), engine=None)
    uv = np.c_[v2[:, 0] / L, v2[:, 1] / W + 0.5]
    lift = 0.25 * L * (v2[:, 0] / L) ** 2 - np.abs(v2[:, 1]) * 0.35
    m = trimesh.Trimesh(np.c_[v2[:, 0], lift, v2[:, 1]], f, process=False)
    return m, uv

def citrus_wheel(r, t, sections=72):
    m = tc.cylinder(radius=r, height=t, sections=sections)  # axis Z -> vertical disc facing Z
    uv = np.c_[m.vertices[:, 0] / (2 * r) + 0.5, 0.5 - m.vertices[:, 1] / (2 * r)]
    return m, uv

def spoon():
    bowl = tc.icosphere(3, 1.0); bowl.apply_scale([0.011, 0.003, 0.0075])
    bowl.vertices[:, 1] = np.where(bowl.vertices[:, 1] > 0, bowl.vertices[:, 1] * 0.2, bowl.vertices[:, 1])
    path = np.c_[np.linspace(0.010, 0.085, 30), 0.0015 + np.linspace(0, 0.010, 30) ** 1.5 * 8, np.zeros(30)]
    h = tube(path, lambda s: (0.0025 * (0.6 + 0.6 * s), 0.0009), sides=12)
    return trimesh.util.concatenate([bowl, h])

# ---------------------------------------------------------------- export
def M(color=None, tex=None, opacity=1.0, rough=0.4, metal=0.0):
    return dict(color=color, tex=tex, opacity=opacity, rough=rough, metal=metal)

def lin(c): return tuple(float(x) ** 2.2 for x in c)

def export(name, parts):
    """parts: list of (mesh, uv or None, material dict)."""
    lo = min(m.bounds[0][1] for m, _, _ in parts)
    scene = trimesh.Scene(); texfiles = {}
    for i, (m, uv, mat) in enumerate(parts):
        mm = m.copy(); mm.apply_translation([0, -lo, 0])
        kw = dict(roughnessFactor=mat['rough'], metallicFactor=mat['metal'], doubleSided=True,
                  alphaMode='BLEND' if mat['opacity'] < 1 else 'OPAQUE')
        if mat['tex'] is not None:
            pm = PBRMaterial(baseColorTexture=mat['tex'], baseColorFactor=[1, 1, 1, mat['opacity']], **kw)
            mm.visual = trimesh.visual.TextureVisuals(uv=uv, material=pm)
        else:
            pm = PBRMaterial(baseColorFactor=[*lin(mat['color']), mat['opacity']], **kw)
            mm.visual = trimesh.visual.TextureVisuals(material=pm)
        scene.add_geometry(mm, node_name=f'part{i}')
    scene.export(f'{OUT}/{name}.glb')
    # USDZ
    cwd = os.getcwd(); os.chdir(OUT)
    st = Usd.Stage.CreateNew(f'{name}.usdc'); UsdGeom.SetStageUpAxis(st, UsdGeom.Tokens.y); UsdGeom.SetStageMetersPerUnit(st, 1.0)
    root = UsdGeom.Xform.Define(st, '/Root'); st.SetDefaultPrim(root.GetPrim())
    written = []
    for i, (m, uv, mat) in enumerate(parts):
        mm = m.copy(); mm.apply_translation([0, -lo, 0])
        g = UsdGeom.Mesh.Define(st, f'/Root/p{i}')
        g.CreatePointsAttr([Gf.Vec3f(*map(float, p)) for p in mm.vertices])
        g.CreateFaceVertexCountsAttr([3] * len(mm.faces)); g.CreateFaceVertexIndicesAttr([int(x) for x in mm.faces.flatten()])
        g.CreateSubdivisionSchemeAttr('none'); g.CreateDoubleSidedAttr(True)
        g.CreateNormalsAttr([Gf.Vec3f(*map(float, n)) for n in mm.vertex_normals]); g.SetNormalsInterpolation('vertex')
        Mt = UsdShade.Material.Define(st, f'/Root/m{i}'); sh = UsdShade.Shader.Define(st, f'/Root/m{i}/pbr'); sh.CreateIdAttr('UsdPreviewSurface')
        sh.CreateInput('roughness', Sdf.ValueTypeNames.Float).Set(float(mat['rough'])); sh.CreateInput('metallic', Sdf.ValueTypeNames.Float).Set(float(mat['metal']))
        sh.CreateInput('opacity', Sdf.ValueTypeNames.Float).Set(float(mat['opacity']))
        if mat['tex'] is not None:
            fn = f'{name}_t{i}.jpg'; mat['tex'].convert('RGB').save(fn, quality=88); written.append(fn)
            UsdGeom.PrimvarsAPI(g).CreatePrimvar('st', Sdf.ValueTypeNames.TexCoord2fArray, UsdGeom.Tokens.vertex).Set([Gf.Vec2f(float(a), float(b)) for a, b in uv])
            rd = UsdShade.Shader.Define(st, f'/Root/m{i}/st'); rd.CreateIdAttr('UsdPrimvarReader_float2'); rd.CreateInput('varname', Sdf.ValueTypeNames.Token).Set('st')
            tx = UsdShade.Shader.Define(st, f'/Root/m{i}/tex'); tx.CreateIdAttr('UsdUVTexture'); tx.CreateInput('file', Sdf.ValueTypeNames.Asset).Set(fn)
            tx.CreateInput('st', Sdf.ValueTypeNames.Float2).ConnectToSource(rd.ConnectableAPI(), 'result'); tx.CreateOutput('rgb', Sdf.ValueTypeNames.Float3)
            sh.CreateInput('diffuseColor', Sdf.ValueTypeNames.Color3f).ConnectToSource(tx.ConnectableAPI(), 'rgb')
        else:
            sh.CreateInput('diffuseColor', Sdf.ValueTypeNames.Color3f).Set(Gf.Vec3f(*lin(mat['color'])))
        Mt.CreateSurfaceOutput().ConnectToSource(sh.ConnectableAPI(), 'surface')
        UsdShade.MaterialBindingAPI.Apply(g.GetPrim()).Bind(Mt)
    st.GetRootLayer().Save(); UsdUtils.CreateNewUsdzPackage(Sdf.AssetPath(f'{name}.usdc'), f'{name}.usdz')
    os.remove(f'{name}.usdc'); [os.remove(f) for f in written]; os.chdir(cwd)
    ext = np.round((np.max([m.bounds[1] for m, _, _ in parts], 0) - np.min([m.bounds[0] for m, _, _ in parts], 0)) * 100, 1)
    print(f'{name}: {ext[0]} x {ext[1]} x {ext[2]} cm')

def P(m, uv=None, mat=None): return (m, uv, mat)
def T(m, x=0, y=0, z=0): m = m.copy(); m.apply_translation([x, y, z]); return m
def Rz(m, a): m = m.copy(); m.apply_transform(trimesh.transformations.rotation_matrix(a, [0, 0, 1])); return m
def Ry(m, a): m = m.copy(); m.apply_transform(trimesh.transformations.rotation_matrix(a, [0, 1, 0])); return m

PORCELAIN = M((0.96, 0.95, 0.93), rough=0.12)
GLASS = M((0.96, 0.98, 0.99), opacity=0.08, rough=0.02)
ICE = M((0.93, 0.97, 1.0), opacity=0.42, rough=0.04)
STEEL = M((0.80, 0.80, 0.82), rough=0.18, metal=1.0)
LEAF_T = tex_leaf()

def mint_sprig(cx, cy, cz, n=4, seed=0, size=1.0):
    out = []; r = np.random.default_rng(seed)
    for k in range(n):
        lm, uv = leaf_mesh(0.020 * size * r.uniform(0.8, 1.1), 0.010 * size, seed + k)
        lm = Rz(lm, r.uniform(0.05, 0.35)); lm = Ry(lm, k * 2 * np.pi / n + r.uniform(-0.3, 0.3))
        out.append(P(T(lm, cx, cy, cz), uv, M(tex=LEAF_T, rough=0.45)))
    return out

def saucer(r=0.065, well=0.024):
    prof = [[0, 0.0], [well * 1.1, 0.0], [well * 1.25, 0.0025], [r * 0.82, 0.0045], [r * 0.97, 0.0105], [r, 0.0125],
            [r * 0.985, 0.0135], [r * 0.95, 0.0118], [r * 0.80, 0.0075], [well * 1.2, 0.0058], [well, 0.0052], [0, 0.0052]]
    return revolve(prof)

# ================================================================ drinks
def espresso():
    cup = [[0.016, 0.006], [0.020, 0.006], [0.024, 0.010], [0.029, 0.022], [0.031, 0.040], [0.032, 0.056]]
    body, rtop = liquid_body(cup, 0.047)
    crema = top_disc(rtop, 0.047)
    parts = [P(saucer(0.060, 0.022), mat=PORCELAIN), P(T(shell(cup), y=0.0), mat=PORCELAIN),
             P(cup_handle(0.031, 0.020, 0.048, 0.014), mat=PORCELAIN), P(body, mat=M((0.20, 0.10, 0.04), rough=0.5)),
             P(crema, planar_uv(crema, rtop), M(tex=tex_crema(seed=21), rough=0.55)),
             P(T(Ry(spoon(), np.pi * 0.85), x=0.0, y=0.0085, z=0.042), mat=STEEL)]
    export('espresso', parts)

def americano():
    cup = [[0.020, 0.006], [0.025, 0.006], [0.030, 0.012], [0.036, 0.030], [0.039, 0.060], [0.040, 0.082]]
    body, rtop = liquid_body(cup, 0.073)
    top = top_disc(rtop, 0.073)
    parts = [P(saucer(0.072, 0.026), mat=PORCELAIN), P(shell(cup), mat=PORCELAIN),
             P(cup_handle(0.039, 0.030, 0.072, 0.017, (0.005, 0.003)), mat=PORCELAIN), P(body, mat=M((0.16, 0.08, 0.03), rough=0.5)),
             P(top, planar_uv(top, rtop), M(tex=tex_crema(seed=33, center=(0.45, 0.26, 0.11), rim=(0.25, 0.12, 0.05), patchy=0.35), rough=0.4)),
             P(T(Ry(spoon(), np.pi * 0.85), x=0.0, y=0.0085, z=0.052), mat=STEEL)]
    export('americano', parts)

def flat_white():
    cup = [[0.020, 0.006], [0.026, 0.006], [0.032, 0.012], [0.040, 0.026], [0.045, 0.045], [0.047, 0.062]]
    body, rtop = liquid_body(cup, 0.0575)
    top = top_disc(rtop, 0.0575, meniscus=0.0018)
    red = M((0.70, 0.11, 0.09), rough=0.14)
    parts = [P(saucer(0.074, 0.028), mat=red), P(shell(cup), mat=red), P(cup_handle(0.046, 0.030, 0.058, 0.016, (0.005, 0.0032)), mat=red),
             P(body, mat=M((0.55, 0.35, 0.18), rough=0.5)), P(top, planar_uv(top, rtop), M(tex=tex_latte_art(seed=41), rough=0.6))]
    export('flat-white', parts)

def latte():
    g = [[0.029, 0.0], [0.031, 0.004], [0.032, 0.030], [0.036, 0.132]]
    body, rtop = liquid_body(g, 0.120, thick=0.0022)
    top = top_disc(rtop, 0.120)
    layers = tex_body_layers([(0, (0.93, 0.89, 0.80)), (0.50, (0.92, 0.87, 0.77)), (0.60, (0.62, 0.40, 0.20)), (0.78, (0.52, 0.31, 0.14)),
                              (0.84, (0.90, 0.84, 0.74)), (1, (0.97, 0.94, 0.88))], seed=51)
    parts = [P(shell(g, 0.0022), mat=GLASS), P(body, cyl_uv(body), M(tex=layers, rough=0.5)),
             P(top, planar_uv(top, rtop), M(tex=tex_foam(seed=52, dust=0.02), rough=0.8))]
    export('latte', parts)

def iced_latte():
    g = [[0.031, 0.0], [0.033, 0.004], [0.034, 0.030], [0.038, 0.135]]
    body, rtop = liquid_body(g, 0.112, thick=0.0022)
    top = top_disc(rtop, 0.112)
    layers = tex_body_layers([(0, (0.94, 0.91, 0.84)), (0.42, (0.92, 0.88, 0.80)), (0.62, (0.66, 0.45, 0.25)), (0.85, (0.46, 0.27, 0.12)), (1, (0.42, 0.24, 0.10))], seed=61, marble=0.12)
    topt = tex_crema(seed=62, center=(0.55, 0.36, 0.18), rim=(0.45, 0.27, 0.12))
    parts = [P(shell(g, 0.0022), mat=GLASS), P(body, cyl_uv(body), M(tex=layers, rough=0.45)), P(top, planar_uv(top, rtop), M(tex=topt, rough=0.35))]
    for k, (dx, dz, dy) in enumerate([(-0.010, 0.006, 0.112), (0.011, -0.004, 0.114), (0.0, -0.014, 0.110), (0.002, 0.012, 0.100)]):
        parts.append(P(T(rounded_box(0.020, seed=60 + k), dx, dy, dz), mat=ICE))
    straw = tube(np.c_[np.linspace(0.006, 0.030, 30), np.linspace(0.02, 0.185, 30), np.zeros(30)], lambda s: (0.0035, 0.0035), 16)
    parts.append(P(straw, mat=M((0.10, 0.10, 0.10), rough=0.3)))
    export('iced-latte', parts)

def hot_chocolate():
    mug = [[0.032, 0.0], [0.038, 0.0], [0.041, 0.006], [0.042, 0.050], [0.043, 0.094]]
    sh = shell(mug, 0.0045)
    body, rtop = liquid_body(mug, 0.082, thick=0.0045)
    top = top_disc(rtop, 0.082)
    parts = [P(sh, cyl_uv(sh), M(tex=tex_speckle(seed=71), rough=0.35)), P(cup_handle(0.042, 0.022, 0.078, 0.026, (0.007, 0.0045)), mat=M((0.92, 0.88, 0.79), rough=0.35)),
             P(body, mat=M((0.20, 0.09, 0.04), rough=0.5)), P(top, planar_uv(top, rtop), M(tex=tex_hot_choc(seed=72), rough=0.28))]
    r = np.random.default_rng(73)
    for k in range(7):
        mm = rounded_box(1.0, 0.3, seed=74 + k); mm.apply_scale([0.011, 0.009, 0.011])
        a = r.uniform(0, 2 * np.pi); rad = r.uniform(0, rtop - 0.010)
        parts.append(P(T(mm, rad * np.cos(a), 0.085, rad * np.sin(a)), mat=M((0.99, 0.97, 0.94), rough=0.85)))
    export('hot-chocolate', parts)

def mint_tea():
    g = [[0.021, 0.0], [0.023, 0.004], [0.024, 0.020], [0.031, 0.092]]
    body, rtop = liquid_body(g, 0.084, thick=0.0018)
    top = top_disc(rtop, 0.084)
    band = tc.annulus(0.0313, 0.0320, 0.014, sections=96); band.apply_transform(UP); band.apply_translation([0, 0.068, 0])
    # slight taper: scale band radius by height
    parts = [P(shell(g, 0.0018), mat=GLASS), P(body, mat=M((0.48, 0.22, 0.02), rough=0.1)),
             P(top, planar_uv(top, rtop), M(tex=tex_tea_top(seed=81), rough=0.5)),
             P(band, cyl_uv(band), M(tex=tex_gold_band(), rough=0.25, metal=1.0))]
    parts += mint_sprig(0.0, 0.086, 0.0, n=4, seed=82, size=0.9)
    export('mint-tea', parts)

def orange_juice():
    g = [[0.029, 0.0], [0.031, 0.004], [0.032, 0.030], [0.034, 0.142]]
    body, rtop = liquid_body(g, 0.128, thick=0.0022)
    top = top_disc(rtop, 0.128)
    wheel, wuv = citrus_wheel(0.028, 0.006)
    parts = [P(shell(g, 0.0022), mat=GLASS),
             P(body, cyl_uv(body), M(tex=tex_body_layers([(0, (0.97, 0.55, 0.06)), (1, (0.99, 0.63, 0.12))], seed=91, marble=0.05), rough=0.25)),
             P(top, planar_uv(top, rtop), M(tex=tex_juice_top(seed=92), rough=0.4)),
             P(T(Ry(wheel, 0.5), x=0.030, y=0.139, z=0.004), wuv, M(tex=tex_citrus(seed=93), rough=0.45))]
    export('orange-juice', parts)

def lemonade():
    g = [[0.031, 0.0], [0.033, 0.004], [0.034, 0.030], [0.037, 0.125]]
    body, rtop = liquid_body(g, 0.110, thick=0.0022)
    top = top_disc(rtop, 0.110)
    wheel, wuv = citrus_wheel(0.023, 0.005)
    lemon = tex_citrus(peel=(0.95, 0.83, 0.10), flesh=(0.98, 0.93, 0.55), pith=(0.99, 0.97, 0.85), seed=101)
    parts = [P(shell(g, 0.0022), mat=GLASS), P(body, mat=M((0.95, 0.92, 0.60), opacity=0.72, rough=0.05)),
             P(top, planar_uv(top, rtop), M(tex=tex_lemonade_top(seed=102), opacity=0.9, rough=0.3)),
             P(T(Ry(wheel, -0.4), x=0.033, y=0.122, z=-0.004), wuv, M(tex=lemon, rough=0.45))]
    for k, (dx, dz, dy) in enumerate([(-0.012, 0.004, 0.106), (0.008, -0.010, 0.108), (0.010, 0.010, 0.100)]):
        parts.append(P(T(rounded_box(0.019, seed=103 + k), dx, dy, dz), mat=ICE))
    parts += mint_sprig(-0.004, 0.118, 0.002, n=5, seed=104, size=1.1)
    straw = tube(np.c_[np.linspace(-0.008, -0.026, 30), np.linspace(0.02, 0.175, 30), np.zeros(30)], lambda s: (0.0035, 0.0035), 16)
    parts.append(P(straw, cyl_uv(straw), M(tex=tex_stripes(), rough=0.6)))
    export('lemonade', parts)

if __name__ == '__main__':
    for f in (espresso, americano, flat_white, latte, iced_latte, hot_chocolate, mint_tea, orange_juice, lemonade):
        f()
