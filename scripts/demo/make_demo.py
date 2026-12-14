"""Render a Shakedown demo from a real MuJoCo simulation of a robot.

Every curve and metric in the animation is computed from the simulation; nothing is drawn by hand.

Usage:
    MUJOCO_GL=egl python make_demo.py <robot id> <model xml> <frames dir> <metrics.json>

Robot ids and their settings are in robots.py. See README.md for the models and the ffmpeg step.
"""

import json
import math
import os
import sys

import cairocffi as cairo
import cv2
import mujoco
import numpy as np

ROBOT, MODEL, OUT, METRICS_OUT = sys.argv[1:5]
UI = "cli" if "--cli" in sys.argv[5:] else "window"  # minimal terminal output, or the full window
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from robots import ROBOTS, SUITE_ORDER, joint_qadr  # noqa: E402
from studio import build  # noqa: E402

cfg = ROBOTS[ROBOT]
W, H, FPS = 960, 540, 15
SPEED = cfg.get("speed", 2.0)

BG = (0x0E, 0x0F, 0x12)
CARD = (0x16, 0x17, 0x1B)
BORDER = (0x2A, 0x2C, 0x31)
DIVIDER = (0x22, 0x24, 0x28)
TEXT = (0xED, 0xED, 0xED)
SEC = (0xA1, 0xA1, 0xA1)
TER = (0x70, 0x70, 0x70)
BLUE = (0x52, 0xA8, 0xFF)
BLUE_SOLID = (0x00, 0x70, 0xF3)
AMBER = (0xF5, 0xA6, 0x23)
GREEN = (0x50, 0xE3, 0xC2)
PURPLE = (0xC0, 0x84, 0xFC)


def c(rgb, a=1.0):
    return (rgb[0] / 255, rgb[1] / 255, rgb[2] / 255, a)


# ---------------------------------------------------------------- model and start pose
model = build(MODEL, edit=cfg.get("edit"), recolor=cfg.get("recolor"))
data = mujoco.MjData(model)
assert model.nq == model.nv, "demo expects a fixed-base robot"
DT = model.opt.timestep
if cfg.get("keyframe"):
    mujoco.mj_resetDataKeyframe(model, data, model.key(cfg["keyframe"]).id)

LO = np.full(model.nq, -np.inf)
HI = np.full(model.nq, np.inf)
for jid in range(model.njnt):
    if model.jnt_limited[jid]:
        adr = model.jnt_qposadr[jid]
        LO[adr], HI[adr] = model.jnt_range[jid]


def clip(q):
    return np.clip(q, LO + 1e-3, HI - 1e-3)


S = data.qpos.copy()
for name, value in cfg["start"].items():
    S[joint_qadr(model, name)] = value
S = clip(S)


def pose(overrides, base=None):
    q = (S if base is None else base).copy()
    for name, value in overrides.items():
        q[joint_qadr(model, name)] = value
    return clip(q)


# ---------------------------------------------------------------- bimanual setups
# Both arms go through every suite at the same time, mirrored. For each joint of the first arm, the
# matching joint of the second arm and the sign that mirrors it are found from the kinematics: a
# positive step on both joints must move the two end effectors symmetrically across the y = 0 plane.
MIRROR = {}
EE2_NAME = None
if cfg.get("bimanual"):
    side_a, side_b = cfg["bimanual"]
    EE2_NAME = cfg["ee"][1].replace(side_a, side_b)
    data.qpos[:] = S
    mujoco.mj_forward(model, data)

    def _jac(site_name):
        jp, jr = np.zeros((3, model.nv)), np.zeros((3, model.nv))
        mujoco.mj_jacSite(model, data, jp, jr, model.site(site_name).id)
        return jp, jr

    (jpa, jra), (jpb, jrb) = _jac(cfg["ee"][1]), _jac(EE2_NAME)
    for jid in range(model.njnt):
        name = model.joint(jid).name
        if side_a not in name:
            continue
        other = name.replace(side_a, side_b)
        da, db = model.jnt_dofadr[jid], model.jnt_dofadr[model.joint(other).id]
        va = np.concatenate([jpa[:, da], 0.3 * jra[:, da]])
        vb = np.concatenate([jpb[:, db] * [1, -1, 1], 0.3 * jrb[:, db] * [-1, 1, -1]])
        MIRROR[name] = (other, 1.0 if va @ vb >= 0 else -1.0)

    def _mirror_pose(targets):
        out = dict(targets)
        for j, v in targets.items():
            if j in MIRROR:
                other, sign = MIRROR[j]
                out[other] = S[joint_qadr(model, other)] + sign * (v - S[joint_qadr(model, j)])
        return out

    cfg = dict(cfg)
    cfg["sweep"] = [
        (
            f"{label} · L+R",
            {
                **joints,
                **{
                    MIRROR[j][0]: (MIRROR[j][1] * lo, MIRROR[j][1] * hi)
                    for j, (lo, hi) in joints.items()
                    if j in MIRROR
                },
            },
        )
        for label, joints in cfg["sweep"]
    ]
    cfg["poses"] = [_mirror_pose(p) for p in cfg["poses"]]
    print("mirror", {k: v for k, v in MIRROR.items()})


def mirror_of(joint):
    """(qpos address, sign) of the mirrored joint on the second arm, or None."""
    if joint not in MIRROR:
        return None
    other, sign = MIRROR[joint]
    return joint_qadr(model, other), sign


# ---------------------------------------------------------------- reference trajectory
VMAX = cfg["vmax"]


class Plan:
    def __init__(self, q0):
        self.ref = [q0[None, :]]
        self.events = []

    @property
    def n(self):
        return sum(len(r) for r in self.ref)

    @property
    def last(self):
        return self.ref[-1][-1]

    def move(self, to, dur=None):
        to = clip(np.asarray(to, float))
        if dur is None:  # velocity-limited minimum-jerk move (peak speed 1.875·Δ/T)
            dur = max(0.25, 1.875 * np.abs(to - self.last).max() / VMAX)
        n = int(round(dur / DT))
        tau = np.linspace(0, 1, n, endpoint=False)
        s = 10 * tau**3 - 15 * tau**4 + 6 * tau**5
        self.ref.append(self.last + (to - self.last) * s[:, None])

    def hold(self, dur, q=None):
        q = self.last if q is None else clip(np.asarray(q, float))
        self.ref.append(np.repeat(q[None, :], int(round(dur / DT)), axis=0))

    def mark(self, kind, payload=None):
        self.events.append((self.n, kind, payload))


