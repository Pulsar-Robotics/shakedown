# How it works

This page follows a run of `shakedown run --robot so101` from start to finish.

```mermaid
sequenceDiagram
    actor You
    participant S as Shakedown
    participant R as Robot
    You->>S: shakedown run --robot so101
    S->>R: Read IDs, firmware, voltage, temperatures, calibration
    R-->>S: State
    S->>You: Pre-flight summary, confirm workspace is clear
    You->>S: y
    S->>R: Move slowly to the start pose
    loop For each suite
        S->>R: Commands checked by the safety guard
        R-->>S: Measurements
        S->>You: Live progress and warnings
    end
    S->>R: Park, torque off
    S->>You: Score, diagnostics, report
```

## Two interfaces

The run is the same; only the way you watch it changes.

| | Terminal (default) | Full window (`--viz`) |
|---|---|---|
| Shows | Each suite with a progress bar, then its result and duration, then a summary | A 3D view of the robot with end-effector trails, the suite list, live charts and a summary card |
| Best for | SSH sessions, headless machines, CI, quick checks | Debugging, demos, understanding what a suite does |
| Needs | Nothing | A display (or a forwarded one) |

Both write the same HTML and JSON reports.

## 1. Pre-flight: the robot stays still

Shakedown connects through the adapter in the robot's profile and reads:

- motor IDs and firmware versions
- supply voltage and every motor's temperature
- whether a calibration exists

It refuses to move if a motor doesn't answer, the voltage is low, a motor is already hot or the calibration is missing. Otherwise it prints a summary, the suites it will run and their estimated duration, then asks you to confirm that the workspace is clear and the emergency stop is within reach. The first time you test a robot, it offers a `--dry-run` first.

## 2. Start pose

The robot moves slowly to a reference pose defined in its profile. Every suite starts from this pose.

## 3. Test suites

Suites run one after another. See [Test suites](suites.md) for the motions and metrics of each one.

While a suite runs, the terminal shows the current suite, its progress and any warning as soon as a measurement looks abnormal. Two things stop a run:

- **You**, by pressing Space or Ctrl-C
- **The safety guard**, when a position, speed, torque, temperature or tracking-error limit is crossed

Either way, the robot stops, holds its position, moves slowly to its park pose and turns motor torque off. The report records why the run stopped.

## 4. Park

At the end, the robot returns to its park pose and turns motor torque off.

## 5. Analysis

Raw measurements are turned into metrics, then compared to the robot model's thresholds and, when available, to other robots of the same model. See [Scoring](scoring.md).

Shakedown then writes diagnostics in plain language, for example:

```text
⚠ Joint 3: friction peak near +40° — check horn screw and cable routing
```

## 6. Outputs

Every run writes to `shakedown-report/`:

| File | Content |
|---|---|
| `<robot>-<date>.html` | The report: score, diagnostics, a plot for every test, per-joint details, method used |
| `<robot>-<date>.json` | Raw results, metrics and metadata, for your own analysis or CI |

If an earlier run of the same robot exists, the report includes a comparison. Shakedown then asks whether to submit the result to the [leaderboard](../README.md#leaderboard); the default is no.

## Durations

| Run | Approximate duration |
|---|---|
| Default suites | 10 minutes |
| With `endurance` and `payload` | 30 minutes |
| Simulation | A few minutes |

## Simulation and dry runs

- `--sim` runs the whole run against the robot's MuJoCo model. It measures the controller and the model, not your hardware. Use it to try Shakedown and in CI.
- `--dry-run` replays every planned motion in simulation, at real speed, without connecting to the hardware.
