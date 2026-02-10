import argparse
import csv
import glob
import json
import os
from typing import Dict, List


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", nargs="+", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    run_dirs: List[str] = []
    for pattern in args.runs:
        run_dirs.extend(glob.glob(pattern))

    rows: List[Dict[str, str]] = []
    for run_dir in sorted(set(run_dirs)):
        metrics_path = os.path.join(run_dir, "metrics.json")
        if not os.path.exists(metrics_path):
            continue
        with open(metrics_path, "r", encoding="utf-8") as f:
            metrics = json.load(f)
        metrics["run_dir"] = run_dir
        rows.append(metrics)

    if not rows:
        raise SystemExit("No metrics.json found in provided runs")

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    keys = sorted({k for row in rows for k in row.keys()})

    with open(args.out, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


if __name__ == "__main__":
    main()