SUITES = SUITE_ORDER[cfg["unit"]]
plan = Plan(S)
plan.mark("phase", "intro")
plan.hold(1.7)

for suite in SUITES:
    plan.mark("phase", suite)
    if suite == "joint_health":
        for g, (_label, joints) in enumerate(cfg["sweep"]):
            plan.mark("group", g)
            plan.move(pose({j: S[joint_qadr(model, j)] + lo for j, (lo, hi) in joints.items()}))
            plan.move(pose({j: S[joint_qadr(model, j)] + hi for j, (lo, hi) in joints.items()}))
            plan.move(S)
    elif suite == "repeatability":
        for _cycle in range(2):
            for k, p in enumerate(cfg["poses"]):
                plan.move(pose(p))
                plan.hold(0.35)  # let the arm settle before measuring
                plan.mark("visit", k)
        plan.move(S)
    elif suite == "tracking":
        ch = cfg["chirp"]
        adr = joint_qadr(model, ch["joint"])
        T = 3.0
        t = np.arange(int(T / DT)) * DT
        phase = 2 * np.pi * (ch["f0"] * t + (ch["f1"] - ch["f0"]) * t**2 / (2 * T))
        env = np.clip(t / 0.25, 0, 1) * np.clip((T - t) / 0.25, 0, 1)
        seg = np.repeat(S[None, :], len(t), axis=0)
        seg[:, adr] = S[adr] + ch["amp"] * env * np.sin(phase)
        if mirror_of(ch["joint"]):
            adr_b, sign = mirror_of(ch["joint"])
            seg[:, adr_b] = S[adr_b] + sign * ch["amp"] * env * np.sin(phase)
        plan.mark("chirp_start")
        plan.ref.append(clip(seg))
        plan.mark("chirp_end")
        plan.hold(0.15)
    elif suite == "latency":
        adr = joint_qadr(model, cfg["steps"]["joint"])
        level = S.copy()
        for step in cfg["steps"]["steps"]:
            level = level.copy()
            level[adr] += step
            if mirror_of(cfg["steps"]["joint"]):
                adr_b, sign = mirror_of(cfg["steps"]["joint"])
                level[adr_b] += sign * step
            plan.mark("step", step)
            plan.hold(0.42, level)
    elif suite == "hand":
        gr = cfg["grasp"]
        for _cycle in range(gr["cycles"]):
            plan.move(pose(gr["open"]))
            plan.hold(0.15)
            plan.move(pose(gr["closed"]))
            plan.hold(0.3)
            plan.mark("grasp_closed")
        plan.move(S)
    plan.mark("phase_end", suite)

plan.mark("phase", "done")
plan.hold(3.6)
REF = np.vstack(plan.ref)
N = len(REF)
TIME = np.arange(N) * DT
events = plan.events


def idx(kind, payload=None):
    return [i for i, k, p in events if k == kind and (payload is None or p == payload)]


# ---------------------------------------------------------------- simulate
act_q = np.array([model.jnt_qposadr[model.actuator_trnid[a, 0]] for a in range(model.nu)])
act_dof = np.array([model.jnt_dofadr[model.actuator_trnid[a, 0]] for a in range(model.nu)])
kp = model.actuator_gainprm[:, 0]
kd = -model.actuator_biasprm[:, 2]
VREF = np.gradient(REF, DT, axis=0)  # reference velocity, for the velocity feedforward
lo_ctrl, hi_ctrl = model.actuator_ctrlrange[:, 0], model.actuator_ctrlrange[:, 1]
kind, ee_name = cfg["ee"]
ee_id = model.site(ee_name).id if kind == "site" else model.body(ee_name).id


def ee_pos():
    return data.site_xpos[ee_id] if kind == "site" else data.xpos[ee_id]


data.qpos[:] = REF[0]
data.qvel[:] = 0
mujoco.mj_forward(model, data)
QPOS = np.zeros((N, model.nq))
EE = np.zeros((N, 3))
EXTRA = [
    (k, model.site(n).id if k == "site" else model.body(n).id) for k, n in cfg.get("trails", [])
]
EE_EXTRA = np.zeros((len(EXTRA), N, 3))
ee2_id = model.site(EE2_NAME).id if EE2_NAME else None
EE2 = np.zeros((N, 3)) if EE2_NAME else None
for i in range(N):
    ctrl = REF[i, act_q].copy()
    if cfg.get("gravity_comp"):  # PD + gravity compensation + velocity feedforward
        ctrl += (data.qfrc_bias[act_dof] + kd * VREF[i, act_q]) / kp
    data.ctrl[:] = np.clip(ctrl, lo_ctrl, hi_ctrl)
    QPOS[i] = data.qpos
    EE[i] = ee_pos()
    if EE2 is not None:
        EE2[i] = data.site_xpos[ee2_id]
    for t, (k, oid) in enumerate(EXTRA):
        EE_EXTRA[t, i] = data.site_xpos[oid] if k == "site" else data.xpos[oid]
    mujoco.mj_step(model, data)

# ---------------------------------------------------------------- metrics (all from the simulation above)
phase_start = {name: idx("phase", name)[0] for name in SUITES + ["done"]}
phase_end = {name: idx("phase_end", name)[0] for name in SUITES}
metrics = {"robot": ROBOT}
SUMMARY = {}
unit = cfg["unit"]

groups = idx("group")
max_err = 0.0
for g, start in enumerate(groups):
    end = groups[g + 1] if g + 1 < len(groups) else phase_end["joint_health"]
    adrs = [joint_qadr(model, j) for j in cfg["sweep"][g][1]]
    max_err = max(max_err, np.abs(REF[start:end, adrs] - QPOS[start:end, adrs]).max())
n_groups = len(cfg["sweep"])
n_tested = n_groups if unit == "fingers" else len({j for _l, js in cfg["sweep"] for j in js})
metrics["joint_health"] = {unit: n_tested, "max_tracking_error_deg": math.degrees(max_err)}
SUMMARY["joint_health"] = f"{n_tested}/{n_tested} {unit} · max err {math.degrees(max_err):.1f}°"

visits = [(i, p) for i, k, p in events if k == "visit"]
if "repeatability" in SUITES:
    spread = 0.0
    for path in [EE] + ([EE2] if EE2 is not None else []):
        for k in range(len(cfg["poses"])):
            pts = np.array([path[i - 1] for i, p in visits if p == k])
            spread = max(spread, np.linalg.norm(pts - pts.mean(0), axis=1).max())
    spread_mm = spread * 1000
    arms = 2 if EE2 is not None else 1
    metrics["repeatability"] = {
        "poses": len(cfg["poses"]),
        "arms": arms,
        "cycles": 2,
        "max_spread_mm": spread_mm,
    }
    shown = "< 0.01 mm" if spread_mm < 0.01 else f"±{spread_mm:.2f} mm"
    poses_label = (
        f"{len(cfg['poses'])} poses × 2 arms" if arms == 2 else f"{len(cfg['poses'])} poses"
    )
    SUMMARY["repeatability"] = f"{poses_label} · {shown}"

