from pathlib import Path
from .parser import parse
from .codegen import generate
from .passmanager import PASSES
from .vm import run as vmrun

PASSES_ORDER = ("constfold", "constprop", "copyprop", "algebraic", "cse", "dce")


def key(code):
    return tuple((x.op, x.a, x.b, x.c) for x in code)


def main(lengths=range(1, 7)):
    out = Path("outputs")
    out.mkdir(exist_ok=True)
    rows = ["benchmark,sequence,static,dynamic,equivalent"]
    wanted = set(lengths)
    limit = max(wanted, default=0)
    for file in sorted(Path(__file__).with_name("benchmarks").glob("*.src")):
        base = generate(parse(file.read_text()))
        expected, base_steps = vmrun(base)
        pass_cache = {}
        vm_cache = {key(base): (expected, base_steps)}

        def apply(code, name):
            pair = (key(code), name)
            if pair not in pass_cache:
                pass_cache[pair] = PASSES[name].run(code)[0]
            return pass_cache[pair]

        def measure(code):
            code_key = key(code)
            if code_key not in vm_cache:
                vm_cache[code_key] = vmrun(code)
            actual, steps = vm_cache[code_key]
            if actual != expected:
                raise RuntimeError(f"mismatch for {file.stem}")
            return len(code), steps

        static, dynamic = measure(base)
        rows.append(f"{file.stem},none,{static},{dynamic},True")

        def visit(code, seq):
            if len(seq) in wanted:
                static, dynamic = measure(code)
                rows.append(f'{file.stem},{"+".join(seq)},{static},{dynamic},True')
            if len(seq) < limit:
                for name in PASSES_ORDER:
                    visit(apply(code, name), seq + (name,))

        visit(base, ())
    Path("outputs/results.csv").write_text("\n".join(rows) + "\n")
    Path("outputs/results.txt").write_text(f"{len(rows)-1} verified sequence rows\n")
    print(len(rows) - 1)


if __name__ == "__main__":
    main()
