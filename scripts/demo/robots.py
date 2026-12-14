"""Per-robot settings for the README demos: model edits, poses, suites and camera."""

import mujoco


def _so101_recolor(spec):
    """Official SO-101 follower look: black printed parts and servos, white fixed jaw."""
    for mat in spec.materials:
        if "sts3215" in mat.name:  # servos
            mat.rgba = [0.06, 0.06, 0.07, 1]
            mat.specular, mat.shininess = 0.4, 0.5
        elif mat.name == "wrist_roll_follower_so101_v1_material":  # fixed jaw
            mat.rgba = [0.92, 0.92, 0.9, 1]
            mat.specular, mat.shininess = 0.3, 0.4
        elif mat.name.endswith("_material"):  # printed parts
            mat.rgba = [0.13, 0.13, 0.14, 1]
            mat.specular, mat.shininess = 0.45, 0.5
    for geom in spec.geoms:  # the wrist camera mount shares the jaw's material but is printed black
        if geom.meshname == "wrist_roll_follower_so101_camera_mount":
            geom.material = "upper_arm_so101_v1_material"


def _openarm_recolor(spec):
    """Official OpenArm look: the model already has black links and silver rings; the base plate
    and bracket are raw aluminum rather than the model's bluish white."""
    for mat in spec.materials:
        if mat.name.startswith("body_link0_") and mat.rgba[2] > 0.9:
            mat.rgba = [0.55, 0.56, 0.58, 1]
            mat.specular, mat.shininess = 0.7, 0.7


def _wuji_recolor(spec):
    """Wuji Hand "Bare" look: black palm, silver finger hardware."""
    for geom in spec.geoms:
        body = geom.parent.name if geom.parent else ""
        if body == "right_palm_link":
            geom.rgba = [0.08, 0.08, 0.09, 1]
        elif body.startswith("right_finger"):
            geom.rgba = [0.74, 0.75, 0.77, 1]


def _fingers(flex1, abd, flex3, flex4, thumb):
    q = {}
    for k in range(2, 6):
        q[f"right_finger{k}_joint1"] = flex1
        q[f"right_finger{k}_joint2"] = abd
        q[f"right_finger{k}_joint3"] = flex3
        q[f"right_finger{k}_joint4"] = flex4
    for m, v in zip(range(1, 5), thumb, strict=True):
        q[f"right_finger1_joint{m}"] = v
    return q


ARM_STEPS = [0.25, -0.5, 0.5, -0.25]