c0, c1 = idx("chirp_start")[0], idx("chirp_end")[0]
ca = joint_qadr(model, cfg["chirp"]["joint"])
lag, rms = 0, 0.0
for adr in [ca] + (
    [mirror_of(cfg["chirp"]["joint"])[0]] if mirror_of(cfg["chirp"]["joint"]) else []
):
    cmd, meas = REF[c0:c1, adr], QPOS[c0:c1, adr]
    lag = max(
        lag, min(range(int(0.2 / DT)), key=lambda L: np.mean((cmd[: len(cmd) - L] - meas[L:]) ** 2))
    )  # noqa: B023
    rms = max(rms, math.degrees(np.sqrt(np.mean((cmd - meas) ** 2))))
metrics["tracking"] = {"rms_error_deg": rms, "lag_ms": lag * DT * 1000}
SUMMARY["tracking"] = f"lag {lag * DT * 1000:.0f} ms · rms {rms:.1f}°"

sa = joint_qadr(model, cfg["steps"]["joint"])
sa2 = mirror_of(cfg["steps"]["joint"])[0] if mirror_of(cfg["steps"]["joint"]) else None
rises = []
for i in idx("step"):
    for adr in [sa] + ([sa2] if sa2 is not None else []):
        q0, target = QPOS[i, adr], REF[i, adr]
        seg = QPOS[i : i + int(0.4 / DT), adr]
        reached = np.where(np.abs(seg - q0) >= 0.9 * abs(target - q0))[0]
        rises.append(reached[0] * DT * 1000 if len(reached) else float("nan"))
metrics["latency"] = {
    "rise_90_ms_mean": float(np.nanmean(rises)),
    "steps": len(idx("step")),
    "arms": 2 if sa2 is not None else 1,
}
SUMMARY["latency"] = f"90% rise · {np.nanmean(rises):.0f} ms"

if "hand" in SUITES:
    gr = cfg["grasp"]
    flex = [joint_qadr(model, j) for j in gr["closed"]]
    errs = [np.abs(REF[i - 1, flex] - QPOS[i - 1, flex]).max() for i in idx("grasp_closed")]
    metrics["hand"] = {"grasps": len(errs), "max_closure_error_deg": math.degrees(max(errs))}
    SUMMARY["hand"] = f"{len(errs)} grasps · max err {math.degrees(max(errs)):.1f}°"

with open(METRICS_OUT, "w") as fh:
    json.dump(metrics, fh, indent=2)
print(json.dumps(metrics, indent=2))


def phase_at(i):
    current = "intro"
    for name, s in sorted(phase_start.items(), key=lambda kv: kv[1]):
        if i >= s:
            current = name
    return current


# ---------------------------------------------------------------- 3D rendering
VX, VY, VW, VH = 16, 60, 460, 464  # 3D viewport card
renderer = mujoco.Renderer(model, VH * 2, VW * 2)
cam = mujoco.MjvCamera()
cam.lookat[:] = cfg["camera"]["lookat"]
cam.distance = cfg["camera"]["distance"]
cam.elevation = cfg["camera"]["elevation"]
TRAIL_N = int(0.45 / DT)
TRAIL_STRIDE = max(1, int(0.015 / DT))
TRAIL_RGBA = [BLUE[0] / 255, BLUE[1] / 255, BLUE[2] / 255]


def add_geom(scene, gtype, size, pos, rgba):
    if scene.ngeom >= scene.maxgeom:
        return None
    g = scene.geoms[scene.ngeom]
    mujoco.mjv_initGeom(
        g,
        gtype,
        np.asarray(size, float),
        np.asarray(pos, float),
        np.eye(3).flatten(),
        np.asarray(rgba, np.float32),
    )
    scene.ngeom += 1
    return g


POSE_EE = []
if "repeatability" in SUITES:
    for p in cfg["poses"]:
        data.qpos[:] = pose(p)
        mujoco.mj_kinematics(model, data)
        POSE_EE.append(ee_pos().copy())
POSE_EE = np.array(POSE_EE)
POSE_EE2 = []
if EE2_NAME and "repeatability" in SUITES:
    for p in cfg["poses"]:
        data.qpos[:] = pose(p)
        mujoco.mj_kinematics(model, data)
        POSE_EE2.append(data.site_xpos[ee2_id].copy())
POSE_EE2 = np.array(POSE_EE2)
PURPLE_RGBA = [PURPLE[0] / 255, PURPLE[1] / 255, PURPLE[2] / 255]


def render_arm(i, t_sec):
    data.qpos[:] = QPOS[i]
    mujoco.mj_kinematics(model, data)
    cam.azimuth = cfg["camera"]["azimuth"] + 10 * math.sin(t_sec * 0.35)
    renderer.update_scene(data, cam)
    scene = renderer.scene
    if phase_at(i) == "repeatability":
        for p in POSE_EE:
            add_geom(
                scene, mujoco.mjtGeom.mjGEOM_SPHERE, [cfg["marker"], 0, 0], p, [*TRAIL_RGBA, 0.4]
            )
        for p in POSE_EE2:
            add_geom(
                scene, mujoco.mjtGeom.mjGEOM_SPHERE, [cfg["marker"], 0, 0], p, [*PURPLE_RGBA, 0.4]
            )
    trail = list(range(max(0, i - TRAIL_N), i + 1, TRAIL_STRIDE))
    paths = [(EE, 0.9, TRAIL_RGBA)] + [(p, 0.5, TRAIL_RGBA) for p in EE_EXTRA]
    if EE2 is not None:
        paths.append((EE2, 0.9, PURPLE_RGBA))
    for path, alpha, rgb in paths:
        for a, b in zip(trail[:-1], trail[1:], strict=False):
            age = (i - b) / TRAIL_N
            g = add_geom(
                scene,
                mujoco.mjtGeom.mjGEOM_CAPSULE,
                [0, 0, 0],
                [0, 0, 0],
                [*rgb, alpha * (1 - age)],
            )
            if g is not None:
                mujoco.mjv_connector(
                    g, mujoco.mjtGeom.mjGEOM_CAPSULE, cfg["trail"], path[a], path[b]
                )
    img = renderer.render()
    return cv2.resize(img, (VW, VH), interpolation=cv2.INTER_AREA)


