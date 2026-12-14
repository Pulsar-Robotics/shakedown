# Security and safety policy

Shakedown moves real robots, so we treat **unsafe motion** with the same priority as a security vulnerability.

## What to report privately

- A robot moved outside the limits of its profile, or faster than expected
- Shakedown failed to stop when a limit was crossed, or when you pressed Space or Ctrl-C
- A dry run in simulation did not match what the real robot did
- Anything that lets a leaderboard submission, profile or report execute code or leak private data

## How to report

Please **do not open a public issue**. Use GitHub's [private vulnerability reporting](https://github.com/Pulsar-Robotics/shakedown/security/advisories/new) instead.

Include the robot and its revision, the exact command, the Shakedown version and, if possible, the JSON report. If someone was hurt or equipment was damaged, say so first so we can prioritize.

We aim to acknowledge reports within 2 business days and to publish a fix or a mitigation before any public disclosure.

## Supported versions

Until v1.0, only the latest release receives fixes.
