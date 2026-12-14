# Architecture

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
