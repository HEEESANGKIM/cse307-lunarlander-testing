# SBU Computer Science at SUNY Korea

**Heesang Kim** · heesang.kim@stonybrook.edu  
**Teammate:** Student A

## CSE 307 Capstone Project 3 — Testing a C neural network controller

**Instructor:** Professor Zhoulai Fu

Can a valid eight-dimensional input make the LunarLander controller return
`output[3] <= output[0]`? **Yes.** With seed 307, the first random sample gave
`output[3] = -2.63362741` and `output[0] = -1.61052692`. Replaying the saved
input reproduced both scores. This establishes a counterexample for the pinned
C network. All three methods found a distinct counterexample on their first
checked candidate. The direct-proposal run took 154.947 seconds, including
154.940 seconds from dispatch to receipt of the 32-row batch. The corner-first script took 0.006
seconds. One run per method cannot establish average search performance.
[Measured baseline](code/results/baseline.json) · [Method comparison](code/results/comparison.md)

The fixed-candidate follow-up checked 1,024 uniform draws, all 32 archived
model proposals and the complete 6,561-point grid. All 7,617 evaluations
violated the property. The analysis compares score gaps, endpoint coverage
and paired changes along each grid axis. [Follow-up results and reproduction](code/results/profile-findings.md) · [Evidence and paper-writing prompt](code/prompts/report-writing.md)

## Reproduce the recorded result

Run commands from the repository root. The checker requires a C11 compiler
with binary32 floats. The scripts use Python 3.9+ and its standard library.
Git and network access are needed to fetch the benchmark once. The recorded run
used Windows 11 x86-64, Git 2.55.0.windows.3, Python 3.12.14, and Clang 18.1.6
from Zig 0.13.0. Inference runs on the CPU. Start from a checkout containing
`README.md` and `code/`, including the archived evidence in `code/results/`.
To obtain the project, run

```sh
git clone https://github.com/HEEESANGKIM/cse307-lunarlander-testing.git
cd cse307-lunarlander-testing
```

**Windows (PowerShell).** These commands install the recorded compiler in a
local virtual environment, fetch the pinned sources, build the checker, and
verify the recorded result.

```powershell
py -3 -m venv .venv
.venv/Scripts/python.exe -m pip install ziglang==0.13.0
.venv/Scripts/python.exe code/scripts/build.py --zig
.venv/Scripts/python.exe code/scripts/experiment.py verify
```

If the Python launcher cannot find an interpreter, substitute the path to
your Python executable for `py -3`. The recorded Windows setup used

```powershell
& 'C:/Users/USER/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe' -m venv .venv
```

**Linux or macOS.** With GCC or Clang installed, use the system C compiler.
Set `CC` to its executable if the name differs from `cc`.

```sh
python3 code/scripts/build.py
python3 code/scripts/experiment.py verify
```

**Expected result.** `verify` runs the smoke tests, regenerates the seed-307
baseline in a temporary directory, and replays each confirmed witness. The first baseline
candidate must give `output[0] = -1.61052692`, `output[3] = -2.63362741`,
verdict `violation`, one valid input, and zero invalid inputs. It compares
the candidate log, stopping reason and smoke results with the archived
evidence, checks that all three run logs identify the same executable by
SHA-256, and checks the comparison table against the saved runs. Success
exits 0 and prints
`PASS: smoke tests, seeded baseline, shared checker, witness replays, and comparison table match.`
A mismatch exits nonzero. Runtime and compiler metadata can vary between
machines.

**Build files.** The submission includes the build and test scripts in
`code/scripts/` and the recorded experiment logs in `code/results/`.
Running the build script creates `code/build/` with the pinned C files,
generated bounds, checker executable, and local build metadata. Git ignores
this directory and the upstream source cache `.upstream/`.

The build uses `-std=c11 -O2 -fno-fast-math -ffp-contract=off -Icode/build`.
`code/build/build.json` records the current compiler and command. Each measured
run preserves its original command, including the former `build/` path in the
[first baseline](code/results/initial/baseline.json). The comparison uses a
new seed-307 run made with the exact executable used for B and C.

