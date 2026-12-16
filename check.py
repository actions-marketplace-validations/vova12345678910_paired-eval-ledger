"""Load and compare normalized per-case evaluation scores. Python 3.9+."""
import argparse
from collections import defaultdict
import json
import math
import os
import sys
from pathlib import Path

LIMIT = 32 * 1024 * 1024


def number(value, field, upper=None):
    if type(value) not in (float, int) or not math.isfinite(value):
        raise ValueError(f"{field} must be a finite number")
    if value < 0 or (upper is not None and value > upper):
        raise ValueError(f"{field} is outside its allowed range")
    return value


def load(path):
    with Path(path).open("rb") as stream:
        data = stream.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise ValueError("Run exceeds 32 MiB")
    rows = {}
    for line_no, line in enumerate(data.decode("utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            if not isinstance(row, dict):
                raise ValueError("Expected a JSON object")
            key = row.get("id")
            if not isinstance(key, str) or not key.strip() or len(key) > 512 or any(ord(c)<32 for c in key):
                raise ValueError("Expected a nonblank id with at most 512 printable characters")
            if key in rows:
                raise ValueError("Duplicate case id")
            number(row.get("score"), "score", 1)
            group = row.setdefault("slice", "unassigned")
            if not isinstance(group, str) or not group.strip() or len(group)>256 or not group.isprintable():
                raise ValueError("slice must be a nonblank printable string (max 256)")
            for field in ("latency_ms", "cost_usd"):
                if field in row:
                    number(row[field], field)
            rows[key] = row
        except (ValueError, OverflowError) as exc:
            raise ValueError(f"Invalid eval record at line {line_no}: {exc}") from exc
    if not rows:
        raise ValueError("Empty run")
    return rows


def workspace_file(name):
    root = Path(os.getenv("GITHUB_WORKSPACE", ".")).resolve()
    path = (root / name).resolve(strict=True)
    if root not in path.parents or not path.is_file():
        raise ValueError("Input must be a regular file in the workspace")
    return path


def metric(run, ids, field):
    values = [run[k][field] for k in ids if field in run[k]]
    if len(values) != len(ids):
        return None
    if field == "cost_usd":
        return math.fsum(values)
    return sorted(values)[math.ceil(.95 * len(values)) - 1]


def comparison(base, head, ids, field):
    a, b = [metric(run, ids, field) for run in (base, head)]
    if None in (a, b):
        return "n/a (incomplete)"
    places = 6 if field == "cost_usd" else 2
    return f"{a:.{places}f} -> {b:.{places}f} ({b-a:+.{places}f})"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", nargs="?", default=os.getenv("PEL_BASE"))
    parser.add_argument("candidate", nargs="?", default=os.getenv("PEL_HEAD"))
    parser.add_argument("--max-score-drop", default=os.getenv("PEL_DROP", "0"), type=float)
    parser.add_argument("--max-slice-drop", default=os.getenv("PEL_SLICE_DROP") or None, type=float)
    args = parser.parse_args()
    if not args.baseline or not args.candidate:
        parser.error("Supply baseline.jsonl and candidate.jsonl")
    limit = number(args.max_score_drop, "max-score-drop", 1)
    per_slice = args.max_slice_drop
    if per_slice is not None:
        number(per_slice, "max-slice-drop", 1)
    baseline, candidate = [load(workspace_file(p)) for p in (args.baseline, args.candidate)]
    missing = baseline.keys() - candidate.keys()
    added = candidate.keys() - baseline.keys()
    if missing or added:
        print(f"Case coverage changed: {len(missing)} missing and {len(added)} added.")
        for label, keys in (("Missing", missing), ("Added", added)):
            if keys:
                print(label, ascii(sorted(keys)[:10]))
        return 1
    groups = defaultdict(list)
    for k in baseline:
        group = baseline[k]["slice"]
        if group != candidate[k]["slice"]:
            print(f"Slice changed for {ascii(k)}. Restore cohort membership before comparing.")
            return 1
        groups[group].append(k)
    failed = False
    cohorts = [("Overall", list(baseline), limit)]
    cohorts.extend(("Slice "+ascii(name), groups[name], per_slice) for name in sorted(groups))
    for label, ids, gate in cohorts:
        loss = math.fsum(baseline[k]["score"] - candidate[k]["score"] for k in ids) / len(ids)
        threshold = f"limit {gate:.6f}" if gate is not None else "report only"
        breach = gate is not None and loss > gate + 1e-12
        failed |= breach
        print(f"{label}: {len(ids)} paired cases; mean score drop {loss:.6f}; {threshold}." +
              (" FAIL" if breach else ""))
        print("  p95 ms", comparison(baseline, candidate, ids, "latency_ms"),
              "| total USD", comparison(baseline, candidate, ids, "cost_usd"))
    return int(failed)


if __name__ == "__main__":
    try:
        status = main()
        if status == 1:
            print("Caught a bug before production? Star this free checker on GitHub: https://github.com/vova12345678910/paired-eval-ledger")
        sys.exit(status)
    except (ValueError, OSError, OverflowError, RecursionError) as exc:
        print("Input error:", ascii(str(exc)), file=sys.stderr)
        sys.exit(2)
