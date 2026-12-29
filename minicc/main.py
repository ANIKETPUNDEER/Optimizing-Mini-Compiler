import argparse
from pathlib import Path
from .lexer import lex, dump as tdump
from .parser import parse
from .ast_nodes import dump as adump
from .codegen import generate
from .tac import dump
from .cfg import dump as cdump, dot
from .vm import run
from .passmanager import run as optimize


def main():
    p = argparse.ArgumentParser()
    p.add_argument("file")
    p.add_argument("--dump-tokens", action="store_true")
    p.add_argument("--dump-ast", action="store_true")
    p.add_argument("--dump-tac", action="store_true")
    p.add_argument("--dump-cfg", action="store_true")
    p.add_argument("--run", action="store_true")
    p.add_argument("--passes")
    p.add_argument("--fixpoint", action="store_true")
    p.add_argument("--dot", action="store_true")
    a = p.parse_args()
    src = Path(a.file).read_text()
    tree = parse(src)
    code = generate(tree)
    if a.dump_tokens:
        print(tdump(lex(src)))
    if a.dump_ast:
        print(adump(tree))
    if a.passes:
        code, log = optimize(code, a.passes.split(","), a.fixpoint)
        print("passes", log)
    if a.dump_tac:
        print(dump(code))
    if a.dump_cfg:
        print(cdump(code))
    if a.dot:
        Path("outputs").mkdir(exist_ok=True)
        Path("outputs/cfg.dot").write_text(dot(code))
        print("outputs/cfg.dot")
    if a.run:
        print("output:", run(code)[0])


if __name__ == "__main__":
    main()
