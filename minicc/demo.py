from pathlib import Path
from .lexer import lex, dump as tdump
from .parser import parse
from .ast_nodes import dump as adump
from .codegen import generate
from .tac import dump
from .cfg import dump as cdump, dot
from .vm import run
from .passmanager import run as optimize

src = "a = 4; b = a + 2; print(b);"
tree = parse(src)
code = generate(tree)
opt, log = optimize(code, ["copyprop", "constprop", "constfold"], True)
print("TOKENS\n" + tdump(lex(src)))
print("AST\n" + adump(tree))
print("TAC\n" + dump(code))
print("CFG\n" + cdump(code))
print("OPTIMIZED\n" + dump(opt))
print("OUTPUT", run(opt)[0], "LOG", log)
Path("outputs").mkdir(exist_ok=True)
Path("outputs/cfg.dot").write_text(dot(code))
