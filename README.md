# MiniCC: studying compiler pass order

MiniCC is a small integer compiler built for a Compiler Design project. It turns a compact source language into three-address code, builds a control-flow graph, runs optimization passes in configurable orders, and executes the result in a virtual machine.

The project studies a practical compiler question: when several correct optimizations run in sequence, does their order change the resulting program?

For example, on `a = 4; b = a + 2; print(b)`, running `constprop,constfold,constprop,dce` reduces the TAC to `print 6; halt` (2 instructions). Running `dce,constfold,constprop` leaves 5 instructions. Both produce `[6]`; the order changes how much code the passes can remove.

## What it includes

- A hand-written lexer and recursive-descent parser for assignments, `print`, `if`/`else`, `while`, integer arithmetic, and comparisons.
- Three-address code generation, basic-block CFG construction, text dumps, and Graphviz DOT export.
- A virtual machine with truncation-toward-zero integer division and modulo, output capture, instruction counts, and a step limit.
- Reaching-definitions, liveness, and available-copies dataflow analyses.
- Six reorderable optimization passes:
  - `constfold`: evaluates constant operations and constant branches.
  - `constprop`: propagates integer constants when all reaching definitions agree.
  - `copyprop`: propagates available copies across CFG paths.
  - `algebraic`: applies arithmetic identities and strength reduction.
  - `cse`: reuses repeated expressions inside a basic block.
  - `dce`: removes dead assignments while preserving possible division-by-zero errors.
- Thirteen deterministic benchmark programs, a command-line interface, and a unittest suite.

## Results

The experiment exhaustively runs every sequence of the six passes, with repeats allowed, at lengths 1 through 6. This gives 55,986 optimized sequences per benchmark. It also records one unoptimized baseline for each of the 13 benchmarks, for 727,831 result rows total. Every optimized output is checked against its unoptimized VM output, and the experiment stops on a mismatch.

The best fixed sequence is `algebraic+constprop+constfold+copyprop+constprop+dce`. Its geometric-mean dynamic instruction ratio is 0.75348035 relative to unoptimized programs. Six fixed sequences tie for the best ratio. The best fixed sequence reaches the per-program best dynamic count on 12 of 13 benchmarks; `isqrt` is the exception. The geometric mean of per-program best ratios is 0.74739833.

The repeat-until-no-change pipeline `constfold+constprop+copyprop+algebraic+cse+dce` has a ratio of 0.65789298. It repeats passes until no changes remain, so it may run more than six pass steps and is reported separately from the exhaustive length-1-to-6 search. These are instruction counts, not wall-clock timing measurements.

## Requirements

Python 3.10 or newer. The compiler and experiment use only the Python standard library.

## Run it

From the repository root:

```bash
python -m unittest discover -s minicc/tests -v
python main.py minicc/benchmarks/review1.src --dump-tokens --dump-ast --dump-tac --dump-cfg --run
python main.py minicc/benchmarks/review1.src --passes constprop,constfold,constprop,dce --dump-tac --run
```

Run the full experiment and analysis:

```bash
python -m minicc.experiment
python analysis.py
```

The experiment writes `outputs/results.csv`. The analysis script reads that file and writes `outputs/analysis.md` plus raw CSV tables for benchmark summaries, fixed-sequence ratios, pairwise pass interactions, and pass-deletion losses.

## Repository map

```text
minicc/                 Compiler, VM, analyses, passes, tests, benchmarks
minicc/passes/          The six optimization passes
minicc/benchmarks/      Thirteen source programs
outputs/results.csv     Raw baseline and optimized experiment results
outputs/analysis.md     RQ1, RQ2, and RQ3 findings and tables
analysis.py             Rebuilds report tables from results.csv
```

## Limits

- CSE is local to one basic block.
- DCE retains division and modulo assignments because removing one could hide a runtime error.
- Undefined variables evaluate to zero in both the VM and propagation analysis.
- The benchmark suite is small and deterministic; the reported instruction counts do not establish real-time performance.
- Random-program differential testing and loop-invariant code motion remain stretch work.

## Tests

The current suite has 24 tests covering lexing and parsing, TAC and CFG generation, VM behavior, dataflow analyses, each optimization pass, loop and branch cases, CSE self-redefinition, and pass-sequence equivalence.