ROBOTS = {
    "so101": {
        "name": "SO-101",
        "unit": "joints",
        "recolor": _so101_recolor,
        "vmax": 3.0,
        "start": {
            "shoulder_pan": 0.0,
            "shoulder_lift": -0.9,
            "elbow_flex": 0.9,
            "wrist_flex": 0.6,
            "wrist_roll": 0.0,
            "gripper": 0.3,
        },
        "sweep": [
            ("shoulder_pan", {"shoulder_pan": (-0.9, 0.9)}),
            ("shoulder_lift", {"shoulder_lift": (-0.5, 0.45)}),
            ("elbow_flex", {"elbow_flex": (-0.55, 0.55)}),
            ("wrist_flex", {"wrist_flex": (-0.7, 0.7)}),
            ("wrist_roll", {"wrist_roll": (-0.9, 0.9)}),
            ("gripper", {"gripper": (-0.25, 0.7)}),
        ],
        "poses": [
            {"shoulder_pan": 0.5, "shoulder_lift": -0.5, "elbow_flex": 0.6, "wrist_flex": 0.7},
            {"shoulder_pan": -0.5, "shoulder_lift": -0.5, "elbow_flex": 0.6, "wrist_flex": 0.7},
            {"shoulder_pan": 0.0, "shoulder_lift": -0.2, "elbow_flex": 0.2, "wrist_flex": 0.9},
            {"shoulder_pan": 0.35, "shoulder_lift": -1.1, "elbow_flex": 1.3, "wrist_flex": 0.4},
            {"shoulder_pan": -0.35, "shoulder_lift": -1.1, "elbow_flex": 1.3, "wrist_flex": 0.4},
        ],
        "chirp": {"joint": "shoulder_pan", "amp": 0.45, "f0": 0.4, "f1": 1.5},
        "steps": {"joint": "wrist_flex", "steps": ARM_STEPS},
        "ee": ("site", "gripperframe"),
        "camera": {"lookat": [0.15, 0.0, 0.13], "distance": 0.80, "elevation": -20, "azimuth": 146},
        "marker": 0.009,
        "trail": 0.0022,
    },
    "fr3": {
        "name": "Franka FR3",
        "unit": "joints",
        "gravity_comp": True,
        "vmax": 2.4,
        "start": {
            "fr3_joint1": 0.0,
            "fr3_joint2": 0.0,
            "fr3_joint3": 0.0,
            "fr3_joint4": -1.5708,
            "fr3_joint5": 0.0,
            "fr3_joint6": 1.5708,
            "fr3_joint7": -0.7854,
        },
        "sweep": [
            (f"fr3_joint{k}", {f"fr3_joint{k}": r})
            for k, r in zip(
                range(1, 8),
                [
                    (-0.6, 0.6),
                    (-0.45, 0.45),
                    (-0.6, 0.6),
                    (-0.45, 0.45),
                    (-0.7, 0.7),
                    (-0.45, 0.45),
                    (-0.7, 0.7),
                ],
                strict=True,
            )
        ],
        "poses": [
            {"fr3_joint1": 0.5, "fr3_joint2": 0.3, "fr3_joint4": -1.9},
            {"fr3_joint1": -0.5, "fr3_joint2": 0.3, "fr3_joint4": -1.9},
            {"fr3_joint1": 0.0, "fr3_joint2": 0.5, "fr3_joint4": -1.4, "fr3_joint6": 1.9},
            {"fr3_joint1": 0.3, "fr3_joint2": -0.2, "fr3_joint4": -2.2},
            {"fr3_joint1": -0.3, "fr3_joint2": -0.2, "fr3_joint4": -2.2},
        ],
        "chirp": {"joint": "fr3_joint1", "amp": 0.4, "f0": 0.3, "f1": 1.2},
        "steps": {"joint": "fr3_joint6", "steps": [0.2, -0.4, 0.4, -0.2]},
        "ee": ("site", "attachment_site"),
        "camera": {"lookat": [0.3, 0.0, 0.5], "distance": 1.95, "elevation": -16, "azimuth": 146},
        "marker": 0.02,
        "trail": 0.005,
    },
    "openarm": {
        "name": "OpenArm",
        "unit": "joints",
        "recolor": _openarm_recolor,
        "keyframe": "home",
        "bimanual": ("right", "left"),  # both arms in every suite, mirrored
        "gravity_comp": True,
        "vmax": 2.5,
        "start": {},
        "sweep": [
            (f"joint{k}", {f"openarm_right_joint{k}": r})
            for k, r in zip(
                range(1, 8),
                [
                    (-0.6, 0.6),
                    (-0.1, 0.6),
                    (-0.45, 0.7),
                    (-0.6, 0.6),
                    (-0.8, 0.8),
                    (-0.5, 0.5),
                    (-0.8, 0.8),
                ],
                strict=True,
            )
        ],
        "poses": [
            {"openarm_right_joint1": 0.4, "openarm_right_joint4": 1.2},
            {"openarm_right_joint1": -0.4, "openarm_right_joint4": 1.2},
            {"openarm_right_joint1": 0.0, "openarm_right_joint2": 0.3, "openarm_right_joint4": 0.9},
            {"openarm_right_joint1": 0.3, "openarm_right_joint4": 1.9},
            {"openarm_right_joint1": -0.3, "openarm_right_joint4": 1.9},
        ],
        "chirp": {
            "joint": "openarm_right_joint1",
            "amp": 0.4,
            "f0": 0.3,
            "f1": 1.2,
            "label": "joint1",
        },
        "steps": {
            "joint": "openarm_right_joint4",
            "steps": [0.25, -0.5, 0.5, -0.25],
            "label": "joint4",
        },
        "ee": ("site", "right_ee_control_point"),
        "camera": {"lookat": [0.12, 0.0, 0.6], "distance": 1.4, "elevation": -14, "azimuth": 162},
        "marker": 0.02,
        "trail": 0.005,
    },
    "wuji_hand": {
        "name": "Wuji Hand",
        "unit": "fingers",
        "recolor": _wuji_recolor,
        "gravity_comp": True,
        "vmax": 4.0,
        "start": _fingers(0.5, 0.0, 0.3, 0.2, [0.5, 0.3, 0.2, 0.2]),
        "sweep": [
            (
                name,
                {
                    f"right_finger{k}_joint1": (-0.4, 0.9),
                    f"right_finger{k}_joint3": (-0.3, 1.0),
                    f"right_finger{k}_joint4": (-0.2, 1.0),
                },
            )
            for k, name in [(1, "thumb"), (2, "index"), (3, "middle"), (4, "ring"), (5, "little")]
        ],
        "chirp": {
            "joint": "right_finger2_joint1",
            "amp": 0.45,
            "f0": 0.5,
            "f1": 2.0,
            "label": "index",
        },
        "steps": {
            "joint": "right_finger3_joint1",
            "steps": [0.3, -0.6, 0.6, -0.3],
            "label": "middle",
        },
        "grasp": {
            "open": _fingers(0.05, 0.0, 0.0, 0.0, [0.15, 0.0, 0.0, 0.0]),
            "closed": _fingers(1.1, 0.0, 1.0, 0.8, [0.8, 0.4, 0.4, 0.4]),
            "cycles": 3,
            "fingers": [("thumb", 1), ("index", 2), ("middle", 3), ("ring", 4), ("little", 5)],
        },
        "ee": ("body", "right_finger2_link4"),
        "camera": {"lookat": [0.0, 0.02, 0.1], "distance": 0.5, "elevation": -12, "azimuth": 150},
        "marker": 0.006,
        "trail": 0.0012,
    },
}

SUITE_ORDER = {
    "fingers": ["joint_health", "tracking", "latency", "hand"],
    "joints": ["joint_health", "repeatability", "tracking", "latency"],
}


def joint_qadr(model, name):
    return model.jnt_qposadr[mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, name)]
