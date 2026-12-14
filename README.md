<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="media/shakedown-logo-dark.svg">
    <img alt="Shakedown" src="media/shakedown-logo-light.svg" width="372">
  </picture>
</p>

<h3 align="center">Benchmark and stress-test any robot. One command, one score, one report.</h3>

<p align="center">
  <a href="https://github.com/Pulsar-Robotics/shakedown/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/Pulsar-Robotics/shakedown/actions/workflows/ci.yml/badge.svg"></a>
  <a href="https://pypi.org/project/robot-shakedown/"><img alt="PyPI" src="https://img.shields.io/pypi/v/robot-shakedown?color=FF5A1F"></a>
  <a href="https://pypi.org/project/robot-shakedown/"><img alt="Python" src="https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12-blue"></a>
  <a href="LICENSE"><img alt="License" src="https://img.shields.io/badge/license-Apache%202.0-green"></a>
  <img alt="Status" src="https://img.shields.io/badge/status-developer%20preview-blue">
  <a href="https://github.com/Pulsar-Robotics/shakedown/discussions"><img alt="Discussions" src="https://img.shields.io/github/discussions/Pulsar-Robotics/shakedown"></a>
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="#what-it-tests">What it tests</a> ·
  <a href="#supported-robots">Supported robots</a> ·
  <a href="#documentation">Documentation</a> ·
  <a href="CONTRIBUTING.md">Contributing</a>
</p>

<table>
  <tr>
    <td width="33%" align="center">
      <img src="media/embodiment-so101.gif" alt="A simulated SO-101 arm sweeping its joints during a Shakedown run">
      <br/><b>Arm</b> · SO-101<br/><code>--robot so101</code>
    </td>
    <td width="33%" align="center">
      <img src="media/embodiment-wuji_hand.gif" alt="A simulated Wuji Hand flexing its fingers during the Shakedown hand suite">
      <br/><b>Dexterous hand</b> · Wuji Hand<br/><code>--robot wuji_hand</code>
    </td>
    <td width="33%" align="center">
      <img src="media/embodiment-openarm.gif" alt="A simulated bimanual OpenArm moving both arms in mirror during a Shakedown run">
      <br/><b>Bimanual</b> · OpenArm<br/><code>--robot openarm</code>
    </td>
  </tr>
</table>

<table>
  <tr>
    <td width="50%" align="center">
      <img src="media/cli-so101.gif" alt="Shakedown's minimal terminal output: each suite with a progress bar, then its result, then a summary">
      <br/><b>Terminal</b> (default) · works over SSH and in CI<br/><code>shakedown run --robot so101</code>
    </td>
    <td width="50%" align="center">
      <img src="media/demo-so101.gif" alt="Shakedown's full window: 3D view of the robot, suite list, live charts and a summary card">
      <br/><b>Full window</b> · 3D view and live charts<br/><code>shakedown run --robot so101 --viz</code>
    </td>
  </tr>
</table>
<p align="center"><sub>Same command, any embodiment, two ways to watch it. Real MuJoCo simulations: every curve and number is measured from the simulation, and reflects each simulation model rather than the real robot. Robot motion plays at 2× speed. <a href="scripts/demo/">How the demos are made</a>.</sub></p>

