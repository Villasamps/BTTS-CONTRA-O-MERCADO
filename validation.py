"""Chronological holdout helpers. No random shuffling for time-dependent market data."""
from datetime import datetime

def split_chronologically(rows, date_key="date", discovery_fraction=0.70):
    if not 0 < discovery_fraction < 1:
        raise ValueError("discovery_fraction must be between 0 and 1")
    ordered = sorted(rows, key=lambda r: str(r.get(date_key) or ""))
    cut = int(len(ordered) * discovery_fraction)
    return ordered[:cut], ordered[cut:]

def assert_no_overlap(discovery, validation, identity=("date", "league", "season", "home", "away")):
    a = {tuple(r.get(k) for k in identity) for r in discovery}
    b = {tuple(r.get(k) for k in identity) for r in validation}
    overlap = a & b
    if overlap:
        raise ValueError(f"Discovery/validation overlap: {len(overlap)} records")
    return True
