# Franka FR3 / Panda

<img src="../../media/demo-fr3.gif" alt="Shakedown running in simulation on this robot" width="720">

<sub>MuJoCo simulation at 2× speed. See [how the demos are made](../../scripts/demo/README.md).</sub>

The Franka Research 3 and the older Franka Panda (FER) are 7-DoF arms with torque sensors in every joint and a 1 kHz control interface. With its high-quality sensing, the FR3 serves as a reference robot for calibrating Shakedown's scales.

| | |
|---|---|
| Profile | `fr3` |
| Adapter | `native` via [pylibfranka](https://pypi.org/project/pylibfranka/) |
| Milestone | v0.2 |
| Suites | `joint_health`, `repeatability`, `tracking`, `latency`, `tasks`; opt-in `endurance`, `payload` |

## Setup

1. Install a real-time kernel and enable FCI in Franka Desk, following [Franka's documentation](https://support.franka.de/docs/index.html).
2. Install Shakedown with the Franka extra:
   ```bash
   pip install "robot-shakedown[franka]"
   ```
3. Run, using your robot's IP address:
   ```bash
   shakedown run --robot fr3 --dry-run
   shakedown run --robot fr3
   ```
   Set the IP in the profile's `adapter_config.robot_ip`.

## Notes

- **Torque sensing.** Joint torques make `joint_health` friction profiles and `payload` results the most precise of any supported robot.
- **Franka's own safety stays on.** Reflexes and collision thresholds are left as configured. If a reflex triggers, Shakedown records it and parks the robot.