## What the checker tests

The benchmark revision is `92901329b63d2efcb3b06305c7c3cf0d4192eae3`.
The property declares one row of eight C `float` inputs, assigns an independent
nondeterministic float to each index, and applies the eight inclusive bounds
below. The table uses the decimal literals from the property. C rounds each
`f`-suffixed literal to binary32. The build extracts the same literals into
the checker's bounds array. [Original property](https://github.com/emanino/plain_c_nn_benchmark/blob/92901329b63d2efcb3b06305c7c3cf0d4192eae3/benchmarks/reinforcement_learning/safety_properties/lunarlander/lunarlander_15_unsafe.c)

| Input index | Lower bound | Upper bound |
| ---: | ---: | ---: |
| 0 | -0.058966294732262704 | 0.06981929918782911 |
| 1 | 0.1356072030399541 | 0.2643927969600459 |
| 2 | 0.4852362237308721 | 0.614021817650964 |
| 3 | -0.0808465498751104 | 0.04793904404498141 |
| 4 | -0.07067394606800875 | 0.05811164785208306 |
| 5 | -0.18889181992070875 | -0.060106226000616936 |
| 6 | -0.0643927969600459 | 0.0643927969600459 |
| 7 | -0.0643927969600459 | 0.0643927969600459 |

Pass inputs in tensor order, index 0 through 7. These eight intervals
are the complete set of assumptions, including for indices 6 and 7.
The property calls `entry(const float input[1][8], float output[1][4])`
and asserts `!(output[0][3] <= output[0][0])`. Equality is a violation.
The unmodified network defines `entry`, the weights, and all inference code.
It includes standard C headers and the upstream verifier header. Only the
property harness calls the nondeterministic input function. The executable
links the network with our checker as its entry point. [Network](https://github.com/emanino/plain_c_nn_benchmark/blob/92901329b63d2efcb3b06305c7c3cf0d4192eae3/benchmarks/reinforcement_learning/c_networks/lunarlander.c) · [Verifier header](https://github.com/emanino/plain_c_nn_benchmark/blob/92901329b63d2efcb3b06305c7c3cf0d4192eae3/extern/verifier_functions.h) · [Checker](code/src/checker.c)

```powershell
.\code\build\checker.exe --bounds
.\code\build\checker.exe 0 0.2 0.55 0 0 -0.12 0 0
.\code\build\checker.exe --comparison-tests
```

Use `./code/build/checker` on POSIX. The checker converts each token with `strtof`,
rejects malformed, nonfinite, or out-of-range values, and requires exactly
eight tokens. A valid row exits 0 and prints its input, scores, and either
`holds` or `violation`. An invalid row exits 2. Inputs and scores use nine
significant decimal digits to round-trip binary32 values. The smoke log
includes a real network evaluation, an out-of-range rejection, and three
synthetic comparison tests for greater than, equality, and less than. [Smoke evidence](code/results/smoke.json)

## Experiment methods

All methods use the same checker executable. The preselected stopping rules
are the first checker-confirmed violation, exhaustion of the method's finite
batch, or 600 seconds, whichever comes first. Setup and smoke tests precede
measurement. The clock includes candidate generation, checker process startup,
inference, and per-row logging. Replay and summary generation follow measurement.
Counts cover candidates checked within budget. Elapsed times depend on the
machine. One successful draw establishes existence but cannot rank the methods.

**A. Seeded random sampling.** Python's `random.Random(307)` samples each axis
independently with `uniform` between the checker's bounds. The batch limit is
1,024 rows. The measured command was
`.venv/Scripts/python.exe code/scripts/experiment.py baseline`. To repeat it
beside the archived run and replay the repeat, use a new output directory.

```powershell
.venv/Scripts/python.exe code/scripts/experiment.py replay code/results/baseline.json
.venv/Scripts/python.exe code/scripts/experiment.py baseline --out code/build/repeat-run
.venv/Scripts/python.exe code/scripts/experiment.py replay code/build/repeat-run/baseline.json
```

**B. Direct proposals from an independent GPT-6.2 conversation.** A fresh
`gpt-6.2-sol` agent received the pinned network, the property and the prompt.
It returned 32 rows. The checker confirmed the first row and stopped. To
recheck the archived batch, use its recorded proposal time. A new live run
requires measuring the new response wait from dispatch through receipt.
[Session and timing](code/prompts/direct-session.md) · [Prompt](code/prompts/direct-prompt.txt) · [Response](code/prompts/direct-response.txt)

```powershell
.venv/Scripts/python.exe code/scripts/experiment.py direct --response code/prompts/direct-response.txt --proposal-seconds 154.940 --out code/build/recheck-direct
```

The importer archives the response under `code/prompts/direct-response.txt`
and saves every nonblank line in `code/inputs/direct-candidates.txt`. Each
line is one proposal, in original order. Headings, fences, malformed rows,
and out-of-range rows count as invalid when checked. Rows after a stopping
condition remain available in the extracted batch. The remaining checking
budget is 600 seconds minus the actual proposal time.

**B-2. Standard ChatGPT conversation (additional trial).** Use a new GPT-6.2
conversation in ChatGPT. Attach the pinned files `code/build/lunarlander.c`
and `code/build/lunarlander_15_unsafe.c`. Send the same
[direct-proposal prompt](code/prompts/direct-prompt.txt). Measure from sending
the prompt until the complete response arrives. Keep the entire reply in a
UTF-8 text file. The same checker, 600-second total budget and first-violation
rule apply. The command below archives the reply and imported candidates under
the `b-2` name and records the result in `code/results/b-2.json`.

```powershell
$reply = Read-Host 'Path to the complete B-2 response'
$seconds = Read-Host 'Measured seconds from sending to receipt'
.venv/Scripts/python.exe code/scripts/experiment.py b-2 --response "$reply" --proposal-seconds $seconds
```

If no answer arrives by the 600-second deadline, record that observed outcome
with `b-2 --proposal-seconds 600`. The comparison table shows the trial as
pending until an actual run is recorded.

**C. AI-assisted search.** Heesang reviewed the two lines that put the
256 corners first and admit only midpoint-containing combinations in the
second pass. He approved that order without edits. The grid contains 6,561
possible candidates. The first corner (all eight lower bounds) produced a
violation, so no midpoint was tested. Repeat with the recorded review in a
fresh output directory. [Generator](code/scripts/assisted.py) ·
[Human review](code/prompts/assisted-review.txt) · [Measured run](code/results/assisted.json)

```powershell
.venv/Scripts/python.exe code/scripts/experiment.py assisted --review code/prompts/assisted-review.txt --out code/build/repeat-assisted
```

Each run writes `code/results/<method>-checks.jsonl` and
`code/results/<method>.json`. The latter contains the stopping reason, timing,
counts, build, and any witness and replay command. The runner rebuilds the
comparison from the JSON logs after each run. To regenerate it independently
or replay the saved witnesses, use the following commands.

```powershell
.venv/Scripts/python.exe code/scripts/experiment.py table
.venv/Scripts/python.exe code/scripts/experiment.py replay code/results/direct.json
.venv/Scripts/python.exe code/scripts/experiment.py replay code/results/assisted.json
```

## AI assistance

GPT-6.2 was used as the AI coding assistant for this project.
It inspected the pinned sources, integrated the C checker, wrote the sampling
and import scripts, ran all three methods, and replayed their witnesses.
The independent GPT-6.2 agent proposed the numeric inputs for method B.
Heesang selected the independent-agent setup and reviewed the corner-first
generator before method C. The exact English implementation request and the assistant's
technical handoff are saved below. The full implementation conversation still
needs to be exported by the project member. [Implementation request](code/prompts/implementation-request.txt) · [Technical handoff](code/prompts/implementation-response.md)
