# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html). Test suites are versioned separately, because any change to how a metric is measured affects the leaderboard.

## [Unreleased]

### Added

- Project structure, documentation and contribution guidelines
- Robot profile format with validation, and profiles for SO-101, OpenArm, Franka FR3, Unitree G1 and Wuji Hand
- `shakedown robots` command; `run`, `diff` and `submit` arrive with v0.1
- Two interfaces: terminal output by default, full window with a 3D view with `--viz`
- Bimanual setups: `arms` in robot profiles, both arms tested by default, `--arm` to test one
- README demo GIFs for SO-101, Franka FR3, OpenArm and Wuji Hand, rendered from MuJoCo simulations (`scripts/demo/`)