> [!NOTE]
> **Developer Preview.** Robot profiles, the test protocol and the simulation demos are available today; runs on real hardware arrive with v0.1. We are calibrating the tests with a small group of early-access labs. [Join the early-access program](https://github.com/Pulsar-Robotics/shakedown/discussions) to get your robot in.

Every robot drifts. Gears wear, screws loosen, a motor runs hot, and the policy you train quietly learns the noise. **Shakedown** catches it in about ten minutes: one command takes an arm, a hand or a humanoid through a standard set of tests, turns the measurements into plain-language diagnostics, and gives you a score you can compare across robots, labs and time.

- **Any robot.** Built on LeRobot, ROS 2 and the manufacturers' SDKs. Bimanual setups test both arms, mirrored.
- **Diagnostics, not just numbers.** *"Joint 3: friction peak near +40°, check horn screw and cable routing."*
- **Simulation first.** Every test runs in MuJoCo, and `--dry-run` previews each motion before the hardware moves.
- **Comparable.** The same protocol on every robot, a history of every run, and a fleet to compare against.

## Quick start

```bash
pip install "robot-shakedown[lerobot]"

shakedown run --robot so101 --sim        # no robot? run every suite in simulation
shakedown run --robot so101 --dry-run    # preview every motion, hardware untouched
shakedown run --robot so101              # test the real robot
shakedown run --robot so101 --viz        # same run, full window with the 3D view
shakedown diff before.json after.json    # did the repair work?
```

Shakedown runs on Linux with Python 3.10+. Each robot's setup is in [Getting started](docs/getting-started.md); read the [safety guide](docs/safety.md) before your first run on real hardware.

## What it tests

| Suite | What the robot does | What is measured | Runs |
|---|---|---|---|
| `joint_health` | Each joint sweeps its full range, then makes small reversals | Range, friction profile, hard spots, encoder jumps, backlash | default |
| `repeatability` | Visits 5 poses about 30 times (method inspired by ISO 9283) | Spread around each pose: encoder-based, or end-effector-based with `--reference camera` | default |
| `tracking` | Follows sine sweeps of increasing speed | Tracking error, lag, speed at which tracking breaks down | default |
| `latency` | Small step commands | Command-to-motion delay, control-loop jitter | default |
| `tasks` | Reaches targets on a printable standard mat | Success rate, time per reach | default |
| `endurance` | Repeats a duty cycle for 15–20 minutes | Temperature rise, position drift, current trend | opt-in |
| `payload` | Holds and moves known weights you attach | Position holding and current under load | opt-in |
| `hand` | Per-finger sweeps and grasp cycles (dexterous hands) | Finger range, tracking, grip effort, tactile sensor health | hands |

Metrics, thresholds and scoring: [Test suites](docs/suites.md) and [Scoring](docs/scoring.md).

## Supported robots

| Robot | Type | Adapter | Milestone |
|---|---|---|---|
| [SO-101](docs/robots/so101.md) | 6-DoF arm | `lerobot` | v0.1 |
| [OpenArm](docs/robots/openarm.md) | 7-DoF arm, bimanual | `lerobot` → `native` | v0.1 |
| [Franka FR3 / Panda](docs/robots/franka.md) | 7-DoF arm | `native` | v0.2 |
| [Unitree G1](docs/robots/unitree-g1.md) | Humanoid, 29 joints on a gantry | `lerobot` | v0.2 |
| Pulsar S1 | Modular humanoid | `native` | v0.2 |
| [Wuji Hand](docs/robots/wuji-hand.md) | 20-DoF dexterous hand | `native` | v0.3 |
| AgileX Piper, Trossen WidowX, UR5e | Arms | `lerobot` / `native` | v0.3 |
| Koch, OMX, LeKiwi | Arms, mobile base | `lerobot` | v0.3 |
| Any URDF / MJCF | Any | `ros2` / `sim` | v0.4 |

## Documentation

- [Getting started](docs/getting-started.md): install, first run, setup per robot
- [How it works](docs/how-it-works.md): what happens during a run, terminal and window interfaces
- [Test suites](docs/suites.md) and [Scoring](docs/scoring.md): what is measured and how it is scored
- [Safety](docs/safety.md): limits, aborts and the checklist for real hardware
- [Command-line reference](docs/cli.md), [Architecture](docs/architecture.md), [Roadmap](docs/roadmap.md)
- [Adding a robot](docs/adding-a-robot.md): most robots only need a profile

## Contributing

Robot profiles, new tests and results from real hardware are the most valuable contributions. Start with [CONTRIBUTING.md](CONTRIBUTING.md); questions go to [Discussions](https://github.com/Pulsar-Robotics/shakedown/discussions), bugs to [Issues](https://github.com/Pulsar-Robotics/shakedown/issues), and safety issues to [SECURITY.md](SECURITY.md).

## License

Apache 2.0. Third-party robot models keep their original licenses, listed in each robot's profile. To cite Shakedown, use GitHub's "Cite this repository" button ([CITATION.cff](CITATION.cff)).

Shakedown builds on the work of [LeRobot](https://github.com/huggingface/lerobot), [MuJoCo](https://github.com/google-deepmind/mujoco), [MuJoCo Menagerie](https://github.com/google-deepmind/mujoco_menagerie), [openarm_mujoco](https://github.com/enactic/openarm_mujoco), [wuji-hand-description](https://github.com/wuji-technology/wuji-hand-description) (the simulation models in the demos), [OpenArm](https://github.com/enactic/openarm), [libfranka](https://github.com/frankarobotics/libfranka), [unitree_sdk2_python](https://github.com/unitreerobotics/unitree_sdk2_python) and [wujihandpy](https://pypi.org/project/wujihandpy/). Thank you to their maintainers.

<p align="center">
  Built and maintained by <a href="https://www.pulsar-robotics.com/">Pulsar Robotics</a>, makers of S1.<br/>
  <sub>Need certified results, fleet history or reports for your customers? Pulsar offers that on top of Shakedown.</sub>
</p>
