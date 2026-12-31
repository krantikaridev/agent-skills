#!/usr/bin/env python3
"""Median actual-over-estimate ratio per tier, for hours and tokens.

Usage: calibrate.py stories.csv
Columns: id, tier, est_hours, act_hours, est_tokens, act_tokens (extra columns are ignored).
Rows with a missing or non-positive estimate or actual are skipped and counted.
Exit codes: 0 done, 3 usage or unreadable file. Standard library only.
"""

from __future__ import annotations

import csv
import statistics
import sys

PAIRS = {"hours": ("est_hours", "act_hours"), "tokens": ("est_tokens", "act_tokens")}


def number(value: str | None) -> float | None:
    try:
        n = float((value or "").strip())
    except ValueError:
        return None
    return n if n > 0 else None


def calibrate(rows: list[dict[str, str]]) -> dict[str, dict[str, dict[str, float]]]:
    ratios: dict[str, dict[str, list[float]]] = {}
    skipped: dict[str, int] = {}
    for row in rows:
        tier = (row.get("tier") or "unknown").strip() or "unknown"
        for name, (est_col, act_col) in PAIRS.items():
            est, act = number(row.get(est_col)), number(row.get(act_col))
            if est is None or act is None:
                skipped[f"{tier}/{name}"] = skipped.get(f"{tier}/{name}", 0) + 1
                continue
            ratios.setdefault(tier, {}).setdefault(name, []).append(act / est)
    out: dict[str, dict[str, dict[str, float]]] = {}
    for tier, by_name in ratios.items():
        for name, values in by_name.items():
            out.setdefault(tier, {})[name] = {
                "median_ratio": round(statistics.median(values), 2),
                "rows": len(values),
                "skipped": skipped.get(f"{tier}/{name}", 0),
            }
    return out


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 3
    try:
        with open(argv[1], newline="") as handle:
            rows = list(csv.DictReader(handle))
    except OSError as err:
        print(f"cannot read {argv[1]}: {err}", file=sys.stderr)
        return 3
    result = calibrate(rows)
    if not result:
        print("no usable rows")
        return 0
    for tier in sorted(result):
        for name in sorted(result[tier]):
            r = result[tier][name]
            print(
                f"{tier:8} {name:7} x{r['median_ratio']:<5} rows={r['rows']} skipped={r['skipped']}"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
