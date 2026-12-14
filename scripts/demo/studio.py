"""Shared studio look for the demo scenes: dark background, grid floor, soft lights."""

import mujoco

BG = (0.105, 0.11, 0.125)
FLOOR = [0.135, 0.14, 0.155]
GRID = [0.2, 0.21, 0.235]


def _studio(spec, floor_z, light_scale):
    spec.visual.global_.offwidth = 1400
    spec.visual.global_.offheight = 1400
    spec.visual.quality.offsamples = 8
    spec.visual.quality.shadowsize = 4096
    spec.visual.rgba.haze = [*BG, 1]
    spec.visual.headlight.ambient = [0.28, 0.28, 0.30]
    spec.visual.headlight.diffuse = [0.55, 0.55, 0.58]
    spec.visual.headlight.specular = [0.15, 0.15, 0.15]

    # Replace any existing floor, skybox and lights with the studio ones.
    for geom in list(spec.geoms):
        if geom.type == mujoco.mjtGeom.mjGEOM_PLANE:
            spec.delete(geom)
    for light in list(spec.lights):
        spec.delete(light)
    for tex in list(spec.textures):
        if tex.type == mujoco.mjtTexture.mjTEXTURE_SKYBOX:
            spec.delete(tex)

    spec.add_texture(
        name="studio_sky",
        type=mujoco.mjtTexture.mjTEXTURE_SKYBOX,
        builtin=mujoco.mjtBuiltin.mjBUILTIN_GRADIENT,
        rgb1=[0.2, 0.21, 0.235],
        rgb2=list(BG),
        width=512,
        height=3072,
    )
    spec.add_texture(
        name="studio_grid",
        type=mujoco.mjtTexture.mjTEXTURE_2D,
        builtin=mujoco.mjtBuiltin.mjBUILTIN_CHECKER,
        mark=mujoco.mjtMark.mjMARK_EDGE,
        rgb1=FLOOR,
        rgb2=FLOOR,
        markrgb=GRID,
        width=300,
        height=300,
    )
    mat = spec.add_material(
        name="studio_floor", texuniform=True, texrepeat=[12, 12], reflectance=0.08
    )
    mat.textures[mujoco.mjtTextureRole.mjTEXROLE_RGB] = "studio_grid"
    wb = spec.worldbody
    wb.add_geom(
        name="studio_floor",
        type=mujoco.mjtGeom.mjGEOM_PLANE,
        size=[0, 0, 0.05],
        pos=[0, 0, floor_z],
        material="studio_floor",
        contype=0,
        conaffinity=0,
    )
    s = light_scale
    wb.add_light(
        pos=[0, 0, 3.5 + floor_z],
        dir=[0, 0, -1],
        diffuse=[0.5, 0.5, 0.5],
        type=mujoco.mjtLightType.mjLIGHT_DIRECTIONAL,
        castshadow=False,
    )
    wb.add_light(
        pos=[0.6 * s, 0.6 * s, 1.2 * s + floor_z],
        dir=[-0.5, -0.5, -1],
        diffuse=[0.45, 0.45, 0.48],
        castshadow=True,
    )
    wb.add_light(  # rim light from behind, so dark robots stand out from the black background
        pos=[-1.0 * s, 0.7 * s, 1.1 * s + floor_z],
        dir=[1.0, -0.5, -0.6],
        diffuse=[0.42, 0.43, 0.46],
        specular=[0.5, 0.5, 0.5],
        castshadow=False,
    )
    wb.add_light(
        pos=[-0.6 * s, 0.2 * s, 0.9 * s + floor_z],
        dir=[0.6, -0.1, -0.6],
        diffuse=[0.25, 0.22, 0.2],
        castshadow=False,
    )


def build(path, edit=None, recolor=None, floor_z=0.0, light_scale=1.0):
    spec = mujoco.MjSpec.from_file(path)
    if edit:
        edit(spec)
    _studio(spec, floor_z, light_scale)
    if recolor:
        recolor(spec)
    return spec.compile()
