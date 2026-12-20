"""CSV ingestion, row-level validation, and immutable-source inventory."""
from __future__ import annotations
import csv, hashlib
from pathlib import Path
from collections import Counter
from .core import REQUIRED_FIELDS, ODDS_FIELDS, number, valid_odd, btts_result

ALIASES = {
    "date": "Date", "competition": "league", "home_team": "HomeTeam",
    "away_team": "AwayTeam", "fthg": "FTHG", "ftag": "FTAG",
    "btts_yes_open": "bts_yes_open", "btts_no_open": "bts_no_open",
    "btts_yes_close": "bts_yes_close", "btts_no_close": "bts_no_close",
}

def normalize_row(row):
    out = {}
    for k, v in row.items():
        key = (k or "").strip()
        out[ALIASES.get(key.lower(), key)] = (v or "").strip()
    return out

def read_csv(path):
    # utf-8-sig handles BOM; delimiter sniff supports comma/semicolon/tab.
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        sample = f.read(4096)
        f.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
        except csv.Error:
            dialect = csv.excel
        reader = csv.DictReader(f, dialect=dialect)
        for row in reader:
            yield normalize_row(row)

def file_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024*1024), b""):
            h.update(chunk)
    return h.hexdigest()

def audit_directory(folder):
    folder = Path(folder)
    files = sorted(folder.glob("*.csv"))
    inventory, all_rows = [], []
    for path in files:
        rows = list(read_csv(path))
        eligible = []
        missing = Counter()
        invalid = Counter()
        for row in rows:
            for field in REQUIRED_FIELDS:
                if not row.get(field):
                    missing[field] += 1
            odds_ok = all(valid_odd(row.get(x)) for x in ODDS_FIELDS)
            score_ok = btts_result(row.get("FTHG"), row.get("FTAG")) is not None
            if odds_ok and score_ok:
                eligible.append(row)
            for field in ODDS_FIELDS:
                if row.get(field) and not valid_odd(row[field]):
                    invalid[field] += 1
        inventory.append({
            "file": path.name, "rows": len(rows), "eligible_4odds_score": len(eligible),
            "sha256": file_sha256(path),
            "missing_by_field": dict(missing), "invalid_odds_by_field": dict(invalid),
        })
        for idx, row in enumerate(rows, start=2):
            row["_source_file"] = path.name
            row["_source_line"] = idx
            all_rows.append(row)
    keys = Counter(
        (r.get("Date"), r.get("Season"), r.get("HomeTeam"), r.get("AwayTeam"))
        for r in all_rows
    )
    duplicate_keys = [{"key": k, "count": v} for k, v in keys.items() if v > 1]
    return {
        "files": inventory,
        "file_count": len(files),
        "rows_total": sum(x["rows"] for x in inventory),
        "eligible_total": sum(x["eligible_4odds_score"] for x in inventory),
        "duplicate_match_keys": duplicate_keys,
        "duplicate_key_count": len(duplicate_keys),
    }

def eligible_rows(folder):
    for path in sorted(Path(folder).glob("*.csv")):
        for row in read_csv(path):
            actual = btts_result(row.get("FTHG"), row.get("FTAG"))
            if actual and all(valid_odd(row.get(k)) for k in ODDS_FIELDS):
                row["_source_file"] = path.name
                yield row
