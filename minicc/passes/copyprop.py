from ..tac import Instr
from ..analysis import available_copies


def run(code):
    points = available_copies(code)
    out = []
    changed = False
    for i, x in enumerate(code):
        y = Instr(x.op, x.a, x.b, x.c)

        def use(v):
            return points[i].get(v, v) if isinstance(v, str) else v

        if x.op in ("copy", "neg"):
            y.b = use(x.b)
        elif x.op in ("+", "-", "*", "/", "%", "==", "!=", "<", "<=", ">", ">="):
            y.b = use(x.b)
            y.c = use(x.c)
        elif x.op in ("print", "cjump"):
            y.a = use(x.a)
        changed |= y != x
        out.append(y)
    return out, changed
