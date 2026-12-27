"""A synthetic city whose true delay is known."""

import numpy as np
import pandas as pd


def synthetic_city(
    calls: int = 20_000, delay: float = 1.3, late: float = 0.3, uneven: float = 0.0, seed: int = 1
) -> pd.DataFrame:
    """Draw a made-up dispatch log. No row describes a real person.

    Late-coded arrests take ``delay`` times as long. ``uneven`` makes slow
    districts code late more often, which fools a crude comparison.
    """
    rng = np.random.default_rng(seed)
    district = rng.integers(0, 60, calls)
    slow = np.linspace(-0.4, 0.4, 60)[district]
    miss = rng.random(calls) < np.clip(late + uneven * slow, 0.02, 0.98)
    priority = np.where(miss, rng.choice([2, 3, 4], calls, p=[0.6, 0.25, 0.15]), 1)
    minute = rng.integers(0, 3 * 365 * 24 * 60, calls)
    seconds = np.exp(np.log(300) + slow + np.log(delay) * miss + rng.normal(0, 0.45, calls)).round().clip(5, 7000)
    created = pd.Timestamp("2023-01-01") + pd.to_timedelta(minute, unit="min")
    other = rng.choice(["UNCONSCIOUS", "BREATHING", "UNKNOWN", "SICK"], calls, p=[0.46, 0.24, 0.16, 0.14])
    return pd.DataFrame(
        {
            "incident": np.arange(calls).astype(str),
            "first_code": np.where(miss, other, "ARREST"),
            "final_code": "ARREST",
            "first_priority": priority.astype(str),
            "created": created.strftime("%Y-%m-%d %H:%M:%S"),
            "arrived": (created + pd.to_timedelta(seconds, unit="s")).strftime("%Y-%m-%d %H:%M:%S"),
            "district": np.char.add("D", district.astype(str)),
        }
    )
