"""Command-line interface for Shakedown."""

from __future__ import annotations

import argparse
import sys

from shakedown import __version__
from shakedown.profiles import builtin_profiles

NOT_YET = (
    "shakedown {command} arrives with v0.1. This is a Developer Preview: robot profiles "
    "and simulation demos are available now. Roadmap: "
    "https://github.com/Pulsar-Robotics/shakedown/blob/main/docs/roadmap.md"
)


def _cmd_robots(_: argparse.Namespace) -> int:
    profiles = builtin_profiles()
    width = max(len(robot_id) for robot_id in profiles)
    for robot_id, profile in profiles.items():
        columns = f"{robot_id:<{width}}  {profile.name:<20} {profile.type:<10}"
        print(f"{columns} adapter={profile.adapter}")
    return 0


def _not_yet(args: argparse.Namespace) -> int:
    print(NOT_YET.format(command=args.command), file=sys.stderr)
    return 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="shakedown",
        description="Benchmark and stress-test any robot. One command, one score, one report.",
    )
    parser.add_argument("--version", action="version", version=f"shakedown {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    run = sub.add_parser("run", help="run test suites on a robot")
    run.add_argument("--robot", required=True, help="robot profile id, see `shakedown robots`")
    run.add_argument("--sim", action="store_true", help="run in simulation")
    run.add_argument("--dry-run", action="store_true", help="preview every motion in simulation")
    run.add_argument("--viz", action="store_true", help="open the full window with the 3D view")
    run.add_argument("--suites", default="default", help="comma-separated suites, or 'all'")
    run.add_argument("--reference", choices=["encoders", "camera"], default="encoders")
    run.add_argument("--arm", help="bimanual setups: test only this arm (default: both)")
    run.add_argument("--min-score", type=float, help="exit with an error below this score")
    run.set_defaults(func=_not_yet)

    diff = sub.add_parser("diff", help="compare two runs")
    diff.add_argument("before")
    diff.add_argument("after")
    diff.set_defaults(func=_not_yet)

    submit = sub.add_parser("submit", help="share a result on the public leaderboard")
    submit.add_argument("result")
    submit.set_defaults(func=_not_yet)

    robots = sub.add_parser("robots", help="list available robot profiles")
    robots.set_defaults(func=_cmd_robots)

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
