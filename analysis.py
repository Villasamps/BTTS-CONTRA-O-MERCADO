"""Descriptive opening/closing analysis, segments, movement, and CSV exports."""
from __future__ import annotations
import csv
from pathlib import Path
from collections import defaultdict
from .core import classify, btts_result, number, summarize
from .ingest import eligible_rows

def analyze(folder, stake=1.0):
    output = {"opening": [], "closing": []}
    for row in eligible_rows(folder):
        actual = btts_result(row["FTHG"], row["FTAG"])
        for snap, yes_key, no_key in (
            ("opening", "bts_yes_open", "bts_no_open"),
            ("closing", "bts_yes_close", "bts_no_close"),
        ):
            result = classify(row[yes_key], row[no_key], actual)
            if result is None:
                continue
            result.update({
                "date": row.get("Date"), "league": row.get("league"),
                "season": row.get("Season"), "home": row.get("HomeTeam"),
                "away": row.get("AwayTeam"), "actual": actual,
                "source_file": row.get("_source_file"),
            })
            output[snap].append(result)
    return {k: summarize(v, stake) for k, v in output.items()}, output

def grouped_summary(rows, group_fields=("league", "season"), stake=1.0):
    groups = defaultdict(list)
    for row in rows:
        groups[tuple(row.get(f) for f in group_fields)].append(row)
    result = []
    for key, vals in sorted(groups.items(), key=lambda x: str(x[0])):
        s = summarize(vals, stake)
        result.append({**dict(zip(group_fields, key)), **s})
    return result

def movement_analysis(folder):
    rows = []
    for r in eligible_rows(folder):
        op = classify(r["bts_yes_open"], r["bts_no_open"], btts_result(r["FTHG"], r["FTAG"]))
        cl = classify(r["bts_yes_close"], r["bts_no_close"], btts_result(r["FTHG"], r["FTAG"]))
        if not op or not cl:
            continue
        if op["status"] == "EMPATE" or cl["status"] == "EMPATE":
            change = "EMPATE_EM_UMA_ETAPA"
        elif op["favorite"] == cl["favorite"]:
            change = "FAVORITO_MANTEVE"
        else:
            change = "FAVORITO_MUDOU"
        rows.append({
            "date": r.get("Date"), "league": r.get("league"), "season": r.get("Season"),
            "opening_favorite": op["favorite"], "closing_favorite": cl["favorite"],
            "movement_class": change, "actual": op["actual"],
            "opening_break": op["break"], "closing_break": cl["break"],
            "yes_open": number(r["bts_yes_open"]), "yes_close": number(r["bts_yes_close"]),
            "no_open": number(r["bts_no_open"]), "no_close": number(r["bts_no_close"]),
        })
    return rows

def write_csv(path, rows):
    rows = list(rows)
    if not rows:
        Path(path).write_text("", encoding="utf-8")
        return
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
