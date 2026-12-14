# Command-line reference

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

## Leaderboard

```bash
shakedown submit shakedown-report/so101-<date>.json
```

Submitting is optional and never automatic. Only the results file is uploaded: no video, no camera images, no identifying information. Results are grouped by robot model and measurement method, so scores are only ever compared like for like.