# ---------------------------------------------------------------- 2D UI
SANS, SANS_MED, SANS_SEMI = "Geist", "Geist Medium", "Geist SemiBold"
MONO, MONO_MED = "Geist Mono", "Geist Mono Medium"
RX, RW = 492, 452
META = (RX, 60, RW, 84)
STEPS = (RX, 156, RW, 36 * 4)
CHART = (RX, 312, RW, 212)


def text(ctx, x, y, s, rgb, size, family=SANS, align="left", alpha=1.0):
    ctx.select_font_face(family)
    ctx.set_font_size(size)
    w = ctx.text_extents(s)[4]
    if align == "right":
        x -= w
    elif align == "center":
        x -= w / 2
    ctx.set_source_rgba(*c(rgb, alpha))
    ctx.move_to(x, y)
    ctx.show_text(s)
    ctx.new_path()
    return w


def width(ctx, s, size, family=SANS):
    ctx.select_font_face(family)
    ctx.set_font_size(size)
    return ctx.text_extents(s)[4]


def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


def fill(ctx, rgb, a=1.0):
    ctx.set_source_rgba(*c(rgb, a))
    ctx.fill()


def stroke(ctx, rgb, w=1.0, a=1.0):
    ctx.set_source_rgba(*c(rgb, a))
    ctx.set_line_width(w)
    ctx.stroke()


def dot(ctx, x, y, r, rgb, a=1.0):
    ctx.new_path()
    ctx.arc(x, y, r, 0, 2 * math.pi)
    fill(ctx, rgb, a)


def card(ctx, x, y, w, h, r=12):
    rrect(ctx, x, y, w, h, r)
    fill(ctx, CARD)
    rrect(ctx, x + 0.5, y + 0.5, w - 1, h - 1, r)
    stroke(ctx, BORDER)


def hline(ctx, x0, x1, y, rgb=DIVIDER):
    ctx.new_path()
    ctx.move_to(x0, y + 0.5)
    ctx.line_to(x1, y + 0.5)
    stroke(ctx, rgb)


def badge(ctx, x, y, label, rgb=SEC):
    w = width(ctx, label, 11.5, SANS_MED) + 16
    rrect(ctx, x, y, w, 22, 6)
    fill(ctx, (0x1A, 0x1A, 0x1A))
    rrect(ctx, x + 0.5, y + 0.5, w - 1, 21, 6)
    stroke(ctx, (0x2E, 0x2E, 0x2E))
    text(ctx, x + 8, y + 15, label, rgb, 11.5, SANS_MED)
    return w


def icon_done(ctx, x, y):
    dot(ctx, x, y, 8, BLUE_SOLID)
    ctx.new_path()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.move_to(x - 3.4, y + 0.2)
    ctx.line_to(x - 0.9, y + 2.7)
    ctx.line_to(x + 3.6, y - 2.5)
    stroke(ctx, TEXT, 1.8)


def icon_running(ctx, x, y, t_sec):
    ctx.new_path()
    ctx.arc(x, y, 7, 0, 2 * math.pi)
    stroke(ctx, (0x33, 0x33, 0x33), 2)
    a = t_sec * 7
    ctx.new_path()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.arc(x, y, 7, a, a + 1.7)
    stroke(ctx, TEXT, 2)


def icon_pending(ctx, x, y):
    ctx.new_path()
    ctx.set_dash([2, 2.4])
    ctx.arc(x, y, 7, 0, 2 * math.pi)
    stroke(ctx, TER, 1.3)
    ctx.set_dash([])


def polyline(ctx, xs, ys, rgb, w, alpha=1.0, dash=None):
    if len(xs) < 2:
        return
    ctx.new_path()
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_dash(dash or [])
    ctx.move_to(xs[0], ys[0])
    for x, y in zip(xs[1:], ys[1:], strict=False):
        ctx.line_to(x, y)
    stroke(ctx, rgb, w, alpha)
    ctx.set_dash([])


def area(ctx, xs, ys, y_base, top_y):
    if len(xs) < 2:
        return
    ctx.new_path()
    ctx.move_to(xs[0], y_base)
    for x, y in zip(xs, ys, strict=False):
        ctx.line_to(x, y)
    ctx.line_to(xs[-1], y_base)
    ctx.close_path()
    grad = cairo.LinearGradient(0, top_y, 0, y_base)
    grad.add_color_stop_rgba(0, *c(BLUE, 0.22))
    grad.add_color_stop_rgba(1, *c(BLUE, 0.0))
    ctx.set_source(grad)
    ctx.fill()


def grid(ctx, px, py, pw, ph, labels=None):
    for k in range(4):
        gy = py + ph * k / 3
        ctx.new_path()
        ctx.set_dash([3, 3])
        ctx.move_to(px, gy + 0.5)
        ctx.line_to(px + pw, gy + 0.5)
        stroke(ctx, DIVIDER)
        ctx.set_dash([])
        if labels:
            text(ctx, px - 8, gy + 4, labels[k], TER, 10.5, MONO, align="right")


def legend(ctx, x_right, y, items):
    x = x_right
    for label, rgb, dashed in reversed(items):
        w = width(ctx, label, 11.5, SANS)
        x -= w
        text(ctx, x, y, label, SEC, 11.5)
        x -= 20
        ctx.new_path()
        ctx.set_dash([3, 2.5] if dashed else [])
        ctx.move_to(x, y - 4)
        ctx.line_to(x + 14, y - 4)
        stroke(ctx, rgb, 2)
        ctx.set_dash([])
        x -= 14


def short(name):
    return name.removeprefix("openarm_").removesuffix("_joint")


CMD = f"shakedown run --robot {ROBOT} --sim"


def chart_header(ctx, title, right_items=None, right_text=None):
    x, y, w, _h = CHART
    text(ctx, x + 16, y + 25, title, TEXT, 12.5, MONO_MED)
    if right_items:
        legend(ctx, x + w - 16, y + 25, right_items)
    if right_text:
        text(ctx, x + w - 16, y + 25, right_text, SEC, 11.5, MONO, align="right")
    hline(ctx, x, x + w, y + 40)


