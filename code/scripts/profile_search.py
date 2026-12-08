"""Evaluate complete candidate sets after the original time-to-first-witness runs."""

import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
from shutil import rmtree
from statistics import mean, median
import subprocess
from uuid import uuid4

from assisted import candidates as grid
from build import BUILD_DIR, EXE, ROOT
from experiment import INPUTS, RESULTS, SEED, check, save, uniform


SEEDS = range(SEED, SEED + 8)
PER_SEED = 128


def proposals(bounds):
    for seed in SEEDS:
        for index, point in enumerate(uniform(bounds, seed, PER_SEED), 1):
            yield "A", str(seed), index, point
    lines = (INPUTS / "direct-candidates.txt").read_text(encoding="utf-8").splitlines()
    for index, line in enumerate(lines, 1):
        yield "B", "archived", index, line.split()
    for index, point in enumerate(grid(bounds), 1):
        yield "C", "corners" if index <= 2**len(bounds) else "with_midpoint", index, point


def summarize(label, rows):
    valid = [row for row in rows if row["verdict"] != "invalid"]
    gaps = [row["gap"] for row in valid]
    return dict(group=label, checked=len(rows), valid=len(valid), invalid=len(rows)-len(valid),
                holds=sum(row["verdict"] == "holds" for row in valid),
                violations=sum(row["verdict"] == "violation" for row in valid),
                unique_valid=len({tuple(row["input"]) for row in valid}),
                min_gap=min(gaps) if gaps else None, median_gap=median(gaps) if gaps else None,
                max_gap=max(gaps) if gaps else None)


def endpoint_effects(rows, bounds):
    # Each low endpoint has a high partner at exactly the same other seven levels.
    values = {tuple(row["input"]): row["gap"] for row in rows}
    if len(values) != 3**len(bounds):
        raise ValueError("Incomplete or duplicate grid")
    effects = []
    for axis, (low, high) in enumerate(bounds):
        changes = [values[point[:axis] + (high,) + point[axis+1:]] - gap
                   for point, gap in values.items() if point[axis] == low]
        if len(changes) != 3**(len(bounds)-1):
            raise ValueError(f"Missing endpoint pairs on axis {axis}")
        effects.append(dict(axis=axis, pairs=len(changes), mean_change=mean(changes),
                            min_change=min(changes), max_change=max(changes)))
    return effects


def near_endpoint_counts(rows, bounds):
    """Count axes within 1% of their interval width of either endpoint."""
    counts = Counter()
    for row in rows:
        if row["verdict"] != "invalid":
            near = sum(min(x-low, high-x) <= 0.01 * (high-low)
                       for x, (low, high) in zip(row["input"], bounds))
            counts[near] += 1
    return dict(sorted(counts.items()))


def collect(out):
    bounds = [tuple(map(float, line.split())) for line in subprocess.check_output(
        [str(EXE), "--bounds"], text=True).splitlines()]
    by_method = {"A": [], "B": [], "C": []}
    with (out / "checks.jsonl").open("w", encoding="utf-8", newline="\n") as log:
        for method, group, index, point in proposals(bounds):
            row = dict(method=method, group=group, index=index, **check(point))
            if row["verdict"] == "invalid":
                row["proposal"] = list(point)
            else:
                row["gap"] = row["output3"] - row["output0"]
            by_method[method].append(row)
            log.write(json.dumps(row, separators=(",", ":"), allow_nan=False) + "\n")
    groups = []
    prefixes = []
    for method, rows in by_method.items():
        for group in dict.fromkeys(row["group"] for row in rows):
            groups.append(summarize(f"{method}/{group}", [r for r in rows if r["group"] == group]))
        prefixes.append(summarize(method, rows[:32]))
    summary = dict(
        revision=json.loads((BUILD_DIR / "build.json").read_text(encoding="utf-8"))["revision"],
        checker_sha256=hashlib.sha256(EXE.read_bytes()).hexdigest(),
        gap_definition="output3 - output0 using the printed checker scores",
        methods=[summarize(method, rows) for method, rows in by_method.items()],
        groups=groups, first_32=prefixes,
        near_endpoint_axis_counts={m: near_endpoint_counts(rows, bounds) for m, rows in by_method.items()},
        endpoint_effects=endpoint_effects(by_method["C"], bounds))
    save(out / "summary.json", summary)
    for entry in summary["methods"]:
        print(entry)


def main():
    os.chdir(ROOT)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=RESULTS / "profile")
    out = parser.parse_args().out
    if out.exists():
        parser.error("Select a new --out directory to preserve the completed profile.")
    out.parent.mkdir(parents=True, exist_ok=True)
    # Create a sibling with normal inherited permissions for the published logs.
    staged = out.with_name(f".{out.name}-{uuid4().hex}")
    staged.mkdir()
    try:
        collect(staged)
        staged.rename(out)
    finally:
        if staged.exists():
            rmtree(staged)


if __name__ == "__main__":
    main()
