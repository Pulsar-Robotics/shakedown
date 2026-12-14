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
  <a href="docs/getting-started.md">Getting started</a> ·
  <a href="docs/how-it-works.md">How it works</a> ·
  <a href="#supported-robots">Supported robots</a> ·
  <a href="docs/adding-a-robot.md">Add a robot</a> ·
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

---

**Shakedown** is an open-source health check and stress test for robots: OCCT or Geekbench, but for robot arms, hands and humanoids. It takes your robot through a standard set of tests (joints, precision, tracking, latency, heat, real tasks), turns the measurements into plain-language diagnostics, and gives you a score you can compare across robots, labs and time.

```bash
pip install "robot-shakedown[lerobot]"
shakedown run --robot so101
```

> [!NOTE]
> **Developer Preview.** Robot profiles, the test protocol and the simulation demos are available today; runs on real hardware arrive with v0.1. We are working with a small group of early-access labs to calibrate the tests on real robots. Want yours in? [Join the early-access program](https://github.com/Pulsar-Robotics/shakedown/discussions), and follow the [roadmap](#roadmap) and the [changelog](CHANGELOG.md).

## Contents

- [Why Shakedown](#why-shakedown)
- [Features](#features)
- [Supported robots](#supported-robots)
- [Installation](#installation)
- [Quick start](#quick-start)
- [What happens during a run](#what-happens-during-a-run)
- [Test suites](#test-suites)
- [Architecture](#architecture)
- [Command-line reference](#command-line-reference)
- [Safety](#safety)
- [Leaderboard](#leaderboard)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [Citation](#citation)
- [License and acknowledgments](#license-and-acknowledgments)

## Why Shakedown

There is no standard way to answer simple questions about a robot:

- Did I assemble it correctly?
- Is a motor wearing out, and did that repair actually fix it?
- Is my hardware clean enough to train a policy on, or will its noise end up in my dataset?
- How does my setup compare to other robots of the same model?

Shakedown answers them with the same tests, run the same way, on every robot.

## Features

- **Two interfaces.** Results in your terminal by default, so it runs over SSH and in CI; add `--viz` for a full window with a 3D view of the robot and live charts.
- **One command, any robot.** Built on [LeRobot](https://github.com/huggingface/lerobot), ROS 2 and the manufacturers' own SDKs.
- **Real hardware and simulation.** Every suite also runs in [MuJoCo](https://mujoco.org), so you can try it without a robot and use it in CI.
- **Diagnostics, not just numbers.** *"Joint 3: friction peak near +40°, check horn screw and cable routing"* is more useful than a raw curve.
- **Comparable scores.** Each test declares what it needs (control rate, torque sensing, external reference). If a robot can't provide it, the test is skipped and the report says so. Scores are never mixed across measurement methods.
- **Bimanual-aware.** On two-arm setups, both arms go through every suite, mirrored and at the same time, with results per arm.
- **History.** Every run is compared to the previous one on the same robot, so you can track wear and verify repairs.
- **Safe by default.** Limits from the robot profile are enforced on every command, a dry run in simulation comes first, and the risky suites are opt-in.
- **Open data.** Results are plain JSON, and sharing them on the leaderboard is always opt-in.

## Supported robots

| Robot | Type | Adapter | Simulation | Real hardware | Milestone |
|---|---|---|:---:|:---:|:---:|
| [SO-101](docs/robots/so101.md) | 6-DoF arm | `lerobot` | 🗓️ | 🗓️ | **v0.1** |
| [OpenArm](docs/robots/openarm.md) | 7-DoF arm, bimanual | `lerobot` → `native` | 🗓️ | 🗓️ | **v0.1** |
| [Franka FR3 / Panda](docs/robots/franka.md) | 7-DoF arm | `native` | 🗓️ | 🗓️ | v0.2 |
| [Unitree G1](docs/robots/unitree-g1.md) | Humanoid, 29 joints on a gantry | `lerobot` | 🗓️ | 🗓️ | v0.2 |
| [Wuji Hand](docs/robots/wuji-hand.md) | 20-DoF dexterous hand | `native` | 🗓️ | 🗓️ | v0.3 |
| AgileX Piper, Trossen WidowX, UR5e | Arms | `lerobot` / `native` | 🗓️ | 🗓️ | v0.3 |
| Koch, OMX, LeKiwi | Arms, mobile base | `lerobot` | 🗓️ | 🗓️ | v0.3 |
| Pulsar S1 | Modular humanoid | `native` | 🗓️ | 🗓️ | v0.2 |
| Any URDF / MJCF | — | `ros2` / sim | 🗓️ | — | v0.4 |

✅ supported · 🧪 experimental · 🗓️ planned

<sub>Also simulated: [Franka FR3](docs/robots/franka.md). Your robot next? Most robots only need a [profile](docs/adding-a-robot.md).</sub>


Your robot isn't listed? Most robots only need a [profile](docs/adding-a-robot.md). [Request one](https://github.com/Pulsar-Robotics/shakedown/issues/new?template=robot_request.yml) or open a PR.

## Installation

Shakedown requires **Python 3.10+** and runs on **Linux** (Ubuntu 22.04 / 24.04). macOS is supported for simulation only.

```bash
pip install robot-shakedown                 # core + simulation
pip install "robot-shakedown[lerobot]"      # SO-101, OpenArm, G1, Koch, ...
pip install "robot-shakedown[franka]"       # Franka FR3 / Panda (needs a real-time kernel)
pip install "robot-shakedown[wuji]"         # Wuji Hand
```

Unitree robots also need [`unitree_sdk2_python`](https://github.com/unitreerobotics/unitree_sdk2_python), installed from source. The ROS 2 adapter uses your existing ROS 2 installation (Humble or newer). See [Getting started](docs/getting-started.md) for each robot's setup.

<details>
<summary><b>Install from source</b></summary>

```bash
git clone https://github.com/Pulsar-Robotics/shakedown.git
cd shakedown
pip install -e ".[dev]"
pre-commit install
pytest
```

</details>

## Quick start

```bash
# No robot? Run the whole suite in simulation
shakedown run --robot so101 --sim

# Preview every motion in simulation, then run on the real robot
shakedown run --robot so101 --dry-run
shakedown run --robot so101

# Same run, in the full window with the 3D view
shakedown run --robot so101 --viz

# Before/after a repair
shakedown diff runs/so101-before.json runs/so101-after.json
```

## What happens during a run

```mermaid
flowchart LR
    A[Pre-flight<br/>robot stays still] --> B[Safe start pose]
    B --> C[Test suites]
    C --> D[Park and<br/>torque off]
    D --> E[Analysis<br/>and scoring]
    E --> F[Report<br/>HTML + JSON]
    C -. limit crossed or<br/>Space / Ctrl-C .-> D
```

1. **Pre-flight.** Shakedown finds the robot and reads motor IDs, firmware, voltage, temperatures and calibration. It refuses to move if anything looks wrong, then asks you to confirm the workspace is clear.
2. **Safe start pose.** The robot moves slowly to a common reference pose.
3. **Test suites.** They run one after another, with live progress and warnings in the terminal.
4. **Park.** The robot returns to its rest pose and motor torque is turned off.
5. **Analysis.** Measurements are compared to absolute thresholds for the model and to other robots of the same model, then turned into diagnostics.
6. **Report.** You get an HTML report with plots, a JSON file with raw data, a comparison with your previous run, and an optional leaderboard submission.

A default run takes about 10 minutes; a full run with endurance and payload about 30. Details are in [How it works](docs/how-it-works.md).

## Test suites

| Suite | What the robot does | What is measured | Default |
|---|---|---|:---:|
| `joint_health` | Each joint sweeps its full range, then makes small reversals | Range, friction profile, hard spots, encoder jumps, backlash | ✅ |
| `repeatability` | Visits 5 poses about 30 times (method inspired by ISO 9283) | Spread around each pose: encoder-based, or end-effector-based with `--reference camera` | ✅ |
| `tracking` | Follows sine sweeps of increasing speed | Tracking error, lag, speed at which tracking breaks down | ✅ |
| `latency` | Small step commands | Command-to-motion delay, control-loop jitter | ✅ |
| `tasks` | Reaches targets on a printable standard mat | Success rate, time per reach | ✅ |
| `endurance` | Repeats a duty cycle for 15–20 minutes | Temperature rise, position drift, current trend | opt-in |
| `payload` | Holds and moves known weights you attach | Position holding and current under load | opt-in |
| `hand` | Per-finger sweeps and grasp cycles (dexterous hands) | Finger range, tracking, grip effort, tactile sensor health | hands |

Full definitions, metrics and pass/fail thresholds are in [Test suites](docs/suites.md) and [Scoring](docs/scoring.md).

## Architecture

```mermaid
flowchart TB
    CLI[shakedown CLI] --> Runner
    Profiles[(Robot profiles<br/>YAML)] --> Runner
    Runner --> Suites[Test suites]
    Suites -->|require capabilities| Guard[Safety guard<br/>limits, watchdog, abort]
    Guard --> Adapters
    subgraph Adapters
        LR[lerobot]
        NV[native<br/>pylibfranka, openarm_can,<br/>unitree_sdk2, wujihandpy]
        R2[ros2]
        SIM[sim<br/>MuJoCo]
    end
    Adapters --> HW[(Robot)]
    Runner --> Analysis[Analysis and scoring] --> Report[HTML + JSON report]
```

Every test declares the **capabilities** it needs (for example `control_rate >= 500 Hz`, `joint_torque`, `motor_temperature`). Every adapter declares what it provides. The runner only schedules tests the adapter can support, and the report lists the rest as skipped, with the reason.

| Package | Role |
|---|---|
| `shakedown.cli` | Command-line interface |
| `shakedown.profiles` | Loads and validates robot profiles |
| `shakedown.adapters` | `lerobot`, `native`, `ros2` and `sim` backends |
| `shakedown.suites` | Test definitions and the capabilities each one needs |
| `shakedown.safety` | Limit enforcement, watchdog, abort and park |
| `shakedown.analysis` | Metrics, scoring and diagnostics |
| `shakedown.report` | HTML and JSON output |

## Command-line reference

| Command | Description |
|---|---|
| `shakedown run --robot <id>` | Run the default suites on a robot |
| `shakedown run ... --sim` | Run in simulation |
| `shakedown run ... --viz` | Open the full window (3D view, live charts) instead of the terminal output |
| `shakedown run ... --dry-run` | Preview every motion in simulation, without moving hardware |
| `shakedown run ... --suites a,b` | Run specific suites (`all` includes opt-in suites) |
| `shakedown run ... --arm right` | Bimanual setups: test one arm only (default: both) |
| `shakedown run ... --reference camera` | Measure end-effector repeatability with a camera and a fiducial marker |
| `shakedown run ... --min-score <n>` | Exit with an error if the score is below `n` (for CI) |
| `shakedown diff <a.json> <b.json>` | Compare two runs |
| `shakedown robots` | List available robot profiles |
| `shakedown submit <run.json>` | Share a result on the public leaderboard |

## Safety

> [!WARNING]
> Shakedown moves real hardware, sometimes quickly and under load. Read the [safety guide](docs/safety.md) before your first run on a real robot.

- Clear the workspace and keep people out of reach. Keep the emergency stop within reach; Shakedown never disables it.
- Every command is checked against the limits in the robot profile (position, speed, torque, temperature). A crossed limit aborts the run and parks the robot.
- `--dry-run` previews every motion in simulation first. `endurance` and `payload` are opt-in on real hardware.
- Humanoids are tested joint by joint while hanging from a gantry, feet off the ground. Balance and walking come with the locomotion suites.

To report a safety issue, see [SECURITY.md](SECURITY.md).

## Leaderboard

```bash
shakedown submit shakedown-report/so101-<date>.json
```

Submitting is optional and never automatic. Only the results file is uploaded: no video, no camera images, no identifying information. Results are grouped by robot model and measurement method, so scores are only ever compared like for like.

## Roadmap

- **v0.1:** core runner, safety guard, `lerobot` and `sim` adapters, SO-101 and OpenArm, HTML report
- **v0.2:** `native` adapter, Franka FR3, Unitree G1 (full body on a gantry), Pulsar S1, leaderboard
- **v0.3:** `hand` suite and Wuji Hand, Piper, WidowX, UR5e, Koch, OMX, LeKiwi
- **v0.4:** `ros2` adapter, generic URDF / MJCF support, GitHub Action
- **Later:** locomotion suites (balance, walking, getting up), dexterous manipulation tasks

Progress is tracked in [milestones](https://github.com/Pulsar-Robotics/shakedown/milestones).

## Contributing

The most valuable contributions are **robot profiles** for hardware you own, **new tests** that would have caught a real problem you ran into, and **results**: run Shakedown and tell us when something looks wrong.

Start with [CONTRIBUTING.md](CONTRIBUTING.md). Questions and ideas go to [GitHub Discussions](https://github.com/Pulsar-Robotics/shakedown/discussions), and bugs to [Issues](https://github.com/Pulsar-Robotics/shakedown/issues).

## Citation

If you use Shakedown in your research, please cite it. GitHub's "Cite this repository" button uses [CITATION.cff](CITATION.cff).

```bibtex
@software{shakedown,
  title  = {Shakedown: an open benchmark and stress test for robots},
  author = {{Pulsar Robotics}},
  year   = {2026},
  url    = {https://github.com/Pulsar-Robotics/shakedown}
}
```

## License and acknowledgments

Shakedown's code is released under the [Apache 2.0 license](LICENSE). Third-party robot models keep their original licenses, which are listed in each robot's profile.

Shakedown builds on the work of [LeRobot](https://github.com/huggingface/lerobot), [MuJoCo](https://github.com/google-deepmind/mujoco), [MuJoCo Menagerie](https://github.com/google-deepmind/mujoco_menagerie), [openarm_mujoco](https://github.com/enactic/openarm_mujoco), [wuji-hand-description](https://github.com/wuji-technology/wuji-hand-description) (the simulation models in the demos), [OpenArm](https://github.com/enactic/openarm), [libfranka](https://github.com/frankarobotics/libfranka), [unitree_sdk2_python](https://github.com/unitreerobotics/unitree_sdk2_python) and [wujihandpy](https://pypi.org/project/wujihandpy/). Thank you to their maintainers.

<p align="center">
  Built and maintained by <a href="https://www.pulsar-robotics.com/">Pulsar Robotics</a>, makers of S1.<br/>
  <sub>Need certified results, fleet history or reports for your customers? Pulsar offers that on top of Shakedown.</sub>
</p>
