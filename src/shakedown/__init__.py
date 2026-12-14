"""Shakedown: benchmark and stress-test any robot."""

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("robot-shakedown")
except PackageNotFoundError:  # running from a source tree without installing
    __version__ = "0.0.0"

__all__ = ["__version__"]
