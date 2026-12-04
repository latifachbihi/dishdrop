"""Generate simple real-scale placeholder models (GLB + USDZ) for the AR menu.

Units: metres, Y up, model resting on y = 0. Replace with Scaniverse scans later.
Usage: python make_placeholders.py <output_dir>
"""
import sys
from pathlib import Path

import numpy as np
import trimesh
from pxr import Gf, Sdf, Usd, UsdGeom, UsdShade, UsdUtils

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)

Y_UP = trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0])  # z-up -> y-up


def part(mesh, color, y=0.0, x=0.0, z=0.0):
    mesh = mesh.copy()
    mesh.apply_transform(Y_UP)
    mesh.apply_translation([x, y, z])
    return mesh, color


def cyl(r, h, sections=48):
    m = trimesh.creation.cylinder(radius=r, height=h, sections=sections)
    m.apply_translation([0, 0, h / 2])  # base at 0
    return m


def cone(r, h, sections=48):
    return trimesh.creation.cone(radius=r, height=h, sections=sections)


def torus(R, r):
    return trimesh.creation.torus(major_radius=R, minor_radius=r, major_sections=48, minor_sections=24)


def ellipsoid(rx, ry, rz):
    m = trimesh.creation.icosphere(subdivisions=3, radius=1.0)
    m.apply_scale([rx, rz, ry])  # before y-up rotation: z is height
    return m


WHITE = (0.95, 0.94, 0.91)
CERAMIC = (0.97, 0.97, 0.97)
COFFEE = (0.36, 0.22, 0.13)
FOAM = (0.86, 0.74, 0.58)
DOUGH = (0.78, 0.52, 0.27)
DARK_DOUGH = (0.55, 0.32, 0.15)
ICING = (0.98, 0.96, 0.92)
SUGAR = (0.85, 0.62, 0.35)
CHOCO = (0.30, 0.17, 0.10)
CREAM = (0.97, 0.93, 0.85)


def cappuccino():
    parts = [part(cyl(0.075, 0.008), CERAMIC)]
    parts.append(part(cyl(0.045, 0.07), CERAMIC, y=0.008))
    parts.append(part(cyl(0.042, 0.004), FOAM, y=0.072))
    handle = trimesh.creation.torus(major_radius=0.02, minor_radius=0.005)
    handle.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
    parts.append(part(handle, CERAMIC, y=0.0, x=0.058, z=0.0))
    # move handle up after y-up rotation
    m, c = parts[-1]
    m.apply_translation([0, 0.045, 0])
    return parts


def chocolat_chaud():
    parts = cappuccino()
    m, _ = parts[2]
    parts[2] = (m, CHOCO)
    return parts


def cinnamon_roll(scale=1.0):
    s = scale
    parts = [part(cyl(0.055 * s, 0.035 * s), DOUGH)]
    for i, R in enumerate([0.045, 0.032, 0.019]):
        parts.append(part(torus(R * s, 0.006 * s), DARK_DOUGH, y=0.035 * s))
    parts.append(part(ellipsoid(0.05 * s, 0.012 * s, 0.05 * s), ICING, y=0.04 * s))
    return parts


def chimney_cake():
    tube = trimesh.creation.annulus(r_min=0.03, r_max=0.042, height=0.2, sections=48)
    tube.apply_translation([0, 0, 0.1])
    return [part(tube, SUGAR)]


def chimney_cone():
    c = cone(0.035, 0.15)
    c.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]))
    c.apply_translation([0, 0, 0.15])
    return [part(c, SUGAR), part(ellipsoid(0.04, 0.035, 0.04), CREAM, y=0.16)]


def export(name, parts):
    scene = trimesh.Scene()
    for i, (m, color) in enumerate(parts):
        m.visual = trimesh.visual.TextureVisuals(
            material=trimesh.visual.material.PBRMaterial(
                baseColorFactor=[*color, 1.0], roughnessFactor=0.6, metallicFactor=0.0
            )
        )
        scene.add_geometry(m, node_name=f"{name}_{i}")
    scene.export(OUT / f"{name}.glb")

    usdc = OUT / f"{name}.usdc"
    stage = Usd.Stage.CreateNew(str(usdc))
    UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.y)
    UsdGeom.SetStageMetersPerUnit(stage, 1.0)
    root = UsdGeom.Xform.Define(stage, "/Root")
    stage.SetDefaultPrim(root.GetPrim())
    for i, (m, color) in enumerate(parts):
        path = f"/Root/part{i}"
        mesh = UsdGeom.Mesh.Define(stage, path)
        mesh.CreatePointsAttr([Gf.Vec3f(*map(float, v)) for v in m.vertices])
        mesh.CreateFaceVertexCountsAttr([3] * len(m.faces))
        mesh.CreateFaceVertexIndicesAttr([int(x) for x in m.faces.flatten()])
        mesh.CreateSubdivisionSchemeAttr("none")
        mat = UsdShade.Material.Define(stage, f"{path}/mat")
        sh = UsdShade.Shader.Define(stage, f"{path}/mat/pbr")
        sh.CreateIdAttr("UsdPreviewSurface")
        sh.CreateInput("diffuseColor", Sdf.ValueTypeNames.Color3f).Set(Gf.Vec3f(*color))
        sh.CreateInput("roughness", Sdf.ValueTypeNames.Float).Set(0.6)
        sh.CreateInput("metallic", Sdf.ValueTypeNames.Float).Set(0.0)
        mat.CreateSurfaceOutput().ConnectToSource(sh.ConnectableAPI(), "surface")
        UsdShade.MaterialBindingAPI.Apply(mesh.GetPrim()).Bind(mat)
    stage.GetRootLayer().Save()
    UsdUtils.CreateNewUsdzPackage(Sdf.AssetPath(str(usdc)), str(OUT / f"{name}.usdz"))
    usdc.unlink()
    print("ok", name)


export("cappuccino", cappuccino())
export("chocolat-chaud", chocolat_chaud())
export("cinnamon-roll-large", cinnamon_roll(1.0))
export("cinnamon-roll-small", cinnamon_roll(0.75))
export("chimney-cake", chimney_cake())
export("chimney-cone", chimney_cone())
