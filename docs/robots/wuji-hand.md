# Wuji Hand

<img src="../../media/demo-wuji_hand.gif" alt="Shakedown running in simulation on this robot" width="720">

<sub>MuJoCo simulation at 2× speed. See [how the demos are made](../../scripts/demo/README.md).</sub>

The Wuji Hand is a 20-DoF dexterous hand, with four independently controlled joints per finger, connected over USB.

| | |
|---|---|
| Profile | `wuji_hand` |
| Adapter | `native` via [wujihandpy](https://pypi.org/project/wujihandpy/) |
| Milestone | v0.3 |
| Suites | `joint_health`, `tracking`, `latency`, `hand`; opt-in `endurance` |

## Setup

1. Install the Wuji SDK and set USB permissions as described in its documentation (Linux only).
2. Install Shakedown with the Wuji extra:
   ```bash
   pip install "robot-shakedown[wuji]"
   ```
3. Set `side` (`left` or `right`) in the profile, mount the hand firmly, then run:
   ```bash
   shakedown run --robot wuji_hand --dry-run
   shakedown run --robot wuji_hand
   ```

## Notes

- **Hand suite.** Hands use the `hand` suite instead of arm repeatability and tasks: range and tracking per finger, grip effort and tactile sensor health.
- **Wear tracking.** With `endurance`, grasp cycles are counted, so wear can be followed over the hand's life.
