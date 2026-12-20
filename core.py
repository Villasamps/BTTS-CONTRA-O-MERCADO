"""Core calculations for BTTS market research. Standard library only."""
from __future__ import annotations
from dataclasses import dataclass, asdict
from typing import Optional, Iterable
import math

ODDS_FIELDS = (
    "bts_yes_open", "bts_no_open",
    "bts_yes_close", "bts_no_close",
)
REQUIRED_FIELDS = (
    "Date", "league", "Season", "HomeTeam", "AwayTeam",
    "FTHG", "FTAG", *ODDS_FIELDS,
)

def number(value) -> Optional[float]:
    if value is None:
        return None
    s = str(value).strip()
    if not s:
        return None
    try:
        x = float(s.replace(",", "."))
    except ValueError:
        return None
    return x if math.isfinite(x) else None

def valid_odd(value) -> bool:
    x = number(value)
    return x is not None and x > 1.0

def btts_result(fthg, ftag) -> Optional[str]:
    h, a = number(fthg), number(ftag)
    if h is None or a is None or h < 0 or a < 0:
        return None
    return "SIM" if h > 0 and a > 0 else "NAO"

def classify(odd_yes, odd_no, actual, tie_tolerance=1e-9):
    """Classify one snapshot; return None for invalid odds/result."""
    y, n = number(odd_yes), number(odd_no)
    if y is None or n is None or y <= 1 or n <= 1 or actual not in ("SIM", "NAO"):
        return None
    if abs(y - n) <= tie_tolerance:
        return {"status": "EMPATE", "favorite": None, "contrarian": None,
                "actual": actual, "break": None, "contrarian_odd": None,
                "favorite_odd": None, "p_yes_fair": None, "p_no_fair": None,
                "overround": 1/y + 1/n - 1}
    fav = "SIM" if y < n else "NAO"
    contra = "NAO" if fav == "SIM" else "SIM"
    inv_y, inv_n = 1/y, 1/n
    total = inv_y + inv_n
    return {
        "status": "CLASSIFICADO",
        "favorite": fav,
        "contrarian": contra,
        "actual": actual,
        "break": actual == contra,
        "contrarian_odd": n if contra == "NAO" else y,
        "favorite_odd": y if fav == "SIM" else n,
        "p_yes_fair": inv_y / total,
        "p_no_fair": inv_n / total,
        "overround": total - 1,
    }

def settle_flat_stake(odd, won, stake=1.0):
    """Net P/L: winning return includes stake, losing bet loses stake."""
    o = number(odd)
    if o is None or o <= 1 or stake <= 0:
        raise ValueError("Odd must be >1 and stake must be positive.")
    return stake * (o - 1) if won else -stake

def summarize(records: Iterable[dict], stake=1.0):
    rows = list(records)
    ties = [r for r in rows if r["status"] == "EMPATE"]
    classified = [r for r in rows if r["status"] == "CLASSIFICADO"]
    breaks = [r for r in classified if r["break"]]
    confirms = [r for r in classified if not r["break"]]
    pnl = sum(settle_flat_stake(r["contrarian_odd"], r["break"], stake) for r in classified)
    n = len(classified)
    return {
        "total_rows": len(rows), "classified": n, "ties": len(ties),
        "breaks": len(breaks), "confirmations": len(confirms),
        "break_rate": len(breaks)/n if n else None,
        "contrarian_hit_rate": len(breaks)/n if n else None,
        "contrarian_avg_odds": (
            sum(r["contrarian_odd"] for r in classified)/n if n else None
        ),
        "stake_per_bet": stake, "total_staked": n*stake,
        "net_profit": pnl, "roi": pnl/(n*stake) if n else None,
        "break_even_rate_at_avg_odds": (
            1/(sum(r["contrarian_odd"] for r in classified)/n) if n else None
        ),
    }
