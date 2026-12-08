"""Smoke-test, measure, and replay the pinned LunarLander checker."""

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import random
import shutil
import subprocess
import sys
import tempfile
import time

from assisted import candidates as grid
from build import BUILD_DIR, EXE, ROOT


RESULTS = Path("code/results")
INPUTS = Path("code/inputs")
SEED = 307
BATCH = 1024
BUDGET = 600
METHODS = ("baseline", "direct", "b-2", "assisted")


def save(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def check(tokens, timeout=None):
    proc = subprocess.run([str(EXE), "--", *map(str, tokens)], capture_output=True,
                          text=True, timeout=timeout)
    if proc.returncode not in (0, 2):
        raise RuntimeError(proc.stderr or f"Checker failed with status {proc.returncode}")
    return json.loads(proc.stdout)


def smoke(out):
    sample = (INPUTS / "smoke.txt").read_text().split()
    valid = check(sample)
    invalid = check(["1", *sample[1:]])
    comparisons = subprocess.check_output([str(EXE), "--comparison-tests"], text=True)
    if valid["verdict"] == "invalid" or invalid["verdict"] != "invalid":
        raise RuntimeError("Smoke test failed")
    data = dict(valid=valid, rejected_input=["1", *sample[1:]], rejected=invalid,
                comparison_tests=comparisons.splitlines())
    save(out / "smoke.json", data)
    print(json.dumps(data, indent=2))


def comparison_text(out):
    rows = ["| Method | Elapsed (s) | Valid | Invalid | Violation | Stopping reason |",
            "| --- | ---: | ---: | ---: | --- | --- |"]
    for name in METHODS:
        path = out / f"{name}.json"
        if path.exists():
            run = json.loads(path.read_text(encoding="utf-8"))
            rows.append(f"| {name} | {run['elapsed_seconds']:.3f} | {run['valid']} | "
                        f"{run['invalid']} | {run['confirmed']} | {run['stop']} |")
        else:
            rows.append(f"| {name} | — | — | — | Pending | — |")
    return "\n".join(rows) + "\n"


def comparison(out):
    (out / "comparison.md").write_text(comparison_text(out), encoding="utf-8")


def verify():
    """Reproduce the archived baseline through the same CLI used to measure it."""
    if not EXE.is_file():
        raise SystemExit("Build the checker first using code/scripts/build.py.")
    cli = [sys.executable, __file__]

    def read_json(path):
        return json.loads(path.read_text(encoding="utf-8"))

    def read_rows(path):
        return [json.loads(row) for row in path.read_text(encoding="utf-8").splitlines()]

    with tempfile.TemporaryDirectory(dir=BUILD_DIR) as scratch:
        repeat = Path(scratch)
        for action in ("smoke", "baseline"):
            subprocess.run([*cli, action, "--out", str(repeat)], check=True)
        for name, read in (("smoke.json", read_json), ("baseline-checks.jsonl", read_rows)):
            if read(repeat / name) != read(RESULTS / name):
                raise SystemExit(f"Reproduction differs from code/results/{name}")
        archived = read_json(RESULTS / "baseline.json")
        actual = read_json(repeat / "baseline.json")
        for key in ("method", "seed", "batch_size", "budget_seconds", "valid", "invalid",
                    "confirmed", "stop", "witness"):
            if actual[key] != archived[key]:
                raise SystemExit(f"Baseline mismatch for {key}: {actual[key]} != {archived[key]}")
        if actual["build"]["revision"] != archived["build"]["revision"]:
            raise SystemExit("Benchmark revision differs from the archived baseline")
        for method in METHODS:
            log = RESULTS / f"{method}.json"
            if method == "b-2" and not log.exists():
                continue
            run = read_json(log)
            if run["checker_sha256"] != archived["checker_sha256"]:
                raise SystemExit(f"Different checker executable recorded for {method}")
            if run["confirmed"]:
                subprocess.run([*cli, "replay", str(log)], check=True)
        if comparison_text(RESULTS) != (RESULTS / "comparison.md").read_text(encoding="utf-8"):
            raise SystemExit("Archived comparison table disagrees with the measured logs")
    print("PASS: smoke tests, seeded baseline, shared checker, witness replays, and comparison table match.")


def uniform(bounds, seed=SEED, count=BATCH):
    rng = random.Random(seed)
    for _ in range(count):
        yield tuple(rng.uniform(low, high) for low, high in bounds)


def measure(args):
    method, out = args.action, args.out
    if (out / f"{method}.json").exists():
        raise SystemExit("A completed run exists here. Select another --out directory.")
    run = dict(method=method, budget_seconds=BUDGET, valid=0, invalid=0, confirmed=False,
               build=json.loads((BUILD_DIR / "build.json").read_text(encoding="utf-8")),
               checker_sha256=hashlib.sha256(EXE.read_bytes()).hexdigest())
    bounds = [tuple(map(float, row.split())) for row in subprocess.check_output(
        [str(EXE), "--bounds"], text=True).splitlines()]
    wait = 0.0
    if method == "baseline":
        batch = uniform(bounds)
        run.update(seed=SEED, batch_size=BATCH)
    elif method == "assisted":
        review = args.review.read_text(encoding="utf-8").strip() if args.review else ""
        if not review:
            raise SystemExit("Supply the human review notes with --review FILE.")
        run.update(human_review=review, batch_size=3**8, script_sha256=hashlib.sha256(
            Path("code/scripts/assisted.py").read_bytes()).hexdigest())
        batch = grid(bounds)
    else:
        if args.proposal_seconds is None or not math.isfinite(args.proposal_seconds) or args.proposal_seconds < 0:
            raise SystemExit("Supply the actual elapsed proposal time with --proposal-seconds.")
        wait = args.proposal_seconds
        if not args.response and wait < BUDGET:
            raise SystemExit("Supply the verbatim chat reply with --response FILE.")
    started = time.perf_counter()
    if method in ("direct", "b-2"):
        archive = Path("code/prompts") / f"{method}-response.txt"
        extracted = INPUTS / f"{method}-candidates.txt"
        lines = []
        if args.response:
            if archive.exists() and archive.read_bytes() != args.response.read_bytes():
                raise SystemExit("A different direct chat response is already archived.")
            if args.response.resolve() != archive.resolve():
                shutil.copyfile(args.response, archive)
            lines = [line for line in archive.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
            extracted.write_text("".join(line + "\n" for line in lines), encoding="utf-8")
        run.update(model="GPT-6.2", proposal_seconds=wait, batch_size=len(lines))
        if method == "b-2":
            run["interface"] = "ChatGPT, fresh conversation"
        batch = (line.split() for line in lines)
    deadline = started + BUDGET - wait
    stop = "batch exhausted"
    if time.perf_counter() >= deadline:
        stop = "time limit"
    with (out / f"{method}-checks.jsonl").open("w", encoding="utf-8") as log:
        for index, proposal in enumerate(batch, start=1):
            remaining = deadline - time.perf_counter()
            if remaining <= 0:
                stop = "time limit"
                break
            try:
                row = check(proposal, timeout=remaining)
            except subprocess.TimeoutExpired:
                stop = "time limit"
                break
            if time.perf_counter() > deadline:
                stop = "time limit"
                break
            if row["verdict"] == "invalid":
                row["proposal"] = list(proposal)
                run["invalid"] += 1
            else:
                run["valid"] += 1
            log.write(json.dumps(dict(index=index, **row), separators=(",", ":")) + "\n")
            if row["verdict"] == "violation":
                run.update(confirmed=True, witness=row)
                stop = "first confirmed violation"
                break
    run.update(checking_seconds=time.perf_counter() - started, stop=stop)
    run["elapsed_seconds"] = wait + run["checking_seconds"]
    if run["confirmed"]:
        # Independent replay is verification after the timed search.
        if check(run["witness"]["input"]) != run["witness"]:
            raise RuntimeError("Witness replay disagreed with measured scores")
        run["replay"] = f'python code/scripts/experiment.py replay "{(out / (method + ".json")).as_posix()}"'
    save(out / f"{method}.json", run)
    comparison(out)
    print(f"{method}: {stop}, {run['valid']} valid, {run['invalid']} invalid, "
          f"{run['elapsed_seconds']:.3f} s")


def main():
    os.chdir(ROOT)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["verify", "smoke", *METHODS, "replay", "table"])
    parser.add_argument("run", nargs="?", type=Path, help="measured JSON log for replay")
    parser.add_argument("--out", type=Path, default=RESULTS)
    parser.add_argument("--response", type=Path)
    parser.add_argument("--proposal-seconds", type=float)
    parser.add_argument("--review", type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    if args.action == "verify":
        verify()
    elif args.action == "smoke":
        smoke(args.out)
    elif args.action == "table":
        comparison(args.out)
    elif args.action == "replay":
        if args.run is None:
            parser.error("Supply a measured JSON log for replay")
        witness = json.loads(args.run.read_text(encoding="utf-8")).get("witness")
        if not witness:
            raise SystemExit("This run has no confirmed witness.")
        actual = check(witness["input"])
        print(json.dumps(actual))
        if actual != witness:
            raise SystemExit("Replay disagreed with saved result")
    else:
        measure(args)


if __name__ == "__main__":
    main()
