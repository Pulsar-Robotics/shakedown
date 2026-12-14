# README demos

The GIFs in `media/` are rendered from real MuJoCo simulations by `make_demo.py`. Every curve and metric in them is computed from the simulated joint positions; nothing is drawn by hand. The script also writes the metrics to a JSON file.

| GIF | Robot | Model | Model license |
|---|---|---|---|
| `demo-so101.gif` | SO-101 | `robotstudio_so101` from [MuJoCo Menagerie](https://github.com/google-deepmind/mujoco_menagerie) | Apache 2.0 |
| `demo-fr3.gif` | Franka FR3 | `franka_fr3` from MuJoCo Menagerie | Apache 2.0 |
| `demo-openarm.gif` | OpenArm | `v2/pedestal` from [openarm_mujoco](https://github.com/enactic/openarm_mujoco) | Apache 2.0 |
| `demo-wuji_hand.gif` | Wuji Hand | `mjcf/right.xml` from [wuji-hand-description](https://github.com/wuji-technology/wuji-hand-description) | MIT |

## How the demos are made

- **Scene.** `studio.py` replaces each model's floor, sky and lights with the same studio look, on a charcoal background with a rim light, so dark robots stand out.
- **Colors.** Each robot is shown in its real colors: the SO-101 as in the official follower photo (black printed parts and servos, white fixed jaw), the Wuji Hand in its "Bare" finish (black palm, silver fingers), and OpenArm with its black links and silver rings and a raw-aluminum base. The Franka FR3 keeps the model's own colors.
- **Motions.** `robots.py` defines, per robot, the start pose, the joints swept by `joint_health`, the repeatability poses, the tracking chirp and the latency steps (and grasp cycles for the hand). Moves are minimum-jerk and velocity-limited to realistic joint speeds.
- **Control.** Each model's own position actuators track the commands. For the Franka FR3, OpenArm and the Wuji Hand, the command adds gravity compensation and a velocity feedforward, as their real controllers do; the SO-101's hobby servos get neither.
- **Bimanual.** For OpenArm (`"bimanual"` in `robots.py`), every suite runs on both arms at the same time. The script finds each left joint and the sign that mirrors it from the end-effector Jacobians, then mirrors every motion; charts show the left arm in purple, mapped onto the right arm's frame.
- **Playback.** Motion phases play at 2× speed; the intro and the summary play in real time.

Simulation measures each model and its controllers, not real hardware. Values differ a lot between models because their actuator gains differ: they are not a ranking of the real robots.

## Two interfaces

`make_demo.py` renders the full window by default. Add `--cli` as a last argument to render the minimal terminal view instead (`media/cli-so101.gif`); it uses the same simulation and metrics.

## Regenerate

```bash
pip install mujoco numpy opencv-python-headless cairocffi
# plus the Geist fonts, see the end of this page
git clone --depth 1 https://github.com/google-deepmind/mujoco_menagerie.git
git clone --depth 1 https://github.com/enactic/openarm_mujoco.git
git clone --depth 1 https://github.com/wuji-technology/wuji-hand-description.git

# robot id and model:
#   so101       mujoco_menagerie/robotstudio_so101/scene.xml
#   fr3         mujoco_menagerie/franka_fr3/scene.xml
#   openarm     openarm_mujoco/v2/pedestal/pedestal.xml
#   wuji_hand   wuji-hand-description/mjcf/right.xml
MUJOCO_GL=egl python scripts/demo/make_demo.py so101 \
    mujoco_menagerie/robotstudio_so101/scene.xml frames/ metrics.json

ffmpeg -framerate 15 -i frames/f%04d.png -vf palettegen=max_colors=128 palette.png
ffmpeg -framerate 15 -i frames/f%04d.png -i palette.png \
    -lavfi paletteuse=dither=bayer:bayer_scale=3 -loop 0 media/demo-so101.gif
```

The gallery GIFs use `fps=12` and 96 colors to keep them light. The `embodiment-*.gif` files at the top of the README are the same frames cropped to the 3D view (`crop=460:464:16:60`). Set `PREVIEW=1` to render only one frame per phase.

The UI uses [Geist and Geist Mono](https://github.com/vercel/geist-font) (SIL Open Font License); install them locally before rendering, for example with `npm pack geist` and copying the `.ttf` files to `~/.fonts`.
