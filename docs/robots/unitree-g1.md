# Unitree G1

The Unitree G1 is a humanoid robot, supported by LeRobot in its 23- and 29-DoF variants.

| | |
|---|---|
| Profile | `unitree_g1` |
| Adapter | `lerobot`, with `unitree_sdk2_python` |
| Milestone | v0.2 (full body on a gantry) |
| Suites | `joint_health` on all 29 joints (legs, waist, arms), `repeatability` of whole-body poses, `tracking` on the waist, `latency` on the knees; opt-in `endurance` |

> [!WARNING]
> Run with the robot hanging from a gantry, feet off the ground. A `--dry-run` is required before the first run.

## Setup

1. Install [`unitree_sdk2_python`](https://github.com/unitreerobotics/unitree_sdk2_python) from source.
2. Install Shakedown with the LeRobot extra:
   ```bash
   pip install "robot-shakedown[lerobot]"
   ```
3. Set your variant (`29dof` or `23dof`) in the profile, then run:
   ```bash
   shakedown run --robot unitree_g1 --dry-run
   shakedown run --robot unitree_g1
   ```

## Notes

- **Legs.** On the gantry, hips, knees and ankles are tested like any other joint. Balance, walking and getting-up suites are on the roadmap.
- **Hands.** Dexterous hands mounted on the G1 will be tested with the `hand` suite once their profiles exist.