def series_chart(ctx, i, start, adr, window, y_lo, y_hi, title, mirror=None):
    x, y, w, h = CHART
    if mirror:
        items = [
            ("command", (0x5E, 0x5E, 0x5E), True),
            ("right", BLUE, False),
            ("left", PURPLE, False),
        ]
    else:
        items = [("command", (0x5E, 0x5E, 0x5E), True), ("measured", BLUE, False)]
    chart_header(ctx, title, items)
    px, py, pw, ph = x + 52, y + 58, w - 68, h - 92
    labels = [f"{math.degrees(v):.0f}°" for v in np.linspace(y_hi, y_lo, 4)]
    grid(ctx, px, py, pw, ph, labels)
    t_right = max(i * DT, start * DT + window)  # grow from the left, then scroll
    i0 = max(start, i - int(window / DT))
    sl = slice(i0, i + 1, max(1, int(0.01 / DT)))
    to_x = lambda tt: px + (tt - (t_right - window)) / window * pw  # noqa: E731
    to_y = lambda v: py + ph - (v - y_lo) / (y_hi - y_lo) * ph  # noqa: E731
    xs = [to_x(tt) for tt in TIME[sl]]
    ys = [to_y(v) for v in QPOS[sl, adr]]
    area(ctx, xs, ys, py + ph, py)
    polyline(ctx, xs, [to_y(v) for v in REF[sl, adr]], (0x5E, 0x5E, 0x5E), 1.5, 1.0, [4, 4])
    polyline(ctx, xs, ys, BLUE, 2.6 if mirror else 2)
    if xs:
        dot(ctx, xs[-1], ys[-1], 6, BLUE, 0.25)
        dot(ctx, xs[-1], ys[-1], 3, BLUE)
    if mirror:  # second arm, mapped onto the first arm's frame; drawn on top so both stay visible
        adr_b, sign = mirror
        ys_b = [to_y(S[adr] + sign * (v - S[adr_b])) for v in QPOS[sl, adr_b]]
        polyline(ctx, xs, ys_b, PURPLE, 1.3)
        if xs:
            dot(ctx, xs[-1], ys_b[-1], 2, PURPLE)


def repeat_chart(ctx, i):
    x, y, w, h = CHART
    done = sum(1 for vi, _ in visits if vi <= i)
    chart_header(ctx, "repeatability · top view", right_text=f"{done}/{len(visits)} visits")
    cx, cy = x + w / 2, y + 40 + (h - 40) / 2
    allp = np.vstack([POSE_EE] + ([POSE_EE2] if len(POSE_EE2) else []))
    span = np.maximum(np.ptp(allp[:, :2], axis=0), 1e-3)
    scale = min(0.78 * w / span[1], 0.5 * (h - 60) / span[0])
    center = (allp[:, :2].min(0) + allp[:, :2].max(0)) / 2
    to_xy = lambda p: (cx - (p[1] - center[1]) * scale, cy - (p[0] - center[0]) * scale)  # noqa: E731
    sets = [(EE, POSE_EE, BLUE)] + ([(EE2, POSE_EE2, PURPLE)] if EE2 is not None else [])
    for path, targets, color in sets:
        pts = [to_xy(p) for p in path[phase_start["repeatability"] : i + 1 : TRAIL_STRIDE, :2]]
        if len(pts) > 1:
            polyline(ctx, [p[0] for p in pts], [p[1] for p in pts], (0x44, 0x44, 0x44), 1.2)
        for k, p in enumerate(targets):
            X, Y = to_xy(p[:2])
            ctx.new_path()
            ctx.arc(X, Y, 10, 0, 2 * math.pi)
            stroke(ctx, (0x3A, 0x3A, 0x3A), 1.2)
            text(ctx, X + 15, Y + 4, f"P{k + 1}", TER, 10.5, MONO)
        for vi, _p in visits:
            if vi <= i:
                X, Y = to_xy(path[vi - 1, :2])
                dot(ctx, X, Y, 6, color, 0.25)
                dot(ctx, X, Y, 3.2, color)
        X, Y = to_xy(path[i, :2])
        dot(ctx, X, Y, 3, TEXT)
    if EE2 is not None:
        legend(
            ctx, x + w - 16, y + h - 12, [("right arm", BLUE, False), ("left arm", PURPLE, False)]
        )


def latency_chart(ctx, i):
    x, y, w, h = CHART
    label = cfg["steps"].get("label", short(cfg["steps"]["joint"]))
    if sa2 is not None:
        items = [("right", BLUE, False), ("left", PURPLE, False), ("90%", GREEN, True)]
    else:
        items = [("target", (0x5E, 0x5E, 0x5E), True), ("90%", GREEN, True)]
    chart_header(ctx, f"latency · {label} step response", items)
    px, py, pw, ph = x + 52, y + 58, w - 68, h - 86
    to_y = lambda v: py + ph - (v * 0.78 + 0.05) * ph  # noqa: E731
    grid(ctx, px, py, pw, ph, ["", "", "", ""])
    win = 0.3
    to_x = lambda tt: px + tt / win * pw  # noqa: E731
    polyline(ctx, [px, px + pw], [to_y(1), to_y(1)], (0x5E, 0x5E, 0x5E), 1.5, 1.0, [4, 4])
    polyline(ctx, [px, px + pw], [to_y(0.9), to_y(0.9)], GREEN, 1.2, 0.8, [2, 3])
    text(ctx, px - 8, to_y(1) + 4, "100%", TER, 10.5, MONO, align="right")
    text(ctx, px - 8, to_y(0) + 4, "0%", TER, 10.5, MONO, align="right")
    for k, tick in enumerate(["0", "100", "200", "300 ms"]):
        text(
            ctx,
            px + pw * k / 3,
            py + ph + 16,
            tick,
            TER,
            10.5,
            MONO,
            align="center" if 0 < k < 3 else ("left" if k == 0 else "right"),
        )
    stride = max(1, int(0.002 / DT))
    for si in idx("step"):
        if si > i:
            break
        end = min(i, si + int(win / DT))
        current = end == i
        for adr, color in [(sa, BLUE)] + ([(sa2, PURPLE)] if sa2 is not None else []):
            q0, target = QPOS[si, adr], REF[si, adr]
            seg = (QPOS[si : end + 1 : stride, adr] - q0) / (target - q0)
            tt = np.arange(len(seg)) * stride * DT
            polyline(
                ctx,
                [to_x(v) for v in tt],
                [to_y(v) for v in seg],
                color,
                2 if current else 1.4,
                1.0 if current else 0.35,
            )


