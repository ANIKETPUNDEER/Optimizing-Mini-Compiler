from ..tac import Instr


def run(code):
    out = []
    changed = False
    for x in code:
        y = Instr(x.op, x.a, x.b, x.c)
        if x.op in ("+", "-") and x.c == 0:
            y = Instr("copy", x.a, x.b)
        elif x.op == "*" and x.c == 1:
            y = Instr("copy", x.a, x.b)
        elif x.op == "*" and x.c == 0:
            y = Instr("copy", x.a, 0)
        elif x.op == "*" and x.c == 2:
            y = Instr("+", x.a, x.b, x.b)
        elif x.op == "-" and x.b == x.c:
            y = Instr("copy", x.a, 0)
        elif x.op == "/" and x.c == 1:
            y = Instr("copy", x.a, x.b)
        changed |= y != x
        out.append(y)
    return out, changed
