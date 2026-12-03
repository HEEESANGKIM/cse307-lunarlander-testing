"""Fetch the three pinned source blobs and compile the CPU checker."""

import argparse
import json
import os
from pathlib import Path
import platform
import re
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
PIN = "92901329b63d2efcb3b06305c7c3cf0d4192eae3"
UPSTREAM = "https://github.com/emanino/plain_c_nn_benchmark.git"
BASE = "benchmarks/reinforcement_learning/"
SOURCES = [
    BASE + "safety_properties/lunarlander/lunarlander_15_unsafe.c",
    BASE + "c_networks/lunarlander.c",
    "extern/verifier_functions.h",
]
BUILD_DIR = Path("code/build")
EXE = BUILD_DIR / ("checker.exe" if os.name == "nt" else "checker")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zig", action="store_true", help="use the ziglang compiler package")
    args = parser.parse_args()
    os.chdir(ROOT)
    BUILD_DIR.mkdir(exist_ok=True)
    cache = Path(".upstream")
    git = ["git", "-C", str(cache)]
    if not cache.exists():
        subprocess.run(["git", "init", "--quiet", str(cache)], check=True)
    if subprocess.run(git + ["cat-file", "-e", PIN], stderr=subprocess.DEVNULL).returncode:
        subprocess.run(git + ["fetch", "--depth=1", UPSTREAM, PIN], check=True)
    for source in SOURCES:
        data = subprocess.check_output(git + ["show", f"{PIN}:{source}"])
        (BUILD_DIR / Path(source).name).write_bytes(data)

    # Take the literal f-suffixed endpoints directly from each assumption.
    prop = (BUILD_DIR / Path(SOURCES[0]).name).read_text(encoding="utf-8")
    assumptions = [line.strip() for line in prop.splitlines() if "__VERIFIER_assume" in line]
    rows = []
    for i, line in enumerate(assumptions):
        x = re.escape(f"tensor_input[0][{i}]")
        value = r"(-?[0-9.]+f)"
        match = re.fullmatch(rf"__VERIFIER_assume\({x} >= {value} && {x} <= {value}\);", line)
        if not match:
            raise ValueError(f"Unrecognized input constraint: {line}")
        rows.append("    {" + ", ".join(match.groups()) + "}")
    if len(rows) != 8:
        raise ValueError("Expected eight input constraints")
    (BUILD_DIR / "bounds.h").write_text(
        "static const float bounds[8][2] = {\n" + ",\n".join(rows) + "\n};\n",
        encoding="ascii",
    )
    compiler = [sys.executable, "-m", "ziglang", "cc"] if args.zig else [os.getenv("CC", "cc")]
    if args.zig:
        os.environ["ZIG_GLOBAL_CACHE_DIR"] = str(BUILD_DIR.resolve() / "zig-cache")
        os.environ["ZIG_LOCAL_CACHE_DIR"] = str(BUILD_DIR.resolve() / "zig-local")
    flags = ["-std=c11", "-O2", "-fno-fast-math", "-ffp-contract=off", f"-I{BUILD_DIR.as_posix()}"]
    network = (BUILD_DIR / "lunarlander.c").as_posix()
    command = compiler + flags + ["code/src/checker.c", network, "-o", EXE.as_posix()]
    version = subprocess.check_output(compiler + ["--version"], text=True).strip()
    subprocess.run(command, check=True)
    metadata = dict(revision=PIN, compiler=version, command=command,
                    python=platform.python_version(), platform=platform.platform())
    (BUILD_DIR / "build.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    print(version)
    print("Built", EXE, "with", " ".join(flags))


if __name__ == "__main__":
    main()
