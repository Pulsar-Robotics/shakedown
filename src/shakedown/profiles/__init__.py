"""Robot profiles: what a robot is, how to reach it, and the limits Shakedown must respect."""

from __future__ import annotations

from dataclasses import dataclass, field
from importlib.resources import files
from pathlib import Path
from typing import Any

import yaml

ADAPTERS = {"lerobot", "native", "ros2", "sim"}
ROBOT_TYPES = {"arm", "hand", "humanoid", "mobile_manipulator", "mobile_base"}
SUITES = {
    "joint_health",
    "repeatability",
    "tracking",
    "latency",
    "tasks",
    "endurance",
    "payload",
    "hand",
}
REQUIRED_KEYS = ("id", "name", "type", "adapter", "safety", "suites")
REQUIRED_SAFETY_KEYS = ("speed_scale", "max_motor_temperature_c", "joint_limit_margin_deg")


class ProfileError(ValueError):
    """Raised when a robot profile is missing fields or has invalid values."""


@dataclass(frozen=True)
class Profile:
    id: str
    name: str
    type: str
    adapter: str
    safety: dict[str, Any]
    suites: list[str]
    opt_in_suites: list[str] = field(default_factory=list)
    capabilities: list[str] = field(default_factory=list)
    arms: list[str] = field(default_factory=list)
    raw: dict[str, Any] = field(default_factory=dict, repr=False)

    @property
    def bimanual(self) -> bool:
        """Bimanual setups run every suite on both arms, mirrored and at the same time."""
        return len(self.arms) == 2


def _validate(data: dict[str, Any], source: str) -> Profile:
    missing = [key for key in REQUIRED_KEYS if key not in data]
    if missing:
        raise ProfileError(f"{source}: missing keys {missing}")
    if data["adapter"] not in ADAPTERS:
        raise ProfileError(f"{source}: unknown adapter {data['adapter']!r}")
    if data["type"] not in ROBOT_TYPES:
        raise ProfileError(f"{source}: unknown robot type {data['type']!r}")

    safety = data["safety"]
    missing_safety = [key for key in REQUIRED_SAFETY_KEYS if key not in safety]
    if missing_safety:
        raise ProfileError(f"{source}: missing safety keys {missing_safety}")
    if not 0 < float(safety["speed_scale"]) <= 1:
        raise ProfileError(f"{source}: safety.speed_scale must be in (0, 1]")

    opt_in = data.get("opt_in_suites", [])
    unknown = sorted((set(data["suites"]) | set(opt_in)) - SUITES)
    if unknown:
        raise ProfileError(f"{source}: unknown suites {unknown}")

    arms = data.get("arms", [])
    if arms and (len(arms) not in (1, 2) or len(set(arms)) != len(arms)):
        raise ProfileError(f"{source}: arms must list one or two distinct arm names")

    return Profile(
        id=data["id"],
        name=data["name"],
        type=data["type"],
        adapter=data["adapter"],
        safety=safety,
        suites=list(data["suites"]),
        opt_in_suites=list(opt_in),
        capabilities=list(data.get("capabilities", [])),
        arms=list(arms),
        raw=data,
    )


def load_profile(path: str | Path) -> Profile:
    """Load and validate a single profile file."""
    path = Path(path)
    with path.open(encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    if not isinstance(data, dict):
        raise ProfileError(f"{path.name}: expected a YAML mapping")
    return _validate(data, path.name)


def builtin_profiles() -> dict[str, Profile]:
    """Return the profiles shipped with Shakedown, keyed by robot id."""
    profiles: dict[str, Profile] = {}
    for entry in files(__package__).iterdir():
        if entry.name.endswith(".yaml"):
            data = yaml.safe_load(entry.read_text(encoding="utf-8"))
            profile = _validate(data, entry.name)
            profiles[profile.id] = profile
    return dict(sorted(profiles.items()))
