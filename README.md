# Rattle vs C • group tickets

A ticket costs $10, or $8 per person for groups of ten or more. A shared Python HTTP server launches a fresh native worker for each quote. The form calls both endpoints. C with GCC is the conventional compiled baseline. Rattle uses its Rust dialect. The HTTP server itself is Python in both cases.

## One local run

![Rattle took longer to compile and produced a larger binary. Its median request and batch times were lower.](chart.svg)

Median elapsed time in milliseconds, x86-64 Linux, GCC 14.2.0, both at -O3. See [raw samples](results.json).

| Measurement | C | Rattle |
|---|---:|---:|
| Build and link, 5 runs | 97.30 | 2704.15 |
| One local HTTP request, 101 runs | 2.71 | 1.77 |
| 20 million quotes in one process, 11 runs | 52.06 | 36.47 |
| Executable bytes | 16,008 | 160,616 |

Rattle took about 28 times as long to build here. It compiled seven library crates from source on each invocation. GCC linked against the installed C library. This is the cost of these build commands. It says little about incremental builds or the upstream comparison to Rust. Both workers skip formal proofs during timing.

The Rattle batch took 30% less time. Each worker cycles through seat counts 1–100 and prints one checksum. This small arithmetic loop may be especially sensitive to optimizer choices. HTTP timings include Python, a new TCP connection, process launch and output parsing. Rattle links statically and C dynamically, which can affect startup and binary size. Requests are sequential. These measurements cannot predict production throughput.

Each series discards one warm-up pair and alternates order. The script checks the batch checksum, all 100 valid inputs per endpoint and four invalid requests per endpoint. Run without Python optimization so assertions remain enabled.

## What failed

[Compiler output](diagnostics.txt) shows both compilers reject a misspelled variable and a string used as a price. Rattle points at the source span and reports the missing name or incompatible types. GCC also suggests the intended variable name.

Both ordinary builds accept changing >= to >. For ten seats they charge $100 instead of $80. [rate.rt](rate.rt) isolates the unit price rule in plain Rattle. Its contract requires an 800-cent price at exactly ten seats. The default tactic proves the correct version. The changed version leaves an [open proof goal](proof.txt) with the branch facts and exits 1. A failed proof generally needs investigation. Here the ten-seat test confirms a real error.

The theorem covers only this separate function and property. It does not cover the worker, input parsing, HTTP or every price. A focused test also caught the boundary error in both languages. For this app I would keep the tests and consider contracts for rules where a mistake is expensive.

## Reproduce

Use an isolated x86-64 Linux machine with AVX2, Bash, Python 3.12, GCC, Git, curl, GNU tar and coreutils. Allow several GB of storage. Run from the repository root in a path without spaces.

[Anthropic's preview](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle) is unaudited. Its bootstrap calls for 32 GiB RAM. This experiment used [unofficial binaries and checked libraries](https://github.com/suryarajendhran/rattle-builds/releases/tag/rattle-3237c1496) with pinned SHA-256 checksums. Those checks verify download integrity only. Running the commands trusts the publisher. Use only local test data. The fast build explicitly disables proof checking.

```sh
./setup                 # fetch source, compiler and proof cache
source env.sh           # repeat in each shell
python3 bench.py        # build workers, check endpoints, write results.json
python3 chart.py        # refresh the README chart from results.json
python3 bugs.py         # generate mutants and diagnostics.txt
./prove                 # prove rate, expect mutant rejection and write proof.txt
python3 server.py       # open http://127.0.0.1:8080/
```

The proof script invokes the theorem step directly with cached logic and core contracts. logic.py reconstructs the system call modules using the upstream model lock and naming conventions in logic/linux/table. The expected failure prints the remaining goal. The script succeeds only if the original passes and the mutant leaves a return goal. Generated sources and binaries stay in out/.
