"""Measure late-coded emergencies in a dispatch log, and the time they lost."""

from ._core import Report, Warning_, audit, ratio, read
from ._demo import synthetic_city

__version__ = "0.1.0"
__all__ = ["Report", "Warning_", "audit", "ratio", "read", "synthetic_city"]
