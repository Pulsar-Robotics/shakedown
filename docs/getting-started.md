# Getting started

## Requirements

- Linux (Ubuntu 22.04 or 24.04) with Python 3.10 or newer
- For simulation only, macOS also works
- For real hardware, the robot's own setup must already work: calibrated, connected and controllable with its usual tools

## Install

```bash
pip install robot-shakedown
```

Then add the extra for your robot:

| Robot | Install | Extra setup |
|---|---|---|
| SO-101, Koch, OMX, LeKiwi | `pip install "robot-shakedown[lerobot]"` | LeRobot calibration done |
| OpenArm | `pip install "robot-shakedown[lerobot]"` | CAN interface up (`can0`) |
| Unitree G1 | `pip install "robot-shakedown[lerobot]"` | `unitree_sdk2_python` installed from source |
| Franka FR3 / Panda | `pip install "robot-shakedown[franka]"` | Real-time kernel, FCI enabled in Desk |
| Wuji Hand | `pip install "robot-shakedown[wuji]"` | USB permissions set |

Check that Shakedown sees your robot's profile:

```bash
shakedown robots
```

## First run in simulation

```bash
shakedown run --robot so101 --sim
```

This runs the default suites against the robot's simulation model, in a few minutes, with no hardware. Use it to learn what the run looks like and what the report contains.

## First run on real hardware

1. Read the [safety guide](safety.md).
2. Preview every motion:
   ```bash
   shakedown run --robot so101 --dry-run
   ```
3. Clear the workspace, keep the emergency stop within reach, and run:
   ```bash
   shakedown run --robot so101
   ```
4. Open the HTML report printed at the end. To watch the run in a window with a 3D view of the robot, add `--viz`.

## Next steps

- Measure true end-effector repeatability with a camera: `--reference camera` (see [Test suites](suites.md#repeatability))
- Track wear over time: run regularly and compare runs with `shakedown diff`
- Gate a CI pipeline on simulation results: `--sim --min-score <n>`
