from ..tac import Instr
from ..analysis import assigned


def run(code):
    out = []
    table = {}
    changed = False
    for x in code:
        if x.op in ("label", "jump", "cjump"):
            table = {}
        y = Instr(x.op, x.a, x.b, x.c)
        if x.op in ("+", "-", "*", "==", "!=", "<", "<=", ">", ">="):
            key = (x.op, x.b, x.c)
            if key in table:
                y = Instr("copy", x.a, table[key])
            else:
                table[key] = x.a
        if assigned(x):
            table = {k: v for k, v in table.items() if x.a not in k and v != x.a}
        if y.op in ("+", "-", "*", "==", "!=", "<", "<=", ">", ">=") and y.a not in (
            y.b,
            y.c,
        ):
            table[(y.op, y.b, y.c)] = y.a
        changed |= y != x
        out.append(y)
    return out, changed
