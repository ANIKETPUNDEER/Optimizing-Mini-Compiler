# MiniCC status

Implemented: lexer, parser, AST and TAC dumps, CFG and DOT output, VM, reaching definitions, liveness, global constant propagation, global available-copy propagation, constant folding, algebraic simplification, local CSE, DCE, deterministic experiment, and CSV analysis.

Passes: `constfold` evaluates constant operations and constant branches. `constprop` replaces a use only when all reaching definitions agree on one integer. `copyprop` uses copies available on every incoming path. `algebraic` applies identity and strength reductions. `cse` reuses expressions inside one basic block. `dce` removes dead assignments.

`constfold` does not fold division or modulo by zero.

`constprop` does not replace a variable when reaching definitions disagree.

`copyprop` does not propagate values that are not available copies on every incoming path.

`algebraic` does not rewrite division or modulo except division by one.

`cse` does not reuse expressions across basic blocks or after an operand is redefined.

`dce` does not remove prints, control flow, division, or modulo assignments.

Variables without an assignment are defined as zero in the VM and propagation analysis.

Reproduce from the repository root:

`python -m unittest discover -s minicc/tests -v`

`python -m minicc.experiment`

`python analysis.py`

`python main.py minicc/benchmarks/review1.src --passes constprop,constfold,dce --run`

Measured with `Get-ChildItem -Recurse -Filter *.py | Where-Object { $_.FullName -notlike '*\\give-claude\\*' }`: 26 Python source files and 573 Python lines. The final test run has 24 tests, 24 passed and 0 failed. The experiment has 13 benchmarks and 727,832 CSV lines: 13 baseline rows and 13 times 55,986 six-pass sequences. Every optimized run matched its unoptimized VM output.