def hand_chart(ctx, i):
    x, y, w, h = CHART
    gr = cfg["grasp"]
    done = sum(1 for k in idx("grasp_closed") if k <= i)
    chart_header(ctx, "hand · grasp cycles", right_text=f"{done}/{gr['cycles']} grasps")
    px, py, pw, ph = x + 24, y + 56, w - 48, h - 92
    open_q, closed_q = pose(gr["open"]), pose(gr["closed"])
    slot = pw / len(gr["fingers"])
    for k, (fname, fid) in enumerate(gr["fingers"]):
        adrs = [joint_qadr(model, f"right_finger{fid}_joint{m}") for m in (1, 3, 4)]
        span = closed_q[adrs] - open_q[adrs]
        meas = float(np.clip(np.mean((QPOS[i, adrs] - open_q[adrs]) / span), 0, 1.05))
        cmdv = float(np.clip(np.mean((REF[i, adrs] - open_q[adrs]) / span), 0, 1.05))
        bx, bw = px + k * slot + slot * 0.32, slot * 0.36
        rrect(ctx, bx, py, bw, ph, 6)
        fill(ctx, (0x14, 0x14, 0x14))
        bh = max(8.0, ph * meas)
        rrect(ctx, bx, py + ph - bh, bw, bh, 6)
        grad = cairo.LinearGradient(0, py + ph - bh, 0, py + ph)
        grad.add_color_stop_rgba(0, *c(BLUE, 1.0))
        grad.add_color_stop_rgba(1, *c(BLUE_SOLID, 0.7))
        ctx.set_source(grad)
        ctx.fill()
        cy = py + ph - ph * cmdv
        ctx.new_path()
        ctx.move_to(bx - 5, cy)
        ctx.line_to(bx + bw + 5, cy)
        stroke(ctx, TEXT, 1.6)
        text(ctx, bx + bw / 2, py + ph + 18, fname, SEC, 11.5, SANS, align="center")


def summary_card(ctx, a):
    x, y, w, h = CHART
    n = len(SUITES)
    dot(ctx, x + 22, y + 30, 4.5, GREEN, a)
    text(ctx, x + 34, y + 35, "Completed", GREEN, 12.5, SANS_MED, alpha=a)
    text(ctx, x + 16, y + 68, f"{n} / {n} suites completed", TEXT, 22, SANS_SEMI, alpha=a)
    text(ctx, x + 16, y + 90, f"Report written for the simulated {cfg['name']}.", SEC, 13, alpha=a)
    hline(ctx, x, x + w, y + 106)
    for row, (label, path) in enumerate(
        [
            ("Report", f"shakedown-report/{ROBOT}-sim.html"),
            ("Data", f"shakedown-report/{ROBOT}-sim.json"),
        ]
    ):
        ry = y + 130 + 22 * row
        text(ctx, x + 16, ry, label, TER, 12, SANS, alpha=a)
        text(ctx, x + 76, ry, path, TEXT, 12, MONO, alpha=a)
    by = y + h - 44
    rrect(ctx, x + 16, by, 112, 30, 6)
    fill(ctx, TEXT, a)
    text(ctx, x + 72, by + 19.5, "Open report", BG, 12.5, SANS_MED, align="center", alpha=a)
    rrect(ctx, x + 136.5, by + 0.5, 92, 29, 6)
    stroke(ctx, (0x33, 0x33, 0x33), 1, a)
    text(ctx, x + 182.5, by + 19.5, "View data", TEXT, 12.5, SANS_MED, align="center", alpha=a)
    text(
        ctx,
        x + w - 16,
        by + 19.5,
        "Simulation, not hardware",
        TER,
        11,
        SANS,
        align="right",
        alpha=a,
    )


def logo_mark(ctx, x, y, s):
    rrect(ctx, x, y, s, s, s * 0.24)
    fill(ctx, TEXT)
    ctx.new_path()
    for k in range(41):
        t = k / 40
        px = x + s * (0.18 + 0.62 * t)
        py = y + s * 0.5 - s * 0.26 * math.exp(-3.2 * t) * math.sin(2 * math.pi * 4.5 * t)
        ctx.move_to(px, py) if k == 0 else ctx.line_to(px, py)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    stroke(ctx, BG, 1.8)


def slash(ctx, x):
    ctx.new_path()
    ctx.move_to(x + 6, 15)
    ctx.line_to(x, 31)
    stroke(ctx, (0x3A, 0x3A, 0x3A), 1.2)
    return 18


def status_of(i):
    if i < phase_start[SUITES[0]]:
        return "Queued", TER
    if i < phase_start["done"]:
        return "Running", AMBER
    return "Completed", GREEN


