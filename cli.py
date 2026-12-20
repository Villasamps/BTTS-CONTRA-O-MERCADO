import argparse, json
from pathlib import Path
from .ingest import audit_directory
from .analysis import analyze, grouped_summary, movement_analysis, write_csv

def main():
    p = argparse.ArgumentParser(prog="btts-market")
    sub = p.add_subparsers(dest="command", required=True)
    for name in ("audit", "analyze"):
        sp = sub.add_parser(name)
        sp.add_argument("folder")
        sp.add_argument("--out", default="reports")
        sp.add_argument("--stake", type=float, default=1.0)
    args = p.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    audit = audit_directory(args.folder)
    (out / "audit_inventory.json").write_text(json.dumps(audit, indent=2, ensure_ascii=False), encoding="utf-8")
    if args.command == "audit":
        print(json.dumps({k:v for k,v in audit.items() if k != "files"}, indent=2, ensure_ascii=False))
        return
    summaries, detail = analyze(args.folder, args.stake)
    (out / "market_summary.json").write_text(json.dumps(summaries, indent=2, ensure_ascii=False), encoding="utf-8")
    for snap, rows in detail.items():
        write_csv(out / f"{snap}_detail.csv", rows)
        write_csv(out / f"{snap}_by_league_season.csv", grouped_summary(rows, stake=args.stake))
    write_csv(out / "opening_closing_movement.csv", movement_analysis(args.folder))
    print(json.dumps(summaries, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
