# Scoring

Shakedown turns raw measurements into three things: **diagnostics**, **sub-scores** and the **Shakedown score**.

## From measurement to sub-score

Each metric is compared with two references:

1. **Absolute thresholds for the robot model.** Every metric falls in one of three bands: *good*, *watch* or *repair*. Initial thresholds come from manufacturer specifications where they exist, and are then calibrated on community results.
2. **The fleet.** When enough results of the same model and method exist on the leaderboard, the report also gives a percentile, for example *"better than 70% of SO-101 runs"*.

Each metric becomes a value from 0 to 100. A suite's sub-score is the weighted mean of its metrics.

## The Shakedown score

The Shakedown score is the weighted mean of the sub-scores, on a scale from 0 to 1000. Suites that were skipped are left out, and the report lists them.

On bimanual setups, each metric is measured on both arms and the sub-score uses the worse arm: a pair is only as good as its weakest arm.

Two rules keep scores honest:

- **Like for like.** A score is tagged with the robot model, the suites that ran, the measurement method (for example `--reference encoders`) and the version of each suite. The leaderboard only compares scores with the same tags.
- **Versioned suites.** Any change to how a metric is measured or weighted bumps the suite's version. Older results stay visible but are not ranked against newer ones.

## Diagnostics

Diagnostics are rules that match patterns in the measurements and explain them in plain language, with a likely cause and what to check:

| Pattern | Example diagnostic |
|---|---|
| Friction peak at a fixed angle | *Joint 3: friction peak near +40°. Check horn screw and cable routing.* |
| Backlash above the model's range | *Gripper: backlash above typical range. Check gear wear.* |
| Fast temperature rise on one motor | *Joint 2 heats faster than the others under the same load. Check for binding or an undersized supply.* |
| Repeatability worse than last run | *Repeatability dropped since 2026-12-02. Compare joint_health reports for wear.* |

New diagnostic rules are one of the most useful contributions. See [CONTRIBUTING.md](../CONTRIBUTING.md).