def draw_ui(ctx, i, t_sec):
    ph = phase_at(i)
    total = phase_start["done"]
    elapsed = min(i, total) * DT

    # top bar
    logo_mark(ctx, 18, 12, 22)
    x = 52
    x += slash(ctx, x)
    x += text(ctx, x, 27, "pulsar-robotics", SEC, 13.5, SANS_MED) + 10
    x += slash(ctx, x)
    x += text(ctx, x, 27, "shakedown", SEC, 13.5, SANS_MED) + 10
    x += slash(ctx, x)
    x += text(ctx, x, 27, ROBOT, TEXT, 13.5, SANS_MED) + 10
    x += badge(ctx, x, 11, "Simulation") + 6
    if MIRROR:
        badge(ctx, x, 11, "Bimanual")
    rx = W - 18
    for label in ("Changelog", "Docs"):
        rx -= text(ctx, rx, 27, label, SEC, 13, SANS, align="right") + 20
    hline(ctx, 0, W, 43, (0x1F, 0x1F, 0x1F))

    # 3D viewport card
    rrect(ctx, VX + 0.5, VY + 0.5, VW - 1, VH - 1, 12)
    stroke(ctx, BORDER)
    badge(ctx, VX + 12, VY + 12, f"{cfg['name']} · MuJoCo")
    if phase_start[SUITES[0]] <= i < total:
        speed_label = f"{SPEED:g}× speed"
        bw = width(ctx, speed_label, 11.5, SANS_MED) + 16
        badge(ctx, VX + VW - 12 - bw, VY + 12, speed_label)

    # meta card: command + status
    x, y, w, h = META
    card(ctx, x, y, w, h)
    typed = min(len(CMD), int(max(0.0, t_sec - 0.15) * 30))
    tx = x + 16 + text(ctx, x + 16, y + 26, "$ ", TER, 13, MONO)
    text(ctx, tx, y + 26, CMD[:typed], TEXT, 13, MONO)
    if typed < len(CMD) or int(t_sec * 2.5) % 2 == 0:
        cw = width(ctx, CMD[:typed], 13, MONO) if typed else 0
        ctx.rectangle(tx + cw + 2, y + 14, 7, 15)
        fill(ctx, TEXT, 0.8)
    hline(ctx, x, x + w, y + 40)
    status, scolor = status_of(i)
    cols = [
        ("Robot", cfg["name"]),
        ("Status", status),
        ("Duration", f"{elapsed:.1f}s"),
        ("Target", f"{n_tested} {unit}"),
    ]
    colw = (w - 32) / 4
    for k, (label, value) in enumerate(cols):
        cx = x + 16 + k * colw
        text(ctx, cx, y + 58, label, TER, 11, SANS)
        if label == "Status":
            dot(ctx, cx + 4, y + 72, 4, scolor)
            text(ctx, cx + 14, y + 76, value, TEXT, 12.5, SANS_MED)
        else:
            text(ctx, cx, y + 76, value, TEXT, 12.5, SANS_MED)

    # steps card
    x, y, w, h = STEPS
    card(ctx, x, y, w, h)
    for k, name in enumerate(SUITES):
        ry = y + 36 * k
        if k:
            hline(ctx, x, x + w, ry)
        start, end = phase_start[name], phase_end[name]
        state = "done" if i >= end else "running" if i >= start else "pending"
        cy = ry + 18
        if state == "running":
            rrect(ctx, x + 1, ry + 1, w - 2, 34, 11 if k in (0, len(SUITES) - 1) else 0)
            fill(ctx, (0x11, 0x11, 0x11))
        text(ctx, x + 14, cy + 4.5, "›", TER, 14, SANS)
        if state == "done":
            icon_done(ctx, x + 36, cy)
        elif state == "running":
            icon_running(ctx, x + 36, cy, t_sec)
        else:
            icon_pending(ctx, x + 36, cy)
        text(ctx, x + 54, cy + 4.5, name, TEXT if state != "pending" else TER, 13, SANS_MED)
        dur = (min(i, end) - start) * DT if state != "pending" else None
        if dur is not None:
            text(ctx, x + w - 14, cy + 4.5, f"{dur:.1f}s", TER, 12, MONO, align="right")
        if state == "done":
            a = min(1.0, (i - end) * DT / 0.35)
            text(ctx, x + w - 62, cy + 4.5, SUMMARY[name], SEC, 12, MONO, align="right", alpha=a)

    # chart card
    x, y, w, h = CHART
    card(ctx, x, y, w, h)
    if ph == "intro":
        text(
            ctx,
            x + w / 2,
            y + h / 2 + 4,
            "Waiting for the first suite…",
            TER,
            12.5,
            SANS,
            align="center",
        )
    elif ph == "joint_health":
        g = max(k for k, s in enumerate(groups) if s <= i)
        label, joints = cfg["sweep"][g]
        first = next(iter(joints))
        adr = joint_qadr(model, first)
        lo, hi = S[adr] + joints[first][0], S[adr] + joints[first][1]
        pad = 0.15 * (hi - lo)
        series_chart(
            ctx,
            i,
            groups[g],
            adr,
            2.0,
            lo - pad,
            hi + pad,
            f"joint_health · {label}",
            mirror=mirror_of(first),
        )
        for k in range(n_groups):
            color = BLUE if k < g else TEXT if k == g else (0x33, 0x33, 0x33)
            dot(ctx, x + w / 2 + (k - (n_groups - 1) / 2) * 12, y + h - 13, 2.8, color)
    elif ph == "repeatability":
        repeat_chart(ctx, i)
    elif ph == "tracking":
        ch = cfg["chirp"]
        label = ch.get("label", short(ch["joint"]))
        series_chart(
            ctx,
            i,
            phase_start["tracking"],
            ca,
            2.6,
            S[ca] - 1.33 * ch["amp"],
            S[ca] + 1.33 * ch["amp"],
            f"tracking · {label} chirp",
            mirror=mirror_of(ch["joint"]),
        )
    elif ph == "latency":
        latency_chart(ctx, i)
    elif ph == "hand":
        hand_chart(ctx, i)
    elif ph == "done":
        summary_card(ctx, min(1.0, (i - phase_start["done"]) * DT / 0.4))


# ---------------------------------------------------------------- minimal CLI view
TX, TY, TW, TH = 40, 34, 880, 472  # terminal window
LINE = 26


def cli_check(ctx, x, y):
    """A check mark on the text baseline (the mono font has no glyph for it)."""
    ctx.new_path()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.move_to(x + 1, y - 5)
    ctx.line_to(x + 4.5, y - 1.5)
    ctx.line_to(x + 11, y - 10)
    stroke(ctx, GREEN, 2)


def cli_spinner(ctx, x, y, t_sec):
    ctx.new_path()
    ctx.arc(x + 6, y - 5, 5.5, 0, 2 * math.pi)
    stroke(ctx, (0x3A, 0x3C, 0x42), 1.8)
    a = t_sec * 8
    ctx.new_path()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.arc(x + 6, y - 5, 5.5, a, a + 1.8)
    stroke(ctx, AMBER, 1.8)


def suite_detail(name, i):
    """Short live detail for the running suite, from the same events as the window view."""
    start, end = phase_start[name], phase_end[name]
    if name == "joint_health":
        g = max(k for k, s in enumerate(groups) if s <= i)
        return cfg["sweep"][g][0], (
            g + (i - groups[g]) / max(1, ((groups + [end])[g + 1] - groups[g]))
        ) / n_groups
    if name == "repeatability":
        done = sum(1 for vi, _ in visits if vi <= i)
        return f"visit {done}/{len(visits)}", (i - start) / (end - start)
    if name == "tracking":
        return f"chirp {min(3.0, (i - start) * DT):.1f}/3.0 s", (i - start) / (end - start)
    if name == "latency":
        done = sum(1 for k in idx("step") if k <= i)
        return f"step {done}/{len(idx('step'))}", (i - start) / (end - start)
    if name == "hand":
        done = sum(1 for k in idx("grasp_closed") if k <= i)
        return f"grasp {done}/{cfg['grasp']['cycles']}", (i - start) / (end - start)
    return "", (i - start) / (end - start)


