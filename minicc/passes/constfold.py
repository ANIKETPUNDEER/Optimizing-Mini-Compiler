from ..tac import Instr
from ..vm import calc


def run(code):
    out = []
    changed = False
    for x in code:
        y = Instr(x.op, x.a, x.b, x.c)
        if (
            x.op in ("neg", "+", "-", "*", "/", "%", "==", "!=", "<", "<=", ">", ">=")
            and isinstance(x.b, int)
            and (x.op == "neg" or isinstance(x.c, int))
            and not (x.op in ("/", "%") and x.c == 0)
        ):
            y = Instr("copy", x.a, calc(x.op, x.b, x.c))
            changed = True
        if x.op == "cjump" and isinstance(x.a, int):
            y = Instr("jump", x.b if x.a else x.c)
            changed = True
        out.append(y)
    return out, changed
