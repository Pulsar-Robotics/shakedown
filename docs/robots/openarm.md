# OpenArm

<img src="../../media/demo-openarm.gif" alt="Shakedown running in simulation on this robot" width="720">

<sub>MuJoCo simulation at 2× speed. See [how the demos are made](../../scripts/demo/README.md).</sub>

[OpenArm](https://github.com/enactic/openarm) by Enactic is an open-source, human-scale 7-DoF arm with a parallel gripper, driven by Damiao quasi-direct-drive motors over CAN-FD. It is usually used as a bimanual pair, and Shakedown tests both arms together.

| | |
|---|---|
| Profile | `openarm` |
| Adapter | `lerobot` (v0.1), then `native` via `openarm_can` for 1 kHz suites |
| Milestone | v0.1 |
| Suites | Both arms, mirrored: `joint_health` (14 joints), `repeatability`, `tracking`, `latency`, `tasks`; opt-in `endurance`, `payload` |

## Setup

1. Bring up the CAN interface (`can0`) and check that the arm works with the OpenArm tools.
2. Install Shakedown with the LeRobot extra:
   ```bash
   pip install "robot-shakedown[lerobot]"
   ```
3. Run. Both arms are tested by default; add `--arm right` or `--arm left` to test one:
   ```bash
   shakedown run --robot openarm --dry-run
   shakedown run --robot openarm
   ```

## Notes

- **Both arms, mirrored.** Every suite runs on the two arms at the same time, with mirrored motions. Results are reported per arm, and the score uses the worse one.

- **Backlash without extra hardware.** Each motor has an encoder on the rotor and one on the output, so `joint_health` measures backlash directly from their difference.
- **Backdrivability.** The quasi-direct-drive joints make friction and backdrivability measurements especially informative.
- **OpenArm Cell.** In the standardized OpenArm Cell, results from different labs are directly comparable.
