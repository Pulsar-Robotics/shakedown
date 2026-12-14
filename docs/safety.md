# Safety

Shakedown moves real hardware, sometimes quickly and under load. Read this page before your first run on a real robot.

## Before every run

- [ ] The workspace is clear, and nobody is within the robot's reach
- [ ] The emergency stop is within reach, and you know how to use it
- [ ] The robot is firmly mounted (or on a gantry, for humanoids)
- [ ] Nothing is attached that isn't part of the test
- [ ] You previewed the run with `--dry-run` if this is the first run on this robot, or after changing its profile

## What Shakedown does to keep you safe

- **Profile limits on every command.** Position, speed, torque and temperature caps from the robot's profile are checked before each command is sent. Profiles ship with conservative values: `speed_scale` is 0.5 or less, and joint limits keep a margin from the hardware's own limits.
- **Watchdog.** If the robot stops answering, or the tracking error grows beyond the limit, the run aborts.
- **Abort and park.** Space or Ctrl-C, or any crossed limit, stops the robot, holds its position, moves it slowly to its park pose and turns torque off.
- **Manufacturer safety stays on.** Shakedown never disables an emergency stop, a reflex or a collision detection, such as Franka's.
- **Risky suites are opt-in.** `endurance` and `payload` only run on real hardware when you ask for them.

## Humanoids

Until the locomotion suites ship, humanoids are tested **on a gantry only**: the robot hangs with its feet off the ground, so legs, waist and arms can be tested joint by joint without any risk of a fall. A dry run is required before every first run on a humanoid.

## Reporting a problem

If a robot moved outside its limits or failed to stop, report it privately: see [SECURITY.md](../SECURITY.md).