def draw_cli(ctx, i, t_sec):
    # window
    rrect(ctx, TX, TY, TW, TH, 12)
    fill(ctx, (0x12, 0x13, 0x16))
    rrect(ctx, TX + 0.5, TY + 0.5, TW - 1, TH - 1, 12)
    stroke(ctx, BORDER)
    for k in range(3):
        dot(ctx, TX + 20 + k * 16, TY + 18, 5, (0x3A, 0x3C, 0x42))
    text(ctx, TX + TW / 2, TY + 22.5, "shakedown — terminal", TER, 12, SANS, align="center")
    hline(ctx, TX, TX + TW, TY + 36)
    text(
        ctx,
        W - 40,
        22,
        "simulation · motion at " + f"{SPEED:g}× speed",
        TER,
        11,
        SANS,
        align="right",
    )

    x0, y = TX + 24, TY + 70
    mono = 15
    typed = min(len(CMD), int(max(0.0, t_sec - 0.15) * 30))
    px = x0 + text(ctx, x0, y, "$ ", TER, mono, MONO)
    text(ctx, px, y, CMD[:typed], TEXT, mono, MONO)
    if typed < len(CMD):
        cw = width(ctx, CMD[:typed], mono, MONO)
        ctx.rectangle(px + cw + 2, y - 13, 8, 16)
        fill(ctx, TEXT, 0.8)
        return
    if t_sec < 1.35:
        return
    y += LINE
    head = f"shakedown 0.1 · {cfg['name']}"
    if MIRROR:
        head += " · bimanual (right + left)"
    text(ctx, x0, y, head + " · MuJoCo simulation", TER, mono - 1, MONO)
    y += LINE
    cli_check(ctx, x0, y)
    text(
        ctx,
        x0 + 24,
        y,
        f"profile {ROBOT} · {n_tested} {unit} · safety limits loaded",
        SEC,
        mono - 1,
        MONO,
    )
    y += LINE * 1.5

    name_w = 160
    for name in SUITES:
        start, end = phase_start[name], phase_end[name]
        if i < start:
            break
        if i >= end:
            cli_check(ctx, x0, y)
            text(ctx, x0 + 24, y, name, TEXT, mono, MONO)
            text(ctx, x0 + 24 + name_w, y, SUMMARY[name], SEC, mono - 1, MONO)
            text(
                ctx,
                TX + TW - 24,
                y,
                f"{(end - start) * DT:5.1f}s",
                TER,
                mono - 1,
                MONO,
                align="right",
            )
        else:
            cli_spinner(ctx, x0, y, t_sec)
            text(ctx, x0 + 24, y, name, TEXT, mono, MONO)
            detail, prog = suite_detail(name, i)
            prog = float(np.clip(prog, 0, 1))
            bx, bw = x0 + 24 + name_w, 140
            rrect(ctx, bx, y - 9, bw, 6, 3)
            fill(ctx, (0x2A, 0x2C, 0x31))
            rrect(ctx, bx, y - 9, max(6, bw * prog), 6, 3)
            fill(ctx, BLUE)
            text(ctx, bx + bw + 14, y, detail, SEC, mono - 1, MONO)
            text(
                ctx,
                TX + TW - 24,
                y,
                f"{(i - start) * DT:5.1f}s",
                TER,
                mono - 1,
                MONO,
                align="right",
            )
        y += LINE

    if i >= phase_start["done"]:
        a = min(1.0, (i - phase_start["done"]) * DT / 0.4)
        y += LINE * 0.6
        total = phase_start["done"] * DT
        n = len(SUITES)
        text(ctx, x0, y, f"{n}/{n} suites completed", GREEN, mono, MONO_MED, alpha=a)
        text(
            ctx,
            x0 + width(ctx, f"{n}/{n} suites completed", mono, MONO_MED) + 10,
            y,
            f"in {total:.1f}s",
            SEC,
            mono - 1,
            MONO,
            alpha=a,
        )
        y += LINE
        for label, path in [
            ("report", f"shakedown-report/{ROBOT}-sim.html"),
            ("data", f"shakedown-report/{ROBOT}-sim.json"),
        ]:
            text(ctx, x0, y, label, TER, mono - 1, MONO, alpha=a)
            text(ctx, x0 + 70, y, path, TEXT, mono - 1, MONO, alpha=a)
            y += LINE
        y += LINE * 0.5
        text(
            ctx,
            x0,
            y,
            "Run with --viz to open the full window with the 3D view.",
            TER,
            mono - 1,
            MONO,
            alpha=a,
        )
        y += LINE * 1.5
        px = x0 + text(ctx, x0, y, "$ ", TER, mono, MONO, alpha=a)
        if int(t_sec * 2.5) % 2 == 0:
            ctx.rectangle(px + 2, y - 13, 8, 16)
            fill(ctx, TEXT, 0.8 * a)


def mask_viewport(ctx):
    """Round the corners of the 3D viewport by painting the background outside the card."""
    ctx.new_path()
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    ctx.rectangle(VX - 1, VY - 1, VW + 2, VH + 2)
    rrect(ctx, VX, VY, VW, VH, 12)
    fill(ctx, BG)
    ctx.set_fill_rule(cairo.FILL_RULE_WINDING)


# ---------------------------------------------------------------- frames
schedule = []
t_sim = 0.0
motion0, motion1 = phase_start[SUITES[0]], phase_start["done"]
while t_sim < N * DT - 1e-9:
    i = min(N - 1, int(round(t_sim / DT)))
    schedule.append(i)
    t_sim += (SPEED if motion0 <= i < motion1 else 1.0) / FPS

wanted = None
if os.environ.get("PREVIEW"):  # one frame in the middle of each phase, plus the summary
    marks = [(phase_start[s] + phase_end[s]) // 2 for s in SUITES] + [
        phase_start["done"] + int(1.5 / DT)
    ]
    wanted = {min(range(len(schedule)), key=lambda f: abs(schedule[f] - m)) for m in marks}
os.makedirs(OUT, exist_ok=True)
for f, i in enumerate(schedule):
    if wanted is not None and f not in wanted:
        continue
    t_sec = f / FPS
    frame = np.zeros((H, W, 4), np.uint8)
    frame[:, :, 0], frame[:, :, 1], frame[:, :, 2], frame[:, :, 3] = BG[2], BG[1], BG[0], 255
    if UI == "window":
        frame[VY : VY + VH, VX : VX + VW, :3] = render_arm(i, t_sec)[:, :, ::-1]
    surface = cairo.ImageSurface.create_for_data(
        memoryview(frame.reshape(-1)), cairo.FORMAT_ARGB32, W, H, W * 4
    )
    ctx = cairo.Context(surface)
    if UI == "window":
        mask_viewport(ctx)
        draw_ui(ctx, i, t_sec)
    else:
        draw_cli(ctx, i, t_sec)
    surface.flush()
    cv2.imwrite(os.path.join(OUT, f"f{f:04d}.png"), frame[:, :, :3])
print("frames", len(schedule))
