# Test suites

Each suite declares the **capabilities** it needs. If the robot's adapter can't provide one, the suite (or the affected metric) is skipped, and the report says why. Shakedown never silently falls back to a weaker measurement.

| Suite | Default | Needs |
|---|:---:|---|
| [`joint_health`](#joint_health) | ✅ | `joint_position`; better with `motor_current`, `dual_encoder` |
| [`repeatability`](#repeatability) | ✅ | `joint_position`; `camera` for end-effector repeatability |
| [`tracking`](#tracking) | ✅ | `joint_position` |
| [`latency`](#latency) | ✅ | `joint_position`; finer results with high control rates |
| [`tasks`](#tasks) | ✅ arms | `joint_position`, printed target mat |
| [`endurance`](#endurance) | opt-in | `motor_temperature` |
| [`payload`](#payload) | opt-in | Known weights; better with `joint_torque` |
| [`hand`](#hand) | hands | `joint_position`; better with `joint_effort`, tactile sensors |

## Bimanual setups

When a profile lists two arms (`arms: [right, left]`, as for OpenArm), **both arms go through every suite**, mirrored and at the same time:

- Every motion of the first arm is mirrored on the second. Which joints are inverted is found from the kinematics, so mirrored motions stay symmetric even when the two arms' joint conventions differ.
- Metrics are computed for each arm. The report shows them side by side, and a large gap between the two arms gets its own diagnostic.
- Ranges and poses are chosen so the two arms stay clear of each other. A run aborts if the arms touch.

To test a single arm, for example after a repair, add `--arm right` or `--arm left`.

## `joint_health`

**Motion.** Each joint sweeps slowly through its full range, one at a time, then makes small back-and-forth reversals at several points.

**Metrics.**
- Usable range compared to the profile's range
- Friction profile: current (or torque) as a function of position, with hard spots flagged
- Encoder consistency: jumps and noise
- Backlash at each reversal. On robots with two encoders per joint (such as OpenArm), backlash is measured directly from the difference between the rotor and output encoders.

## `repeatability`

**Motion.** The robot visits 5 poses, about 30 times each, in a fixed order. The method is inspired by ISO 9283.

**Metrics.** Spread around each pose.

**Measurement method.** This matters for comparing results:

| `--reference` | What is measured | Catches |
|---|---|---|
| `encoders` (default) | Joint positions from the robot's own encoders | Motor and calibration problems |
| `camera` | End-effector pose from a camera and a printed fiducial marker | Also gear backlash and link flex |

The method is written in every report, and results are only compared between runs that used the same method.

## `tracking`

**Motion.** Sine sweeps of increasing frequency, joint by joint, then a few multi-joint trajectories.

**Metrics.** Tracking error, lag, and the speed at which tracking breaks down.

## `latency`

**Motion.** Small step commands from rest.

**Metrics.** Time from command to the first measured motion, and the jitter of the control loop. Results depend on the adapter's control rate, which is recorded in the report.

## `tasks`

**Setup.** Print the standard target mat (a PDF shipped with v0.1) and place it at the position given in the robot's guide.

**Motion.** Reaches to each target in a fixed sequence.

**Metrics.** Success rate and time per reach.

## `endurance`

**Motion.** A fixed duty cycle, repeated for 15 to 20 minutes.

**Metrics.** Temperature rise per motor, position drift and current trend. The run stops early if a motor reaches the profile's temperature cap.

## `payload`

**Setup.** Shakedown asks you to attach known weights, one step at a time, never above the robot's rated payload.

**Metrics.** Position holding and current (or torque) under load.

## `hand`

For dexterous hands, instead of arm repeatability and tasks.

**Motion.** Each finger sweeps its range, then performs repeated grasp cycles.

**Metrics.** Range per finger, tracking per finger, grip effort, and tactile sensor health when the hand has tactile sensors. With `endurance`, grasp cycles are counted, so wear can be tracked against the manufacturer's rated life.
