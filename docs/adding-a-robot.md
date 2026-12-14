# Adding a robot

A robot in Shakedown is a **profile**: a YAML file that says what the robot is, which adapter reaches it, what it can measure and which limits Shakedown must respect. If the robot is already supported by LeRobot or ROS 2, the profile is usually all you need.

## 1. Pick an adapter

| Adapter | Use it when | Notes |
|---|---|---|
| `lerobot` | The robot is supported by [LeRobot](https://github.com/huggingface/lerobot), natively or through a plugin | The fastest path |
| `native` | The manufacturer's SDK gives access to higher control rates or extra sensors | Needs a small driver class |
| `ros2` | The robot has a ROS 2 driver that publishes joint states and accepts trajectories | Timing results are approximate |
| `sim` | Simulation only, from a URDF or MJCF model | Used by `--sim` and `--dry-run` for every robot |

## 2. Write the profile

Create `src/shakedown/profiles/<robot_id>.yaml`:

```yaml
id: my_arm
name: My Arm
type: arm                 # arm, hand, humanoid, mobile_manipulator, mobile_base
# arms: [right, left]     # bimanual setups: both arms are tested, mirrored
dof: 6
adapter: lerobot
adapter_config:
  robot_type: my_arm_follower
  port: auto
model:
  sim: mujoco
  license: Apache-2.0     # license of the simulation model
capabilities:             # what the adapter can measure on this robot
  - joint_position
  - motor_temperature
  - motor_current
safety:                   # Shakedown's own caps, on top of the robot's limits
  speed_scale: 0.5        # fraction of the robot's maximum speed, at most 1
  max_motor_temperature_c: 55
  joint_limit_margin_deg: 5
suites: [joint_health, repeatability, tracking, latency, tasks]
opt_in_suites: [endurance, payload]
```

Check it:

```bash
shakedown robots
pytest tests/test_profiles.py
```

### Bimanual setups

For a robot with two arms, add `arms: [right, left]`, with the prefixes used in its joint names. Shakedown then runs every suite on both arms at the same time, mirroring the motions; you only describe the first arm.

### Choosing safety values

Start conservative. `speed_scale` of 0.5 or less, a joint-limit margin of a few degrees, and a temperature cap well below the motor's own cut-off. It is easy to relax a limit after a few clean runs; it is hard to undo a broken gearbox.

## 3. Add a simulation model

Every robot needs a simulation model, so its suites can be reviewed and tested without hardware. Use the manufacturer's URDF or MJCF when its license allows redistribution, and state that license in the profile.

## 4. Write a native driver (only if needed)

A native driver is a class that implements the adapter interface: connect, read state, send commands, stop and park, and report capabilities. Native drivers live in `src/shakedown/adapters/native/`; the first ones (Franka, OpenArm) arrive in v0.2 and are the reference examples.

## 5. Test and open a PR

1. Run all default suites in simulation.
2. If you own the robot, run them on real hardware, starting with `--dry-run`.
3. Add a robot guide in `docs/robots/` with setup steps and any robot-specific notes.
4. Open a PR using the template, and attach a JSON report from your real-hardware run if you have one.
