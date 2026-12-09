# CSE 307 Capstone Project 3 — Testing the LunarLander C controller

SBU Computer Science at SUNY Korea · Professor Zhoulai Fu

Heesang Kim (heesang.kim@stonybrook.edu) and Jeehun Chung (jeehun.chung@stonybrook.edu)

We test whether an allowed eight-dimensional input can make the controller return `output[3] <= output[0]` using seeded random sampling (A), direct AI proposals (B), and an AI-assisted grid search (C). The original C run preceded human review; a post-review reproduction is recorded separately.

## Setup, build and test

The recorded run used Windows 11 x86-64, Git 2.55.0.windows.3, Python 3.12.14, and Clang 18.1.6 from Zig 0.13.0. The first build fetches the pinned [controller](https://github.com/emanino/plain_c_nn_benchmark/blob/92901329b63d2efcb3b06305c7c3cf0d4192eae3/benchmarks/reinforcement_learning/c_networks/lunarlander.c) and [property](https://github.com/emanino/plain_c_nn_benchmark/blob/92901329b63d2efcb3b06305c7c3cf0d4192eae3/benchmarks/reinforcement_learning/safety_properties/lunarlander/lunarlander_15_unsafe.c).

```sh
git clone https://github.com/HEEESANGKIM/cse307-lunarlander-testing.git
cd cse307-lunarlander-testing
```

**Windows (PowerShell)**

```powershell
py -3 -m venv .venv
.venv/Scripts/python.exe -m pip install ziglang==0.13.0
.venv/Scripts/python.exe code/scripts/build.py --zig
.venv/Scripts/python.exe code/scripts/experiment.py verify
```

**Linux or macOS** with Python 3.9+ and a C11 compiler (GCC or Clang)

```sh
python3 code/scripts/build.py
python3 code/scripts/experiment.py verify
```

`verify` runs the smoke tests, regenerates the seeded baseline and replays the three saved counterexamples. A successful run prints `PASS`.

## Reproduce the experiments

Use the same interpreter as above in place of `python`. From a fresh clone, these commands write new logs under `code/build/`. For another run, choose fresh output directories. Method B reuses the archived reply and its original 154.940-second response time.

```sh
python code/scripts/experiment.py baseline --out code/build/repeat
python code/scripts/experiment.py direct --response code/prompts/direct-response.txt --proposal-seconds 154.940 --out code/build/repeat
python code/scripts/experiment.py assisted --review code/prompts/assisted-review.txt --out code/build/repeat
```

`code/results/comparison.md` preserves the original same-checker A/B/C timed comparison. The separately reviewed C reproduction from December 9, 2026 is documented in [its run record](code/results/assisted-review-rerun-2026-12-09.md) and [JSON log](code/results/assisted-reviewed-2026-12-09.json). It confirms the known witness and uses a different checker binary hash, so it is not folded into the original comparison table.

To reproduce the optional full-candidate analysis, run `python code/scripts/profile_search.py --out code/build/profile-repeat`. [Archived results](code/results/)

## AI assistance

GPT-6.2 was used as the AI coding assistant for this project. A separate `gpt-6.2-sol` session proposed the inputs for method B. [Original proposal prompt](code/prompts/direct-prompt.txt)

The project member reviewed and approved the unchanged C grid strategy on December 9, 2026, before the separate post-review reproduction. The original December 3 C run happened before that review and is retained as a pre-review pilot.

### Run this repository with an AI coding assistant

Copy this prompt into a coding assistant with terminal and network access.

```text
Clone https://github.com/HEEESANGKIM/cse307-lunarlander-testing.git and follow
the README for your OS. Build the checker, run verify, and rerun A, B and C in
a fresh output directory using the archived B reply and C review. Report the
commit, verification status and log path. From the new logs, show each method's
valid and invalid counts, output0, output3, verdict and checking time. Label
B's archived response time separately. If a command fails, show its error.
```
