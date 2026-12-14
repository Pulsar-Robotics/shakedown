# Contributing to Shakedown

Thanks for helping make robots easier to trust. This guide covers how to set up the project, what we're looking for, and how to get a change merged.

## Ways to contribute

- **Add a robot.** Most robots only need a profile. See [Adding a robot](docs/adding-a-robot.md).
- **Propose a test.** The best new tests come from real problems: a test that would have caught something that went wrong on your robot. Open a [feature request](https://github.com/Pulsar-Robotics/shakedown/issues/new?template=feature_request.yml) describing the problem first.
- **Share results.** Run Shakedown on your hardware and tell us when a score or a diagnostic looks wrong. That feedback is how thresholds get calibrated.
- **Improve the docs.** If something confused you, it will confuse the next person too.

## Development setup

```bash
git clone https://github.com/Pulsar-Robotics/shakedown.git
cd shakedown
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pre-commit install
pytest
```

## Ground rules

1. **Safety comes first.** Every motion goes through the safety guard. A test must never raise a profile's limits, disable an emergency stop or bypass a manufacturer's own safety features. New motions must work with `--dry-run`.
2. **Simulation first.** Every test must run in simulation, so it can be reviewed and tested in CI without hardware.
3. **Declare capabilities.** A test lists what it needs from the robot (control rate, torque sensing, external reference). Never silently fall back to a weaker measurement: skip the test and say why.
4. **Comparable or nothing.** A change to how a metric is measured or scored is a breaking change for the leaderboard. Bump the suite version and describe it in `CHANGELOG.md`.
5. **Licenses.** Only add simulation models whose license allows redistribution, and state the license in the profile.

## Pull requests

- Keep PRs focused: one robot, one test or one fix per PR.
- Fill in the PR template, including how you tested (simulation, real hardware, or both).
- `ruff check .`, `ruff format --check .` and `pytest` must pass.
- Add an entry under **Unreleased** in `CHANGELOG.md`.

A maintainer reviews every PR. Changes to the safety guard or to scoring need two approvals.

## Code of conduct

This project follows our [Code of Conduct](CODE_OF_CONDUCT.md). By participating, you agree to uphold it.
